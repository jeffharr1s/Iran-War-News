"""Tests: deduplication logic."""
from datetime import datetime, timezone

from src.cluster.dedupe import exact_dedupe, similarity_dedupe, deduplicate
from src.models import NormalizedItem


def _item(url=None, title="Default Title", source="Test"):
    return NormalizedItem(
        source_type="rss",
        source_name=source,
        url=url,
        title=title,
        published_at=datetime.now(timezone.utc),
    )


def test_exact_dedupe_by_item_id():
    item = _item(url="https://example.com/a", title="Title A")
    existing_ids = {item.item_id}
    result = exact_dedupe([item], existing_ids, set())
    assert result == [], "Item with existing ID should be dropped"


def test_exact_dedupe_by_url():
    item = _item(url="https://example.com/b", title="Title B")
    result = exact_dedupe([item], set(), {"https://example.com/b"})
    assert result == [], "Item with existing URL should be dropped"


def test_exact_dedupe_passes_new():
    item = _item(url="https://example.com/new", title="New item")
    result = exact_dedupe([item], set(), set())
    assert len(result) == 1


def test_exact_dedupe_dedupes_within_batch():
    item = _item(url="https://example.com/same", title="Same")
    result = exact_dedupe([item, item], set(), set())
    assert len(result) == 1, "Duplicates within same batch should be removed"


def test_similarity_dedupe_drops_near_duplicate():
    candidates = [_item(title="Iran fires missiles at Israel")]
    references = ["Israel hit by Iranian missile strike"]  # high similarity
    result = similarity_dedupe(candidates, references, threshold=70.0)
    assert len(result) == 0, "Near-duplicate should be dropped"


def test_similarity_dedupe_keeps_distinct():
    candidates = [_item(title="US Navy deploys carrier to Persian Gulf")]
    references = ["Iran's nuclear talks resume in Vienna"]
    result = similarity_dedupe(candidates, references, threshold=85.0)
    assert len(result) == 1, "Distinct title should be kept"


def test_similarity_dedupe_dedupes_within_candidates():
    items = [
        _item(title="Explosion near Tehran reported by witnesses"),
        _item(title="Explosion near Tehran, witnesses report"),
    ]
    result = similarity_dedupe(items, [], threshold=85.0)
    assert len(result) == 1, "Near-identical candidates should collapse to one"


def test_deduplicate_combined():
    existing_item = _item(url="https://example.com/existing")
    new_similar = _item(title="Iran fires missiles at Israeli targets")
    new_distinct = _item(title="Saudi Arabia closes airspace")

    result = deduplicate(
        [existing_item, new_similar, new_distinct],
        existing_ids={existing_item.item_id},
        existing_urls=set(),
        reference_titles=["Iran launches missiles toward Israel"],
        similarity_threshold=70.0,
    )
    assert len(result) == 1
    assert result[0].title == "Saudi Arabia closes airspace"
