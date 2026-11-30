"""Restricted Chrome bridge shared by the frozen Native Messaging host and local API."""
import hmac
import json
import re
import secrets
import struct
import sys
import time
from dataclasses import dataclass, field
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

from backend import store

ORIGIN = "chrome-extension://fmbbbllhhjkacplackngomebpbgdbphe/"
PROTOCOL = 1
MAX_MESSAGE = 16384
MAX_SESSION_COMMANDS = 4096
REQUEST_ID_PATTERN = r"[a-zA-Z0-9-]{1,64}"
MUTATING_ACTIONS = frozenset({"start", "pause", "resume", "dashboard", "form-contact", "form-profile", "form-resume"})
host_key = secrets.token_urlsafe(32)
pairings = {}
sessions = {}


@dataclass
class Session:
    expires: float
    command_ids: set[str] = field(default_factory=set)


def endpoint_file():
    return store.ROOT / "config" / "chrome-agent.json"


def publish(port):
    path = endpoint_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps({"port": port, "key": host_key}), encoding="utf-8")
    temporary.replace(path)


def remove_endpoint():
    path = endpoint_file()
    try:
        if json.loads(path.read_text(encoding="utf-8")).get("key") == host_key:
            path.unlink(missing_ok=True)
    except (OSError, ValueError):
        pass


def authorize_host(request):
    return hmac.compare_digest(request.headers.get("x-nexaplyx-native", "").encode(), host_key.encode())


def prune(mapping):
    now = time.monotonic()
    for token in tuple(mapping):
        if mapping[token] <= now:
            del mapping[token]


def pairing_code():
    prune(pairings)
    if len(pairings) >= 8:
        return None
    code = secrets.token_urlsafe(32)
    pairings[code] = time.monotonic() + 120
    return code


def pair(code):
    prune(pairings)
    if not isinstance(code, str) or pairings.pop(code.strip(), None) is None:
        return None
    now = time.monotonic()
    for token, session in tuple(sessions.items()):
        if session.expires <= now:
            del sessions[token]
    if len(sessions) >= 8:
        sessions.pop(next(iter(sessions)))
    session = secrets.token_urlsafe(32)
    sessions[session] = Session(expires=now + 12 * 3600)
    return session


def authorize_command(token, action, request_id):
    session = sessions.get(token)
    if session is None:
        return 401
    if session.expires <= time.monotonic():
        del sessions[token]
        return 401
    if action in MUTATING_ACTIONS:
        if request_id in session.command_ids:
            return 409
        if len(session.command_ids) >= MAX_SESSION_COMMANDS:
            del sessions[token]
            return 401
        # Reserve before dispatch so a retry cannot repeat a side effect after a lost response.
        session.command_ids.add(request_id)
    return None


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, file, code, message, headers, newurl):
        return None


def execute(message):
    if not isinstance(message, dict) or message.get("version") != PROTOCOL:
        raise ValueError("Unsupported extension protocol.")
    request_id = message.get("id")
    if not isinstance(request_id, str) or not re.fullmatch(REQUEST_ID_PATTERN, request_id):
        raise ValueError("Invalid request ID.")
    desktop = json.loads(endpoint_file().read_text(encoding="utf-8"))
    port, key = desktop["port"], desktop["key"]
    if type(port) is not int or not 1 <= port <= 65535 or not re.fullmatch(r"[a-zA-Z0-9_-]{43}", key):
        raise ValueError("Invalid desktop connection metadata.")
    request = Request(
        f"http://127.0.0.1:{port}/api/chrome/message",
        data=json.dumps(message).encode("utf-8"),
        headers={"Content-Type": "application/json", "X-Nexaplyx-Native": key},
        method="POST",
    )
    opener = build_opener(ProxyHandler({}), NoRedirect())
    try:
        with opener.open(request, timeout=8) as response:
            data = json.loads(response.read(MAX_MESSAGE))
        return {"id": request_id, "data": data}
    except HTTPError as error:
        if error.code not in (400, 401, 403, 409, 422, 429):
            raise
        detail = json.loads(error.read(MAX_MESSAGE)).get("detail", "Request failed.")
        return {"id": request_id, "error": detail, "status": error.code}


def native_main():
    # Chrome provides the invoking extension origin as the first argument on Windows.
    if len(sys.argv) < 2 or sys.argv[1] != ORIGIN:
        return 1
    source, sink = sys.stdin.buffer, sys.stdout.buffer
    while True:
        header = source.read(4)
        if not header:
            return 0
        if len(header) != 4:
            return 1
        size = struct.unpack("=I", header)[0]
        if not 0 < size <= MAX_MESSAGE:
            return 1
        body = source.read(size)
        if len(body) != size:
            return 1
        try:
            message = json.loads(body)
        except ValueError:
            return 1
        try:
            reply = execute(message)
        except (OSError, URLError, ValueError, KeyError, TypeError):
            request_id = message.get("id") if isinstance(message, dict) else None
            reply = {"id": request_id if isinstance(request_id, str) else None,
                     "error": "The local agent is unavailable. Open NEXAPLYX AI and try again."}
        encoded = json.dumps(reply, ensure_ascii=True).encode("ascii")
        if len(encoded) > MAX_MESSAGE:
            return 1
        sink.write(struct.pack("=I", len(encoded)) + encoded)
        sink.flush()
