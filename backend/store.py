import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(os.environ.get("NEXAPLYX_DATA") or Path(os.environ.get("LOCALAPPDATA", Path.home())) / "NexaplyxAI")

SCHEMA = """
CREATE TABLE IF NOT EXISTS settings (name TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS profiles (
 id INTEGER PRIMARY KEY, data TEXT NOT NULL, verified INTEGER NOT NULL,
 created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS jobs (
 id INTEGER PRIMARY KEY, url TEXT NOT NULL UNIQUE, state TEXT NOT NULL DEFAULT 'queued',
 profile_id INTEGER REFERENCES profiles(id), analysis TEXT, document TEXT, evidence TEXT,
 confirmation TEXT, error TEXT, created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS events (
 id INTEGER PRIMARY KEY, job_id INTEGER NOT NULL REFERENCES jobs(id), message TEXT NOT NULL,
 created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS usage (
 id INTEGER PRIMARY KEY, model TEXT NOT NULL, tokens INTEGER NOT NULL,
 created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
PRAGMA user_version = 1;
"""


@contextmanager
def connection():
    db = sqlite3.connect(ROOT / "database" / "nexaplyx.sqlite3")
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    try:
        with db:
            yield db
    finally:
        db.close()


def initialize():
    for directory in ("database", "profiles", "browser-sessions", "resumes/original",
                      "resumes/master", "resumes/generated", "cover-letters", "documents",
                      "applications", "screenshots", "evidence", "backups", "logs",
                      "cache", "config", "temporary"):
        (ROOT / directory).mkdir(parents=True, exist_ok=True)
    with connection() as db:
        db.executescript(SCHEMA)
        interrupted = db.execute("SELECT id,state FROM jobs WHERE state IN ('running','submitting')").fetchall()
        for job in interrupted:
            state = "uncertain" if job["state"] == "submitting" else "paused"
            message = ("Submission was interrupted. Verify portal records before taking further action."
                       if state == "uncertain" else "Recovered an interrupted run. Resume to restart preparation.")
            db.execute("UPDATE jobs SET state=?,error=? WHERE id=?", (state, message, job["id"]))
            db.execute("INSERT INTO events(job_id,message) VALUES (?,?)", (job["id"], message))


def setting(name):
    with connection() as db:
        row = db.execute("SELECT value FROM settings WHERE name=?", (name,)).fetchone()
    return row["value"] if row else None


def set_setting(name, value):
    with connection() as db:
        db.execute("INSERT OR REPLACE INTO settings VALUES (?,?)", (name, value))
