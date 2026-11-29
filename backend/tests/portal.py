"""Local recruitment fixture. Start explicitly on 127.0.0.1 with synthetic data."""
from hashlib import scrypt
from hmac import compare_digest
from html import escape
from secrets import token_urlsafe
from uuid import uuid4

from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse

app = FastAPI()
receipts = {}
accounts = {}
sessions = {}
SCREENING = "What is your notice period?"


def screening_required(job_id):
    return job_id in {101, 102, 103}


def cover_letter_required(job_id):
    return job_id == 104


def digest(password, salt):
    return scrypt(password.encode(), salt=salt.encode(), n=16384, r=8, p=1)


def session_email(request):
    return sessions.get(request.cookies.get("nx_fixture_session"))


def sign_in(email, job_id):
    token = token_urlsafe(24)
    sessions[token] = email
    response = RedirectResponse(f"/jobs/{job_id}/apply", status_code=303)
    response.set_cookie("nx_fixture_session", token, httponly=True, samesite="strict")
    return response


def account_form(job_id, action, label):
    return f'<form method="post" action="/jobs/{job_id}/{action}"><label>Account email<input type="email" name="email" required></label><label>Account password<input type="password" name="password" required></label><button>{label}</button></form>'


@app.post("/jobs/{job_id}/login", response_class=HTMLResponse)
def login(job_id: int, email: str = Form(), password: str = Form()):
    email = email.strip().casefold()
    account = accounts.get(email)
    if not account:
        return HTMLResponse('<main><p data-testid="account-missing">Candidate account not found.</p></main>', status_code=404)
    if not compare_digest(account["hash"], digest(password, account["salt"])):
        return HTMLResponse("<main>Sign-in failed</main>", status_code=403)
    return sign_in(email, job_id)


@app.get("/jobs/{job_id}/register", response_class=HTMLResponse)
def registration_form(job_id: int):
    return "<main><h1>Create a fixture account</h1>" + account_form(job_id, "register", "Create account") + "</main>"


@app.post("/jobs/{job_id}/register", response_class=HTMLResponse)
def register(job_id: int, email: str = Form(), password: str = Form()):
    email = email.strip().casefold()
    if email in accounts:
        return HTMLResponse("<main>Account already exists</main>", status_code=409)
    salt = token_urlsafe(16)
    accounts[email] = {"hash": digest(password, salt), "salt": salt, "activation": token_urlsafe(24)}
    return sign_in(email, job_id)


@app.get("/jobs/{job_id}/activate")
def activate(job_id: int, request: Request, code: str):
    account = accounts.get(session_email(request))
    if not account or not account["activation"] or not compare_digest(account["activation"], code):
        return HTMLResponse("<main>Activation rejected</main>", status_code=403)
    account["activation"] = None
    return RedirectResponse(f"/jobs/{job_id}/apply", status_code=303)


def activated_email(request):
    email = session_email(request)
    return email if email and not accounts[email]["activation"] else None



@app.get("/jobs/{job_id}", response_class=HTMLResponse)
def posting(job_id: int):
    screening = f'<p data-testid="screening-question">{SCREENING}</p>' if screening_required(job_id) else ""
    return f"""<main><h1>Software Engineer</h1><p>Nexaplyx Test Recruitment</p>
    <p>Remote. Build accessible interfaces and maintain Python services.</p>
    {screening}<a href="/jobs/{job_id}/apply">Apply</a></main>"""


@app.get("/jobs/{job_id}/apply", response_class=HTMLResponse)
def apply(job_id: int, request: Request):
    email = session_email(request)
    if not email:
        return "<main><h1>Sign in to apply</h1>" + account_form(job_id, "login", "Sign in") + "</main>"
    activation = accounts[email]["activation"]
    if activation:
        return f'<main><h1>Fixture outbox</h1><a href="/jobs/{job_id}/activate?code={activation}">Activate candidate account</a></main>'
    screening = f'<label>{SCREENING}<input name="notice" required maxlength="200"></label>' if screening_required(job_id) else ""
    return f"""<main><h1>Candidate details</h1><form method="post" action="/jobs/{job_id}/review">
    <label>Full name<input name="name" required></label>
    {screening}
    <p>Signed in as {escape(email)}</p>
    <button>Continue</button></form></main>"""


@app.post("/jobs/{job_id}/review", response_class=HTMLResponse)
def review(job_id: int, request: Request, name: str = Form(), notice: str = Form(default="")):
    email = activated_email(request)
    if not email:
        return HTMLResponse("<main>Activate your candidate account first.</main>", status_code=403)
    if screening_required(job_id) and not 1 <= len(notice.strip()) <= 200:
        return HTMLResponse("<main>Enter a valid notice period.</main>", status_code=422)
    cover_letter = ('<label>Cover letter PDF<input name="cover_letter" type="file" accept=".pdf" required></label>'
                    if cover_letter_required(job_id) else "")
    return f"""<main><h1>Review your application</h1><p>{escape(name)}</p><p>{escape(notice)}</p>
    <form method="post" enctype="multipart/form-data" action="/jobs/{job_id}/submit">
    <label>Resume PDF<input name="resume" type="file" accept=".pdf" required></label>
    {cover_letter}
    <button>Submit application</button></form></main>"""


@app.post("/jobs/{job_id}/submit", response_class=HTMLResponse)
async def submit(job_id: int, request: Request, resume: UploadFile, cover_letter: UploadFile | None = File(default=None)):
    email = activated_email(request)
    if not email:
        return HTMLResponse("<main>Activate your candidate account first.</main>", status_code=403)
    if await resume.read(5) != b"%PDF-":
        return HTMLResponse("<main>Invalid PDF</main>", status_code=422)
    if cover_letter_required(job_id) and (cover_letter is None or await cover_letter.read(5) != b"%PDF-"):
        return HTMLResponse("<main>A cover letter PDF is required</main>", status_code=422)
    key = (job_id, email.casefold())
    if key in receipts:
        return HTMLResponse("<main>Application already received</main>", status_code=409)
    reference = "NX-" + uuid4().hex[:12]
    receipts[key] = reference
    return f'<main><h1>Application received</h1><p data-testid="confirmation-reference">{reference}</p></main>'
