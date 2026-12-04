"""Ephemeral browser frames. One gateway process serves the worker and web viewers."""
import asyncio
import hmac
import os
import re
from contextlib import asynccontextmanager, suppress

from appwrite.exception import AppwriteException
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from websockets.asyncio.client import connect

from backend.cloud import Missing, Repository, identify
from backend.config import Config

router = APIRouter()
viewers = {}
MAX_FRAME = 256_000


def valid_job(key):
    return bool(re.fullmatch("[a-f0-9]{36}", key))


@router.websocket("/live/{job}")
async def view(ws: WebSocket, job: str):
    config = Config.load()
    if not config.ready() or not valid_job(job) or ws.headers.get("origin") != config.origin:
        return await ws.close(code=1008)
    await ws.accept()
    subscribed = None
    try:
        jwt = await asyncio.wait_for(ws.receive_text(), 6)
        if not 10 <= len(jwt) <= 16000:
            return await ws.close(code=1008)
        user = await asyncio.to_thread(identify, config, jwt)
        if not user.status or not user.emailverification:
            return await ws.close(code=1008)
        repo = Repository(config)
        row = await asyncio.to_thread(repo.owned, "job_queue", job, user.id)
        if row["state"] != "running":
            return await ws.close(code=1000)
        key = (job, user.id, row["generation"])
        subscribers = viewers.setdefault(key, set())
        if len(subscribers) >= 4:
            return await ws.close(code=1013)
        subscribed = asyncio.Queue(maxsize=1)
        subscribers.add(subscribed)
        async with asyncio.timeout(90):
            while True:
                frame = await asyncio.wait_for(subscribed.get(), 25)
                await ws.send_bytes(frame)
    except (Missing, AppwriteException, TimeoutError):
        with suppress(RuntimeError,WebSocketDisconnect):
            await ws.close(code=1008)
    except WebSocketDisconnect:
        pass
    finally:
        if subscribed is not None:
            subscribers.discard(subscribed)
            if not subscribers:
                viewers.pop(key,None)


@router.websocket("/internal/live/{job}/{generation}")
async def publish(ws: WebSocket, job: str, generation: int):
    token = os.getenv("WORKER_STREAM_SECRET", "")
    config = Config.load()
    if (not config.ready() or not valid_job(job) or len(token) < 32 or
            not hmac.compare_digest(ws.headers.get("authorization",""), "Bearer " + token)):
        return await ws.close(code=1008)
    repo = Repository(config)
    try:
        row = await asyncio.to_thread(repo.get,"job_queue",job)
        if row["state"] != "running" or row["generation"] != generation:
            return await ws.close(code=1008)
        key = (job, row["owner"], generation)
        await ws.accept()
        async with asyncio.timeout(100):
            while True:
                frame = await ws.receive_bytes()
                if len(frame)>MAX_FRAME or not frame.startswith(b"\xff\xd8"):
                    return await ws.close(code=1009)
                for queue in viewers.get(key, ()):
                    if queue.full():
                        queue.get_nowait()
                    queue.put_nowait(frame)
    except (Missing,AppwriteException,TimeoutError):
        with suppress(WebSocketDisconnect,RuntimeError):
            await ws.close(code=1008)
    except WebSocketDisconnect:
        pass


@asynccontextmanager
async def broadcast(page, claim):
    endpoint = os.getenv("WORKER_STREAM_URL","").rstrip("/")
    token = os.getenv("WORKER_STREAM_SECRET","")
    async def capture():
        uri = f"{endpoint}/internal/live/{claim['$id']}/{claim['generation']}"
        async with connect(uri,additional_headers={"Authorization":"Bearer "+token},open_timeout=3,
                           close_timeout=1,compression=None,proxy=None) as socket:
            while True:
                image = await page.screenshot(type="jpeg",quality=54,timeout=1500,
                    mask=[page.locator("input,textarea,select,[contenteditable=true]")])
                if len(image)<=MAX_FRAME:
                    await socket.send(image)
                await asyncio.sleep(0.45)
    task = asyncio.create_task(capture()) if endpoint and len(token)>=32 else None
    try:
        yield
    finally:
        if task:
            task.cancel()
            with suppress(asyncio.CancelledError, Exception):
                await task
