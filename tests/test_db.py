"""Tests: DB idempotency — inserting the same item twice must not raise or duplicate."""
import shutil
import tempfile
from datetime import datetime, timezone

from src.db import init_db, upsert_item, get_conn, get_all_item_ids_and_urls
from src.models import NormalizedItem


def _make_db():
    """Create a temp directory + DB inside it.

    Using a temp directory (instead of a temp file) allows shutil.rmtree cleanup,
    which handles Windows WAL/SHM file locks that prevent direct os.unlink().
    """
    tmpdir = tempfile.mkdtemp()
    db_path = tmpdir + "/test.db"
    init_db(db_path)
    return db_path, tmpdir


def test_upsert_item_idempotent():
    db, tmpdir = _make_db()
    try:
        item = NormalizedItem(
            source_type="rss",
            source_name="Test",
            url="https://example.com/idempotent",
            title="Test Article",
            published_at=datetime.now(timezone.utc),
        )
        with get_conn(db) as conn:
            inserted_first = upsert_item(conn, item)
            inserted_second = upsert_item(conn, item)

        assert inserted_first is True, "First insert should return True"
        assert inserted_second is False, "Second insert should return False (already exists)"
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def test_item_count_stays_1_on_duplicate():
    db, tmpdir = _make_db()
    try:
        item = NormalizedItem(
            source_type="gdelt",
            source_name="GDELT",
            url="https://example.com/dup-test",
            title="Duplicate test",
        )
        with get_conn(db) as conn:
            upsert_item(conn, item)
            upsert_item(conn, item)
            count = conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]
        assert count == 1
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def test_multiple_items_stored_correctly():
    db, tmpdir = _make_db()
    try:
        items = [
            NormalizedItem(source_type="rss", source_name="F", url=f"https://x.com/{i}", title=f"Title {i}")
            for i in range(5)
        ]
        with get_conn(db) as conn:
            for it in items:
                upsert_item(conn, it)
            count = conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]
        assert count == 5
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def test_app_state_roundtrip():
    db, tmpdir = _make_db()
    try:
        from src.db import set_app_state, get_app_state
        with get_conn(db) as conn:
            set_app_state(conn, "last_fetch", "2024-01-01T00:00:00Z")
            val = get_app_state(conn, "last_fetch")
        assert val == "2024-01-01T00:00:00Z"
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
