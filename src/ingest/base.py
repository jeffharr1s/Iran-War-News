"""Abstract base class for all ingestion connectors."""
from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from datetime import datetime, timezone

from src.models import NormalizedItem

logger = logging.getLogger(__name__)


class BaseConnector(ABC):
    """Every connector must implement fetch() and expose name/source_type."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable connector name (used for logging and app_state keys)."""

    @property
    @abstractmethod
    def source_type(self) -> str:
        """Source type tag stored in items.source_type."""

    @abstractmethod
    def fetch(self) -> list[NormalizedItem]:
        """Fetch and return normalized items. Must not raise — catch and log instead."""

    def safe_fetch(self) -> list[NormalizedItem]:
        """Wrapper that catches all exceptions and returns an empty list on failure."""
        try:
            items = self.fetch()
            logger.info("[%s] fetched %d item(s)", self.name, len(items))
            return items
        except NotImplementedError:
            logger.warning("[%s] not yet implemented — skipping", self.name)
            return []
        except Exception as exc:
            logger.error("[%s] fetch failed: %s", self.name, exc, exc_info=True)
            return []

    @staticmethod
    def utcnow() -> datetime:
        return datetime.now(timezone.utc)
