import asyncio
import base64
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from uuid import uuid4

import httpx
import pytest
from playwright.sync_api import sync_playwright
from lxml import html

from backend import browser, chrome_bridge, public_portal
from backend.tests.test_workflow import api, configure, wait_for


JOB = "https://careers.example.org/jobs/42"
DESCRIPTION = ("Software Engineer. Job description. Build accessible interfaces and Python services. "
               "Responsibilities include testing and maintaining application services and technical documentation.")


@pytest.fixture
def employer(monkeypatch):
    records = []
    config = {"extra": "", "receipt": "Application received. Application reference: EMP-4242"}

    class Employer(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def reply(self, content, code=200):
            self.send_response(code)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(content.encode())

        def do_GET(self):
            if self.path == "/robots.txt":
                return self.reply("User-agent: *\nAllow: /\n")
            if self.path != "/jobs/42":
                return self.reply("", 404)
            self.reply(f"""<main><h1>Software Engineer</h1><p>{DESCRIPTION}</p>
              <form action="/applications" method="post" enctype="multipart/form-data">
              <label>Full name<input name="name" required></label>
              <label>Email address<input type="email" name="email" required></label>
              <label>Resume PDF<input type="file" name="resume" required></label>{config["extra"]}
              <button type="submit">Submit application</button></form></main>""")

        def do_POST(self):
            assert self.path == "/applications"
            records.append(self.rfile.read(int(self.headers["Content-Length"])))
            if config.get("disconnect"):
                self.close_connection = True
                return
            self.reply("<main>" + config["receipt"] + "</main>")

    with ThreadingHTTPServer(("127.0.0.1", 0), Employer) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        def local_exchange(url, method="GET", body=None, content_type=None):
            assert url.startswith("https://careers.example.org/")
            target = url.split("#")[0].replace("https://careers.example.org", f"http://127.0.0.1:{server.server_port}", 1)
            with httpx.Client(trust_env=False) as client:
                result = client.request(method, target, content=body,
                                        headers={"Content-Type": content_type} if content_type else {})
                return result.status_code, result.headers, result.content
        monkeypatch.setattr(public_portal, "exchange", local_exchange)
        try:
            yield records, config
        finally:
            server.shutdown()
            thread.join(5)


@pytest.mark.parametrize("automatic", [True, False])
def test_native_employer_application(api, monkeypatch, employer, automatic):
    configure(api, monkeypatch)
    records, _ = employer
    job = api.post("/api/jobs", json={"urls": [JOB], "auto_submit": automatic}).raise_for_status().json()["id"]
    if not automatic:
        wait_for(api, job, "review")
        assert not records
        api.post(f"/api/jobs/{job}/submit").raise_for_status()
    assert wait_for(api, job, "applied")["confirmation"] == "EMP-4242"
    assert len(records) == 1
    assert b"test@example.test" in records[0] and b"Test Candidate" in records[0] and b"%PDF-" in records[0]
    assert api.post(f"/api/jobs/{job}/submit").status_code == 409


@pytest.mark.parametrize(("extra", "confirmation", "state", "sent"), [
    ("<label>Work authorization<select required><option>Choose</option></select></label>", "", "manual", 0),
    ('<script src="/form-validation.js"></script>', "", "manual", 0),
    ("", "Thank you", "uncertain", 1),
    ("", "No application received. Application reference: EMP-4242", "uncertain", 1),
    ('<label>Cover letter<input type="file" name="letter" accept=".docx"></label>', "", "manual", 0),
])
def test_intervention_and_uncertainty(api, monkeypatch, employer, extra, confirmation, state, sent):
    configure(api, monkeypatch)
    records, config = employer
    config.update(extra=extra, receipt=confirmation)
    job = api.post("/api/jobs", json={"urls": [JOB], "auto_submit": True}).raise_for_status().json()["id"]
    assert wait_for(api, job, state)["confirmation"] is None
    assert len(records) == sent
    assert api.post(f"/api/jobs/{job}/submit").status_code == 409


def test_credential_and_local_urls_rejected():
    for url in ("https://user@careers.example.org/jobs/42", "https://127.0.0.1/jobs", "https://dev.local/jobs",
                "https://careers.example.org:8443/jobs", "file:///tmp/job"):
        with pytest.raises(browser.WorkflowError):
            browser.normalize(url)


def test_lost_response_and_alias_cannot_repeat_submission(api, monkeypatch, employer):
    configure(api, monkeypatch)
    records, config = employer
    config["disconnect"] = True
    request = {"urls": [JOB], "auto_submit": True}
    first = api.post("/api/jobs", json=request).raise_for_status().json()["id"]
    wait_for(api, first, "uncertain")
    second = api.post("/api/jobs", json={**request, "urls": [JOB + "#apply"]}).raise_for_status().json()["id"]
    assert "already has a submission attempt" in wait_for(api, second, "manual")["error"]
    assert len(records) == 1


def test_direct_application_identifies_role_without_inventing_requirements():
    tree = html.fromstring('<main><h1>Apply for Software Engineer</h1><form><input type="email" '
                           'value="private@example.org"></form></main>', base_url=JOB)
    posting = public_portal.posting_text(tree)
    assert "Software Engineer" in posting and "no job requirements" in posting and "private@" not in posting


def test_paired_chrome_scopes_contacts_and_document_to_job(api, monkeypatch, employer):
    original = configure(api, monkeypatch)
    job = api.post("/api/jobs", json={"urls": [JOB]}).raise_for_status().json()["id"]
    wait_for(api, job, "review")
    api.put("/api/profile", json={**original, "name": "Changed Candidate"}).raise_for_status()
    session = chrome_bridge.pair(chrome_bridge.pairing_code())
    def send(action, url):
        return api.post("/api/chrome/message", headers={"X-Nexaplyx-Native": chrome_bridge.host_key}, json={
            "version": 1, "id": str(uuid4()), "action": action, "job_id": job, "session": session, "url": url})
    assert send("form-contact", JOB + "/apply").raise_for_status().json() == {
        "name": "Test Candidate", "email": "test@example.test"}
    assert send("form-resume", JOB.replace("42", "43")).status_code == 409
    resume = send("form-resume", JOB).raise_for_status().json()
    assert base64.b64decode(resume["pdf"]).startswith(b"%PDF-")
    assert resume["name"] == f"resume-{job}.pdf"
    chrome_bridge.sessions.pop(session, None)


def test_active_browser_form_fields_and_upload():
    source = Path("chrome-extension/form-fields.js").read_text(encoding="utf-8").replace("export function", "function", 1)
    with sync_playwright() as playwright, playwright.chromium.launch() as chromium:
        page = chromium.new_page()
        page.route(JOB, lambda route: route.fulfill(content_type="text/html", body="""
          <form><label>Full name<input id="name"></label><label>Email address<input type="email" value="saved@example.test"></label>
          <label>Resume<input type="file" name="resume" accept=".pdf"></label><button>Submit application</button></form>"""))
        page.goto(JOB)
        page.add_script_tag(content=source)
        contact = {"name": "Synthetic Name", "email": "synthetic@example.test"}
        apply = "args => fillApplicationFields(...args)"
        assert page.evaluate(apply, [JOB, "form-contact", contact]) == 1
        assert page.locator("#name").input_value() == contact["name"]
        assert page.get_by_label("Email address").input_value() == "saved@example.test"
        document = {"name": "resume-1.pdf", "pdf": base64.b64encode(b"%PDF-test").decode()}
        assert page.evaluate(apply, [JOB, "form-resume", document]) == 1
        assert page.get_by_label("Resume").evaluate("el => el.files[0].name") == "resume-1.pdf"
        assert page.evaluate(apply, [JOB, "form-resume", document]) == 0
        assert page.evaluate(apply, [JOB + "3", "form-contact", contact]) == 0


@pytest.mark.parametrize("provider", ["Lever", "Ashby", "SmartRecruiters"])
def test_public_posting_api_routing(monkeypatch, provider):
    key = "794dc102-a777-4888-b83b-362db3d806ed"
    if provider == "Lever":
        url = f"https://jobs.lever.co/example/{key}"
        payload = {"id": key, "text": "Engineer", "hostedUrl": url, "descriptionPlain": "Build software."}
        entry = url + "/apply?utm_source=test"
        endpoint = f"https://api.lever.co/v0/postings/example/{key}?mode=json"
    elif provider == "Ashby":
        url = f"https://jobs.ashbyhq.com/example/{key}"
        payload = {"jobs": [{"isListed": True, "title": "Engineer", "descriptionPlain": "Build software.", "jobUrl": url}]}
        entry, endpoint = url + "/application", "https://api.ashbyhq.com/posting-api/job-board/example"
    else:
        entry = url = "https://jobs.smartrecruiters.com/Example/1234567-engineer"
        payload = {"id": "1234567", "name": "Engineer", "jobAd": {"sections": {"jobDescription": {"text": "<p>Build software.</p>"}}}}
        endpoint = "https://api.smartrecruiters.com/v1/companies/Example/postings/1234567"
    def exchange(actual, **options):
        assert actual == endpoint and options["limit"] > 0
        return 200, {"Content-Type": "application/json"}, json.dumps(payload).encode()
    monkeypatch.setattr(public_portal, "exchange", exchange)
    assert browser.normalize(entry) == url
    assert "Build software." in asyncio.run(browser.posting(browser.normalize(entry), None))
