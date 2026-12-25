import ipaddress
import re
import socket
from urllib.parse import urljoin, urlsplit, urlunsplit

import certifi
import urllib3
from lxml import html
from pydantic import BaseModel

MAX_BYTES = 2_000_000


class SourceError(Exception):
    """Source failure with a safe message for the editor."""


class Evidence(BaseModel):
    url: str
    title: str
    passages: list[str]


def destination(url: str):
    if any(char.isspace() or ord(char) < 32 or char == "\\" for char in url):
        raise ValueError
    parts = urlsplit(url)
    host = parts.hostname
    if (parts.scheme != "https" or not host or parts.username is not None
            or parts.port not in (None, 443) or not re.fullmatch(r"[a-z0-9.-]+", host)):
        raise ValueError
    addresses = socket.getaddrinfo(host, 443, socket.AF_INET, socket.SOCK_STREAM)
    ips = [ipaddress.ip_address(record[4][0]) for record in addresses]
    if not ips or any(not ip.is_global or ip.is_multicast for ip in ips):
        raise ValueError
    path = urlunsplit(("", "", parts.path or "/", parts.query, ""))
    return host, str(ips[0]), path


def fetch(url: str):
    for _ in range(4):
        host, address, path = destination(url)
        with urllib3.HTTPSConnectionPool(
            address, server_hostname=host, assert_hostname=host,
            ca_certs=certifi.where(),
            cert_reqs="CERT_REQUIRED", timeout=urllib3.Timeout(connect=4, read=7)
        ) as pool:
            response = pool.urlopen(
                "GET", path, redirect=False, retries=False, preload_content=False,
                headers={"Host": host, "User-Agent": "StoryRang/1.0", "Accept-Encoding": "identity"}
            )
            try:
                redirect = response.get_redirect_location()
                if redirect:
                    url = urljoin(url, redirect)
                    continue
                if response.status != 200:
                    raise SourceError(f"The site returned HTTP {response.status}. Check the link and public access.")
                mime = response.headers.get("Content-Type", "").split(";")[0].strip().lower()
                if mime not in ("text/html", "text/plain"):
                    raise SourceError("Use an HTML article or plain text page. PDFs and other files are unsupported.")
                if response.headers.get("Content-Encoding", "identity").lower() != "identity":
                    raise SourceError("The site sent compressed content despite the plain response request.")
                body = response.read(MAX_BYTES + 1, decode_content=False)
                if len(body) > MAX_BYTES:
                    raise SourceError("The page exceeds the 2 MB download limit. Try a shorter article.")
                return url, mime, body.decode("utf-8", errors="replace")
            finally:
                response.close()
    raise SourceError("Too many redirects. Try the final article URL.")


def extract(url: str) -> Evidence:
    parts = urlsplit(url)
    repo = re.fullmatch(r"/([\w.-]+)/([\w.-]+)/?", parts.path, re.ASCII)
    github = parts.hostname == "github.com" and repo and parts.netloc == "github.com" and parts.scheme == "https"
    if github:
        owner, project = repo.groups()
        url = f"https://github.com/{owner}/{project}"
        target = f"https://raw.githubusercontent.com/{owner}/{project}/HEAD/README.md"
    else:
        target = url
    try:
        final_url, mime, body = fetch(target)
    except urllib3.exceptions.TimeoutError:
        if not github:
            raise
        final_url, mime, body = fetch(url)
    source = url if github else final_url.split("?")[0].split("#")[0]
    title = repo.group(0).strip("/") if github else urlsplit(source).hostname
    if mime == "text/html":
        page = html.fromstring(body)
        title = page.findtext(".//title") or title
        for element in page.xpath("//script|//style|//noscript|//nav|//footer|//aside|//form|//template|//*[@hidden]"):
            element.drop_tree()
        articles = page.xpath("//article")
        if github and not articles:
            raise SourceError("Could not find a rendered README on the repository page.")
        roots = articles or page.xpath("//main") or [page]
        blocks = [node.text_content() for node in roots[0].xpath(".//p|.//li|.//h1|.//h2|.//h3")]
    else:
        blocks = re.split(r"\n\s*\n", body)
    passages = []
    for block in blocks:
        cleaned = " ".join(block.split())
        if len(cleaned) >= 20 and cleaned not in passages:
            passages.append(cleaned[:850])
        if len(passages) == 18:
            break
    if sum(map(len, passages)) < 100:
        raise SourceError("The page loaded but contained too little readable text. Try a longer static article.")
    return Evidence(url=source, title=" ".join(title.split())[:120], passages=passages)
