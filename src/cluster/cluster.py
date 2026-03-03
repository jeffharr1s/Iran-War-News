"""Event clustering, confidence scoring, and impact scoring.

Clustering algorithm (MVP):
1. Extract watchlist keywords from each item's title+text.
2. Group items that are within CLUSTER_TIME_WINDOW hours of each other
   AND share at least CLUSTER_KEYWORD_OVERLAP_MIN watchlist keywords.
3. Match groups to existing open events (same overlap + time criteria).
4. If no match, create a new Event.

Confidence scoring (explainable):
- Base = max source weight in the event's item set.
- Boost  = 0.05 per additional independent source (capped at +0.25).
- Status thresholds: Unconfirmed < developing ≤ Confirmed.

Impact scoring (explainable):
- Sum of keyword-category weights from watchlists.yaml for all matched terms.
- Normalized to [0, 1].
"""
from __future__ import annotations

import hashlib
import json
import logging
from datetime import datetime, timezone
from typing import Optional

from src.config import config
from src.models import Event, NormalizedItem, make_event_id

logger = logging.getLogger(__name__)

# Source-type confidence weights
_SOURCE_WEIGHTS: dict[str, float] = {
    "official": 1.00,
    "rss": 0.80,
    "youtube": 0.55,
    "gdelt": 0.60,
    "reddit": 0.30,
    "x": 0.20,
}

# Impact keyword weight tiers (from watchlists.yaml categories)
_IMPACT_TIERS: dict[str, float] = {
    "high_impact": 1.0,
    "medium_impact": 0.6,
    "low_impact": 0.2,
}


def _load_watchlist_keywords(watchlists: dict) -> dict[str, set[str]]:
    """Map category name → set of lowercase keywords."""
    result: dict[str, set[str]] = {}
    for cat, words in watchlists.items():
        if isinstance(words, list):
            result[cat] = {w.lower() for w in words}
    return result


def extract_keywords(text: str, keyword_sets: dict[str, set[str]]) -> set[str]:
    """Return watchlist keywords found in text (case-insensitive)."""
    text_lower = text.lower()
    found: set[str] = set()
    for cat_words in keyword_sets.values():
        for kw in cat_words:
            if kw in text_lower:
                found.add(kw)
    return found


def extract_entities_locations(text: str, watchlists: dict) -> tuple[list[str], list[str]]:
    text_lower = text.lower()
    entities = [e for e in watchlists.get("entities", []) if e.lower() in text_lower]
    locations = [loc for loc in watchlists.get("locations", []) if loc.lower() in text_lower]
    return entities, locations


def _group_items(
    items: list[NormalizedItem],
    keyword_sets: dict[str, set[str]],
    window_hours: int,
    min_overlap: int,
) -> list[list[NormalizedItem]]:
    """Greedy clustering by time window + keyword overlap."""
    if not items:
        return []

    def pub(item: NormalizedItem) -> datetime:
        return item.published_at or item.fetched_at

    sorted_items = sorted(items, key=pub)
    item_kws: dict[str, set[str]] = {
        it.item_id: extract_keywords(it.full_text, keyword_sets) for it in sorted_items
    }

    assigned: set[str] = set()
    clusters: list[list[NormalizedItem]] = []

    for i, anchor in enumerate(sorted_items):
        if anchor.item_id in assigned:
            continue
        cluster = [anchor]
        assigned.add(anchor.item_id)
        anchor_kws = item_kws[anchor.item_id]

        for other in sorted_items[i + 1:]:
            if other.item_id in assigned:
                continue
            dt = abs((pub(other) - pub(anchor)).total_seconds())
            if dt > window_hours * 3600:
                break  # list is sorted; no later items can match
            overlap = anchor_kws & item_kws[other.item_id]
            if len(overlap) >= min_overlap:
                cluster.append(other)
                assigned.add(other.item_id)

        clusters.append(cluster)

    return clusters


def _match_to_existing(
    cluster: list[NormalizedItem],
    existing_events: list[dict],
    keyword_sets: dict[str, set[str]],
    window_hours: int,
    min_overlap: int,
) -> Optional[str]:
    """Find an existing event that the cluster belongs to."""
    cluster_kws = set()
    cluster_times = []
    for it in cluster:
        cluster_kws |= extract_keywords(it.full_text, keyword_sets)
        cluster_times.append(it.published_at or it.fetched_at)

    cluster_mid = min(cluster_times)

    for ev in existing_events:
        ev_first = datetime.fromisoformat(ev["first_seen"])
        if ev_first.tzinfo is None:
            ev_first = ev_first.replace(tzinfo=timezone.utc)
        dt = abs((cluster_mid - ev_first).total_seconds())
        if dt > window_hours * 3600 * 2:
            continue
        # Rebuild event keywords from its headline+summary
        ev_text = f"{ev['headline']} {ev.get('summary', '')}"
        ev_kws = extract_keywords(ev_text, keyword_sets)
        if len(cluster_kws & ev_kws) >= min_overlap:
            return ev["event_id"]

    return None


