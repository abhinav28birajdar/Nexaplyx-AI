import os
import re
from hashlib import sha256
from secrets import token_urlsafe
from html.parser import HTMLParser
from urllib.parse import urlsplit

import httpx
from playwright.async_api import async_playwright

from backend import integrations, posting_apis, public_portal, store


class WorkflowError(Exception):
    pass


GREENHOUSE = {"boards.greenhouse.io", "job-boards.greenhouse.io"}
configured_fixture = os.environ.get("NEXAPLYX_TEST_PORTAL", "")
DEMO_URL = configured_fixture if re.fullmatch(r"http://127\.0\.0\.1:[1-9][0-9]{0,4}", configured_fixture) else ""


def attachment(name):
    path = (store.ROOT / name).resolve()
    root = store.ROOT.resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise WorkflowError("This document is unavailable.")
    return path


def normalize(raw):
    if DEMO_URL and re.fullmatch(re.escape(DEMO_URL) + r"/jobs/[1-9][0-9]{0,5}", raw):
        return raw
    try:
        url = urlsplit(raw)
        if url.hostname not in GREENHOUSE:
            try:
                public = public_portal.public_url(raw)
                target = posting_apis.identify(public)
                return target[3] if target else public
            except public_portal.PortalError as error:
                raise WorkflowError(str(error)) from None
        if url.scheme != "https" or url.netloc not in GREENHOUSE:
            raise ValueError()
        board, job_id = re.fullmatch(r"/([a-zA-Z0-9_-]+)/jobs/([0-9]{1,18})/?", url.path).groups()
    except (ValueError, AttributeError):
        raise WorkflowError("Use a hosted Greenhouse job link in the form https://job-boards.greenhouse.io/company/jobs/123.") from None
    return f"https://job-boards.greenhouse.io/{board}/jobs/{job_id}"


def demo(url):
    return bool(DEMO_URL and url.startswith(DEMO_URL + "/jobs/"))


class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.items = []

    def handle_data(self, value):
        self.items.append(value)


async def greenhouse(url):
    board, _, job_id = urlsplit(url).path.strip("/").split("/")
    try:
        async with httpx.AsyncClient(timeout=20, trust_env=False) as client:
            endpoint = f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs/{job_id}"
            async with client.stream("GET", endpoint) as response:
                response.raise_for_status()
                body = bytearray()
                async for chunk in response.aiter_bytes():
                    body.extend(chunk)
                    if len(body) > 2_000_000:
                        raise ValueError()
        import json
        job = json.loads(body)
        parser = Text()
        from html import unescape
        parser.feed(unescape(job["content"]))
        return "\n".join([job["title"], job["location"]["name"], *parser.items])[:30000]
    except (httpx.HTTPError, ValueError, KeyError, TypeError):
        raise WorkflowError("Could not read this Greenhouse posting. It may have expired or be unavailable.") from None


async def open_demo(playwright, url):
    browser = await playwright.chromium.launch(headless=True)
    try:
        context = await browser.new_context(service_workers="block", accept_downloads=False)

        async def route_request(route):
            target = urlsplit(route.request.url)
            origin = urlsplit(DEMO_URL)
            if (target.scheme, target.netloc) != (origin.scheme, origin.netloc):
                await route.abort()
            else:
                await route.continue_()

        await context.route("**/*", route_request)
        page = await context.new_page()
        page.set_default_timeout(7000)
        await page.goto(url, wait_until="domcontentloaded")
        if not page.url.startswith(DEMO_URL + "/jobs/"):
            raise WorkflowError("The recruitment fixture navigated unexpectedly.")
        return browser, page
    except BaseException:
        await browser.close()
        raise


async def posting(url, frame):
    if not demo(url):
        if urlsplit(url).hostname in GREENHOUSE:
            return await greenhouse(url)
        target = posting_apis.identify(url)
        if target:
            return await posting_apis.posting(url, target)
        return await public_portal.posting(url)
    async with async_playwright() as playwright:
        browser, page = await open_demo(playwright, url)
        try:
            await frame(page)
            question = page.get_by_test_id("screening-question")
            label = await question.inner_text() if await question.count() else None
            if label is not None and not 1 <= len(label.strip()) <= 200:
                raise WorkflowError("The fixture disclosed an invalid screening question.")
            return (await page.locator("main").inner_text())[:30000], label.strip() if label else None
        finally:
            await browser.close()


async def authenticate_fixture(page, job_url, email):
    # Keyring isolates fixture credentials by portal origin and candidate address.
    identifier = sha256(f"{DEMO_URL}\n{email.strip().casefold()}".encode()).hexdigest()
    key = "fixture-account:" + identifier
    password = integrations.secret(key)
    if not password:
        password = token_urlsafe(32)
        integrations.save_secret(key, password)
    await page.get_by_label("Account email").fill(email)
    await page.get_by_label("Account password").fill(password)
    await page.get_by_role("button", name="Sign in", exact=True).click()
    if await page.get_by_test_id("account-missing").count():
        await page.goto(job_url + "/register", wait_until="domcontentloaded")
        await page.get_by_label("Account email").fill(email)
        await page.get_by_label("Account password").fill(password)
        await page.get_by_role("button", name="Create account", exact=True).click()
    activation = page.get_by_role("link", name="Activate candidate account", exact=True)
    if await activation.count():
        link = await activation.get_attribute("href")
        expected = urlsplit(job_url).path + "/activate"
        if not link or not re.fullmatch(re.escape(expected) + r"\?code=[A-Za-z0-9_-]+", link):
            raise WorkflowError("The fixture provided an invalid activation link.")
        await activation.click()
    await page.get_by_role("heading", name="Candidate details", exact=True).wait_for()


async def submit_demo(job, profile, frame):
    async with async_playwright() as playwright:
        browser, page = await open_demo(playwright, job["url"])
        try:
            await page.get_by_role("link", name="Apply").click()
            await authenticate_fixture(page, job["url"], profile["email"])
            await page.get_by_label("Full name").fill(profile["name"])
            screening = job["screening"]
            if screening:
                await page.get_by_label(screening["question"], exact=True).fill(screening["answer"])
            await page.get_by_role("button", name="Continue").click()
            await page.get_by_label("Resume PDF").set_input_files(attachment(job["document"]))
            cover_letter = page.get_by_label("Cover letter PDF", exact=True)
            if await cover_letter.count():
                if not job["cover_letter"]:
                    raise WorkflowError("The portal requires a cover letter PDF, and this preparation has no cover letter.")
                await cover_letter.set_input_files(attachment(job["cover_letter"]))
            await frame(page)
            await page.get_by_role("button", name="Submit application").click()
            reference = await page.get_by_test_id("confirmation-reference").inner_text()
            if not re.fullmatch(r"NX-[0-9a-f]{12}", reference):
                raise WorkflowError("The portal did not return a recognized confirmation.")
            evidence = store.ROOT / "evidence" / f"job-{job['id']}.png"
            await page.screenshot(path=evidence, timeout=5000)
            await frame(page)
            return reference, str(evidence.relative_to(store.ROOT))
        finally:
            await browser.close()
