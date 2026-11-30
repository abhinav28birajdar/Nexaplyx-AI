"""Public HTTPS job postings and single-request, same-origin native form transport."""
import asyncio
import ipaddress
import json
import hashlib
import re
import socket
from urllib.parse import urljoin, urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser

import certifi
import urllib3
from lxml import etree, html


class PortalError(Exception):
    """A posting or application needs attention in the employer's browser."""


AGENT = "Nexaplyx"
LIMIT = 1_500_000


def public_url(raw):
    if len(raw) > 3000 or re.search(r"[\x00-\x20\x7f\\]", raw):
        raise PortalError("Use a public HTTPS job posting URL.")
    try:
        url = urlsplit(raw)
        host = url.hostname or ""
        if (url.scheme != "https" or url.netloc.lower() != host or
                not re.fullmatch(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}", host)
                or host.endswith((".localhost", ".local", ".internal", ".lan", ".home", ".invalid", ".test"))):
            raise ValueError()
    except ValueError:
        raise PortalError("Use a public HTTPS job posting URL without credentials or a custom port.") from None
    return urlunsplit(("https", host, url.path or "/", url.query, url.fragment))


def exchange(url, method="GET", body=None, content_type=None, *, limit=LIMIT):
    """Pin the connection to an inspected public address, preserving TLS hostname checks."""
    target = urlsplit(public_url(url))
    host = target.hostname
    try:
        records = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
        addresses = [ipaddress.ip_address(record[4][0]) for record in records]
        if not addresses or any(not addr.is_global or addr.is_multicast or addr.is_reserved or
                                (addr.version == 6 and (addr.ipv4_mapped or addr.sixtofour or addr.teredo
                                                        or addr not in ipaddress.IPv6Network("2000::/3")))
                                for addr in addresses):
            raise PortalError("The employer address must resolve to a public internet host.")
        address = next((addr for addr in addresses if addr.version == 4), addresses[0])
        headers = {"Host": host, "User-Agent": AGENT, "Accept-Encoding": "identity"}
        if content_type:
            headers["Content-Type"] = content_type
            headers["Origin"] = "https://" + host
        path = urlunsplit(("", "", target.path or "/", target.query, ""))
        with urllib3.HTTPSConnectionPool(str(address), port=443, server_hostname=host, assert_hostname=host,
                                        cert_reqs="CERT_REQUIRED", ca_certs=certifi.where(),
                                        timeout=urllib3.Timeout(connect=6, read=8)) as pool:
            with pool.urlopen(method, path, body=body, headers=headers, retries=False, redirect=False,
                              preload_content=False) as response:
                if response.headers.get("Content-Encoding", "identity").lower() != "identity":
                    raise PortalError("The employer returned an unsupported response encoding.")
                data = response.read(limit + 1, decode_content=False)
                if len(data) > limit:
                    raise PortalError("The employer response exceeds the supported size.")
                return response.status, response.headers, data
    except (OSError, urllib3.exceptions.HTTPError) as error:
        raise PortalError("The employer page could not be reached. Open it in your browser.") from error


def matches_application(saved_url, tab_url):
    job = urlsplit(public_url(saved_url))
    tab = urlsplit(public_url(tab_url))
    if job.netloc != tab.netloc or job.query != tab.query or job.fragment != tab.fragment:
        return False
    if job.path == tab.path:
        return True
    def job_path(path):
        return re.sub(r"/(?:apply|application)(?:/(?:applyManually|my-information|my-experience|application-questions|step-[1-9][0-9]?))?/?$",
                      "", path.rstrip("/"))
    base = job_path(job.path)
    return bool(base) and base == job_path(tab.path)


def check_access(url):
    url = public_url(url)
    status, _, data = exchange(urljoin(url, "/robots.txt"))
    if status in (404, 410):
        return
    if status != 200:
        raise PortalError("The site's automated access preferences could not be verified.")
    rules = RobotFileParser()
    rules.parse(data.decode("utf-8", "replace").splitlines())
    if not rules.can_fetch(AGENT, url):
        raise PortalError("This employer requests browser-only access for this page.")


