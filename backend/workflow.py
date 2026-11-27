import asyncio
import base64
import json

from backend import browser, documents, greenhouse_assist, integrations, store


ACTIVE = {"running", "submitting"}
RECOVERABLE = {"paused", "failed", "queued"}
frames = {}
workers = {}
assists = {}


def job(job_id):
    with store.connection() as db:
        row = db.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
        if not row:
            raise browser.WorkflowError("Application was not found.")
        result = dict(row)
        if result["analysis"]:
            result["analysis"] = json.loads(result["analysis"])
        result["events"] = [dict(event) for event in db.execute(
            "SELECT message,created FROM events WHERE job_id=? ORDER BY id DESC LIMIT 30", (job_id,))]
        result["test_portal"] = browser.demo(result["url"])
        return result


def update(job_id, state, message, *, error=None, **fields):
    with store.connection() as db:
        changes = {"state": state, "error": error, **fields}
        assignment = ",".join(f"{name}=?" for name in changes)
        db.execute(f"UPDATE jobs SET {assignment} WHERE id=?", (*changes.values(), job_id))
        db.execute("INSERT INTO events(job_id,message) VALUES (?,?)", (job_id, message))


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
    frames[job_id] = {"url": page.url, "image": base64.b64encode(
        await page.screenshot(type="jpeg", quality=65, timeout=5000)).decode("ascii")}


async def run(job_id, candidate, submission):
    try:
        current = job(job_id)
        async def frame(page):
            await capture(job_id, page)
        if submission:
            reference, evidence = await browser.submit_demo(current, candidate, frame)
            update(job_id, "applied", f"Portal confirmed receipt ({reference}).",
                   confirmation=reference, evidence=evidence)
            return
        posting = await browser.posting(current["url"], frame)
        update(job_id, "running", "Posting loaded. Analyzing job requirements with Gemini.")
        analysis = await integrations.analyze(posting, candidate["facts"])
        document = documents.resume(job_id, candidate, analysis.relevant_fact_ids)
        message = ("Resume ready. Review and authorize submission to the local test portal."
                   if current["test_portal"] else
                   "Resume ready. Open the Greenhouse posting to complete the application manually.")
        update(job_id, "review" if current["test_portal"] else "manual", message,
               analysis=analysis.model_dump_json(), document=document)
    except asyncio.CancelledError:
        if submission:
            update(job_id, "uncertain", "Submission was interrupted.", error="Verify the portal before taking further action.")
        else:
            update(job_id, "paused", "Preparation paused. Resume to restart it.")
        raise
    except Exception as error:
        message = str(error) if isinstance(error, (browser.WorkflowError, integrations.IntegrationError)) else (
            "The browser or document operation failed. Check the browser runtime and try again.")
        update(job_id, "uncertain" if submission else "failed", message, error=message)
    finally:
        workers.pop(job_id, None)
        # A queued item proceeds only following verified submission.
        if job(job_id)["state"] == "applied":
            launch_next()


def launch(job_id, submission=False):
    if workers:
        raise browser.WorkflowError("An agent run is already active.")
    current = job(job_id)
    if submission:
        if current["state"] != "review" or not current["test_portal"]:
            raise browser.WorkflowError("This application cannot be submitted by the agent.")
        candidate = profile(current["profile_id"])
        if not candidate or not candidate["verified"]:
            raise browser.WorkflowError("The original verified profile is unavailable.")
        update(job_id, "submitting", "Approval recorded before submission.")
    else:
        if current["state"] not in RECOVERABLE:
            raise browser.WorkflowError("This application cannot be restarted.")
        candidate = profile()
        if not candidate or not candidate["verified"]:
            raise browser.WorkflowError("Save and verify a candidate profile before starting.")
        if not store.setting("gemini_model"):
            raise browser.WorkflowError("Configure Gemini in Settings before starting.")
        frames.clear()
        update(job_id, "running", "Reading the job posting.", profile_id=candidate["id"])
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
    if current["state"] != "manual" or current["test_portal"]:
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
