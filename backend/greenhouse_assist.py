"""Hosted Greenhouse adapter. Prepare confirmed fields and leave the page with the user."""
import asyncio
import re
from urllib.parse import urlsplit

from playwright.async_api import Error, async_playwright

from backend.browser import WorkflowError, normalize

FIELDS = (("First Name", "first_name"), ("Last Name", "last_name"), ("Email", "email"))


def expected_posting(current_url, job_url):
    try:
        return normalize(current_url) == job_url and urlsplit(current_url).netloc == "job-boards.greenhouse.io"
    except WorkflowError:
        return False


async def fill_contact(page, job_url, contact):
    if not expected_posting(page.url, job_url):
        raise WorkflowError("The browser left the selected Greenhouse posting. No additional fields were filled.")
    replacements = []
    for name, key in FIELDS:
        field = page.get_by_role("textbox", name=re.compile(rf"^{name}\s*\*?$", re.IGNORECASE))
        if await field.count() != 1 or not await field.is_visible() or not await field.is_editable():
            raise WorkflowError("The visible Greenhouse form does not match the supported contact fields.")
        value = await field.input_value()
        if value and value != contact[key]:
            raise WorkflowError("The form already contains different contact details. Review them in your browser.")
        replacements.append((field, contact[key]))
    for field, value in replacements:
        if not expected_posting(page.url, job_url):
            raise WorkflowError("The browser left the selected Greenhouse posting during preparation.")
        await field.fill(value)
        if await field.input_value() != value:
            raise WorkflowError("Greenhouse did not retain a contact field. Review it in your browser.")


async def attach_generated_resume(page, job_url, resume_path):
    if not expected_posting(page.url, job_url):
        raise WorkflowError("The browser left the selected posting before attaching the resume.")
    field = page.locator('input[type="file"]:is([id="resume"], [name="resume"])')
    if await field.count() != 1 or not await field.is_enabled():
        raise WorkflowError("Could not identify a unique resume field. Attach your PDF in Edge.")
    if await field.evaluate("(input) => input.files.length") != 0:
        raise WorkflowError("The resume field already has a file. Review it in Edge.")
    await field.set_input_files(resume_path)
    retained = await field.evaluate("(input) => input.files[0]?.name")
    if retained != resume_path.name:
        raise WorkflowError("Edge could not verify the attached PDF. Check the resume field.")

async def assist(job_url, contact, report, resume_path=None):
    async with async_playwright() as playwright:
        try:
            browser = await playwright.chromium.launch(channel="msedge", headless=False, chromium_sandbox=True)
        except Error:
            raise WorkflowError("Microsoft Edge could not open for assisted filling. Use Open Greenhouse posting to continue.") from None
        try:
            context = await browser.new_context(service_workers="block", accept_downloads=False)
            page = await context.new_page()
            page.set_default_timeout(8000)

            async def protect_preparation(route):
                request = route.request
                if request.method not in {"GET", "HEAD"} or (
                    request.is_navigation_request() and not expected_posting(request.url, job_url)
                ):
                    await route.abort()
                else:
                    await route.continue_()

            preparing = True

            async def block_socket(socket):
                if preparing:
                    await socket.close()
                else:
                    socket.connect_to_server()

            await context.route("**/*", protect_preparation)
            await context.route_web_socket("**/*", block_socket)
            try:
                await page.goto(job_url, wait_until="domcontentloaded")
                form = page.get_by_role("textbox", name=re.compile(r"^First Name\s*\*?$", re.IGNORECASE))
                if not await form.count():
                    apply = page.get_by_role("button", name="Apply", exact=True)
                    if await apply.count() == 1:
                        await apply.click()
                await form.wait_for()
                await fill_contact(page, job_url, contact)
                if resume_path:
                    await attach_generated_resume(page, job_url, resume_path)
            except (Error, WorkflowError) as error:
                message = str(error) if isinstance(error, WorkflowError) else "Contact filling could not complete. Review the fields in Edge."
                report(message, True)
            else:
                if resume_path:
                    report("Contact fields filled and the PDF selected in Edge. Review the attachment, complete screening, and submit in Edge.", False)
                else:
                    report("Contact fields filled in Edge. Attach your resume, complete screening, and submit in Edge.", False)
            finally:
                preparing = False
                await context.unroute("**/*", protect_preparation)
            # Keep Edge and its isolated context alive for the user's handoff.
            if not page.is_closed() and browser.is_connected():
                closed = asyncio.Event()
                page.once("close", lambda *_: closed.set())
                browser.once("disconnected", lambda *_: closed.set())
                if not page.is_closed() and browser.is_connected():
                    await closed.wait()
        finally:
            await browser.close()
