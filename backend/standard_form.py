"""Submit a supported, single-page HTML application with a job-specific authorization."""
import asyncio
import base64
import re
from copy import deepcopy
from urllib.parse import urljoin, urlsplit

from lxml import html
from playwright.async_api import async_playwright

from backend import posting_apis, public_portal
from backend.public_portal import PortalError

CONTACT_LABELS = {
    "name": "name", "full name": "name", "applicant name": "name",
    "first name": "first_name", "given name": "first_name",
    "last name": "last_name", "family name": "last_name", "surname": "last_name",
    "email": "email", "email address": "email", "phone": "phone", "phone number": "phone",
}


def same_site(base, relative):
    url = public_portal.public_url(urljoin(base, relative))
    if urlsplit(url).netloc != urlsplit(base).netloc:
        raise PortalError("The application changes employer domain. Review the destination in your browser.")
    return url


def application_page(url, expected_posting):
    target = posting_apis.identify(url)
    api_text = posting_apis.read(url, *target) if target else None
    url, headers, tree = public_portal.read_page(url)
    current = api_text if target else public_portal.posting_text(deepcopy(tree))
    if not expected_posting or public_portal.fingerprint(current) != expected_posting:
        raise PortalError("The posting changed after preparation. Review the current employer page.")
    if not tree.xpath("//form[.//input[@type='email'] or .//input[@autocomplete='email']]"):
        links = {same_site(url, link.get("href")) for link in tree.xpath("//a[@href]")
                 if " ".join(link.text_content().lower().split()) in ("apply", "apply now", "apply for this job")}
        if len(links) != 1:
            raise PortalError("A single application form could not be found. Open the employer page.")
        url, headers, tree = public_portal.read_page(links.pop())
    # This adapter implements native HTML submission. Script-driven validation, account
    # sessions and framed forms require the employer's interactive workflow.
    if (headers.get("Set-Cookie") or tree.xpath(
            "//script[not(@type='application/ld+json' or @type='application/json')]|//iframe|//base|"
            "//meta[translate(@http-equiv,'REFSH','refsh')='refresh']|//input[@type='password']|"
            "//*[@*[starts-with(translate(name(),'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'on')]]")
            or re.search(r"\b(captcha|recaptcha|attest|certify|certification of accuracy|by submitting|"
                         r"security check|verification code)\b", tree.text_content(), re.I)):
        raise PortalError("This application requires interactive validation, a declaration, or a session. Open it in your browser.")
    return url, tree


