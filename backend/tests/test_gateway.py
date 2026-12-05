import asyncio
import json
from types import SimpleNamespace

from backend.function_entry import main
from backend.main import invocation_config


def test_serverless_gateway_and_scoped_credentials(monkeypatch):
    monkeypatch.setenv("APPWRITE_FUNCTION_PROJECT_ID","fixture")
    monkeypatch.setenv("APPWRITE_FUNCTION_API_ENDPOINT","https://sgp.cloud.appwrite.io/v1")
    monkeypatch.setenv("WEB_APP_ORIGIN","https://web.example.org")
    res=SimpleNamespace(binary=lambda data,status,headers:(status,json.loads(data),headers))
    req=SimpleNamespace(path="/health",method="GET",headers={"x-appwrite-key":"test-runtime-key"},body_binary=b"")
    status,result,headers=asyncio.run(main(SimpleNamespace(req=req,res=res)))
    assert status==200 and result["configured"] and headers["cache-control"]=="private, no-store"
    assert invocation_config.get() is None
    req.path="/v1/workspace"
    assert asyncio.run(main(SimpleNamespace(req=req,res=res)))[0]==401
