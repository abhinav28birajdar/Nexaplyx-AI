import asyncio
import base64
import hmac
import json
import logging
import os
import socket
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field, ValidationError

from backend import analytics, browser, chrome_bridge, documents, integrations, interview, profile_backup, public_portal, store, web_companion, workflow
from backend import remote_worker

TOKEN = os.environ.get("NEXAPLYX_API_TOKEN", "")
configuration_lock = asyncio.Lock()
backup_lock = asyncio.Lock()
logging.getLogger("httpx").setLevel(logging.WARNING)


@asynccontextmanager
async def lifespan(app):
    store.initialize()
    monitor = asyncio.create_task(remote_worker.monitor())
    yield
    tasks = [monitor, *workflow.workers.values(), *workflow.assists.values()]
    for task in tasks:
        task.cancel()
    await asyncio.gather(*tasks, return_exceptions=True)


app = FastAPI(title="NEXAPLYX AI", lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)


@app.middleware("http")
async def authenticate(request, call_next):
    supplied = request.headers.get("authorization", "")
    path = request.url.path
    public = (request.method == "GET" and (path == "/" or path.startswith("/assets/"))) or (
        request.method == "POST" and path == "/web/exchange")
    desktop = bool(TOKEN and hmac.compare_digest(supplied.encode(), f"Bearer {TOKEN}".encode()))
    native = path == "/api/chrome/message" and chrome_bridge.authorize_host(request)
    desktop_only = path in {"/api/web/pair", "/api/chrome/pair", "/api/chrome/revoke", "/api/chrome/message", "/api/remote/device"}
    if not (public or desktop or native or (not desktop_only and web_companion.authorized(request))):
        return JSONResponse({"detail": "Open the web app from the desktop to pair this browser."}, status_code=401)
    request.state.desktop = desktop
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(RequestValidationError)
async def invalid_input(request, error):
    return JSONResponse({"detail": "Invalid input. Check the required values and their lengths."}, status_code=422)


@app.exception_handler(browser.WorkflowError)
@app.exception_handler(integrations.IntegrationError)
async def domain_error(request, error):
    return JSONResponse({"detail": str(error)}, status_code=409)


class PairingCode(BaseModel):
    code: str = Field(min_length=43, max_length=43)


@app.get("/")
def web_dashboard():
    return web_companion.static_file("index.html")


@app.get("/assets/{name}")
def web_asset(name: str):
    return web_companion.static_file("assets/" + name)


@app.post("/api/web/pair")
async def web_pair():
    return {"code": web_companion.new_pair()}


@app.post("/web/exchange")
async def web_exchange(request: Request, pairing: PairingCode):
    return web_companion.exchange(request, pairing.code)


class ApplicationFields(BaseModel):
    city: str = Field(default="", max_length=160)
    country: str = Field(default="", max_length=120)
    current_company: str = Field(default="", max_length=180)
    current_title: str = Field(default="", max_length=180)
    school: str = Field(default="", max_length=240)
    degree: str = Field(default="", max_length=180)
    field_of_study: str = Field(default="", max_length=180)
    linkedin: str = Field(default="", max_length=500)
    github: str = Field(default="", max_length=500)
    portfolio: str = Field(default="", max_length=500)


