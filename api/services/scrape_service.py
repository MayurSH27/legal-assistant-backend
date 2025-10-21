from __future__ import annotations

from typing import List, Dict
from datetime import datetime
from django.utils import timezone as tz

from django.db import transaction

from ..models import Article, Source
from ..scraper.sites import ALL_SCRAPERS
from ..scraper.base import text_hash


def simple_keywords(text: str, max_terms: int = 8) -> List[str]:
    text = text.lower()
    for ch in ",.!?:;()[]{}|/\\\n\t\r\"'":
        text = text.replace(ch, " ")
    stop = {
        "the","and","for","you","are","your","with","that","this","have","from","not","can","will","has","was","had","but","its","it's","they","them","their","there","about","what","when","where","how","who","why","to","of","in","on","is","a","an"
    }
    freq: Dict[str, int] = {}
    for w in text.split():
        if len(w) < 3 or w in stop:
            continue
        freq[w] = freq.get(w, 0) + 1
    return [w for w, _ in sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))[:max_terms]]


def summarize_bullets(content: str, max_bullets: int = 5) -> List[str]:
    lines = [ln.strip() for ln in content.split("\n") if ln.strip()]
    bullets: List[str] = []
    for ln in lines:
        if len(bullets) >= max_bullets:
            break
        if 60 <= len(ln) <= 240:
            bullets.append(ln)
    if not bullets and lines:
        bullets = [" ".join(lines)[:200]]
    return bullets


def upsert_source(key: str, name: str, base_url: str) -> Source:
    src, _ = Source.objects.get_or_create(key=key, defaults={"name": name, "base_url": base_url})
    if src.name != name or src.base_url != base_url:
        src.name = name
        src.base_url = base_url
        src.save(update_fields=["name", "base_url"])
    return src


@transaction.atomic
def save_results(items: List[Dict]) -> List[Article]:
    saved: List[Article] = []
    for it in items:
        src = upsert_source(it["source_key"], it["source_name"], it["url"].split("/", 3)[:3][2] if "//" in it["url"] else it["source_key"])  # coarse base
        chash = text_hash(it["content"])[:64]
        published_at = it.get("published_at") or tz.now()
        if isinstance(published_at, datetime) and tz.is_naive(published_at):
            published_at = tz.make_aware(published_at, tz.get_current_timezone())
        art, created = Article.objects.get_or_create(
            url=it["url"],
            defaults={
                "source": src,
                "title": it.get("title", "Untitled"),
                "summary": "\n".join(summarize_bullets(it.get("content", ""))),
                "content": it.get("content", ""),
                "topics": simple_keywords(it.get("content", "")),
                "published_at": published_at,
                "content_hash": chash,
            },
        )
        if not created:
            if art.content_hash != chash:
                art.title = it.get("title", art.title)
                art.content = it.get("content", art.content)
                art.summary = "\n".join(summarize_bullets(art.content))
                art.topics = simple_keywords(art.content)
                art.content_hash = chash
                art.save()
        saved.append(art)
    return saved


def scrape_on_demand(query: str, budget: int = 4) -> List[Article]:
    # Very simple: query all scrapers; real-time timeboxing omitted for simplicity
    all_items: List[Dict] = []
    for s in ALL_SCRAPERS:
        try:
            items = s.search(query)
            if items:
                all_items.extend(items)
        except Exception:
            continue
    return save_results(all_items)


def retrieve_relevant_articles(query: str, limit: int = 3) -> List[Article]:
    kws = simple_keywords(query, max_terms=6)
    qs = Article.objects.all()
    for kw in kws:
        qs = qs.filter(title__icontains=kw) | qs.filter(topics__icontains=kw)
    return list(qs.order_by("-published_at")[:limit])


def format_fact_lines(articles: List[Article], max_bullets: int = 5) -> str:
    lines: List[str] = []
    for art in articles[:max_bullets]:
        point = art.summary.split("\n")[0] if art.summary else art.title
        src_name = art.source.name if art.source_id else "Source"
        lines.append(f"- {art.title} ({src_name}) — {point}\n  Link: {art.url}")
    return "\n".join(lines)