def parse_page(url, headers, body):
    if "text/html" not in headers.get("Content-Type", "").lower() or not body.strip():
        raise PortalError("The employer did not return an HTML application page.")
    try:
        charset = re.search(r"charset=([\w-]+)", headers.get("Content-Type", ""), re.I)
        return html.fromstring(body, parser=html.HTMLParser(encoding=charset.group(1) if charset else "utf-8"), base_url=url)
    except (etree.ParserError, ValueError, LookupError):
        raise PortalError("The employer did not return a readable HTML page.") from None


def read_page(url):
    for _ in range(4):
        check_access(url)
        status, headers, body = exchange(url)
        if status in (301, 302, 303, 307, 308) and headers.get("Location"):
            destination = public_url(urljoin(url, headers["Location"]))
            if urlsplit(destination).netloc != urlsplit(url).netloc:
                raise PortalError("Paste the final application URL from the employer's site.")
            url = destination
            continue
        if status != 200 or "text/html" not in headers.get("Content-Type", "").lower() or not body.strip():
            raise PortalError("Open the employer page to check availability or complete its access check.")
        return url, headers, parse_page(url, headers, body)
    raise PortalError("Paste the final URL after the employer's redirects.")


def posting_text(tree):
    postings = []
    def collect(item, depth=0):
        if depth > 8:
            return
        if isinstance(item, list):
            for child in item[:100]:
                collect(child, depth + 1)
        elif isinstance(item, dict):
            kinds = item.get("@type")
            if "JobPosting" in (kinds if isinstance(kinds, list) else [kinds]):
                postings.append(item)
            collect(item.get("@graph"), depth + 1)

    for text in tree.xpath('//script[@type="application/ld+json"]/text()')[:25]:
        try:
            collect(json.loads(text))
        except (ValueError, RecursionError):
            continue
    if len(postings) == 1:
        item = postings[0]
        if isinstance(item.get("title"), str) and isinstance(item.get("description"), str) and item["description"].strip():
            description = html.fragment_fromstring(item["description"], create_parent=True).text_content()
            org = item.get("hiringOrganization")
            company = org.get("name") if isinstance(org, dict) else ""
            return "\n".join(str(value) for value in (item["title"], company, description) if value)[:30000]
    # Some employers link directly to a form with a named role and no separate job description.
    role = None
    headings = tree.xpath("//h1")
    if len(headings) == 1 and len(tree.xpath("//form[.//input[@type='email'] or .//input[@autocomplete='email']]")) == 1:
        heading = " ".join(headings[0].text_content().split())
        match = re.fullmatch(r"(?:apply (?:for|to)|application for)\s*[:–—-]?\s+(.{3,180})", heading, re.I)
        if match and match[1].casefold() not in {"this job", "this role", "this position", "a job", "a position"}:
            role = match[1]
    for node in tree.xpath("//script|//style|//nav|//form|//footer|//noscript|//template"):
        node.drop_tree()
    headings = tree.xpath("//h1")
    regions = tree.xpath('//main|//article|//*[@role="main"]') or [tree]
    text = " ".join(regions[0].text_content().split())
    if len(postings) > 1 or len(headings) != 1 or len(text) < 120 or not re.search(
            r"\b(responsibilities|qualifications|job description|about the role|what you.ll do)\b", text, re.I):
        if role and not postings:
            return f"Job title: {role}\nApplication site: {urlsplit(tree.base_url or '').hostname or ''}\nThe form lists no job requirements."
        raise PortalError("A single public job description could not be identified. Open the employer's posting.")
    return (headings[0].text_content() + "\n" + text)[:30000]


async def posting(url):
    _, _, tree = await asyncio.to_thread(read_page, url)
    return posting_text(tree)


def fingerprint(text):
    return hashlib.sha256(" ".join(text.split()).encode("utf-8")).hexdigest()
