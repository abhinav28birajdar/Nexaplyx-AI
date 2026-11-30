"""Read-only live checks, disabled unless the caller opts in."""
import asyncio
import os

import pytest

from backend import browser, integrations, store
from backend.tests.test_workflow import api, wait_for


@pytest.mark.skipif(not os.getenv("NEXAPLYX_LIVE_POSTING_URL"), reason="No opt-in cross-portal URL")
def test_live_public_posting_read():
    url = browser.normalize(os.environ["NEXAPLYX_LIVE_POSTING_URL"])
    assert len(asyncio.run(browser.posting(url, None))) > 100


@pytest.mark.skipif(not os.getenv("NEXAPLYX_LIVE_POSTING_URL"), reason="No opt-in cross-portal URL")
def test_live_public_posting_prepares_documents(api):
    api.put("/api/profile", json={"name":"Nexaplyx QA", "email":"example@example.test",
        "verified":True, "facts":["Developed software and tested Python services."]}).raise_for_status()
    job = api.post("/api/jobs", json={"urls":[os.environ["NEXAPLYX_LIVE_POSTING_URL"]],
        "task_mode":"resume", "analysis_mode":"local"}).raise_for_status().json()["id"]
    result = wait_for(api, job, "prepared")
    assert result["analysis"]["title"] and not result["confirmation"]
    assert (store.ROOT / result["document"]).read_bytes().startswith(b"%PDF-")
    assert (store.ROOT / result["cover_letter"]).read_bytes().startswith(b"%PDF-")


@pytest.mark.skipif(not os.getenv("NEXAPLYX_LIVE_GREENHOUSE_URL"), reason="No opt-in public job URL")
def test_live_greenhouse_read():
    url = browser.normalize(os.environ["NEXAPLYX_LIVE_GREENHOUSE_URL"])
    assert len(asyncio.run(browser.greenhouse(url))) > 100


@pytest.mark.skipif(os.getenv("NEXAPLYX_LIVE_GEMINI") != "1", reason="Gemini live requests require opt-in")
def test_live_gemini():
    assert store.setting("gemini_model") in asyncio.run(integrations.models())
    analysis = asyncio.run(integrations.analyze(
        "Example Company is recruiting a Python developer. Work is remote.", ["Maintained Python services"]))
    assert analysis.title


@pytest.mark.skipif(os.getenv("NEXAPLYX_LIVE_GMAIL") != "1", reason="Reading live Gmail requires opt-in")
def test_live_gmail():
    assert "@" in integrations.gmail_messages()["email"]
