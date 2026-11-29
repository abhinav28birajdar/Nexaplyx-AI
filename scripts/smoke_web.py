"""Run the built companion UI in Chrome and verify that it writes to the desktop API."""
import json
import os
from contextlib import closing
from pathlib import Path
from secrets import token_urlsafe
import sqlite3
import subprocess
import sys
import tempfile

import httpx
from playwright.sync_api import sync_playwright


def main():
    root = Path(__file__).resolve().parents[1]
    executable = Path(sys.argv[1]).resolve(strict=True) if len(sys.argv) > 1 else None
    cwd = executable.parent.parent if executable else root
    command = [str(executable)] if executable else [sys.executable, "-m", "backend.main"]
    if not (cwd / "dist/index.html").is_file():
        raise RuntimeError("Run npm run build before the web smoke test.")
    token = token_urlsafe(32)
    with tempfile.TemporaryDirectory(prefix="nexaplyx-web-") as temporary:
        process = subprocess.Popen(
            command, stdout=subprocess.PIPE, text=True, cwd=cwd,
            env={**os.environ, "NEXAPLYX_API_TOKEN": token, "NEXAPLYX_DATA": temporary},
        )
        try:
            line = process.stdout.readline().strip()
            if not line.startswith("NEXAPLYX_PORT="):
                raise RuntimeError("The test backend did not report its local port.")
            endpoint = "http://127.0.0.1:" + line.split("=", 1)[1]
            with httpx.Client(base_url=endpoint, headers={"Authorization": "Bearer " + token}, trust_env=False) as client:
                pairing = client.post("/api/web/pair").raise_for_status().json()["code"]
                with sync_playwright() as playwright:
                    browser = playwright.chromium.launch(channel="chrome", headless=True)
                    try:
                        page = browser.new_page()
                        page.goto(endpoint + "/#pair=" + pairing)
                        page.get_by_text("Local backend online", exact=True).wait_for(timeout=30000)
                        page.get_by_role("button", name="Candidate Profile", exact=True).click()
                        page.get_by_label("Full name").fill("Chrome Candidate")
                        page.get_by_label("Email address").fill("chrome@example.test")
                        page.get_by_label("Experience, education, skills and projects").fill("Synthetic experience")
                        page.get_by_label("I verified the information above.").check()
                        page.get_by_role("button", name="Save profile").click()
                        page.get_by_text("Verified profile saved.").wait_for(timeout=20000)
                        assert not page.url.endswith(pairing)
                        desktop_data = client.get("/api/profile").raise_for_status().json()
                        assert desktop_data["name"] == "Chrome Candidate" and desktop_data["verified"]
                        newer = client.put("/api/profile", json={**desktop_data, "name": "Desktop Candidate"})
                        newer.raise_for_status()
                        page.get_by_label("Full name").fill("Stale Chrome Candidate")
                        page.get_by_role("button", name="Save profile").click()
                        page.get_by_text("The profile changed in another workspace.", exact=False).wait_for()
                        assert client.get("/api/profile").raise_for_status().json() == newer.json()
                        page.keyboard.press("Escape")
                        tracked_url = "https://job-boards.greenhouse.io/example/jobs/42"
                        analysis = json.dumps({"company": "Example", "title": "Engineer", "summary": "Build reliable services",
                                               "required_skills": ["Python"], "relevant_fact_ids": [0]})
                        db_path = Path(temporary) / "database" / "nexaplyx.sqlite3"
                        with closing(sqlite3.connect(db_path)) as db, db:
                            db.execute("INSERT INTO jobs(url,state,profile_id,analysis) VALUES (?, 'manual', ?, ?)",
                                       (tracked_url, newer.json()["id"], analysis))
                        page.get_by_role("button", name="Applications", exact=True).click()
                        page.get_by_text(tracked_url, exact=True).click()
                        page.get_by_label("Recorded outcome").select_option("interview")
                        page.get_by_text("Application outcome saved.", exact=True).wait_for()
                        page.get_by_role("button", name="Analytics", exact=True).click()
                        page.get_by_text("100% recorded response rate", exact=True).wait_for()
                        assert client.get("/api/jobs/1").raise_for_status().json()["confirmation"] is None
                        page.get_by_role("button", name="Interview Prep", exact=True).click()
                        page.get_by_text(tracked_url, exact=True).click()
                        page.get_by_role("heading", name="Interview checklist").wait_for()
                        page.get_by_text("Your resume says “Synthetic experience”.", exact=False).wait_for()
                        page.get_by_label("Prepare questions for the interviewer.").check()
                        page.get_by_role("button", name="Candidate Profile", exact=True).click()
                        page.get_by_role("button", name="Export encrypted profile", exact=True).click()
                        password = "synthetic transfer passphrase"
                        page.get_by_label("Passphrase", exact=True).fill(password)
                        page.get_by_label("Confirm passphrase", exact=True).fill(password)
                        with page.expect_download() as download:
                            page.get_by_role("button", name="Save encrypted file").click()
                        archive = Path(temporary) / download.value.suggested_filename
                        download.value.save_as(archive)
                        assert archive.suffix == ".nxprofile"
                        page.get_by_role("button", name="Import encrypted profile", exact=True).click()
                        page.get_by_label("Passphrase", exact=True).fill(password)
                        with page.expect_file_chooser() as chooser:
                            page.get_by_role("button", name="Choose profile file").click()
                        chooser.value.set_files(archive)
                        page.get_by_text("Profile loaded into the editor.", exact=False).wait_for()
                        assert page.get_by_label("Full name").input_value() == "Desktop Candidate"
                        assert not page.get_by_label("I verified the information above.").is_checked()
                        assert client.get("/api/profile").raise_for_status().json() == newer.json()
                    finally:
                        browser.close()
        finally:
            process.terminate()
            process.wait(timeout=15)
    print("Chrome verified profile conflicts, outcome analytics, interview preparation, and encrypted profile transfer.")


if __name__ == "__main__":
    main()
