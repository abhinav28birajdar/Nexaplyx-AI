"""Windows smoke test for either the unpacked app or an installed executable."""
import os
from contextlib import closing
from pathlib import Path
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time

import httpx
from playwright.sync_api import sync_playwright


def main():
    executable = Path(sys.argv[1]).resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix="nexaplyx-smoke-") as directory:
        directory = Path(directory)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        process = subprocess.Popen(
            [str(executable), f"--user-data-dir={directory / 'electron'}",
             f"--remote-debugging-port={port}", "--remote-debugging-address=127.0.0.1", "--disable-gpu"],
            env={**os.environ, "LOCALAPPDATA": str(directory)},
        )
        try:
            endpoint = f"http://127.0.0.1:{port}"
            with httpx.Client(trust_env=False) as client:
                for _ in range(180):
                    try:
                        if client.get(endpoint + "/json/version", timeout=.5).is_success:
                            break
                    except httpx.HTTPError:
                        pass
                    if process.poll() is not None:
                        raise RuntimeError(f"Desktop process exited: {process.returncode}")
                    time.sleep(.5)
                else:
                    raise RuntimeError("Desktop devtools endpoint did not start.")
            with sync_playwright() as playwright:
                browser = playwright.chromium.connect_over_cdp(endpoint)
                page = browser.contexts[0].pages[0]
                page.get_by_role("heading", name="Dashboard", exact=True).wait_for(timeout=90000)
                page.get_by_text("Local backend online", exact=True).wait_for(timeout=90000)
                page.get_by_role("button", name="Candidate Profile", exact=True).click()
                page.get_by_label("Full name").fill("Installer Test")
                page.get_by_label("Email address").fill("installer@example.test")
                page.get_by_label("Experience, education, skills and projects").fill("Synthetic test experience")
                page.get_by_label("I verified the information above.").check()
                page.get_by_role("button", name="Save profile").click()
                page.get_by_text("Verified profile saved.").wait_for(timeout=30000)
                page.get_by_role("button", name="Dashboard", exact=True).click()
                page.get_by_text("Verified", exact=True).wait_for(timeout=30000)
                if "--chrome" in sys.argv[2:]:
                    page.get_by_role("button", name="Settings", exact=True).click()
                    page.get_by_role("button", name="Copy Chrome pairing code").wait_for()
                    page.get_by_role("button", name="Revoke Chrome sessions").wait_for()
                    print("Packaged desktop exposes Chrome pairing and session revocation.")
                if "--assist" in sys.argv[2:]:
                    db_path = directory / "NexaplyxAI/database/nexaplyx.sqlite3"
                    url = "https://job-boards.greenhouse.io/example/jobs/42"
                    with closing(sqlite3.connect(db_path)) as db, db:
                        db.execute("INSERT INTO jobs(url,state) VALUES (?, 'manual')", (url,))
                    page.get_by_role("button", name="Applications", exact=True).click()
                    page.get_by_text(url, exact=True).click()
                    page.get_by_role("button", name="Fill contact details in Edge").click()
                    page.get_by_role("heading", name="Confirm contact details").wait_for()
                    page.get_by_label("First name", exact=True).fill("Synthetic")
                    page.get_by_label("Last name", exact=True).fill("Candidate")
                    assert page.get_by_role("button", name="Open and fill").is_enabled()
                    page.get_by_role("button", name="Cancel", exact=True).click()
                    print("Packaged Greenhouse assistance dialog accepts confirmed contact names.")
                page.close()
            process.wait(timeout=25)
            assert (directory / "NexaplyxAI/database/nexaplyx.sqlite3").is_file()
            print("Packaged desktop rendered, connected to its backend, and persisted a verified profile.")
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=15)


if __name__ == "__main__":
    main()
