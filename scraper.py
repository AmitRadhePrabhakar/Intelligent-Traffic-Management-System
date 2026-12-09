"""Ethical scraper: obeys robots.txt, rate-limits, identifies itself, and only uses
permitted sites. Falls back to local sample data if a site is blocked/offline."""
import time
import urllib.robotparser
from urllib.parse import urlparse
import pandas as pd

USER_AGENT = "TransportStudentProject/1.0 (academic use)"
DELAY_SECONDS = 2


def allowed_by_robots(url: str) -> bool:
    parts = urlparse(url)
    rp = urllib.robotparser.RobotFileParser()
    rp.set_url(f"{parts.scheme}://{parts.netloc}/robots.txt")
    try:
        rp.read()
        return rp.can_fetch(USER_AGENT, url)
    except Exception:
        return False   # if unsure, do NOT scrape


def scrape_tables(url: str) -> list[pd.DataFrame]:
    """Return all HTML tables on a permitted page as DataFrames."""
    import requests
    if not allowed_by_robots(url):
        raise PermissionError(f"Scraping not permitted (robots.txt) for {url}")
    time.sleep(DELAY_SECONDS)
    resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=15)
    resp.raise_for_status()
    from io import StringIO
    return pd.read_html(StringIO(resp.text))


def scrape_links_text(url: str, selector: str = "a") -> list[str]:
    """Extract text of elements matching a CSS selector (e.g. traffic update items)."""
    import requests
    from bs4 import BeautifulSoup
    if not allowed_by_robots(url):
        raise PermissionError(f"Scraping not permitted (robots.txt) for {url}")
    time.sleep(DELAY_SECONDS)
    resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    return [e.get_text(strip=True) for e in soup.select(selector) if e.get_text(strip=True)]


def parse_schedule_html(html: str) -> pd.DataFrame:
    """Parse a schedule table from raw HTML (used for demo/offline testing)."""
    from io import StringIO
    return pd.read_html(StringIO(html))[0]
