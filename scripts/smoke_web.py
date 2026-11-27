"""Run the built companion UI in Chrome and verify that it writes to the desktop API."""
import os
from pathlib import Path
from secrets import token_urlsafe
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
                    finally:
                        browser.close()
        finally:
            process.terminate()
            process.wait(timeout=15)
    print("Chrome paired and saved a synthetic profile that the desktop API could read.")


if __name__ == "__main__":
    main()
