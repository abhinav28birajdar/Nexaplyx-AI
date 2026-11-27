import secrets
import time
from pathlib import Path
from urllib.parse import urlsplit

from fastapi import HTTPException
from fastapi.responses import FileResponse, JSONResponse

COOKIE = "nexaplyx_web"
codes = {}
sessions = {}
STATIC = Path("dist")
HEADER = "x-nexaplyx-web"


def same_origin(request):
    host = request.headers.get("host", "")
    target = urlsplit(request.headers.get("origin", ""))
    return (host.startswith("127.0.0.1:") and host[10:].isdigit()
            and target.scheme == "http" and target.netloc == host
            and request.headers.get(HEADER) == "1")


def prune(records):
    now = time.monotonic()
    for token, expires in tuple(records.items()):
        if expires <= now:
            del records[token]


def new_pair():
    if not (STATIC / "index.html").is_file():
        raise HTTPException(503, "Build the web assets with npm run build first.")
    prune(codes)
    if len(codes) >= 16:
        raise HTTPException(429, "Too many open pairing requests. Try again in one minute.")
    code = secrets.token_urlsafe(32)
    codes[code] = time.monotonic() + 60
    return code


def exchange(request, code):
    prune(codes)
    if not same_origin(request) or codes.pop(code, None) is None:
        raise HTTPException(403, "Pairing expired. Open the web app again from the desktop.")
    prune(sessions)
    if len(sessions) >= 16:
        sessions.pop(next(iter(sessions)))
    session = secrets.token_urlsafe(32)
    sessions[session] = time.monotonic() + 12 * 3600
    result = JSONResponse({"paired": True})
    result.set_cookie(COOKIE, session, httponly=True, samesite="strict", path="/")
    return result


def authorized(request):
    if (request.headers.get(HEADER) != "1"
            or not request.headers.get("host", "").startswith("127.0.0.1:")
            or request.headers.get("sec-fetch-site") != "same-origin"):
        return False
    if request.method not in ("GET", "HEAD") and not same_origin(request):
        return False
    return sessions.get(request.cookies.get(COOKIE), 0) > time.monotonic()


def static_file(name):
    root = STATIC.resolve()
    path = (root / name).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise HTTPException(404, "Web asset unavailable.")
    return FileResponse(path, headers={"Referrer-Policy": "no-referrer", "Cache-Control": "no-store",
                                       "X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY"})
