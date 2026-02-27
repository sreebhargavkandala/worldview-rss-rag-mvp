from __future__ import annotations

import datetime as dt
import feedparser
from email.utils import parsedate_to_datetime

from ..utils.time import utcnow, ensure_utc

def _guess_source(feed_url: str, entry: dict) -> str:
    if "source" in entry and isinstance(entry["source"], dict) and entry["source"].get("title"):
        return str(entry["source"]["title"])
    return feed_url.split("/")[2] if "://" in feed_url else feed_url[:255]

def parse_feed(feed_url: str) -> list[dict]:
    d = feedparser.parse(feed_url)
    out: list[dict] = []
    for e in d.entries:
        title = (e.get("title") or "").strip()
        link = (e.get("link") or "").strip()
        if not title or not link:
            continue

        published = None
        for key in ("published", "updated"):
            if e.get(key):
                try:
                    published = parsedate_to_datetime(e.get(key))
                    break
                except Exception:
                    published = None

        published_at = ensure_utc(published) if isinstance(published, dt.datetime) else utcnow()

        out.append(
            {
                "feed_url": feed_url,
                "source": _guess_source(feed_url, e),
                "title": title,
                "url": link,
                "published_at": published_at,
            }
        )
    return out