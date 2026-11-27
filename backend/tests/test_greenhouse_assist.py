import pytest
from playwright.sync_api import sync_playwright

from backend import greenhouse_assist


def test_managed_greenhouse_contact_is_scoped_and_never_submits(tmp_path):
    import asyncio

    from playwright.async_api import async_playwright

    async def run():
        url = "https://job-boards.greenhouse.io/example/jobs/42"
        requests = []
        async with async_playwright() as playwright:
            browser = await playwright.chromium.launch()
            try:
                page = await browser.new_page()
                async def route(request):
                    requests.append(request.request.method)
                    await request.fulfill(body="""
                      <form method="post">
                        <label>First Name*<input required></label>
                        <label>Last Name*<input required></label>
                        <label>Email*<input type="email" required></label>
                        <label>Screening question<input></label>
                        <input type="file" id="resume" hidden>
                        <input type="file" id="cover_letter" hidden>
                        <button>Submit application</button>
                      </form>""", content_type="text/html")
                await page.route("**/*", route)
                await page.goto(url)
                contact = {"first_name": "Synthetic", "last_name": "Candidate", "email": "candidate@example.test"}
                await greenhouse_assist.fill_contact(page, url, contact)
                assert await page.get_by_label("First Name*").input_value() == "Synthetic"
                assert await page.get_by_label("Last Name*").input_value() == "Candidate"
                assert await page.get_by_label("Email*").input_value() == contact["email"]
                assert not await page.get_by_label("Screening question").input_value()
                resume = tmp_path / "generated-resume.pdf"
                resume.write_bytes(b"%PDF-1.7\nSynthetic test file")
                await greenhouse_assist.attach_generated_resume(page, url, resume)
                assert await page.locator("#resume").evaluate("(el) => el.files[0].name") == resume.name
                assert await page.locator("#cover_letter").evaluate("(el) => el.files.length") == 0
                assert requests == ["GET"]
                with pytest.raises(greenhouse_assist.WorkflowError, match="already has a file"):
                    await greenhouse_assist.attach_generated_resume(page, url, resume)
                with pytest.raises(greenhouse_assist.WorkflowError, match="different contact"):
                    await greenhouse_assist.fill_contact(page, url, {**contact, "last_name": "Replacement"})
                await page.goto("https://example.test/jobs/42")
                with pytest.raises(greenhouse_assist.WorkflowError, match="left the selected"):
                    await greenhouse_assist.fill_contact(page, url, contact)
            finally:
                await browser.close()
    asyncio.run(run())
