"""Owner-initiated, read-only Gmail connection. Tokens are encrypted at rest."""
import base64
import hashlib
import json
import os
import secrets
import time
from urllib.parse import urlencode

import httpx
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from backend.cloud import Missing, packed

SCOPE="https://www.googleapis.com/auth/gmail.readonly"
TOKEN_URL="https://oauth2.googleapis.com/token"


def settings():
    try:
        key=base64.b64decode(os.environ["INTEGRATION_ENCRYPTION_KEY"],validate=True)
        if len(key)!=32:
            raise ValueError()
        return (AESGCM(key),os.environ["GMAIL_CLIENT_ID"],os.environ["GMAIL_CLIENT_SECRET"])
    except (KeyError,ValueError):
        raise HTTPException(503,"Gmail has not been configured for this deployment.") from None


def protect(cipher,owner,purpose,value):
    nonce=os.urandom(12)
    sealed=cipher.encrypt(nonce,packed(value).encode(),(owner+"/"+purpose).encode())
    return base64.b64encode(nonce+sealed).decode()


def unlock(cipher,owner,purpose,value):
    data=base64.b64decode(value,validate=True)
    return json.loads(cipher.decrypt(data[:12],data[12:],(owner+"/"+purpose).encode()))


class Callback(BaseModel):
    state:str=Field(pattern="^[a-f0-9]{32}$")
    code:str=Field(min_length=4,max_length=2048)


def request_json(method,url,**kwargs):
    try:
        with httpx.Client(timeout=12,follow_redirects=False) as client:
            response=client.request(method,url,**kwargs)
            response.raise_for_status()
            return response.json()
    except (httpx.HTTPError,ValueError):
        raise HTTPException(502,"Google could not complete this operation. Reconnect if access has expired.") from None


def routes(owner_dependency,repo_dependency):
    router=APIRouter(prefix="/v1/gmail")
    current=Depends(owner_dependency)
    repository=Depends(repo_dependency)

    @router.get("")
    def status(user=current,repo=repository):
        try:
            repo.owned("gmail_connections",user,user)
            return {"connected":True}
        except Missing:
            return {"connected":False}

    @router.post("/connect")
    def begin(user=current,repo=repository):
        cipher,client_id,_=settings()
        state,verifier=secrets.token_hex(16),secrets.token_urlsafe(48)
        challenge=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
        repo.tables.create_row(repo.db,"oauth_states",state,{"owner":user,"expires":int(time.time())+600,
            "payload":protect(cipher,user,state,verifier)},permissions=[])
        query=urlencode({"client_id":client_id,"redirect_uri":repo.config.origin+"/workspace/settings",
            "response_type":"code","scope":SCOPE,"state":state,"access_type":"offline","prompt":"consent",
            "code_challenge":challenge,"code_challenge_method":"S256"})
        return {"url":"https://accounts.google.com/o/oauth2/v2/auth?"+query}

    @router.post("/callback")
    def complete(body:Callback,user=current,repo=repository):
        cipher,client_id,secret=settings()
        with repo.transaction() as tx:
            row=repo.owned("oauth_states",body.state,user,tx)
            if row["expires"]<time.time():
                raise HTTPException(400,"The authorization request expired.")
            repo.tables.delete_row(repo.db,"oauth_states",body.state,transaction_id=tx)
        verifier=unlock(cipher,user,body.state,row["payload"])
        tokens=request_json("POST",TOKEN_URL,data={"client_id":client_id,"client_secret":secret,"code":body.code,
            "grant_type":"authorization_code","code_verifier":verifier,"redirect_uri":repo.config.origin+"/workspace/settings"})
        if SCOPE not in tokens.get("scope","").split() or not tokens.get("refresh_token"):
            raise HTTPException(400,"Read-only offline access was not granted. Reconnect to try again.")
        repo.tables.upsert_row(repo.db,"gmail_connections",user,
            {"owner":user,"payload":protect(cipher,user,"gmail",tokens["refresh_token"])},permissions=[])
        return {"connected":True}

    @router.post("/updates")
    def updates(user=current,repo=repository):
        cipher,client_id,secret=settings()
        row=repo.owned("gmail_connections",user,user)
        refresh=unlock(cipher,user,"gmail",row["payload"])
        tokens=request_json("POST",TOKEN_URL,data={"client_id":client_id,"client_secret":secret,
            "grant_type":"refresh_token","refresh_token":refresh})
        headers={"Authorization":"Bearer "+tokens["access_token"]}
        root="https://gmail.googleapis.com/gmail/v1/users/me/messages"
        result=request_json("GET",root,headers=headers,params={"maxResults":8,
            "q":"newer_than:30d {subject:application subject:interview subject:recruiting} -in:spam -in:trash"})
        messages=[]
        for item in result.get("messages",[]):
            message=request_json("GET",root+"/"+item["id"],headers=headers,
                params=[("format","metadata"),("metadataHeaders","Subject"),("metadataHeaders","Date")])
            fields={x["name"].lower():x["value"] for x in message.get("payload",{}).get("headers",[])}
            messages.append({"subject":fields.get("subject","(No subject)")[:240],"date":fields.get("date","")[:100]})
        return {"messages":messages}

    @router.delete("")
    def disconnect(user=current,repo=repository):
        cipher,_,_=settings()
        try:
            row=repo.owned("gmail_connections",user,user)
        except Missing:
            return {"connected":False}
        refresh=unlock(cipher,user,"gmail",row["payload"])
        try:
            with httpx.Client(timeout=10) as client:
                response=client.post("https://oauth2.googleapis.com/revoke",data={"token":refresh})
                already_invalid=response.status_code==400 and response.json().get("error")=="invalid_token"
                if not response.is_success and not already_invalid:
                    raise ValueError()
        except (httpx.HTTPError,ValueError):
            raise HTTPException(502,"Google could not confirm revocation. Try again or revoke access in your Google Account.") from None
        repo.tables.delete_row(repo.db,"gmail_connections",user)
        return {"connected":False}
    return router
