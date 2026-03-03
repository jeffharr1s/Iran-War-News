"""Briefing generator — 'What matters now'.

Ranks events by impact × confidence and produces a top-5 briefing.
Also compiles the risk watchlist (entities/locations with elevated recent mentions).
"""
from __future__ import annotations

import json
import logging
from collections import Counter
from datetime import datetime, timezone
from typing import Any

logger = logging.getLogger(__name__)

_DISCLAIMER = (
    "[INFORMATIONAL ONLY] This briefing is auto-generated and may contain errors. "
    "All probabilities are estimates. Do not make safety decisions based on this output."
)


def _fmt_dt(iso: str | None) -> str:
    if not iso:
        return "?"
    try:
        dt = datetime.fromisoformat(iso)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.strftime("%b %d %H:%M UTC")
    except ValueError:
        return iso[:16]


def _cite_first(items: list[dict]) -> str:
    """Return the first available URL from an item list."""
    for it in items:
        if it.get("url"):
            return it["url"]
    return ""


def generate_briefing(
    events: list[dict],
    items_by_event: dict[str, list[dict]],
    outlook: dict[str, dict],
    watchlists: dict,
) -> dict[str, Any]:
    """
    Returns a structured briefing dict:
      - top_events: list of up to 5 dicts
      - scenarios: current scenario probability snapshot
      - risk_watchlist: entities/locations with high recent mention count
      - generated_at: ISO timestamp
    """
    # ── Rank events ───────────────────────────────────────────────────────────
    def rank_key(ev: dict) -> float:
        return ev.get("impact_score", 0.0) * ev.get("confidence_score", 0.0)

    top_events_raw = sorted(events, key=rank_key, reverse=True)[:5]

    top_events = []
    for ev in top_events_raw:
        items = items_by_event.get(ev["event_id"], [])
        reasoning_raw = ev.get("reasoning_json") or "{}"
        try:
            reasoning = json.loads(reasoning_raw)
        except Exception:
            reasoning = {}

        impact_kws: list[str] = []
        if "impact" in reasoning:
            impact_kws = list(reasoning["impact"].get("matched_keywords", {}).keys())[:5]

        top_events.append(
            {
                "event_id": ev["event_id"],
                "headline": ev["headline"],
                "summary": ev.get("summary", ""),
                "status": ev.get("status", "Unconfirmed"),
                "confidence_score": ev.get("confidence_score", 0.0),
                "impact_score": ev.get("impact_score", 0.0),
                "combined_score": round(rank_key(ev), 4),
                "first_seen_fmt": _fmt_dt(ev.get("first_seen")),
                "source_count": len(items),
                "impact_keywords": impact_kws,
                "first_url": _cite_first(items),
                "sources_preview": [
                    {"name": it.get("source_name", ""), "url": it.get("url", ""), "title": it.get("title", "")[:80]}
                    for it in items[:4]
                ],
            }
        )

    # ── Risk watchlist ────────────────────────────────────────────────────────
    entity_counter: Counter = Counter()
    location_counter: Counter = Counter()

    for ev in events:
        try:
            ents = json.loads(ev.get("entities_json") or "[]")
            locs = json.loads(ev.get("locations_json") or "[]")
        except Exception:
            ents, locs = [], []
        entity_counter.update(ents)
        location_counter.update(locs)

    risk_entities = [
        {"name": name, "mention_count": cnt, "type": "entity"}
        for name, cnt in entity_counter.most_common(10)
        if cnt >= 2
    ]
    risk_locations = [
        {"name": name, "mention_count": cnt, "type": "location"}
        for name, cnt in location_counter.most_common(8)
        if cnt >= 2
    ]

    # ── Scenario snapshot ─────────────────────────────────────────────────────
    scenarios_display = []
    display_names = {
        "regional_escalation": "Regional Escalation",
        "us_allied_retaliation": "Retaliation Against US/Allied Assets",
        "de_escalation": "De-escalation / Ceasefire Signals",
        "regime_instability": "Regime Instability",
    }
    for key, snap in outlook.items():
        scenarios_display.append(
            {
                "name": key,
                "display_name": display_names.get(key, key),
                "probability": snap.get("probability", 0.0),
                "probability_pct": f"{snap.get('probability', 0.0) * 100:.0f}%",
                "ts": _fmt_dt(snap.get("ts")),
            }
        )
    scenarios_display.sort(key=lambda s: s["probability"], reverse=True)

    return {
        "top_events": top_events,
        "scenarios": scenarios_display,
        "risk_entities": risk_entities,
        "risk_locations": risk_locations,
        "generated_at": datetime.utcnow().isoformat(),
        "disclaimer": _DISCLAIMER,
    }


def _build_scenario_display(outlook: dict[str, dict]) -> list[dict]:
    """Reusable scenario display builder for timeline and other pages."""
    from src.outlook.scenarios import SCENARIOS
    display = []
    for name, defn in SCENARIOS.items():
        snap = outlook.get(name, {})
        display.append({
            "name": name,
            "display_name": defn["display_name"],
            "description": defn["description"],
            "probability": snap.get("probability", defn["base_probability"]),
            "probability_pct": f"{snap.get('probability', defn['base_probability']) * 100:.0f}%",
            "ts": snap.get("ts", ""),
        })
    display.sort(key=lambda s: s["probability"], reverse=True)
    return display