def compute_confidence(items: list[NormalizedItem]) -> tuple[float, dict]:
    """Return (confidence_score, reasoning_dict)."""
    if not items:
        return 0.0, {}

    source_types = [it.source_type for it in items]
    weights = [_SOURCE_WEIGHTS.get(st, 0.3) for st in source_types]
    base = max(weights)

    unique_sources = len({it.source_name for it in items})
    corroboration_boost = min(0.25, 0.05 * (unique_sources - 1))
    score = min(1.0, base + corroboration_boost)

    reasoning = {
        "base_weight": base,
        "best_source_type": max(zip(weights, source_types))[1],
        "unique_sources": unique_sources,
        "corroboration_boost": round(corroboration_boost, 3),
        "final_score": round(score, 3),
        "source_breakdown": {st: _SOURCE_WEIGHTS.get(st, 0.3) for st in set(source_types)},
    }
    return score, reasoning


def compute_impact(items: list[NormalizedItem], watchlists: dict) -> tuple[float, dict]:
    """Return (impact_score, reasoning_dict)."""
    kw_sets = _load_watchlist_keywords(watchlists)
    hit_weights: dict[str, float] = {}

    for it in items:
        text = it.full_text
        for cat, tier_weight in _IMPACT_TIERS.items():
            for kw in kw_sets.get(cat, set()):
                if kw in text.lower() and kw not in hit_weights:
                    hit_weights[kw] = tier_weight

    raw_score = sum(hit_weights.values())
    # Normalize: assume 5.0 is a "maximum" event (5 high-impact terms)
    norm = min(1.0, raw_score / 5.0)

    reasoning = {
        "matched_keywords": hit_weights,
        "raw_score": round(raw_score, 3),
        "normalized_score": round(norm, 3),
    }
    return norm, reasoning


def status_from_confidence(score: float) -> str:
    if score >= config.confidence_confirmed:
        return "Confirmed"
    if score >= config.confidence_developing:
        return "Developing"
    return "Unconfirmed"


def cluster_new_items(
    new_items: list[NormalizedItem],
    existing_events: list[dict],
) -> list[tuple[Optional[str], list[NormalizedItem]]]:
    """
    Cluster new items and match to existing events.

    Returns a list of (existing_event_id_or_None, item_list) tuples.
    If existing_event_id is None, a new event should be created.
    """
    watchlists = config.watchlists()
    keyword_sets = _load_watchlist_keywords(watchlists)
    window = config.cluster_time_window_hours
    min_overlap = config.cluster_keyword_overlap_min

    groups = _group_items(new_items, keyword_sets, window, min_overlap)
    result: list[tuple[Optional[str], list[NormalizedItem]]] = []

    for group in groups:
        existing_id = _match_to_existing(group, existing_events, keyword_sets, window, min_overlap)
        result.append((existing_id, group))

    return result


def build_or_update_event(
    item_list: list[NormalizedItem],
    existing_event: Optional[dict],
    all_items_for_event: Optional[list[NormalizedItem]] = None,
) -> Event:
    """Construct or refresh an Event from its constituent items."""
    watchlists = config.watchlists()
    combined_items = list(item_list)
    if all_items_for_event:
        combined_items = all_items_for_event + item_list

    conf_score, conf_reasoning = compute_confidence(combined_items)
    impact_score, impact_reasoning = compute_impact(combined_items, watchlists)
    status = status_from_confidence(conf_score)

    # Pick headline from the highest-confidence source item
    best_item = max(combined_items, key=lambda it: _SOURCE_WEIGHTS.get(it.source_type, 0.3))
    headline = best_item.title

    # Build summary from the top-2 titles
    summary_parts = list({it.title for it in combined_items[:3]})
    summary = " | ".join(summary_parts[:2])

    combined_text = " ".join(it.full_text for it in combined_items)
    entities, locations = extract_entities_locations(combined_text, watchlists)

    times = [it.published_at or it.fetched_at for it in combined_items]
    first_seen = min(times)
    last_seen = max(times)

    # Use existing event_id if updating, otherwise create new
    if existing_event:
        event_id = existing_event["event_id"]
        # Preserve earliest first_seen
        existing_first = datetime.fromisoformat(existing_event["first_seen"])
        if existing_first.tzinfo is None:
            existing_first = existing_first.replace(tzinfo=timezone.utc)
        first_seen = min(first_seen, existing_first)
    else:
        event_id = make_event_id([it.item_id for it in combined_items])

    reasoning = {
        "confidence": conf_reasoning,
        "impact": impact_reasoning,
    }

    return Event(
        event_id=event_id,
        headline=headline,
        summary=summary,
        first_seen=first_seen,
        last_seen=last_seen,
        confidence_score=round(conf_score, 4),
        status=status,
        impact_score=round(impact_score, 4),
        entities=list(dict.fromkeys(entities))[:15],
        locations=list(dict.fromkeys(locations))[:10],
        reasoning=reasoning,
    )
