import asyncio
import base64
import hashlib
import json
from dataclasses import dataclass
from typing import Awaitable, Callable
from urllib.parse import urlsplit
from uuid import uuid4
from playwright.async_api import Error as BrowserError, TimeoutError as BrowserTimeout

from backend import browser, documents, greenhouse_assist, integrations, matching, public_portal, standard_form, store


ACTIVE = {"running", "submitting"}
RECOVERABLE = {"paused", "failed", "queued"}
frames = {}
workers = {}
assists = {}
answer_waiters = {}


@dataclass
class PendingQuestion:
    id: str
    question: str
    kind: str
    choices: list[str]
    validate: Callable[[str], Awaitable[bool]]
    reply: asyncio.Future
    sent: bool


def job(job_id):
    with store.connection() as db:
        row = db.execute(
            "SELECT j.*, o.stage AS outcome FROM jobs j LEFT JOIN application_outcomes o ON o.job_id=j.id WHERE j.id=?",
            (job_id,),
        ).fetchone()
        if not row:
            raise browser.WorkflowError("Application was not found.")
        result = dict(row)
        if result["analysis"]:
            result["analysis"] = json.loads(result["analysis"])
        result["events"] = [dict(event) for event in db.execute(
            "SELECT message,created FROM events WHERE job_id=? ORDER BY id DESC LIMIT 30", (job_id,))]
        result["test_portal"] = browser.demo(result["url"])
        result["greenhouse"] = urlsplit(result["url"]).hostname in browser.GREENHOUSE
        screening = db.execute("SELECT question,answer FROM screening_answers WHERE job_id=?", (job_id,)).fetchone()
        if not screening and result["state"] == "needs_answer":
            screening = db.execute("SELECT question,answer FROM form_answers WHERE job_id=? AND answer IS NULL ORDER BY rowid DESC LIMIT 1", (job_id,)).fetchone()
        result["screening"] = dict(screening) if screening else None
        pending = answer_waiters.get(job_id)
        if (pending and result["screening"] and result["state"] == "needs_answer"
                and result["screening"]["question"] == pending.question):
            result["screening"].update(prompt_id=pending.id, kind=pending.kind, choices=pending.choices)
        return result


def write_update(db, job_id, state, message, *, error=None, **fields):
    changes = {"state": state, "error": error, **fields}
    assignment = ",".join(f"{name}=?" for name in changes)
    db.execute(f"UPDATE jobs SET {assignment} WHERE id=?", (*changes.values(), job_id))
    db.execute("INSERT INTO events(job_id,message) VALUES (?,?)", (job_id, message))


def update(job_id, state, message, **fields):
    with store.connection() as db:
        write_update(db, job_id, state, message, **fields)


async def save_screening_answer(job_id, answer, reusable, question=None, prompt_id=None):
    current = job(job_id)
    if current["state"] == "needs_answer" and job_id in answer_waiters:
        pending = answer_waiters[job_id]
        if question != pending.question or (prompt_id and prompt_id != pending.id) or pending.reply.done():
            raise browser.WorkflowError("This question has changed. Review the current form step.")
        try:
            valid = await pending.validate(answer)
        except BrowserError:
            raise browser.WorkflowError("The application page closed. Review the current form step.") from None
        if not valid:
            raise browser.WorkflowError("Use an available choice or a value that meets the employer's field requirements.")
        if answer_waiters.get(job_id) is not pending or pending.reply.done():
            raise browser.WorkflowError("The application moved to another question.")
        with store.connection() as db:
            db.execute("UPDATE form_answers SET answer=?,reusable=? WHERE job_id=? AND question=?",
                       (answer, int(reusable), job_id, pending.question))
            write_update(db, job_id, "submitting" if pending.sent else "running", "Answer saved. Continuing the authorized form.")
        pending.reply.set_result(answer)
        return job(job_id)
    if not current["test_portal"] or current["state"] != "needs_answer":
        raise browser.WorkflowError("This application is not waiting for a screening answer.")
    with store.connection() as db:
        db.execute("UPDATE screening_answers SET answer=?, reusable=? WHERE job_id=?", (answer, reusable, job_id))
        write_update(db, job_id, "review", "Screening answer recorded. Review and authorize submission.")
    return job(job_id)


def prepare_fixture_review(job_id, current, question, analysis, document, cover_letter):
    answer = None
    with store.connection() as db:
        if question:
            previous = db.execute(
                """SELECT s.answer FROM screening_answers s JOIN jobs j ON j.id=s.job_id
                   WHERE s.reusable=1 AND s.question=? AND j.profile_id=? AND j.url LIKE ?
                   ORDER BY s.job_id DESC LIMIT 1""",
                (question, current["profile_id"], browser.DEMO_URL + "/jobs/%"),
            ).fetchone()
            answer = previous["answer"] if previous else None
            db.execute("INSERT INTO screening_answers(job_id,question,answer) VALUES (?,?,?)",
                       (job_id, question, answer))
        if question and answer is None:
            state, message = "needs_answer", "A required screening question needs your answer."
        else:
            state = "review"
            message = ("Saved screening answer loaded. Review it and authorize submission." if answer else
                       "Resume ready. Review and authorize submission to the local test portal.")
        write_update(db, job_id, state, message, analysis=analysis, document=document, cover_letter=cover_letter)


