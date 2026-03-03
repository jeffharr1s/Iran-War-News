"""Scenario probability model.

Rule-based, explainable. Reads recent events from the DB, scans their
headline+summary for trigger keywords, adjusts probabilities from the
base, stores a history snapshot per run.

The model intentionally does NOT use ML to keep outputs fully explainable.
Every probability change is traceable to a specific event + keyword match.
"""
from __future__ import annotations

import json
import logging
from datetime import datetime, timedelta, timezone
from typing import Any

from src.config import config
from src.db import get_conn, get_recent_events, save_outlook_snapshot
from src.models import OutlookSnapshot
from src.outlook.scenarios import SCENARIOS

logger = logging.getLogger(__name__)

_LOOKBACK_HOURS = 48  # how far back to look for recent events


def _trigger_matches(text: str, triggers: list[str]) -> list[str]:
    """Return which trigger keywords appear in text (case-insensitive)."""
    text_lower = text.lower()
    return [t for t in triggers if t.lower() in text_lower]


def compute_probabilities(events: list[dict]) -> list[OutlookSnapshot]:
    """
    Compute one OutlookSnapshot per scenario, with evidence citations.

    Evidence dict keys:
      - positive_events: list of {event_id, headline, matched_triggers}
      - negative_events: list of {event_id, headline, matched_triggers}
      - adjustments: list of (direction, amount, trigger)
      - final_probability
    """
    snapshots: list[OutlookSnapshot] = []

    for scenario_name, defn in SCENARIOS.items():
        base: float = defn["base_probability"]
        pos_weight: float = defn["positive_weight"]
        neg_weight: float = defn["negative_weight"]
        max_boost: float = defn["max_boost"]
        min_floor: float = defn["min_floor"]

        adjustment = 0.0
        pos_evidence: list[dict[str, Any]] = []
        neg_evidence: list[dict[str, Any]] = []

        for ev in events:
            ev_text = f"{ev.get('headline', '')} {ev.get('summary', '')}".strip()
            if not ev_text:
                continue

            pos_hits = _trigger_matches(ev_text, defn["positive_triggers"])
            neg_hits = _trigger_matches(ev_text, defn["negative_triggers"])

            if pos_hits:
                delta = pos_weight * len(pos_hits)
                adjustment += delta
                pos_evidence.append(
                    {
                        "event_id": ev["event_id"],
                        "headline": ev["headline"][:120],
                        "matched_triggers": pos_hits,
                        "delta": round(delta, 4),
                    }
                )

            if neg_hits:
                delta = neg_weight * len(neg_hits)
                adjustment -= delta
                neg_evidence.append(
                    {
                        "event_id": ev["event_id"],
                        "headline": ev["headline"][:120],
                        "matched_triggers": neg_hits,
                        "delta": round(-delta, 4),
                    }
                )

        # Clamp: cannot exceed base + max_boost, and cannot drop below min_floor
        raw_prob = base + adjustment
        probability = max(min_floor, min(base + max_boost, raw_prob))

        evidence = {
            "base_probability": base,
            "net_adjustment": round(adjustment, 4),
            "positive_events": pos_evidence[:10],
            "negative_events": neg_evidence[:10],
            "events_evaluated": len(events),
            "lookback_hours": _LOOKBACK_HOURS,
        }

        snapshots.append(
            OutlookSnapshot(
                scenario_name=scenario_name,
                probability=round(probability, 4),
                evidence=evidence,
            )
        )
        logger.debug(
            "Scenario '%s': base=%.2f adj=%.3f -> prob=%.3f",
            scenario_name, base, adjustment, probability,
        )

    return snapshots


def run_outlook_update(db_path: str) -> list[OutlookSnapshot]:
    """Fetch recent events, compute probabilities, persist snapshots, return them."""
    with get_conn(db_path) as conn:
        events = get_recent_events(conn, hours=_LOOKBACK_HOURS, limit=500)

    snapshots = compute_probabilities(events)

    with get_conn(db_path) as conn:
        for snap in snapshots:
            save_outlook_snapshot(conn, snap)

    logger.info("Outlook updated: %d scenario(s)", len(snapshots))
    return snapshots


def get_scenario_history_for_display(db_path: str, scenario_name: str, limit: int = 100) -> list[dict]:
    """Return probability history for one scenario, newest-first."""
    from src.db import get_outlook_history  # local import avoids circular deps
    with get_conn(db_path) as conn:
        rows = get_outlook_history(conn, scenario_name=scenario_name, limit=limit)
    return rows
