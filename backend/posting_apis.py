"""Read public advertised jobs from the providers' documented posting APIs."""
import asyncio
import json
import re
from urllib.parse import urlsplit

from lxml import html

from backend import public_portal


BOARD = r"([A-Za-z0-9_-]{1,120})"
UUID = r"([0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12})"


def identify(url):
    parts = urlsplit(url)
    host = parts.hostname
    if host in {"jobs.lever.co", "jobs.eu.lever.co", "jobs.ashbyhq.com"}:
        match = re.fullmatch("/" + BOARD + "/" + UUID + r"(?:/(?:apply|application))?/?", parts.path)
        if match:
            board, job_id = match.groups()
            provider = "Ashby" if host == "jobs.ashbyhq.com" else "Lever"
            return provider, board, job_id, f"https://{host}/{board}/{job_id}"
    if host == "jobs.smartrecruiters.com":
        match = re.fullmatch("/" + BOARD + r"/(\d{6,24})(?:-[^/]*)?/?", parts.path)
        if match:
            board, job_id = match.groups()
            return "SmartRecruiters", board, job_id, f"https://{host}{parts.path.rstrip('/')}"
    return None


def plain(markup):
    if isinstance(markup, str) and markup.strip():
        return " ".join(html.fragment_fromstring(markup, create_parent=True).itertext())
    return ""


def read(url, provider, board, job_id, canonical):
    if provider == "Ashby":
        endpoint = f"https://api.ashbyhq.com/posting-api/job-board/{board}"
    elif provider == "Lever":
        api = "api.eu.lever.co" if urlsplit(url).hostname == "jobs.eu.lever.co" else "api.lever.co"
        endpoint = f"https://{api}/v0/postings/{board}/{job_id}?mode=json"
    else:
        endpoint = f"https://api.smartrecruiters.com/v1/companies/{board}/postings/{job_id}"
    # Ashby publishes one whole board per response, including descriptions for each role.
    status, headers, body = public_portal.exchange(endpoint, limit=12_000_000 if provider == "Ashby" else public_portal.LIMIT)
    if status != 200 or "application/json" not in headers.get("Content-Type", "").lower():
        raise public_portal.PortalError(f"{provider} could not supply this published posting. Open the employer page.")
    try:
        data = json.loads(body)
        if provider == "Ashby":
            matches = [job for job in data["jobs"] if job.get("isListed") is True and job.get("jobUrl") == canonical]
            if len(matches) != 1:
                raise ValueError()
            job = matches[0]
            title, content, location = job["title"], job["descriptionPlain"], job.get("location")
        elif provider == "Lever":
            if data["id"] != job_id or data.get("hostedUrl", "").rstrip("/") != canonical:
                raise ValueError()
            title, location = data["text"], data.get("categories", {}).get("location")
            sections = [data.get("descriptionPlain", "")]
            for section in data.get("lists", []):
                sections.extend([section.get("text", ""), plain(section.get("content"))])
            sections.append(data.get("additionalPlain", ""))
            content = "\n".join(sections)
        else:
            if str(data["id"]) != job_id or data.get("internal") is True:
                raise ValueError()
            title, location = data["name"], data.get("location", {}).get("city")
            sections = data["jobAd"]["sections"]
            content = "\n".join(plain(sections.get(key, {}).get("text")) for key in
                                ("companyDescription", "jobDescription", "qualifications", "additionalInformation"))
        if not title.strip() or not content.strip():
            raise ValueError()
        return "\n".join(value for value in (title, f"Employer board: {board}", location, content) if value)[:30000]
    except (ValueError, KeyError, TypeError, AttributeError):
        raise public_portal.PortalError(f"A matching public {provider} posting could not be verified.") from None


async def posting(url, target):
    return await asyncio.to_thread(read, url, *target)
