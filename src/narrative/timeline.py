"""Timeline narrative generator.

Produces a chronological event-by-event narrative with citations.
Every claim links back to a stored item (URL or DB item_id).
"""
from __future__ import annotations

import json
import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

_DISCLAIMER = (
    "[INFORMATIONAL ONLY] This timeline is auto-generated from public sources. "
    "Confidence levels and source quality vary. Uncertainty is labeled explicitly."
)


def _fmt_dt(iso: str | None) -> str:
    if not iso:
        return "Unknown time"
    try:
        dt = datetime.fromisoformat(iso)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.strftime("%Y-%m-%d %H:%M UTC")
    except ValueError:
        return iso


def _format_citations(items: list[dict]) -> str:
    parts: list[str] = []
    for it in items:
        url = it.get("url") or ""
        title = it.get("title") or it.get("item_id", "source")
        src = it.get("source_name", "")
        if url:
            parts.append(f"[{src}: {title[:60]}]({url})")
        else:
            parts.append(f"[{src}: {title[:60]}] (item_id: {it.get('item_id', '')})")
    return " | ".join(parts) if parts else "No sources linked"


def _confidence_label(score: float) -> str:
    if score >= 0.70:
        return f"High ({score:.0%})"
    if score >= 0.40:
        return f"Moderate ({score:.0%})"
    return f"Low ({score:.0%}) ⚠ treat as unverified"


def generate_timeline(
    events: list[dict],
    items_by_event: dict[str, list[dict]],
) -> list[dict]:
    """
    Return a list of timeline entry dicts, sorted newest-first.

    Each entry contains:
        event_id, headline, summary, first_seen_fmt, status,
        confidence_label, entities, locations, citations, reasoning
    """
    entries: list[dict] = []

    sorted_events = sorted(
        events,
        key=lambda e: e.get("first_seen", ""),
        reverse=True,
    )

    for ev in sorted_events:
        items = items_by_event.get(ev["event_id"], [])
        reasoning = {}
        try:
            reasoning = json.loads(ev.get("reasoning_json") or "{}")
        except (json.JSONDecodeError, TypeError):
            pass

        entities: list[str] = []
        locations: list[str] = []
        try:
            entities = json.loads(ev.get("entities_json") or "[]")
            locations = json.loads(ev.get("locations_json") or "[]")
        except (json.JSONDecodeError, TypeError):
            pass

        entries.append(
            {
                "event_id": ev["event_id"],
                "headline": ev["headline"],
                "summary": ev.get("summary") or "",
                "first_seen_fmt": _fmt_dt(ev.get("first_seen")),
                "last_seen_fmt": _fmt_dt(ev.get("last_seen")),
                "status": ev.get("status", "Unconfirmed"),
                "confidence_score": ev.get("confidence_score", 0.0),
                "confidence_label": _confidence_label(ev.get("confidence_score", 0.0)),
                "impact_score": ev.get("impact_score", 0.0),
                "entities": entities,
                "locations": locations,
                "citations": _format_citations(items),
                "source_count": len(items),
                "reasoning": reasoning,
            }
        )

    return entries


def generate_timeline_markdown(
    events: list[dict],
    items_by_event: dict[str, list[dict]],
) -> str:
    """Render the timeline as a Markdown string (used by the export command)."""
    entries = generate_timeline(events, items_by_event)
    lines = [
        "# Iran War News — Event Timeline",
        f"\n_{_DISCLAIMER}_\n",
        f"_Generated {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}_\n",
        "---\n",
    ]
    for e in entries:
        lines.append(f"## {e['headline']}")
        lines.append(
            f"**{e['first_seen_fmt']}** | Status: **{e['status']}** | "
            f"Confidence: {e['confidence_label']} | Sources: {e['source_count']}"
        )
        if e["summary"]:
            lines.append(f"\n{e['summary']}\n")
        if e["entities"]:
            lines.append(f"**Actors:** {', '.join(e['entities'][:8])}")
        if e["locations"]:
            lines.append(f"**Locations:** {', '.join(e['locations'][:6])}")
        lines.append(f"\n**Citations:** {e['citations']}")
        lines.append("\n---\n")
    return "\n".join(lines)
