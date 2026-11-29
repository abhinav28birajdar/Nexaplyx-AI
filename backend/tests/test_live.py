"""Read-only live checks, disabled unless the caller opts in."""
import asyncio
import os

import pytest

from backend import browser, integrations, store


@pytest.mark.skipif(not os.getenv("NEXAPLYX_LIVE_POSTING_URL"), reason="No opt-in cross-portal URL")
def test_live_public_posting_read():
    url = browser.normalize(os.environ["NEXAPLYX_LIVE_POSTING_URL"])
    assert len(asyncio.run(browser.posting(url, None))) > 100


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
