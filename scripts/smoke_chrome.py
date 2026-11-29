"""Exercise the frozen host from an unpacked extension in isolated Windows Chromium."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
from secrets import token_urlsafe
import subprocess
import sys
import tempfile
import winreg

import httpx
from playwright.sync_api import sync_playwright


@contextmanager
def registration(root, host):
    base = root / "host.json"
    manifest = json.loads(Path("installer/chrome-native-host.json").read_text(encoding="utf-8"))
    manifest["path"] = str(host)
    base.write_text(json.dumps(manifest), encoding="utf-8")
    name = manifest["name"]
    directory = r"Software\Chromium\NativeMessagingHosts"
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, directory) as parent:
        try:
            with winreg.OpenKey(parent, name):
                raise RuntimeError("An existing Chromium registration must be preserved.")
        except FileNotFoundError:
            pass
        with winreg.CreateKey(parent, name) as key:
            winreg.SetValueEx(key, None, 0, winreg.REG_SZ, str(base))
        try:
            yield manifest["allowed_origins"][0]
        finally:
            winreg.DeleteKey(parent, name)


def main():
    host = Path(sys.argv[1]).resolve(strict=True)
    extension = Path("chrome-extension").resolve()
    token = token_urlsafe(32)
    with tempfile.TemporaryDirectory(prefix="nexaplyx-extension-") as temporary:
        root = Path(temporary)
        environment = {**os.environ, "NEXAPLYX_DATA": str(root / "data"),
                       "NEXAPLYX_API_TOKEN": token, "NEXAPLYX_ENABLE_CHROME": "1"}
        with registration(root, host) as origin:
            backend = subprocess.Popen([str(host)], text=True, stdout=subprocess.PIPE, env=environment)
            try:
                line = backend.stdout.readline().strip()
                assert line.startswith("NEXAPLYX_PORT="), "Backend did not start."
                endpoint = "http://127.0.0.1:" + line.partition("=")[2]
                with httpx.Client(base_url=endpoint, headers={"Authorization": "Bearer " + token}, trust_env=False) as api:
                    code = api.post("/api/chrome/pair").raise_for_status().json()["code"]
                    with sync_playwright() as playwright:
                        context = playwright.chromium.launch_persistent_context(
                            str(root / "browser"), channel="chromium", headless=True, env=environment,
                            args=[f"--disable-extensions-except={extension}", f"--load-extension={extension}"],
                        )
                        try:
                            page = context.new_page()
                            page.goto(origin + "workspace.html")
                            page.get_by_label("Desktop pairing code").fill(code)
                            page.get_by_role("button", name="Pair Chrome").click()
                            page.get_by_text("Connected to the local agent", exact=True).wait_for(timeout=30000)
                            page.get_by_text("Verify your profile in Settings", exact=False).wait_for()
                            replay = page.evaluate("""async () => {
                                const { session } = await chrome.storage.session.get('session')
                                const command = { id: crypto.randomUUID(), version: 1, action: 'dashboard', session }
                                const host = 'com.nexaplyx.agent'
                                const first = await chrome.runtime.sendNativeMessage(host, command)
                                const second = await chrome.runtime.sendNativeMessage(host, command)
                                return { issued: Boolean(first.data?.code), duplicate: second.status }
                            }""")
                            assert replay == {"issued": True, "duplicate": 409}
                            tracker = context.new_page()
                            origin_url = "https://nexaplyx-ai.vercel.app/"
                            tracker.route(origin_url, lambda route: route.fulfill(content_type="text/html", body="<title>Test tracker</title>"))
                            tracker.goto(origin_url)
                            job_url = "https://careers.example.org/jobs/42"
                            with context.expect_page() as draft:
                                result = tracker.evaluate("""async ({id, url}) => chrome.runtime.sendMessage(
                                    id, {action: 'open-job-draft', url})""",
                                    {"id": origin.split("/")[2], "url": job_url})
                            assert result == {"opened": True}
                            draft.value.wait_for_function("document.getElementById('url')?.value === 'https://careers.example.org/jobs/42'")
                            assert api.get("/api/jobs").raise_for_status().json() == []
                            draft.value.close()
                            tracker.close()
                            api.post("/api/chrome/revoke").raise_for_status()
                            page.get_by_text("Pair Chrome with the desktop app first.", exact=True).wait_for(timeout=20000)
                        finally:
                            context.close()
            finally:
                backend.terminate()
                backend.wait(timeout=15)
    print("Chromium paired with the frozen host, opened a hosted draft without queuing it, rejected a replay and honored revocation.")


if __name__ == "__main__":
    main()