class Candidate(BaseModel):
    id: int | None = Field(default=None, ge=1)
    name: str = Field(min_length=1, max_length=160)
    first_name: str | None = Field(default=None, max_length=160)
    last_name: str | None = Field(default=None, max_length=160)
    phone: str | None = Field(default=None, max_length=48)
    application_fields: ApplicationFields | None = None
    email: str = Field(min_length=5, max_length=254, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    facts: list[str] = Field(min_length=1, max_length=150)
    preferences: str = Field(default="", max_length=4000)
    verified: bool = False


class URLs(BaseModel):
    urls: list[str] = Field(min_length=1, max_length=20)
    auto_submit: bool = False
    analysis_mode: Literal["gemini", "local"] = "gemini"
    task_mode: Literal["research", "resume", "review", "autonomous"] | None = None


class ModelChoice(BaseModel):
    model: str = Field(min_length=1, max_length=150)


@app.get("/health")
def health():
    candidate = workflow.profile()
    try:
        gmail = bool(integrations.secret("gmail"))
    except integrations.IntegrationError:
        gmail = False
    with store.connection() as db:
        tokens = db.execute("SELECT COALESCE(SUM(tokens),0) FROM usage").fetchone()[0]
    return {"service": "NEXAPLYX AI", "model": store.setting("gemini_model"), "remote_status": store.setting("remote_status"),
            "profile_verified": bool(candidate and candidate["verified"]),
            "gmail": gmail, "tokens": tokens, "test_portal": bool(browser.DEMO_URL)}


class RemoteCode(BaseModel):
    code: str = Field(min_length=100, max_length=3000)


@app.post("/api/remote/device")
async def pair_remote_device(payload: RemoteCode):
    await remote_worker.pair(payload.code)
    return {"paired": True}


@app.delete("/api/remote/device")
async def revoke_remote_device():
    await remote_worker.disconnect()
    return {"paired": False}


@app.post("/api/gemini/connect")
async def connect_gemini():
    if configuration_lock.locked():
        raise HTTPException(409, "A configuration dialog is already open.")
    async with configuration_lock:
        try:
            key = await asyncio.to_thread(integrations.native_key_dialog)
        except Exception:
            raise HTTPException(503, "The native credential dialog could not open.") from None
        if not key or not key.strip():
            return {"cancelled": True}
        options = await integrations.models(key.strip())
        if not options:
            raise HTTPException(422, "No Gemini text generation models were found for this key.")
        model = next((name for name in options if "flash" in name and "preview" not in name), options[0])
        integrations.save_secret("gemini", key.strip())
        store.set_setting("gemini_model", model)
        return {"models": options, "model": model}


@app.get("/api/gemini/models")
async def list_models():
    return {"models": await integrations.models()}


@app.put("/api/gemini/model")
async def choose_model(choice: ModelChoice):
    if choice.model not in await integrations.models():
        raise HTTPException(422, "Choose an available Gemini model.")
    store.set_setting("gemini_model", choice.model)
    return {"model": choice.model}


@app.delete("/api/gemini")
def disconnect_gemini():
    integrations.remove_secret("gemini")
    store.set_setting("gemini_model", "")
    return {"removed": True}


@app.post("/api/gmail/connect")
async def connect_gmail(request: Request):
    if configuration_lock.locked():
        raise HTTPException(409, "A configuration dialog is already open.")
    async with configuration_lock:
        data = bytearray()
        async for chunk in request.stream():
            data.extend(chunk)
            if len(data) > 64000:
                raise HTTPException(413, "OAuth client file is too large.")
        try:
            client = json.loads(data)["installed"]
            if (client["auth_uri"] != "https://accounts.google.com/o/oauth2/auth"
                    or client["token_uri"] != "https://oauth2.googleapis.com/token"
                    or not client["client_id"].endswith(".apps.googleusercontent.com")):
                raise ValueError()
            await asyncio.to_thread(integrations.gmail_connect, {"installed": client})
        except Exception:
            raise HTTPException(422, "Gmail authorization failed. Use a Google Desktop OAuth client JSON and authorize within three minutes.") from None
    return {"connected": True}


@app.get("/api/gmail/messages")
def messages():
    return integrations.gmail_messages()


@app.delete("/api/gmail")
def disconnect_gmail():
    integrations.remove_secret("gmail")
    return {"removed": True}


@app.get("/api/profile")
def get_profile():
    return workflow.profile()


def candidate_fields(candidate):
    data = candidate.model_dump(exclude={"id", "verified"}, exclude_none=True)
    data["name"] = data["name"].strip()
    data["facts"] = [fact.strip() for fact in data["facts"] if fact.strip()]
    if not data["name"] or not data["facts"] or any(len(fact) > 1000 for fact in data["facts"]):
        raise HTTPException(422, "Enter your name and at least one candidate fact of up to 1,000 characters.")
    return data


@app.put("/api/profile")
def put_profile(candidate: Candidate):
    data = candidate_fields(candidate)
    with store.connection() as db:
        if "id" in candidate.model_fields_set:
            db.execute("BEGIN IMMEDIATE")
            latest = db.execute("SELECT MAX(id) FROM profiles").fetchone()[0]
            if candidate.id != latest:
                raise HTTPException(409, "The profile changed in another workspace. Reopen Candidate Profile to load the latest version.")
        row = db.execute("INSERT INTO profiles(data,verified) VALUES (?,?) RETURNING id",
                         (json.dumps(data), candidate.verified)).fetchone()
    return workflow.profile(row["id"])


class BackupPassphrase(BaseModel):
    passphrase: str = Field(min_length=12, max_length=256)


class ImportBackup(BackupPassphrase):
    backup: str = Field(min_length=1, max_length=profile_backup.MAX_BACKUP_LENGTH)


@app.post("/api/profile/backup/export")
async def export_backup(options: BackupPassphrase):
    current = workflow.profile()
    if not current:
        raise HTTPException(409, "Save a profile before exporting it.")
    if backup_lock.locked():
        raise HTTPException(409, "A profile transfer is already running.")
    fields = candidate_fields(Candidate.model_validate(current))
    async with backup_lock:
        backup = await asyncio.to_thread(profile_backup.seal, fields, options.passphrase)
    return {"backup": backup}


@app.post("/api/profile/backup/preview")
async def preview_backup(options: ImportBackup):
    if backup_lock.locked():
        raise HTTPException(409, "A profile transfer is already running.")
    async with backup_lock:
        try:
            fields = await asyncio.to_thread(profile_backup.unseal, options.backup, options.passphrase)
            candidate = Candidate.model_validate(fields)
        except profile_backup.BackupError as error:
            raise HTTPException(422, str(error)) from None
        except ValidationError:
            raise HTTPException(422, "The profile file contains invalid candidate information.") from None
    return candidate_fields(candidate)


@app.post("/api/resume/import")
async def import_resume(request: Request):
    name = request.headers.get("x-document-name", "")
    data = bytearray()
    async for chunk in request.stream():
        data.extend(chunk)
        if len(data) > 8_000_000:
            raise HTTPException(413, "Resume must be smaller than 8 MB.")
    try:
        extracted = (await asyncio.to_thread(documents.extract, name, data)).strip()
    except Exception:
        raise HTTPException(422, "Could not read the selected document. Choose a readable PDF, DOCX or TXT.") from None
    if not extracted:
        raise HTTPException(422, "No selectable text was found in the selected document.")
    path = store.ROOT / "resumes" / "original" / f"{uuid4().hex}{Path(name).suffix.lower()}"
    await asyncio.to_thread(path.write_bytes, data)
    facts = [line.strip()[:1000] for line in extracted.splitlines() if line.strip()][:150]
    return {"facts": facts}


@app.get("/api/jobs")
def get_jobs():
    with store.connection() as db:
        return [dict(row) for row in db.execute(
            """SELECT j.id,j.url,j.state,j.created,j.confirmation,j.error,j.document,o.stage AS outcome
               FROM jobs j LEFT JOIN application_outcomes o ON o.job_id=j.id ORDER BY j.id DESC""")]


@app.get("/api/analytics")
def get_analytics():
    return analytics.summary()


@app.post("/api/jobs")
async def add_jobs(batch: URLs):
    mode = batch.task_mode or ("autonomous" if batch.auto_submit else "review")
    if batch.auto_submit and mode != "autonomous":
        raise HTTPException(422, "Automatic submission requires Autonomous mode.")
    candidate = workflow.profile()
    if mode != "research" and (not candidate or not candidate["verified"]):
        raise HTTPException(409, "Save and verify a candidate profile before starting.")
    if batch.analysis_mode == "gemini" and not store.setting("gemini_model"):
        raise HTTPException(409, "Configure Gemini in Settings before starting.")
    urls = list(dict.fromkeys(browser.normalize(url.strip()) for url in batch.urls))
    with store.connection() as db:
        try:
            ids = [db.execute("INSERT INTO jobs(url,profile_id,auto_submit,analysis_mode,task_mode) VALUES (?,?,?,?,?) RETURNING id",
                              (url, candidate["id"] if mode != "research" else None, int(mode == "autonomous"), batch.analysis_mode, mode)).fetchone()[0]
                   for url in urls]
        except store.sqlite3.IntegrityError:
            raise HTTPException(409, "A selected URL already exists in the application tracker.") from None
    if not workflow.workers:
        workflow.launch(ids[0])
    return {"id": ids[0], "queued": len(ids)}


@app.get("/api/jobs/{job_id}")
def get_job(job_id: int):
    return {**workflow.job(job_id), "frame": workflow.frames.get(job_id)}


@app.get("/api/jobs/{job_id}/interview")
def interview_prep(job_id: int):
    current = workflow.job(job_id)
    if not (current["outcome"] or (current["state"] == "applied" and current["confirmation"])):
        raise HTTPException(409, "Record a submitted application or outcome to open interview preparation.")
    candidate = workflow.profile(current["profile_id"]) if current["profile_id"] else None
    if not current["analysis"] or not candidate or not candidate["verified"]:
        raise HTTPException(409, "Interview preparation requires saved job analysis and a verified application profile.")
    return interview.preparation(current["analysis"], candidate)


class ChromeMessage(BaseModel):
    analysis_mode: Literal["gemini", "local"] = "gemini"
    version: int
    id: str = Field(pattern=rf"^{chrome_bridge.REQUEST_ID_PATTERN}$")
    action: str = Field(min_length=1, max_length=24)
    session: str = Field(default="", max_length=64)
    code: str = Field(default="", max_length=64)
    url: str = Field(default="", max_length=3000)
    job_id: int = Field(default=0, ge=0)


@app.post("/api/chrome/pair")
async def chrome_pair():
    code = chrome_bridge.pairing_code()
    if not code:
        raise HTTPException(429, "Wait for an unused Chrome pairing code to expire.")
    return {"code": code}


@app.post("/api/chrome/revoke")
async def chrome_revoke():
    chrome_bridge.sessions.clear()
    chrome_bridge.pairings.clear()
    return {"revoked": True}


@app.post("/api/chrome/message")
async def chrome_message(request: Request, message: ChromeMessage):
    if message.version != chrome_bridge.PROTOCOL or not chrome_bridge.authorize_host(request):
        raise HTTPException(403, "This route requires the Native Messaging host.")
    if message.action == "pair":
        session = chrome_bridge.pair(message.code)
        if not session:
            raise HTTPException(401, "Pairing code expired or was already used. Copy a new code in the desktop app.")
        return {"session": session}
    authorization_error = chrome_bridge.authorize_command(message.session, message.action, message.id)
    if authorization_error == 401:
        raise HTTPException(401, "Pair Chrome with the desktop app first.")
    if authorization_error == 409:
        raise HTTPException(409, "This Chrome command was already received. Check the application status.")
    if message.action == "disconnect":
        chrome_bridge.sessions.pop(message.session, None)
        return {"disconnected": True}
    if message.action == "dashboard":
        return {"code": web_companion.new_pair(), "port": request.url.port}
    if message.action == "status":
        service = health()
        with store.connection() as db:
            jobs = [dict(row) for row in db.execute(
                "SELECT id, url, state, confirmation FROM jobs ORDER BY id DESC LIMIT 8")]
        return {"profile_verified": service["profile_verified"], "gemini_configured": bool(service["model"]),
                "fixture": service["test_portal"], "jobs": jobs}
    if message.action == "start":
        return await add_jobs(URLs(urls=[message.url], analysis_mode=message.analysis_mode))
    if message.action in {"form-contact", "form-profile", "form-resume"}:
        selected = workflow.job(message.job_id)
        if selected["state"] not in {"manual", "review"} or not selected["profile_id"]:
            raise HTTPException(409, "Prepare the application before filling contact details.")
        try:
            allowed = public_portal.matches_application(selected["url"], message.url)
        except public_portal.PortalError:
            allowed = False
        if not allowed:
            raise HTTPException(409, "Open the tracked job or its application page in the active tab.")
        candidate = workflow.profile(selected["profile_id"])
        if not candidate or not candidate["verified"]:
            raise HTTPException(409, "The verified profile for this application is unavailable.")
        if message.action == "form-resume":
            if not selected["document"]:
                raise HTTPException(409, "Generate a resume for this posting first.")
            path = browser.attachment(selected["document"])
            if path != (store.ROOT / "resumes" / "generated" / f"resume-{message.job_id}.pdf").resolve():
                raise HTTPException(409, "The generated application resume is unavailable.")
            with path.open("rb") as file:
                data = file.read(10001)
            if len(data) > 10000 or not data.startswith(b"%PDF-"):
                raise HTTPException(409, "Open this resume in the dashboard and attach it directly.")
            return {"name": path.name, "pdf": base64.b64encode(data).decode("ascii")}
        if message.action == "form-profile":
            verified = candidate.get("application_fields") or {}
            return {key: verified[key] for key in ApplicationFields.model_fields if verified.get(key)}
        return {key: candidate[key] for key in ("name", "email", "first_name", "last_name", "phone") if candidate.get(key)}
    if message.action in ("pause", "resume") and message.job_id:
        action = "start" if message.action == "resume" else "pause"
        changed = await control(message.job_id, action)
        return {"id": changed["id"], "state": changed["state"]}
    raise HTTPException(400, "Unsupported extension action.")


class ContactNames(BaseModel):
    first_name: str = Field(min_length=1, max_length=160, pattern=r"^\S(?:[^\r\n]*\S)?$")
    last_name: str = Field(min_length=1, max_length=160, pattern=r"^\S(?:[^\r\n]*\S)?$")
    attach_resume: bool = False


@app.post("/api/jobs/{job_id}/assist")
async def assist(job_id: int, contact: ContactNames):
    workflow.launch_assist(job_id, contact.first_name, contact.last_name, contact.attach_resume)
    return {"opened": True}


@app.post("/api/assist/stop")
async def stop_assist():
    tasks = list(workflow.assists.values())
    for task in tasks:
        task.cancel()
    await asyncio.gather(*tasks, return_exceptions=True)
    for job_id, task in list(workflow.assists.items()):
        if task in tasks:
            workflow.assists.pop(job_id)
    return {"closed": bool(tasks)}


class ScreeningAnswer(BaseModel):
    answer: str = Field(min_length=1, max_length=2000)
    question: str | None = Field(default=None, max_length=200)
    prompt_id: str | None = Field(default=None, pattern=r"^[0-9a-f]{32}$")
    reusable: bool = False


class ApplicationOutcome(BaseModel):
    stage: str | None = Field(max_length=24)


@app.put("/api/jobs/{job_id}/outcome")
async def save_outcome(job_id: int, outcome: ApplicationOutcome):
    current = workflow.job(job_id)
    if current["state"] not in {"manual", "applied", "uncertain"}:
        raise HTTPException(409, "Record an outcome after application preparation or submission.")
    if outcome.stage is not None and outcome.stage not in analytics.STAGES:
        raise HTTPException(422, "Choose a supported application outcome.")
    with store.connection() as db:
        if outcome.stage is None:
            db.execute("DELETE FROM application_outcomes WHERE job_id=?", (job_id,))
        else:
            db.execute(
                """INSERT INTO application_outcomes(job_id,stage) VALUES (?,?)
                   ON CONFLICT(job_id) DO UPDATE SET stage=excluded.stage""", (job_id, outcome.stage),
            )
    return workflow.job(job_id)


@app.post("/api/jobs/{job_id}/answer")
async def answer_screening(job_id: int, response: ScreeningAnswer):
    answer = response.answer.strip()
    pending = workflow.answer_waiters.get(job_id)
    multiline = pending and pending.kind == "textarea"
    if (not answer or (not multiline and len(answer) > 200) or
            any(not char.isprintable() and not (multiline and char == "\n") for char in answer)):
        raise HTTPException(422, "Enter a screening answer that fits this field.")
    return await workflow.save_screening_answer(job_id, answer, response.reusable, response.question, response.prompt_id)


@app.post("/api/jobs/{job_id}/{action}")
async def control(job_id: int, action: str):
    current = workflow.job(job_id)
    if action in ("start", "submit", "prepare-local"):
        workflow.launch(job_id, submission=action == "submit", local=action == "prepare-local")
    elif action == "prepare-review" and current["state"] in ("researched", "prepared"):
        candidate = workflow.profile(current["profile_id"])
        if not candidate or not candidate["verified"]:
            raise HTTPException(409, "Verify your candidate profile before preparing an application.")
        workflow.update(job_id, "queued", "Preparing this posting for review.", profile_id=candidate["id"],
                        task_mode="review", auto_submit=0)
        if not workflow.workers:
            workflow.launch(job_id)
    elif action == "pause" and (current["state"] in workflow.ACTIVE or job_id in workflow.answer_waiters) and job_id in workflow.workers:
        task = workflow.workers[job_id]
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)
        # Cancellation can arrive before the task enters its coroutine.
        if workflow.workers.get(job_id) is task:
            workflow.workers.pop(job_id)
            state = "uncertain" if current["state"] == "submitting" else "paused"
            workflow.update(job_id, state, "Run interrupted before it could complete.")
    elif action == "skip" and job_id not in workflow.workers and current["state"] in ("queued", "paused", "failed", "needs_answer", "review", "manual"):
        workflow.update(job_id, "skipped", "Application skipped.")
        workflow.launch_next()
    else:
        raise HTTPException(409, "This action is unavailable for the current application state.")
    return workflow.job(job_id)


