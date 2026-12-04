import base64
from contextlib import nullcontext
from types import SimpleNamespace
from urllib.parse import parse_qs, urlsplit

from fastapi.testclient import TestClient

from backend import mail, main
from backend.cloud import Missing


def test_mail_callback_replay_and_storage(monkeypatch):
    monkeypatch.setenv("INTEGRATION_ENCRYPTION_KEY",base64.b64encode(b"s"*32).decode())
    monkeypatch.setenv("GMAIL_CLIENT_ID","test-client")
    monkeypatch.setenv("GMAIL_CLIENT_SECRET","test-secret")
    rows={}
    class Tables:
        def create_row(self,db,table,key,data,permissions):
            assert permissions==[] and (table,key) not in rows
            rows[table,key]=data
        upsert_row=create_row
        def delete_row(self,db,table,key,transaction_id=None):
            del rows[table,key]
    def owned(table,key,owner,tx=None):
        if (table,key) not in rows or rows[table,key]["owner"]!=owner:
            raise Missing()
        return rows[table,key]
    repo=SimpleNamespace(db="qa",config=SimpleNamespace(origin="https://web.example.org"),
                         tables=Tables(),owned=owned,transaction=lambda:nullcontext("tx"))
    main.app.dependency_overrides[main.owner]=lambda:"alice"
    main.app.dependency_overrides[main.repository]=lambda:repo
    def exchange(method,url,**kwargs):
        assert url==mail.TOKEN_URL and len(kwargs["data"]["code_verifier"])>=43
        return {"scope":mail.SCOPE,"refresh_token":"fixture-refresh-token"}
    monkeypatch.setattr(mail,"request_json",exchange)
    try:
        with TestClient(main.app) as api:
            assert api.get("/v1/gmail").json()=={"connected":False}
            target=api.post("/v1/gmail/connect").json()["url"]
            query=parse_qs(urlsplit(target).query)
            assert query["scope"]==[mail.SCOPE] and query["code_challenge_method"]==["S256"]
            body={"state":query["state"][0],"code":"qa-code"}
            assert api.post("/v1/gmail/callback",json=body).json()=={"connected":True}
            assert api.post("/v1/gmail/callback",json=body).status_code==404
            assert "fixture-refresh-token" not in str(rows)
            assert api.get("/v1/gmail").json()=={"connected":True}
    finally:
        main.app.dependency_overrides.clear()
