"""RSS/Atom ingestion connector.

Reads config/feeds.yaml and fetches all enabled feeds.
"""
from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Optional

import feedparser
import requests

from src.config import config
from src.ingest.base import BaseConnector
from src.models import NormalizedItem

logger = logging.getLogger(__name__)

_UA = "IranWarNews/1.0 (+local; feedparser)"
_TIMEOUT = 20  # seconds


def _parse_dt(entry: feedparser.FeedParserDict) -> Optional[datetime]:
    for field in ("published_parsed", "updated_parsed"):
        t = getattr(entry, field, None)
        if t:
            try:
                import time
                ts = time.mktime(t)
                return datetime.fromtimestamp(ts, tz=timezone.utc)
            except Exception:
                pass
    for field in ("published", "updated"):
        raw = getattr(entry, field, None)
        if raw:
            try:
                return parsedate_to_datetime(raw).astimezone(timezone.utc)
            except Exception:
                pass
    return None


class RSSConnector(BaseConnector):
    """Fetch a single RSS/Atom feed."""

    def __init__(self, feed_cfg: dict):
        self._name = feed_cfg.get("name", feed_cfg.get("url", "unknown"))
        self._url: str = feed_cfg["url"]
        self._tags: list[str] = feed_cfg.get("tags", [])

    @property
    def name(self) -> str:
        return self._name

    @property
    def source_type(self) -> str:
        return "rss"

    def fetch(self) -> list[NormalizedItem]:
        try:
            resp = requests.get(self._url, headers={"User-Agent": _UA}, timeout=_TIMEOUT)
            resp.raise_for_status()
            raw = resp.text
        except Exception as exc:
            logger.warning("[RSS:%s] HTTP error: %s", self._name, exc)
            return []

        feed = feedparser.parse(raw)
        items: list[NormalizedItem] = []
        for entry in feed.entries:
            title = getattr(entry, "title", "").strip()
            if not title:
                continue
            url = getattr(entry, "link", None)
            text = (
                getattr(entry, "summary", None)
                or getattr(entry, "description", None)
                or getattr(entry, "content", [{}])[0].get("value", "")
                if hasattr(entry, "content")
                else getattr(entry, "summary", "")
            )
            author = getattr(entry, "author", None)
            published_at = _parse_dt(entry)

            items.append(
                NormalizedItem(
                    source_type=self.source_type,
                    source_name=self._name,
                    source_ref=self._url,
                    url=url,
                    title=title,
                    text=text,
                    author=author,
                    published_at=published_at,
                    raw_json=json.dumps(dict(entry)),
                    tags=list(self._tags),
                    media_type="text",
                )
            )
        return items


def build_rss_connectors() -> list[RSSConnector]:
    """Build one RSSConnector per enabled feed in config/feeds.yaml."""
    connectors = []
    for feed in config.feeds():
        if not feed.get("enabled", True):
            continue
        if not feed.get("url"):
            continue
        connectors.append(RSSConnector(feed))
    logger.info("Loaded %d RSS feed(s)", len(connectors))
    return connectors
