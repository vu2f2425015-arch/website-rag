"""Visit a website and save each page's title and description in Vespa."""
import hashlib
import sys
import time
from urllib.parse import urldefrag, urljoin
from urllib.robotparser import RobotFileParser

import httpx
from bs4 import BeautifulSoup

from web import AGENT, safe_get, site_of

MAX_PAGES = 50
start = sys.argv[1]
site = site_of(start)

# robots.txt says which pages bots may visit
robots = RobotFileParser()
try:
    _, text = safe_get(urljoin(start, "/robots.txt"), site, kinds=("text/plain",))
    robots.parse(text.decode(errors="ignore").splitlines())
except httpx.HTTPStatusError as e:
    if e.response.status_code >= 500:
        sys.exit("robots.txt is unavailable, try later")
    robots.parse([])
except ValueError:
    robots.parse([])

queue, seen, saved = [start], {start}, 0
while queue and saved < MAX_PAGES:
    url = queue.pop(0)
    if not robots.can_fetch(AGENT, url):
        continue
    try:
        url, html = safe_get(url, site)
        soup = BeautifulSoup(html, "html.parser")

        title = soup.title.get_text(strip=True) if soup.title else url
        meta = (soup.find("meta", attrs={"name": "description"})
                or soup.find("meta", attrs={"property": "og:description"}))
        description = (meta.get("content") or "").strip() if meta else ""

        # collect links before removing menus and footers
        for a in soup.find_all("a", href=True):
            link = urldefrag(urljoin(url, a["href"]))[0]
            if link.startswith("http") and site_of(link) == site and link not in seen:
                seen.add(link)
                queue.append(link)

        if not description:
            for tag in soup(["script", "style", "nav", "header", "footer"]):
                tag.decompose()
            description = soup.get_text(" ", strip=True)[:500]

        doc_id = hashlib.sha1(url.encode()).hexdigest()
        r = httpx.post(
            f"http://localhost:8080/document/v1/page/page/docid/{doc_id}",
            json={"fields": {"url": url, "site": site,
                             "title": title, "description": description}},
            timeout=120,
        )
        r.raise_for_status()
        saved += 1
        print(saved, url)
    except Exception as e:
        print("skipped", url, e)
    time.sleep(1)  # be polite to the website

print(f"Done. Saved {saved} pages.")