async def form_payload(page, profile, resume, cover_letter):
    button = page.get_by_role("button", name=re.compile(r"^(submit|send) (my |your )?application$", re.I))
    if await button.count() != 1 or not await button.is_visible() or not await button.is_enabled():
        raise PortalError("A unique application submit button is required.")
    form = button.locator("xpath=ancestor::form[1]")
    if await form.count() != 1:
        raise PortalError("The submit control must belong to a standard application form.")
    spec = await button.evaluate("""button => {
      const form = button.form
      return { action: button.getAttribute('formaction') ?? form.getAttribute('action') ?? '',
        method: button.getAttribute('formmethod') ?? form.method,
        encoding: button.getAttribute('formenctype') ?? form.enctype,
        outside: form !== button.closest('form') || [...form.elements].some(el => !form.contains(el)),
        validationDisabled: form.noValidate || button.formNoValidate }
    }""")
    if (spec["method"].lower() != "post" or spec["outside"] or spec["validationDisabled"]
            or spec["encoding"] not in ("multipart/form-data", "application/x-www-form-urlencoded")):
        raise PortalError("The application needs browser review before it can be sent.")
    fields = form.locator("input, select, textarea")
    filled = set()
    for field in await fields.all():
        if not await field.is_enabled():
            continue
        kind = await field.evaluate("el => el.type")
        if kind in ("button", "submit", "reset"):
            continue
        name = await field.get_attribute("name") or ""
        if kind == "hidden" and re.fullmatch(r"(csrf[\w-]*|_csrf|_token|authenticity_token|job[_-]?id|"
                                             r"__RequestVerificationToken)", name, re.I):
            continue
        if not name or not await field.is_visible():
            raise PortalError("The form contains an unrecognized or hidden field.")
        label = await field.evaluate(r"""el => (el.getAttribute('aria-label') ||
          [...(el.labels || [])].map(l => l.textContent).join(' ') || el.name)
          .toLowerCase().replace(/[\s_*-]+/g, ' ').trim()""")
        if kind in ("text", "email", "tel") and label in CONTACT_LABELS:
            key = CONTACT_LABELS[label]
            if not profile.get(key):
                if (await field.input_value() or await field.get_attribute("required") is not None
                        or await field.get_attribute("aria-required") == "true"):
                    raise PortalError(f"Save a verified value for {label} before completing this form.")
                continue
            if key in filled or (await field.input_value()) not in ("", profile[key]):
                raise PortalError("Review the repeated or prefilled contact fields.")
            await field.fill(profile[key])
        elif kind == "file" and re.fullmatch(r"(upload )?(your )?(resume|résumé|cv|cover letter)( pdf)?", label):
            key = "letter" if "cover letter" in label else "resume"
            path = cover_letter if key == "letter" else resume
            accepted = {item.strip().lower() for item in (await field.get_attribute("accept") or "").split(",")}
            if (key in filled or not path or spec["encoding"] != "multipart/form-data"
                    or not accepted.intersection({"", ".pdf", "application/pdf", "application/*", "*/*"})):
                raise PortalError("The employer's document request needs review.")
            await field.set_input_files(path)
        else:
            raise PortalError("The employer requests additional information. Complete this form in your browser.")
        filled.add(key)
    has_name = "name" in filled or {"first_name", "last_name"}.issubset(filled)
    if not has_name or "email" not in filled or not await form.evaluate("el => el.checkValidity()"):
        raise PortalError("The application could not be validated with the verified profile.")
    # Use the browser's native form encoding, including the clicked control and PDF bytes.
    payload = await button.evaluate("""async button => {
      const data = new FormData(button.form, button)
      const multipart = (button.getAttribute('formenctype') || button.form.enctype) === 'multipart/form-data'
      const response = new Response(multipart ? data : new URLSearchParams(data))
      const bytes = new Uint8Array(await response.arrayBuffer())
      if (bytes.length > 4000000) return null
      let binary = ''
      for (let i = 0; i < bytes.length; i += 8192)
        binary += String.fromCharCode(...bytes.subarray(i, i + 8192))
      return {type: response.headers.get('Content-Type'), data: btoa(binary)}
    }""")
    if not payload:
        raise PortalError("The application documents exceed the supported upload size.")
    return spec["action"], payload["type"], base64.b64decode(payload["data"])


def receipt(status, headers, body):
    if not (200 <= status < 300 and "text/html" in headers.get("Content-Type", "").lower() and body.strip()):
        raise PortalError("Check the employer portal for a receipt before taking further action.")
    tree = html.fromstring(body)
    for node in tree.xpath("//script|//style|//template|//form|//*[@hidden]"):
        node.drop_tree()
    text = " ".join(tree.text_content().split())
    refs = set(re.findall(r"\b(?:application|confirmation)\s+(?:reference|number|id)\s*[:#]\s*"
                          r"([A-Z0-9][A-Z0-9-]{3,63})\b", text, re.I))
    ambiguous = re.search(r"\b(no|not|failed|failure|error|already|unable|unsuccessful|couldn.t|duplicate)\b", text, re.I)
    affirmative = re.search(r"\b(?:application (?:has been |was )?(?:received|submitted)|thank you for applying)\b", text, re.I)
    if ambiguous or not affirmative or len(refs) != 1:
        raise PortalError("The employer response did not confirm a unique application reference.")
    return refs.pop()


async def submit(url, profile, resume, cover_letter, expected_posting, before_send):
    page_url, tree = await asyncio.to_thread(application_page, url, expected_posting)
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        try:
            page = await browser.new_page(java_script_enabled=False, service_workers="block")
            await page.route("**/*", lambda route: route.abort())
            await page.set_content(html.tostring(tree, encoding="unicode"))
            action, content_type, body = await form_payload(page, profile, resume, cover_letter)
        finally:
            await browser.close()
    destination = same_site(page_url, action or page_url)
    await asyncio.to_thread(public_portal.check_access, destination)
    before_send()
    # One authorized POST. Never follow a redirect with applicant data or replay a timeout.
    status, headers, response = await asyncio.to_thread(public_portal.exchange, destination, "POST", body, content_type)
    return receipt(status, headers, response)
