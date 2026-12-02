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

from backend import browser, chrome_bridge, integrations, public_portal, remote_worker, store
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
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
            self.reply(f"""<main><h1>Software Engineer</h1><p>{DESCRIPTION}</p><h2>Application</h2>
              <form action="{"/draft" if config.get("steps") else "/applications"}" method="post" enctype="multipart/form-data">
              <label>Full name<input name="name" required></label>
              <label>Email address<input type="email" name="email" required></label>
              <label>Resume PDF<input type="file" name="resume" required></label>{config["extra"]}
              <button type="submit">{"Next step" if config.get("steps") else "Submit application"}</button></form></main>""")

        def do_POST(self):
            if self.path == "/draft" and config.get("steps"):
                config.setdefault("drafts", []).append(self.rfile.read(int(self.headers["Content-Length"])))
                return self.reply("""<main><h1>Application step 2 of 2</h1><form method="post" action="/applications">
                    <input type="hidden" name="draft_id" value="draft-42">
                    <label>Current employer<input name="company" required></label>
                    <label>Notice period in days<input type="number" name="notice" min="0" required></label>
                    <button>Submit application</button></form></main>""")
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
    ('<fieldset><legend>Which schedule suits you?</legend><label><input type="radio" name="shift" value="1">'
     'Morning</label><label><input type="radio" name="shift" value="1">Evening</label></fieldset>', "", "manual", 0),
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


def test_multistep_with_real_documents_no_model_and_question_resume(api, monkeypatch, employer):
    records, config = employer
    config["steps"] = True
    candidate = {"name":"Test Candidate", "email":"test@example.test", "facts":["Build Python services."],
                 "verified":True, "application_fields":{"current_company":"Example Corp"}}
    api.put("/api/profile", json=candidate).raise_for_status()
    job = api.post("/api/jobs", json={"urls":[JOB], "analysis_mode":"local", "auto_submit":True}).raise_for_status().json()["id"]
    pending = wait_for(api, job, "needs_answer")
    assert pending["screening"]["question"] == "notice period in days"
    assert len(config["drafts"]) == 1 and b"%PDF-" in config["drafts"][0] and not records
    assert api.post(f"/api/jobs/{job}/answer", json={"answer":"14","question":"a different question"}).status_code == 409
    assert api.post(f"/api/jobs/{job}/answer", json={"answer":"-2","question":"notice period in days"}).status_code == 409
    assert api.get(f"/api/jobs/{job}").json()["state"] == "needs_answer"
    api.post(f"/api/jobs/{job}/answer", json={"answer":"14","question":"notice period in days","reusable":True}).raise_for_status()
    result = wait_for(api, job, "applied")
    assert result["confirmation"] == "EMP-4242" and result["analysis_mode"] == "local"
    assert len(config["drafts"]) == len(records) == 1
    assert b"notice=14" in records[0] and b"company=Example+Corp" in records[0]


def test_employer_choices_and_written_response(api, employer):
    records, config = employer
    config["extra"] = """<label>Which work arrangement do you prefer?
      <select name="work" required><option value="">Select</option><option value="h">Hybrid</option>
      <option value="r">Remote</option></select></label><fieldset><legend>Which schedule suits you?</legend>
      <label><input type="radio" name="schedule" value="am" required>Morning</label>
      <label><input type="radio" name="schedule" value="pm">Evening</label></fieldset>
      <label>Describe a project you worked on.<textarea name="project" required></textarea></label>"""
    api.put("/api/profile", json={"name":"QA Candidate", "email":"qa@example.test", "facts":["Project QA"],
                                 "verified":True}).raise_for_status()
    job = api.post("/api/jobs", json={"urls":[JOB], "analysis_mode":"local","task_mode":"autonomous"}).raise_for_status().json()["id"]
    responses = [
        ("Which work arrangement do you prefer?", ["Hybrid","Remote"], "Remote"),
        ("Which schedule suits you?", ["Morning","Evening"], "Morning"),
        ("Describe a project you worked on.", [], "I wrote and tested a Python service.\nI documented the release."),
    ]
    for question, choices, answer in responses:
        screening = wait_for(api, job, "needs_answer")["screening"]
        assert screening["question"] == question and screening["choices"] == choices and not records
        if choices:
            assert api.post(f"/api/jobs/{job}/answer", json={"question":question,"answer":"Other"}).status_code == 409
        assert api.post(f"/api/jobs/{job}/answer", json={"question":question,"prompt_id":"0"*32,"answer":answer}).status_code == 409
        api.post(f"/api/jobs/{job}/answer", json={"question":question,"prompt_id":screening["prompt_id"],"answer":answer}).raise_for_status()
    assert wait_for(api, job, "applied")["confirmation"] == "EMP-4242"
    assert len(records) == 1
    assert b'name="work"\r\n\r\nr' in records[0] and b'name="schedule"\r\n\r\nam' in records[0]
    assert b'I documented the release.' in records[0]