def profile(version=None):
    with store.connection() as db:
        if version is None:
            row = db.execute("SELECT * FROM profiles ORDER BY id DESC LIMIT 1").fetchone()
        else:
            row = db.execute("SELECT * FROM profiles WHERE id=?", (version,)).fetchone()
        if row:
            return {"id": row["id"], "verified": bool(row["verified"]), **json.loads(row["data"])}
        return None


async def capture(job_id, page):
    try:
        image = await page.screenshot(type="jpeg", quality=65, timeout=5000)
    except BrowserTimeout:
        return
    frames[job_id] = {"url": page.url, "image": base64.b64encode(image).decode("ascii")}


async def run(job_id, candidate, submission):
    sending = False
    try:
        current = job(job_id)
        generic = not current["test_portal"] and not current["greenhouse"]
        async def frame(page):
            await capture(job_id, page)
        def before_send():
            nonlocal sending
            with store.connection() as db:
                db.execute("BEGIN IMMEDIATE")
                previous = db.execute(
                    """SELECT url FROM jobs WHERE id != ? AND state IN ('submitting','applied','uncertain')
                       AND json_extract(analysis, '$.posting_fingerprint') = ?""", (job_id, signature))
                if any(urlsplit(row["url"]).netloc == urlsplit(current["url"]).netloc for row in previous):
                    raise public_portal.PortalError("A matching posting already has a submission attempt. Check the tracker.")
                write_update(db, job_id, "submitting", "Sending the authorized application to the employer.")
            sending = True

        signature = (current["analysis"] or {}).get("posting_fingerprint")
        async def send_standard(resume, letter):
            async def ask(question, field_name, kind, choices, validate):
                parts = urlsplit(current["url"])
                # Include the posting's parent path, its query and the exact choice set.
                # An answer to a different tenant, a changed menu or another verified profile cannot match.
                context = [parts.netloc, parts.path.rstrip("/").rsplit("/", 1)[0], parts.query, field_name, kind, choices]
                scope = hashlib.sha256(json.dumps(context, ensure_ascii=False).encode()).hexdigest()
                with store.connection() as db:
                    row = db.execute("""SELECT a.answer FROM form_answers a JOIN jobs j ON j.id=a.job_id
                        WHERE a.scope=? AND a.question=? AND j.profile_id=? AND a.answer IS NOT NULL
                        AND (a.job_id=? OR a.reusable=1) ORDER BY (a.job_id=?) DESC,a.rowid DESC LIMIT 1""",
                        (scope, question, current["profile_id"], job_id, job_id)).fetchone()
                if row and await validate(row["answer"]):
                    return row["answer"]
                with store.connection() as db:
                    db.execute("""INSERT INTO form_answers(job_id,question,scope,sent) VALUES (?,?,?,?)
                        ON CONFLICT(job_id,question) DO UPDATE SET scope=excluded.scope,sent=excluded.sent,
                        answer=NULL,reusable=0""", (job_id, question, scope, int(sending)))
                    write_update(db, job_id, "needs_answer", "The employer requests a screening answer.")
                future = asyncio.get_running_loop().create_future()
                answer_waiters[job_id] = PendingQuestion(uuid4().hex, question, kind, choices, validate, future, sending)
                try:
                    return await future
                finally:
                    answer_waiters.pop(job_id, None)
            def progress(step, final):
                message = "Validating final submission" if final else "Sending verified fields to continue"
                update(job_id, "submitting", f"Application step {step}. {message}.")
            reference = await standard_form.submit(
                current["url"], candidate, browser.attachment(resume), browser.attachment(letter), signature, before_send, progress, ask)
            update(job_id, "applied", f"Employer confirmed application reference {reference}.", confirmation=reference)

        if submission and generic:
            await send_standard(current["document"], current["cover_letter"])
            return
        if submission:
            sending = True
            reference, evidence = await browser.submit_demo(current, candidate, frame)
            update(job_id, "applied", f"Portal confirmed receipt ({reference}).",
                   confirmation=reference, evidence=evidence)
            return
        posting = await browser.posting(current["url"], frame)
        if current["test_portal"]:
            posting, question = posting
        if current["analysis_mode"] == "local":
            update(job_id, "running", "Reading the posting on this device.")
            analysis = integrations.prepare_locally(posting, candidate["facts"])
        else:
            update(job_id, "running", "Posting loaded. Analyzing job requirements with Gemini.")
            analysis = await integrations.analyze(posting, candidate["facts"])
        result = analysis.model_dump()
        if generic:
            signature = result["posting_fingerprint"] = public_portal.fingerprint(posting)
        result["skill_coverage"] = matching.skill_coverage(analysis.required_skills, candidate["facts"])
        stored_analysis = json.dumps(result)
        if current["task_mode"] == "research":
            update(job_id, "researched", "Posting research is ready.", analysis=stored_analysis)
            return
        document = documents.resume(job_id, candidate, analysis.relevant_fact_ids)
        cover_letter = documents.cover_letter(job_id, candidate, analysis)
        if current["task_mode"] == "resume":
            update(job_id, "prepared", "Resume and cover letter are ready.", analysis=stored_analysis,
                   document=document, cover_letter=cover_letter)
            return
        if current["test_portal"]:
            prepare_fixture_review(job_id, current, question, stored_analysis, document, cover_letter)
        elif generic:
            update(job_id, "running", "Documents ready. Checking the employer's application form.",
                   analysis=stored_analysis, document=document, cover_letter=cover_letter)
            if current["auto_submit"]:
                await send_standard(document, cover_letter)
            else:
                await asyncio.to_thread(standard_form.application_page, current["url"], result["posting_fingerprint"])
                update(job_id, "review", "Review your documents and authorize the agent to validate and submit this form.")
        else:
            update(job_id, "manual", "Resume ready. Open the Greenhouse posting to complete the application manually.",
                   analysis=stored_analysis, document=document, cover_letter=cover_letter)
    except asyncio.CancelledError:
        if sending:
            update(job_id, "uncertain", "Submission was interrupted.", error="Verify the portal before taking further action.")
        else:
            update(job_id, "paused", "Preparation paused. Resume to restart it.")
        raise
    except public_portal.PortalError as error:
        update(job_id, "uncertain" if sending else "manual", str(error), error=str(error))
    except Exception as error:
        message = str(error) if isinstance(error, (browser.WorkflowError, integrations.IntegrationError)) else (
            "The browser or document operation failed. Check the browser runtime and try again.")
        update(job_id, "uncertain" if sending else "failed", message, error=message)
    finally:
        workers.pop(job_id, None)
        state = job(job_id)["state"]
        if state in {"applied", "manual", "researched", "prepared"} or (state == "review" and not current["test_portal"]):
            launch_next()


