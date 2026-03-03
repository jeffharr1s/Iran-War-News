"""Tests: item_id hashing is deterministic and stable."""
from src.models import NormalizedItem, _make_item_id
from datetime import datetime, timezone


def test_item_id_from_url_is_stable():
    url = "https://example.com/article/1"
    id1 = _make_item_id(url, "Some Title", "Source A", None)
    id2 = _make_item_id(url, "Different Title", "Source B", None)
    assert id1 == id2, "URL-based hash must ignore title/source"


def test_item_id_without_url_uses_title_and_source():
    ts = datetime(2024, 1, 1, tzinfo=timezone.utc)
    id1 = _make_item_id(None, "Explosion near Tehran", "Reuters", ts)
    id2 = _make_item_id(None, "Explosion near Tehran", "Reuters", ts)
    id3 = _make_item_id(None, "Explosion near Tehran", "AP News", ts)
    assert id1 == id2, "Same title+source+ts must produce same ID"
    assert id1 != id3, "Different source must produce different ID"


def test_normalized_item_auto_assigns_id():
    item = NormalizedItem(
        source_type="rss",
        source_name="Test Feed",
        url="https://example.com/test",
        title="Test article",
    )
    assert len(item.item_id) == 32
    assert item.item_id == _make_item_id(item.url, item.title, item.source_name, item.published_at)


def test_item_id_length():
    item_id = _make_item_id("https://example.com/a", "title", "source", None)
    assert len(item_id) == 32


def test_tags_json_serialization():
    item = NormalizedItem(
        source_type="rss",
        source_name="Feed",
        title="Test",
        tags=["iran", "nuclear"],
    )
    assert '"iran"' in item.tags_json
    assert '"nuclear"' in item.tags_json
