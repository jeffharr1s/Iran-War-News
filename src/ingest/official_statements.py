"""Official statements connector.

Reads config/official_sources.yaml. Only sources with type=rss|atom and
enabled=true are fetched in MVP. Disabled entries with TODO comments are
intentionally left in config for future implementation.
"""
from __future__ import annotations

import logging

from src.config import config
from src.ingest.base import BaseConnector
from src.ingest.rss import RSSConnector
from src.models import NormalizedItem

logger = logging.getLogger(__name__)


class OfficialStatementsConnector(BaseConnector):
    """Aggregates all enabled official RSS/Atom sources into one connector."""

    def __init__(self):
        self._sub_connectors: list[RSSConnector] = []
        for src in config.official_sources():
            if not src.get("enabled", False):
                continue
            if src.get("type") not in ("rss", "atom"):
                continue
            url = src.get("url", "").strip()
            if not url:
                continue
            self._sub_connectors.append(
                RSSConnector(
                    {
                        "name": src["name"],
                        "url": url,
                        "tags": src.get("tags", ["official"]),
                    }
                )
            )
        logger.info(
            "OfficialStatements: %d active source(s)", len(self._sub_connectors)
        )

    @property
    def name(self) -> str:
        return "OfficialStatements"

    @property
    def source_type(self) -> str:
        return "official"

    def fetch(self) -> list[NormalizedItem]:
        all_items: list[NormalizedItem] = []
        for sub in self._sub_connectors:
            raw = sub.safe_fetch()
            for item in raw:
                # Override source_type so these rank higher in confidence scoring
                item.source_type = "official"
            all_items.extend(raw)
        return all_items
