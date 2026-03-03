"""Deduplication logic.

Two passes:
1. Exact dedup — same item_id (URL hash) or identical URL already in DB.
2. Similarity dedup — rapidfuzz token_set_ratio on title text against
   items stored within a rolling time window.
"""
from __future__ import annotations

import logging
from typing import Optional

from rapidfuzz import fuzz

from src.config import config
from src.models import NormalizedItem

logger = logging.getLogger(__name__)


def exact_dedupe(
    new_items: list[NormalizedItem],
    existing_ids: set[str],
    existing_urls: set[str],
) -> list[NormalizedItem]:
    """Remove items whose item_id or URL are already stored."""
    kept: list[NormalizedItem] = []
    seen_in_batch: set[str] = set()

    for item in new_items:
        if item.item_id in existing_ids:
            continue
        if item.url and item.url in existing_urls:
            continue
        if item.item_id in seen_in_batch:
            continue
        seen_in_batch.add(item.item_id)
        kept.append(item)

    dropped = len(new_items) - len(kept)
    if dropped:
        logger.debug("exact_dedupe: dropped %d duplicate(s)", dropped)
    return kept


def similarity_dedupe(
    candidates: list[NormalizedItem],
    reference_titles: list[str],
    threshold: Optional[float] = None,
) -> list[NormalizedItem]:
    """
    Remove candidates whose title is too similar to an existing reference title.

    Uses rapidfuzz token_set_ratio which handles partial overlaps and word-order
    variations well (e.g., "Iran fires missiles" ≈ "Missiles fired by Iran").
    """
    if threshold is None:
        threshold = config.dedupe_similarity_threshold

    kept: list[NormalizedItem] = []
    batch_titles: list[str] = list(reference_titles)  # copy to extend as we go

    for item in candidates:
        title = item.title.strip()
        is_dupe = False
        for ref in batch_titles:
            score = fuzz.token_set_ratio(title, ref)
            if score >= threshold:
                logger.debug(
                    "similarity_dedupe: dropped '%s' (score=%.0f vs '%s')",
                    title[:60],
                    score,
                    ref[:60],
                )
                is_dupe = True
                break
        if not is_dupe:
            batch_titles.append(title)
            kept.append(item)

    dropped = len(candidates) - len(kept)
    if dropped:
        logger.debug("similarity_dedupe: dropped %d near-duplicate(s)", dropped)
    return kept


def deduplicate(
    new_items: list[NormalizedItem],
    existing_ids: set[str],
    existing_urls: set[str],
    reference_titles: list[str],
    similarity_threshold: Optional[float] = None,
) -> list[NormalizedItem]:
    """Run both dedup passes and return unique new items."""
    after_exact = exact_dedupe(new_items, existing_ids, existing_urls)
    after_sim = similarity_dedupe(after_exact, reference_titles, similarity_threshold)
    total_dropped = len(new_items) - len(after_sim)
    if total_dropped:
        logger.info("deduplicate: %d new -> %d unique (%d dropped)", len(new_items), len(after_sim), total_dropped)
    return after_sim