@app.get("/api/jobs/{job_id}/file/{kind}")
def job_file(request: Request, job_id: int, kind: str):
    current = workflow.job(job_id)
    if kind not in ("document", "cover_letter", "evidence") or not current[kind]:
        raise HTTPException(404, "This file is unavailable.")
    path = browser.attachment(current[kind])
    if request.state.desktop:
        return {"path": str(path)}
    return FileResponse(path, filename=path.name, headers={"X-Content-Type-Options": "nosniff"})


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1].startswith("chrome-extension://"):
        raise SystemExit(chrome_bridge.native_main())

    import uvicorn

    if not TOKEN:
        raise SystemExit("Launch through NEXAPLYX AI to establish local authentication.")
    with socket.socket() as listener:
        if os.name == "nt":
            listener.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        listener.bind(("127.0.0.1", 0))
        listener.listen(128)
        port = listener.getsockname()[1]
        if os.environ.get("NEXAPLYX_ENABLE_CHROME") == "1":
            chrome_bridge.publish(port)
        print(f"NEXAPLYX_PORT={port}", flush=True)
        try:
            uvicorn.Server(uvicorn.Config(app, access_log=False, log_level="warning", ws="none",
                                          loop="asyncio", http="h11")).run(sockets=[listener])
        finally:
            chrome_bridge.remove_endpoint()
