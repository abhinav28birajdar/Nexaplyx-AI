"""Receive encrypted preparation requests from one user-paired cloud queue."""
import asyncio
import base64
import json
import re
from uuid import UUID

import httpx
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from backend import browser, integrations, store, workflow


def decode(value):
    return base64.b64decode(value, validate=True)


def read_code(code):
    try:
        data = json.loads(decode(code))
        if (data["v"] != 1 or not re.fullmatch(r"https://[a-z0-9]{20}\.supabase\.co", data["url"]) or
                not re.fullmatch(r"sb_publishable_[\w-]{12,160}", data["key"]) or
                not re.fullmatch(r"[0-9a-f]{64}", data["secret"]) or len(decode(data["aes"])) != 32 or
                str(UUID(data["device"])) != data["device"]):
            raise ValueError()
        return {key: data[key] for key in ("url","key","device","secret","aes")}
    except (KeyError, TypeError, ValueError, UnicodeError):
        raise browser.WorkflowError("Copy a valid pairing code from your signed-in web workspace.") from None


async def rpc(config, task=None, state=None):
    args = {"target": config["device"], "credential": config["secret"]}
    if task:
        args.update(report_id=task, report_state=state)
    async with httpx.AsyncClient(trust_env=False, timeout=12, follow_redirects=False) as client:
        response = await client.post(config["url"] + "/rest/v1/rpc/nexaplyx_worker",
                                     headers={"apikey": config["key"]}, json=args)
    if response.status_code in (401,403):
        raise PermissionError("Pairing expired or was revoked.")
    response.raise_for_status()
    return response.json()


def enqueue(config, task):
    task_id = str(UUID(task["task_id"]))
    packed = decode(task["envelope"])
    if not 28 < len(packed) < 9000:
        raise ValueError("Invalid remote job size")
    content = AESGCM(decode(config["aes"])).decrypt(packed[:12], packed[12:],
        f"NXR1/{config['device']}/{task_id}".encode())
    command = json.loads(content)
    url, mode = browser.normalize(command["url"]), command["analysis_mode"]
    if not url.startswith("https://") or mode not in ("gemini", "local"):
        raise ValueError("Unsupported remote job")
    with store.connection() as db:
        db.execute("BEGIN IMMEDIATE")
        if db.execute("SELECT job_id FROM remote_jobs WHERE device=? AND task=?", (config["device"],task_id)).fetchone():
            return
        if db.execute("SELECT 1 FROM jobs WHERE url=?", (url,)).fetchone():
            raise ValueError("The URL is already tracked locally")
        if mode == "gemini" and not store.setting("gemini_model"):
            raise ValueError("Gemini has not been configured")
        job_id = db.execute("INSERT INTO jobs(url,profile_id,analysis_mode,auto_submit) VALUES(?,?,?,0) RETURNING id",
                            (url, config["profile_id"], mode)).fetchone()[0]
        db.execute("INSERT INTO remote_jobs(device,task,job_id) VALUES(?,?,?)", (config["device"],task_id,job_id))


async def cycle(config):
    for task in await rpc(config):
        try:
            enqueue(config, task)
        except (ValueError, KeyError, TypeError, InvalidTag, browser.WorkflowError):
            await rpc(config, task["task_id"], "failed")
    with store.connection() as db:
        next_job = db.execute("""SELECT j.id FROM remote_jobs r JOIN jobs j ON j.id=r.job_id
            WHERE r.device=? AND j.state='queued' ORDER BY j.id LIMIT 1""", (config["device"],)).fetchone()
    if next_job and not workflow.workers:
        try:
            workflow.launch(next_job["id"])
        except browser.WorkflowError as error:
            workflow.update(next_job["id"], "failed", str(error))
    with store.connection() as db:
        changes = db.execute("""SELECT r.task,j.state FROM remote_jobs r JOIN jobs j ON j.id=r.job_id
            WHERE r.device=? AND coalesce(r.reported,'')<>j.state ORDER BY j.id LIMIT 50""", (config["device"],)).fetchall()
    for row in changes:
        await rpc(config, row["task"], "accepted" if row["state"] == "queued" else row["state"])
        with store.connection() as db:
            db.execute("UPDATE remote_jobs SET reported=? WHERE device=? AND task=?", (row["state"],config["device"],row["task"]))


lock = asyncio.Lock()


async def pair(code):
    async with lock:
        candidate = workflow.profile()
        if not candidate or not candidate["verified"]:
            raise browser.WorkflowError("Verify your local candidate profile before pairing a worker.")
        config = read_code(code)
        try:
            await rpc(config)
        except (httpx.HTTPError, PermissionError, ValueError):
            raise browser.WorkflowError("Could not verify the device. Check connectivity or issue a fresh pairing code.") from None
        config["profile_id"] = candidate["id"]
        integrations.save_secret("remote-worker", json.dumps(config))
        store.set_setting("remote_device", config["device"])
        store.set_setting("remote_status", "Paired")


async def disconnect():
    async with lock:
        store.set_setting("remote_device", "")
        integrations.remove_secret("remote-worker")
        store.set_setting("remote_status", "Disconnected")


async def monitor():
    while True:
        async with lock:
            device = store.setting("remote_device")
            if device:
                try:
                    config = json.loads(integrations.secret("remote-worker") or "{}")
                    if config.get("device") != device:
                        raise PermissionError()
                    await cycle(config)
                    store.set_setting("remote_status", "Connected")
                except PermissionError:
                    store.set_setting("remote_device", "")
                    integrations.remove_secret("remote-worker")
                    store.set_setting("remote_status", "Revoked or expired")
                except (httpx.HTTPError, ValueError, KeyError, integrations.IntegrationError):
                    store.set_setting("remote_status", "Waiting to reconnect")
        await asyncio.sleep(15)
