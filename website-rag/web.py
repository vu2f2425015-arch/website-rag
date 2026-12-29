"""Safe page downloading, shared by the crawler and the chat tool."""
import ipaddress
import socket
from urllib.parse import urljoin, urlparse

import httpx

AGENT = "BeginnerRAGBot/1.0"
MAX_BYTES = 2_000_000


def site_of(url):
    return (urlparse(url).hostname or "").removeprefix("www.")


def safe_get(url, site, kinds=("text/html",)):
    """Download a page, only from `site` and only from public addresses."""
    for _ in range(5):  # follow at most 5 redirects, checking each one
        parts = urlparse(url)
        if parts.scheme not in ("http", "https") or site_of(url) != site:
            raise ValueError("URL is outside the allowed website")
        for info in socket.getaddrinfo(parts.hostname, None):
            if not ipaddress.ip_address(info[4][0].split("%")[0]).is_global:
                raise ValueError("Private network addresses are blocked")
        with httpx.stream("GET", url, headers={"User-Agent": AGENT}, timeout=20) as r:
            if r.is_redirect:
                url = urljoin(url, r.headers.get("location", ""))
                continue
            r.raise_for_status()
            if not r.headers.get("content-type", "").startswith(kinds):
                raise ValueError("Not a supported page type")
            body = b""
            for chunk in r.iter_bytes():
                body += chunk
                if len(body) > MAX_BYTES:
                    raise ValueError("Page is too large")
            return url, body
    raise ValueError("Too many redirects")
