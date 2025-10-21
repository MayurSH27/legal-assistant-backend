import time
import hashlib
import logging
from dataclasses import dataclass
from typing import Optional, Tuple

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36"
    )
}


@dataclass
class FetchResult:
    url: str
    status_code: int
    text: str
    final_url: str


class RateLimiter:
    def __init__(self, min_delay_seconds: float = 1.0) -> None:
        self.min_delay_seconds = min_delay_seconds
        self._last_ts = 0.0

    def wait(self) -> None:
        now = time.time()
        delta = now - self._last_ts
        if delta < self.min_delay_seconds:
            time.sleep(self.min_delay_seconds - delta)
        self._last_ts = time.time()


def fetch_html(url: str, timeout: float = 10.0, headers: Optional[dict] = None, retries: int = 2) -> Optional[FetchResult]:
    hdrs = {**DEFAULT_HEADERS, **(headers or {})}
    for attempt in range(retries + 1):
        try:
            resp = requests.get(url, headers=hdrs, timeout=timeout, allow_redirects=True)
            if 200 <= resp.status_code < 300 and resp.text:
                return FetchResult(url=url, status_code=resp.status_code, text=resp.text, final_url=str(resp.url))
            if resp.status_code in {403, 429, 503} and attempt < retries:
                time.sleep(1.5 * (attempt + 1))
                continue
            return None
        except requests.RequestException:
            if attempt >= retries:
                logger.exception("fetch_html failed: %s", url)
                return None
            time.sleep(1.0 * (attempt + 1))
    return None


def parse_html(html_text: str) -> BeautifulSoup:
    return BeautifulSoup(html_text, "lxml")


def text_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def extract_main_text(soup: BeautifulSoup) -> Tuple[str, str]:
    # Simple heuristic: prefer article/main tags, fallback to body
    for selector in ["article", "main", "div#content", "div.article", "div.post", "body"]:
        node = soup.select_one(selector)
        if node:
            title = soup.title.get_text(strip=True) if soup.title else ""
            text = node.get_text("\n", strip=True)
            return title, text
    return "", soup.get_text("\n", strip=True)

