import asyncio
import hmac
import json
import logging
import os
import socket
from contextlib import asynccontextmanager
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field

from backend import browser, documents, integrations, store, web_companion, workflow

TOKEN = os.environ.get("NEXAPLYX_API_TOKEN", "")
configuration_lock = asyncio.Lock()
logging.getLogger("httpx").setLevel(logging.WARNING)


@asynccontextmanager
async def lifespan(app):
    store.initialize()
    yield
    tasks = [*workflow.workers.values(), *workflow.assists.values()]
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
    if not (public or desktop or (path != "/api/web/pair" and web_companion.authorized(request))):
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


class Candidate(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    email: str = Field(min_length=5, max_length=254, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    facts: list[str] = Field(min_length=1, max_length=150)
    preferences: str = Field(default="", max_length=4000)
    verified: bool = False


class URLs(BaseModel):
    urls: list[str] = Field(min_length=1, max_length=20)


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
    return {"service": "NEXAPLYX AI", "model": store.setting("gemini_model"),
            "profile_verified": bool(candidate and candidate["verified"]),
            "gmail": gmail, "tokens": tokens, "test_portal": bool(browser.DEMO_URL)}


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


@app.put("/api/profile")
def put_profile(candidate: Candidate):
    data = candidate.model_dump(exclude={"verified"})
    data["name"] = data["name"].strip()
    data["facts"] = [fact.strip() for fact in data["facts"] if fact.strip()]
    if not data["name"] or not data["facts"] or any(len(fact) > 1000 for fact in data["facts"]):
        raise HTTPException(422, "Enter your name and at least one candidate fact of up to 1,000 characters.")
    with store.connection() as db:
        row = db.execute("INSERT INTO profiles(data,verified) VALUES (?,?) RETURNING id",
                         (json.dumps(data), candidate.verified)).fetchone()
    return workflow.profile(row["id"])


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
            "SELECT id,url,state,created,confirmation,error,document FROM jobs ORDER BY id DESC")]


@app.post("/api/jobs")
async def add_jobs(batch: URLs):
    candidate = workflow.profile()
    if not candidate or not candidate["verified"]:
        raise HTTPException(409, "Save and verify a candidate profile before starting.")
    if not store.setting("gemini_model"):
        raise HTTPException(409, "Configure Gemini in Settings before starting.")
    urls = list(dict.fromkeys(browser.normalize(url.strip()) for url in batch.urls))
    with store.connection() as db:
        try:
            ids = [db.execute("INSERT INTO jobs(url) VALUES (?) RETURNING id", (url,)).fetchone()[0]
                   for url in urls]
        except store.sqlite3.IntegrityError:
            raise HTTPException(409, "A selected URL already exists in the application tracker.") from None
    if not workflow.workers:
        workflow.launch(ids[0])
    return {"id": ids[0], "queued": len(ids)}


@app.get("/api/jobs/{job_id}")
def get_job(job_id: int):
    return {**workflow.job(job_id), "frame": workflow.frames.get(job_id)}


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


@app.post("/api/jobs/{job_id}/{action}")
async def control(job_id: int, action: str):
    current = workflow.job(job_id)
    if action in ("start", "submit"):
        workflow.launch(job_id, submission=action == "submit")
    elif action == "pause" and current["state"] in workflow.ACTIVE and job_id in workflow.workers:
        task = workflow.workers[job_id]
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)
        # Cancellation can arrive before the task enters its coroutine.
        if workflow.workers.get(job_id) is task:
            workflow.workers.pop(job_id)
            state = "uncertain" if current["state"] == "submitting" else "paused"
            workflow.update(job_id, state, "Run interrupted before it could complete.")
    elif action == "skip" and current["state"] in ("queued", "paused", "failed", "review", "manual"):
        workflow.update(job_id, "skipped", "Application skipped.")
        workflow.launch_next()
    else:
        raise HTTPException(409, "This action is unavailable for the current application state.")
    return workflow.job(job_id)


@app.get("/api/jobs/{job_id}/file/{kind}")
def job_file(request: Request, job_id: int, kind: str):
    current = workflow.job(job_id)
    if kind not in ("document", "evidence") or not current[kind]:
        raise HTTPException(404, "This file is unavailable.")
    path = browser.attachment(current[kind])
    if request.state.desktop:
        return {"path": str(path)}
    return FileResponse(path, filename=path.name, headers={"X-Content-Type-Options": "nosniff"})


if __name__ == "__main__":
    import uvicorn

    if not TOKEN:
        raise SystemExit("Launch through NEXAPLYX AI to establish local authentication.")
    with socket.socket() as listener:
        if os.name == "nt":
            listener.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        listener.bind(("127.0.0.1", 0))
        listener.listen(128)
        print(f"NEXAPLYX_PORT={listener.getsockname()[1]}", flush=True)
        uvicorn.Server(uvicorn.Config(app, access_log=False, log_level="warning", ws="none",
                                      loop="asyncio", http="h11")).run(sockets=[listener])
