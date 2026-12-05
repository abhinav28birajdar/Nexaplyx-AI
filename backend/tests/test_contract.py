import base64
import hashlib
import json
from contextlib import nullcontext
from types import SimpleNamespace

import pytest
from appwrite.models.row import Row
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from backend import live,main
from backend.cloud import Missing, Repository, acl, asrow
from backend.migrate import archive,decode


def test_authenticated_migration_and_retry():
    record={"owner_id":"owner-a","revision":2,"change_id":"m2"}
    snapshot={"profile":{"name":"Candidate","facts":"Worked with Python"},"jobs":[{"status":"Applied"}]}
    salt,iv=b"S"*16,b"I"*12
    key=hashlib.pbkdf2_hmac("sha256",b"example passphrase",salt,600000,32)
    encrypted=AESGCM(key).encrypt(iv,json.dumps(snapshot).encode(),b"owner-a/2/m2")
    record["envelope"]="NX1."+".".join(base64.b64encode(v).decode() for v in (salt,iv,encrypted))
    digest=hashlib.sha256(record["envelope"].encode()).hexdigest()
    assert decode(record,digest,"example passphrase")[0]==snapshot
    with pytest.raises(InvalidTag):
        decode({**record,"revision":3},digest,"example passphrase")
    with pytest.raises(ValueError):
        decode(record,"0"*64,"example passphrase")
    saved={}
    def owned(table,key,owner,tx=None):
        if (owner,key) not in saved:
            raise Missing()
        return saved[owner,key]
    def insert(table,key,owner,data,tx):
        assert table=="migration_imports" and (owner,key) not in saved
        saved[owner,key]=data
    repo=SimpleNamespace(transaction=lambda:nullcontext("tx"),owned=owned,insert=insert)
    assert archive(repo,"alice",digest,snapshot)==archive(repo,"alice",digest,snapshot)
    assert len(saved)==1


def test_live_relay_isolation(monkeypatch):
    job="a"*36
    origin="https://app.example.org"
    secret="a private test worker credential 42"
    monkeypatch.setenv("WORKER_STREAM_SECRET",secret)
    monkeypatch.setattr(live.Config,"load",lambda:SimpleNamespace(origin=origin,ready=lambda:True))
    def owned(table,key,owner):
        if owner!="alice":
            raise Missing()
        return {"state":"running","owner":"alice","generation":1}
    repo=SimpleNamespace(owned=owned,get=lambda *args:owned(*args,"alice"))
    monkeypatch.setattr(live,"Repository",lambda cfg:repo)
    monkeypatch.setattr(live,"identify",lambda cfg,jwt:SimpleNamespace(status=True,emailverification=True,id=jwt.split("-")[0]))
    with TestClient(main.app) as api:
        with pytest.raises(WebSocketDisconnect):
            with api.websocket_connect("/live/"+job,headers={"origin":"https://other.example.org"}):
                pass
        with api.websocket_connect("/live/"+job,headers={"origin":origin}) as socket:
            socket.send_text("bob-private-session")
            assert socket.receive()["type"]=="websocket.close"
        with api.websocket_connect("/live/"+job,headers={"origin":origin}) as socket:
            socket.send_text("alice-private-session")
            with api.websocket_connect("/internal/live/"+job+"/1",headers={"Authorization":"Bearer "+secret}) as worker:
                import time
                for _ in range(100):
                    if live.viewers: break
                    time.sleep(.01)
                assert live.viewers
                worker.send_bytes(b"\xff\xd8frame")
                assert socket.receive_bytes()==b"\xff\xd8frame"
    assert not live.viewers


def test_row_visibility_and_revision_conflict(monkeypatch):
    created=set()
    class Tables:
        def create_row(self,db,table,guard,data,permissions,transaction_id):
            assert table=="transition_guards" and permissions==[]
            if guard in created:
                raise ValueError("Duplicate revision")
            created.add(guard)
        def update_row(self,db,table,key,data,transaction_id):
            return Row.with_data({"$id":key,**data})
    repo=Repository.__new__(Repository)
    repo.db="qa"
    repo.tables=Tables()
    repo.read_versions={tx:{("job_queue","job"):4} for tx in ("first","second")}
    assert repo.patch("job_queue","job",{"state":"running"},"first")["revision"]==5
    with pytest.raises(ValueError,match="Duplicate revision"):
        repo.patch("job_queue","job",{"state":"cancelled"},"second")
    assert acl("alice")==['read("user:alice")']


def test_appwrite_sdk_row_columns_preserve_owner_and_revision():
    raw={"$id":"account-a","owner":"account-a","version":"v1","revision":3,"payload":"{}"}
    row=asrow(Row.with_data(raw))
    assert all(row[k]==v for k,v in raw.items())
    assert "data" not in row
