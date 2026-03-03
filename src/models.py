"""Pydantic models for normalized items, events, and scenario outlook."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Any, Optional

from pydantic import BaseModel, Field, model_validator


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _make_item_id(url: Optional[str], title: str, source_name: str, published_at: Optional[datetime]) -> str:
    """Deterministic SHA-256 hash that is stable across re-fetches."""
    if url:
        raw = url.strip()
    else:
        ts = published_at.isoformat() if published_at else ""
        raw = f"{title.strip()}|{source_name.strip()}|{ts}"
    return hashlib.sha256(raw.encode()).hexdigest()[:32]


class NormalizedItem(BaseModel):
    """One ingested news item, normalized across all source types."""

    item_id: str = ""
    source_type: str          # rss | reddit | gdelt | official | youtube | x
    source_name: str
    source_ref: Optional[str] = None   # subreddit, feed URL, channel ID …
    url: Optional[str] = None
    title: str
    text: Optional[str] = None
    author: Optional[str] = None
    published_at: Optional[datetime] = None
    fetched_at: datetime = Field(default_factory=_utcnow)
    raw_json: Optional[str] = None
    raw_text: Optional[str] = None
    tags: list[str] = Field(default_factory=list)
    media_type: Optional[str] = None   # text | video | audio
    media_url: Optional[str] = None

    @model_validator(mode="after")
    def _assign_id(self) -> "NormalizedItem":
        if not self.item_id:
            self.item_id = _make_item_id(self.url, self.title, self.source_name, self.published_at)
        return self

    @property
    def tags_json(self) -> str:
        return json.dumps(self.tags)

    @property
    def full_text(self) -> str:
        """Combined title + text for similarity checks."""
        return f"{self.title} {self.text or ''}".strip()


class Event(BaseModel):
    """A clustered real-world event derived from one or more NormalizedItems."""

    event_id: str
    headline: str
    summary: Optional[str] = None
    first_seen: datetime
    last_seen: datetime
    confidence_score: float = 0.0
    status: str = "Unconfirmed"       # Unconfirmed | Developing | Confirmed
    impact_score: float = 0.0
    entities: list[str] = Field(default_factory=list)
    locations: list[str] = Field(default_factory=list)
    reasoning: dict[str, Any] = Field(default_factory=dict)

    @property
    def entities_json(self) -> str:
        return json.dumps(self.entities)

    @property
    def locations_json(self) -> str:
        return json.dumps(self.locations)

    @property
    def reasoning_json(self) -> str:
        return json.dumps(self.reasoning)

    @classmethod
    def from_items(cls, items: list[NormalizedItem], event_id: str) -> "Event":
        sorted_items = sorted(items, key=lambda i: i.published_at or datetime.min.replace(tzinfo=timezone.utc))
        anchor = sorted_items[0]
        last = sorted_items[-1]
        return cls(
            event_id=event_id,
            headline=anchor.title,
            summary=None,
            first_seen=anchor.published_at or anchor.fetched_at,
            last_seen=last.published_at or last.fetched_at,
        )


def make_event_id(item_ids: list[str]) -> str:
    """Stable event ID from sorted item IDs."""
    raw = "|".join(sorted(item_ids))
    return hashlib.sha256(raw.encode()).hexdigest()[:32]


class OutlookSnapshot(BaseModel):
    """Point-in-time probability snapshot for one scenario."""

    ts: datetime = Field(default_factory=_utcnow)
    scenario_name: str
    probability: float
    evidence: dict[str, Any] = Field(default_factory=dict)

    @property
    def evidence_json(self) -> str:
        return json.dumps(self.evidence)
