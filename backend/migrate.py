"""Import one owner-authorized legacy snapshot into private, non-executable history."""
import argparse
import base64
import getpass
import hashlib
import hmac
import json
import re
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from backend.cloud import Missing, Repository, packed
from backend.config import Config


def decode(record, expected_digest, passphrase):
    envelope=record["envelope"]
    digest=hashlib.sha256(envelope.encode()).hexdigest()
    if not hmac.compare_digest(expected_digest.lower(),digest) or len(envelope)>1_400_000:
        raise ValueError("The protected export checksum or size is invalid.")
    parts=envelope.split(".")
    if len(parts)!=4 or parts[0]!="NX1":
        raise ValueError("Unsupported workspace format.")
    salt,iv,cipher=(base64.b64decode(v, validate=True) for v in parts[1:])
    if len(salt)!=16 or len(iv)!=12:
        raise ValueError("Invalid encryption parameters.")
    aad=f"{record['owner_id']}/{int(record['revision'])}/{record['change_id']}".encode()
    key=hashlib.pbkdf2_hmac("sha256",passphrase.encode(),salt,600000,32)
    clear=json.loads(AESGCM(key).decrypt(iv,cipher,aad))
    if not isinstance(clear,dict) or not isinstance(clear.get("profile"),dict) or not isinstance(clear.get("jobs"),list):
        raise ValueError("Invalid legacy workspace.")
    return clear,digest


def archive(repo, owner, digest, snapshot):
    key=hashlib.sha256((owner+"/"+digest).encode()).hexdigest()[:36]
    with repo.transaction() as tx:
        try:
            row=repo.owned("migration_imports",key,owner,tx)
            if row["digest"]!=digest or json.loads(row["payload"])!=snapshot:
                raise ValueError("Existing import failed reconciliation.")
        except Missing:
            repo.insert("migration_imports",key,owner,{"digest":digest,"payload":packed(snapshot)},tx)
    check=repo.owned("migration_imports",key,owner)
    if check["digest"]!=digest or json.loads(check["payload"])!=snapshot:
        raise ValueError("The destination did not match the source.")
    return key


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record",type=Path,help="An exported legacy row in a protected JSON file")
    parser.add_argument("--sha256",required=True,help="Envelope digest from the independent backup manifest")
    parser.add_argument("--apply-to",help="Appwrite user ID after operator verification of both identities")
    args=parser.parse_args()
    if args.record.stat().st_size>2_000_000:
        parser.error("The record exceeds the supported size.")
    try:
        record=json.loads(args.record.read_text("utf-8-sig"))
        clear,digest=decode(record,args.sha256,getpass.getpass("Legacy sync passphrase: "))
        result={"profile_present":bool(clear["profile"]),"historical_jobs":len(clear["jobs"]),"checksum_verified":True}
        if args.apply_to:
            cfg=Config.load()
            if not cfg.ready() or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,35}",args.apply_to):
                parser.error("Configure Appwrite and provide a verified destination identity.")
            result["archive_id"]=archive(Repository(cfg),args.apply_to,digest,clear)
        print(json.dumps(result))
    except (ValueError,InvalidTag,KeyError):
        parser.error("Could not validate the snapshot, passphrase or owner binding.")


if __name__=="__main__":
    main()
