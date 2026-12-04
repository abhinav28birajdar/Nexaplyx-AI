"""python -m backend.provision --plan or --apply. Never deletes existing resources."""
import argparse
import json
import time

from appwrite.exception import AppwriteException
from backend.cloud import Repository
from backend.config import Config
from backend.schema import BUCKET, INDEXES, TABLES


def ensure(read, create):
    try:
        return read()
    except AppwriteException as exc:
        if exc.code != 404:
            raise
    try:
        return create()
    except AppwriteException as exc:
        if exc.code != 409:
            raise
        return read()


def available(read):
    deadline = time.monotonic()+120
    while time.monotonic()<deadline:
        obj = read()
        if obj.status=="available":
            return obj
        if obj.status in ("failed","stuck","deleting"):
            raise RuntimeError(f"Appwrite schema operation returned {obj.status}")
        time.sleep(1)
    raise TimeoutError("Appwrite schema operation exceeded two minutes.")


def apply(config):
    repo = Repository(config)
    db, api = repo.db, repo.tables
    ensure(lambda:api.get(db),lambda:api.create(db,"NEXAPLYX AI"))
    for name, columns in TABLES.items():
        table = ensure(lambda:api.get_table(db,name),
                       lambda:api.create_table(db,name,name,permissions=[],row_security=True))
        if table.permissions or not table.rowsecurity:
            raise RuntimeError(f"Check the permissions and row security for {name}.")
        for field, kind in columns.items():
            def create():
                if kind=="int":
                    return api.create_integer_column(db,name,field,required=True)
                if kind=="bool":
                    return api.create_boolean_column(db,name,field,required=True)
                if kind=="medium":
                    return api.create_mediumtext_column(db,name,field,required=True)
                return api.create_varchar_column(db,name,field,{"id":96,"line":500,"urltext":3000}[kind],required=True)
            read = lambda:api.get_column(db,name,field)
            ensure(read,create)
            col = available(read)
            coltype = {"int":"integer","bool":"boolean","medium":"mediumtext"}.get(kind,"varchar")
            if not col.required or col.array or col.type not in {coltype,"string" if coltype in ("varchar","mediumtext") else coltype}:
                raise RuntimeError(f"Incompatible column {name}.{field}.")
        for idx, keys in INDEXES.get(name,[]):
            read = lambda:api.get_index(db,name,idx)
            ensure(read,lambda:api.create_index(db,name,idx,"key",keys))
            if available(read).columns != keys:
                raise RuntimeError(f"Incompatible index {name}.{idx}.")
    bucket = ensure(lambda:repo.storage.get_bucket(BUCKET), lambda:repo.storage.create_bucket(
        BUCKET,"Private candidate files",permissions=[],file_security=True,maximum_file_size=5_000_000,
        allowed_file_extensions=["pdf","docx","txt","png","jpg"],encryption=True,antivirus=True))
    if bucket.permissions or not bucket.filesecurity:
        raise RuntimeError("Bucket permissions must be private with file security enabled.")
    print(json.dumps({"verified_tables":list(TABLES),"bucket":BUCKET,"database":db}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan",action="store_true")
    mode.add_argument("--apply",action="store_true")
    options = parser.parse_args()
    if options.plan:
        print(json.dumps({"tables":TABLES,"indexes":INDEXES,"private_bucket":BUCKET},indent=2))
    else:
        config = Config.load()
        if not config.ready():
            parser.error("Set APPWRITE_ENDPOINT, APPWRITE_PROJECT_ID, APPWRITE_DATABASE_ID, APPWRITE_API_KEY and WEB_APP_ORIGIN.")
        apply(config)
