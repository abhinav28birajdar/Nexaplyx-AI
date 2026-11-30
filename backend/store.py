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
 profile_id INTEGER REFERENCES profiles(id), analysis TEXT, document TEXT, cover_letter TEXT, evidence TEXT,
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
CREATE TABLE IF NOT EXISTS screening_answers (
 job_id INTEGER PRIMARY KEY REFERENCES jobs(id), question TEXT NOT NULL, answer TEXT,
 reusable INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS application_outcomes (
 job_id INTEGER PRIMARY KEY REFERENCES jobs(id), stage TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS form_answers (
 job_id INTEGER NOT NULL REFERENCES jobs(id), question TEXT NOT NULL, scope TEXT NOT NULL,
 answer TEXT, reusable INTEGER NOT NULL DEFAULT 0, sent INTEGER NOT NULL DEFAULT 0,
 PRIMARY KEY(job_id, question)
);
CREATE TABLE IF NOT EXISTS remote_jobs (
 device TEXT NOT NULL, task TEXT NOT NULL, job_id INTEGER NOT NULL UNIQUE REFERENCES jobs(id),
 reported TEXT, PRIMARY KEY(device,task)
);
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
        db.execute("BEGIN IMMEDIATE")
        if not any(column["name"] == "cover_letter" for column in db.execute("PRAGMA table_info(jobs)")):
            db.execute("ALTER TABLE jobs ADD COLUMN cover_letter TEXT")
        if not any(column["name"] == "auto_submit" for column in db.execute("PRAGMA table_info(jobs)")):
            db.execute("ALTER TABLE jobs ADD COLUMN auto_submit INTEGER NOT NULL DEFAULT 0")
        if not any(column["name"] == "analysis_mode" for column in db.execute("PRAGMA table_info(jobs)")):
            db.execute("ALTER TABLE jobs ADD COLUMN analysis_mode TEXT NOT NULL DEFAULT 'gemini'")
        if not any(column["name"] == "task_mode" for column in db.execute("PRAGMA table_info(jobs)")):
            db.execute("ALTER TABLE jobs ADD COLUMN task_mode TEXT NOT NULL DEFAULT 'review'")
            db.execute("UPDATE jobs SET task_mode='autonomous' WHERE auto_submit=1")
        db.execute("PRAGMA user_version = 6")
        pending = db.execute("""SELECT j.id, MAX(a.sent) AS sent FROM jobs j JOIN form_answers a ON a.job_id=j.id
                                WHERE j.state='needs_answer' AND a.answer IS NULL GROUP BY j.id""").fetchall()
        for item in pending:
            state = "uncertain" if item["sent"] else "review"
            message = "Check the employer's draft after restart." if item["sent"] else "Review the form again after restart."
            db.execute("UPDATE jobs SET state=?,error=? WHERE id=?", (state, message, item["id"]))
            db.execute("INSERT INTO events(job_id,message) VALUES (?,?)", (item["id"], message))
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
