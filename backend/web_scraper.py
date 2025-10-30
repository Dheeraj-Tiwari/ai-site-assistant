# backend/web_scraper.py
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import time

def scrape_url_text(url, max_pages=5, sleep=0.5):
    """Simple crawler that scrapes text from the given domain (up to max_pages).
       Returns concatenated paragraphs as a single string."""
    domain = urlparse(url).netloc
    visited = set()
    to_visit = [url]
    texts = []

    headers = {"User-Agent": "ai-site-assistant-bot/1.0 (+https://example.com)"}

    while to_visit and len(visited) < max_pages:
        u = to_visit.pop(0)
        if u in visited:
            continue
        visited.add(u)

        try:
            resp = requests.get(u, headers=headers, timeout=10)
            if resp.status_code != 200:
                continue
            soup = BeautifulSoup(resp.text, "html.parser")

            # collect paragraph text
            paragraphs = [p.get_text(separator=" ", strip=True) for p in soup.find_all("p")]
            page_text = " ".join(paragraphs)
            if page_text:
                texts.append(page_text)

            # find internal links to crawl
            for a in soup.find_all("a", href=True):
                href = urljoin(u, a['href'])
                parsed = urlparse(href)
                if parsed.netloc == domain and href not in visited:
                    to_visit.append(href)
        except Exception:
            # ignore individual page errors and continue
            pass

        time.sleep(sleep)

    return "\n\n".join(texts)
