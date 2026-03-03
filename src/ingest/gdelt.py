"""GDELT 2.1 DOC API connector.

No API key required. Returns article-level results from GDELT's near-real-time
news index.

Docs: https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/
"""
from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from typing import Any

import requests

from src.config import config
from src.ingest.base import BaseConnector
from src.models import NormalizedItem

logger = logging.getLogger(__name__)

_GDELT_DOC_URL = "https://api.gdeltproject.org/api/v2/doc/doc"
_TIMEOUT = 30


class GDELTConnector(BaseConnector):

    @property
    def name(self) -> str:
        return "GDELT"

    @property
    def source_type(self) -> str:
        return "gdelt"

    def fetch(self) -> list[NormalizedItem]:
        cfg = config.sources().get("gdelt", {})
        if not cfg.get("enabled", True):
            logger.info("GDELT connector disabled in sources.yaml")
            return []

        query: str = cfg.get("query", "Iran OR IRGC")
        max_records: int = min(cfg.get("max_records", 75), 250)
        timespan: str = cfg.get("timespan", "4h")
        sort: str = cfg.get("sort", "DateDesc")

        params = {
            "query": query,
            "mode": "ArtList",
            "maxrecords": max_records,
            "timespan": timespan,
            "sort": sort,
            "format": "json",
        }

        try:
            resp = requests.get(_GDELT_DOC_URL, params=params, timeout=_TIMEOUT)
            resp.raise_for_status()
            data: dict[str, Any] = resp.json()
        except Exception as exc:
            logger.warning("GDELT request failed: %s", exc)
            return []

        articles: list[dict] = data.get("articles", [])
        items: list[NormalizedItem] = []

        for art in articles:
            url: str = art.get("url", "")
            title: str = art.get("title", "").strip()
            if not title:
                continue

            # GDELT seendate format: YYYYMMDDTHHMMSSZ
            seendate: str = art.get("seendate", "")
            published_at: datetime | None = None
            if seendate:
                try:
                    published_at = datetime.strptime(seendate, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
                except ValueError:
                    pass

            items.append(
                NormalizedItem(
                    source_type=self.source_type,
                    source_name=f"GDELT:{art.get('domain', 'unknown')}",
                    source_ref="gdelt_doc_api",
                    url=url or None,
                    title=title,
                    text=None,   # DOC API returns title only; fetch full text separately if needed
                    author=None,
                    published_at=published_at,
                    raw_json=json.dumps(art),
                    tags=["gdelt", art.get("language", "English"), art.get("domain", "")],
                    media_type="text",
                )
            )

        return items
