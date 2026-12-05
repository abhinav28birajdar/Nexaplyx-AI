"""Appwrite Function adapter for the HTTP gateway. Jobs are processed separately."""
import os
import base64
import binascii
import sys
from pathlib import Path

import httpx

# Open Runtimes loads the entrypoint from a nested directory. Its sibling
# packages need that directory on the module search path.
source_root = Path(__file__).resolve().parent
if (source_root / "backend").is_dir() and str(source_root) not in sys.path:
    sys.path.insert(0, str(source_root))

from backend.config import Config
from backend.main import app, invocation_config


async def main(context):
    request=context.req
    config=Config(
        endpoint=os.environ.get("APPWRITE_FUNCTION_API_ENDPOINT",""),
        project=os.environ.get("APPWRITE_FUNCTION_PROJECT_ID",""),
        database=os.environ.get("APPWRITE_DATABASE_ID","nexaplyx_ai"),
        key=request.headers.get("x-appwrite-key",""),
        origin=os.environ.get("WEB_APP_ORIGIN",""),
    )
    path=request.path
    if path not in {"/health","/ready"} and not path.startswith("/v1/"):
        return context.res.json({"detail":"Resource unavailable."},404)
    token=invocation_config.set(config)
    try:
        headers={k:v for k,v in request.headers.items() if k.lower() in {"authorization","content-type"}}
        user_jwt=request.headers.get("x-appwrite-user-jwt")
        if user_jwt:
            headers["authorization"]="Bearer "+user_jwt
        encoded=request.headers.get("x-nexaplyx-encoding")=="base64"
        body=request.body_binary
        if encoded:
            try:
                body=base64.b64decode(body,validate=True)
            except (binascii.Error,ValueError):
                return context.res.json({"detail":"Invalid request body."},400)
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url="http://gateway") as service:
            response=await service.request(request.method,path,headers=headers,content=body)
        allowed={"content-type","cache-control","content-disposition","x-content-type-options"}
        outgoing={k:v for k,v in response.headers.items() if k in allowed}
        outgoing["cache-control"]="private, no-store"
        if encoded:
            return context.res.json({"status":response.status_code,"headers":outgoing,
                "body":base64.b64encode(response.content).decode("ascii")})
        return context.res.binary(response.content,response.status_code,outgoing)
    finally:
        invocation_config.reset(token)