def launch(job_id, submission=False, local=False):
    if workers:
        raise browser.WorkflowError("An agent run is already active.")
    current = job(job_id)
    if submission:
        if current["state"] != "review" or current["greenhouse"]:
            raise browser.WorkflowError("This application cannot be submitted by the agent.")
        candidate = profile(current["profile_id"])
        if not candidate or not candidate["verified"]:
            raise browser.WorkflowError("The original verified profile is unavailable.")
        update(job_id, "submitting" if current["test_portal"] else "running", "Approval recorded before submission.")
    else:
        if current["state"] not in RECOVERABLE:
            raise browser.WorkflowError("This application cannot be restarted.")
        research = current["task_mode"] == "research"
        candidate = {"id": None, "facts": []} if research else profile(current["profile_id"])
        if not research and (not candidate or not candidate["verified"]):
            raise browser.WorkflowError("Save and verify a candidate profile before starting.")
        mode = "local" if local else current["analysis_mode"]
        if mode == "gemini" and not store.setting("gemini_model"):
            raise browser.WorkflowError("Configure Gemini in Settings before starting.")
        frames.clear()
        update(job_id, "running", "Reading the job posting.", profile_id=candidate["id"], analysis_mode=mode)
    workers[job_id] = asyncio.create_task(run(job_id, candidate, submission))


def launch_next():
    with store.connection() as db:
        row = db.execute("SELECT id FROM jobs WHERE state='queued' ORDER BY id LIMIT 1").fetchone()
    if row:
        try:
            launch(row["id"])
        except browser.WorkflowError:
            pass


def launch_assist(job_id, first_name, last_name, attach_resume=False):
    current = job(job_id)
    if current["state"] != "manual" or urlsplit(current["url"]).hostname not in browser.GREENHOUSE:
        raise browser.WorkflowError("Assisted filling requires a prepared hosted Greenhouse posting.")
    if assists:
        raise browser.WorkflowError("Close the existing managed Edge window before opening another.")
    candidate = profile(current["profile_id"])
    if not candidate or not candidate["verified"]:
        raise browser.WorkflowError("The verified profile used for this application is unavailable.")

    resume_path = browser.attachment(current["document"]) if attach_resume and current["document"] else None
    if attach_resume and resume_path is None:
        raise browser.WorkflowError("This application does not have a generated resume.")

    def report(message, error=False):
        update(job_id, "manual", message, error=message if error else None)

    async def prepare():
        try:
            contact = {"first_name": first_name, "last_name": last_name, "email": candidate["email"]}
            if resume_path:
                await greenhouse_assist.assist(current["url"], contact, report, resume_path)
            else:
                await greenhouse_assist.assist(current["url"], contact, report)
        except browser.WorkflowError as error:
            report(str(error), True)
        except Exception:
            report("The managed browser ended unexpectedly. You can open the Greenhouse posting directly.", True)
        finally:
            assists.pop(job_id, None)

    report("Opening Greenhouse in a managed Edge window.")
    assists[job_id] = asyncio.create_task(prepare())