def test_direct_application_identifies_role_without_inventing_requirements():
    tree = html.fromstring('<main><h1>Apply for Software Engineer</h1><form><input type="email" '
                           'value="private@example.org"></form></main>', base_url=JOB)
    posting = public_portal.posting_text(tree)
    assert "Software Engineer" in posting and "no job requirements" in posting and "private@" not in posting


@pytest.mark.parametrize(("mode","state"), [("research","researched"), ("resume","prepared")])
def test_prepare_then_review_without_sending(api, employer, mode, state):
    candidate = {"name":"QA Candidate", "email":"qa@example.test", "facts":["Build services"], "verified":True}
    if mode == "resume":
        api.put("/api/profile", json=candidate).raise_for_status()
    job = api.post("/api/jobs", json={"urls":[JOB], "task_mode":mode, "analysis_mode":"local"}).raise_for_status().json()["id"]
    result = wait_for(api, job, state)
    assert bool(result["document"]) == (mode == "resume")
    if mode == "research":
        assert result["profile_id"] is None
        api.put("/api/profile", json=candidate).raise_for_status()
    api.post(f"/api/jobs/{job}/prepare-review").raise_for_status()
    assert wait_for(api, job, "review")["auto_submit"] == 0
    assert not employer[0]


def test_remote_worker_pair_receive_deduplicate_and_review(api, monkeypatch, employer):
    candidate = {"name":"QA Worker", "email":"qa@example.test", "facts":["Build services"], "verified":True}
    api.put("/api/profile", json=candidate).raise_for_status()
    device, task = str(uuid4()), str(uuid4())
    key = AESGCM.generate_key(bit_length=256)
    config = {"v":1, "url":"https://" + "a"*20 + ".supabase.co", "key":"sb_publishable_" + "a"*24,
              "device":device, "secret":"a"*64, "aes":base64.b64encode(key).decode()}
    code = base64.b64encode(json.dumps(config).encode()).decode()
    iv = bytes(range(12))
    payload = json.dumps({"url":JOB, "analysis_mode":"local"}).encode()
    encrypted = AESGCM(key).encrypt(iv, payload, f"NXR1/{device}/{task}".encode())
    command = {"task_id":task, "envelope":base64.b64encode(iv+encrypted).decode()}
    reports = []
    async def exchange(credentials, task_id=None, state=None):
        assert credentials["secret"] == config["secret"]
        if task_id:
            reports.append((task_id,state))
            return []
        return [command]
    monkeypatch.setattr(remote_worker, "rpc", exchange)
    monkeypatch.setattr(integrations, "remove_secret", lambda name: None)
    api.post("/api/remote/device", json={"code":code}).raise_for_status()
    saved = json.loads(integrations.secret("remote-worker"))
    api.portal.call(remote_worker.cycle, saved)
    jobs = api.get("/api/jobs").json()
    assert len(jobs) == 1
    assert wait_for(api, jobs[0]["id"], "review")["auto_submit"] == 0
    api.portal.call(remote_worker.cycle, saved)
    assert (task, "review") in reports and len(api.get("/api/jobs").json()) == 1 and not employer[0]
    api.delete("/api/remote/device").raise_for_status()
    assert not store.setting("remote_device")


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
    assert send("form-profile", JOB + "/apply/my-experience").raise_for_status().json() == {}
    assert send("form-profile", JOB.replace("42", "43") + "/apply/my-experience").status_code == 409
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
        page.set_content('<main><h1>My Experience</h1><span id="employer">Current company</span>'
                         '<input aria-labelledby="employer"><button>Save and Continue</button></main>')
        assert page.evaluate(apply, [JOB, "form-profile", {"current_company":"Example Company"}]) == 1
        assert page.get_by_label("Current company").input_value() == "Example Company"
        page.set_content('<main><h1>Newsletter</h1><label>Email<input type="email"></label><button>Next</button></main>')
        assert page.evaluate(apply, [JOB, "form-contact", contact]) == 0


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
