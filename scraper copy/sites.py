from typing import List, Dict, Optional
from datetime import datetime
from django.utils import timezone as tz

import dateparser

from .base import fetch_html, parse_html, extract_main_text


class SiteScraper:
    key: str
    name: str
    base_url: str

    def search(self, query: str) -> List[Dict]:
        raise NotImplementedError


class IndiaCodeScraper(SiteScraper):
    key = "indiacode"
    name = "India Code"
    base_url = "https://www.indiacode.nic.in"

    def search(self, query: str) -> List[Dict]:
        # Simple site search via query param, fall back to homepage parsing if needed
        search_url = f"{self.base_url}/?search={query}"
        fr = fetch_html(search_url, timeout=8)
        if not fr:
            return []
        soup = parse_html(fr.text)
        results = []
        for a in soup.select('a'):
            href = a.get('href') or ''
            if not href.startswith('http'):
                href = self.base_url.rstrip('/') + '/' + href.lstrip('/')
            text = a.get_text(strip=True)
            if not text or len(text) < 10:
                continue
            if 'act' in text.lower() or 'code' in text.lower():
                details = self._scrape_detail(href)
                if details:
                    results.append(details)
            if len(results) >= 3:
                break
        return results

    def _scrape_detail(self, url: str) -> Optional[Dict]:
        fr = fetch_html(url, timeout=10)
        if not fr:
            return None
        soup = parse_html(fr.text)
        title, text = extract_main_text(soup)
        published = None
        date_node = soup.find('time')
        if date_node and date_node.get_text(strip=True):
            published = dateparser.parse(date_node.get_text(strip=True))
        return {
            'url': fr.final_url,
            'title': title or 'India Code Document',
            'content': text,
            'published_at': published or tz.now(),
            'source_key': self.key,
            'source_name': self.name,
        }


class ConsumerHelplineScraper(SiteScraper):
    key = "consumerhelpline"
    name = "National Consumer Helpline"
    base_url = "https://consumerhelpline.gov.in"

    def search(self, query: str) -> List[Dict]:
        search_url = f"{self.base_url}/search/node/{query}"
        fr = fetch_html(search_url, timeout=8)
        if not fr:
            return []
        soup = parse_html(fr.text)
        results = []
        for a in soup.select('a'):
            href = a.get('href') or ''
            if href.startswith('/'):
                href = self.base_url + href
            text = a.get_text(strip=True)
            if not text or len(text) < 12:
                continue
            if any(k in text.lower() for k in ['cyber', 'harass', 'fraud', 'complaint', 'rights']):
                detail = self._detail(href)
                if detail:
                    results.append(detail)
            if len(results) >= 3:
                break
        return results

    def _detail(self, url: str) -> Optional[Dict]:
        fr = fetch_html(url, timeout=10)
        if not fr:
            return None
        soup = parse_html(fr.text)
        title, text = extract_main_text(soup)
        published = None
        time_node = soup.find('time')
        if time_node and time_node.get('datetime'):
            published = dateparser.parse(time_node.get('datetime'))
        return {
            'url': fr.final_url,
            'title': title or 'Consumer Helpline Guidance',
            'content': text,
            'published_at': published or tz.now(),
            'source_key': self.key,
            'source_name': self.name,
        }


ALL_SCRAPERS: List[SiteScraper] = [
    IndiaCodeScraper(),
    ConsumerHelplineScraper(),
]


