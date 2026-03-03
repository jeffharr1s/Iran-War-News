"""SQLite schema, connection management, and query helpers.

All writes are idempotent (INSERT OR IGNORE / INSERT OR REPLACE).
WAL mode is enabled for concurrent reads during web serving.
"""
from __future__ import annotations

import json
import logging
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Generator, Optional

from src.models import Event, NormalizedItem, OutlookSnapshot

logger = logging.getLogger(__name__)

# ── Schema ────────────────────────────────────────────────────────────────────

_SCHEMA = """
CREATE TABLE IF NOT EXISTS items (
    item_id     TEXT PRIMARY KEY,
    source_type TEXT NOT NULL,
    source_name TEXT NOT NULL,
    source_ref  TEXT,
    url         TEXT,
    title       TEXT NOT NULL,
    text        TEXT,
    author      TEXT,
    published_at TEXT,
    fetched_at  TEXT NOT NULL,
    raw_json    TEXT,
    raw_text    TEXT,
    tags_json   TEXT,
    media_type  TEXT,
    media_url   TEXT
);
CREATE INDEX IF NOT EXISTS idx_items_published   ON items(published_at);
CREATE INDEX IF NOT EXISTS idx_items_source_type ON items(source_type);
CREATE INDEX IF NOT EXISTS idx_items_url         ON items(url);

CREATE TABLE IF NOT EXISTS events (
    event_id         TEXT PRIMARY KEY,
    headline         TEXT NOT NULL,
    summary          TEXT,
    first_seen       TEXT NOT NULL,
    last_seen        TEXT NOT NULL,
    confidence_score REAL DEFAULT 0.0,
    status           TEXT DEFAULT 'Unconfirmed',
    impact_score     REAL DEFAULT 0.0,
    entities_json    TEXT,
    locations_json   TEXT,
    reasoning_json   TEXT
);
CREATE INDEX IF NOT EXISTS idx_events_first_seen ON events(first_seen);
CREATE INDEX IF NOT EXISTS idx_events_status     ON events(status);

CREATE TABLE IF NOT EXISTS event_items (
    event_id TEXT NOT NULL,
    item_id  TEXT NOT NULL,
    PRIMARY KEY (event_id, item_id),
    FOREIGN KEY (event_id) REFERENCES events(event_id),
    FOREIGN KEY (item_id)  REFERENCES items(item_id)
);
CREATE INDEX IF NOT EXISTS idx_ei_event ON event_items(event_id);
CREATE INDEX IF NOT EXISTS idx_ei_item  ON event_items(item_id);

CREATE TABLE IF NOT EXISTS outlook_history (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    ts            TEXT NOT NULL,
    scenario_name TEXT NOT NULL,
    probability   REAL NOT NULL,
    evidence_json TEXT
);
CREATE INDEX IF NOT EXISTS idx_outlook_ts       ON outlook_history(ts);
CREATE INDEX IF NOT EXISTS idx_outlook_scenario ON outlook_history(scenario_name);

CREATE TABLE IF NOT EXISTS app_state (
    key   TEXT PRIMARY KEY,
    value TEXT
);
"""


# ── Initialisation ────────────────────────────────────────────────────────────

def init_db(db_path: str) -> None:
    """Create tables if they don't exist."""
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.executescript(_SCHEMA)
        conn.commit()
    logger.info("Database ready: %s", db_path)


# ── Connection context manager ────────────────────────────────────────────────

@contextmanager
def get_conn(db_path: str) -> Generator[sqlite3.Connection, None, None]:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# ── Item helpers ─────────────────────────────────────────────────────────────

def upsert_item(conn: sqlite3.Connection, item: NormalizedItem) -> bool:
    """Store item; return True if newly inserted, False if already present."""
    existing = conn.execute(
        "SELECT item_id FROM items WHERE item_id = ?", (item.item_id,)
    ).fetchone()
    if existing:
        return False
    conn.execute(
        """INSERT OR IGNORE INTO items
           (item_id, source_type, source_name, source_ref, url, title, text,
            author, published_at, fetched_at, raw_json, raw_text, tags_json,
            media_type, media_url)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (
            item.item_id, item.source_type, item.source_name, item.source_ref,
            item.url, item.title, item.text, item.author,
            item.published_at.isoformat() if item.published_at else None,
            item.fetched_at.isoformat(),
            item.raw_json, item.raw_text, item.tags_json,
            item.media_type, item.media_url,
        ),
    )
    return True


def get_recent_items(
    conn: sqlite3.Connection,
    hours: int = 48,
    source_type: Optional[str] = None,
    limit: int = 500,
) -> list[dict]:
    since = (
        datetime.utcnow()
        .replace(microsecond=0)
        .isoformat()
    )
    # SQLite datetime arithmetic
    query = """
        SELECT * FROM items
        WHERE datetime(published_at) >= datetime('now', ?)
        {src_filter}
        ORDER BY published_at DESC
        LIMIT ?
    """.format(src_filter=f"AND source_type = ?" if source_type else "")
    params: list[Any] = [f"-{hours} hours"]
    if source_type:
        params.append(source_type)
    params.append(limit)
    rows = conn.execute(query, params).fetchall()
    return [dict(r) for r in rows]


def get_items_by_ids(conn: sqlite3.Connection, item_ids: list[str]) -> list[dict]:
    if not item_ids:
        return []
    placeholders = ",".join("?" * len(item_ids))
    rows = conn.execute(
        f"SELECT * FROM items WHERE item_id IN ({placeholders})", item_ids
    ).fetchall()
    return [dict(r) for r in rows]


def get_all_item_ids_and_urls(conn: sqlite3.Connection) -> list[tuple[str, Optional[str]]]:
    rows = conn.execute("SELECT item_id, url FROM items").fetchall()
    return [(r["item_id"], r["url"]) for r in rows]


# ── Event helpers ─────────────────────────────────────────────────────────────

def upsert_event(conn: sqlite3.Connection, event: Event) -> None:
    conn.execute(
        """INSERT OR REPLACE INTO events
           (event_id, headline, summary, first_seen, last_seen,
            confidence_score, status, impact_score,
            entities_json, locations_json, reasoning_json)
           VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
        (
            event.event_id, event.headline, event.summary,
            event.first_seen.isoformat(), event.last_seen.isoformat(),
            event.confidence_score, event.status, event.impact_score,
            event.entities_json, event.locations_json, event.reasoning_json,
        ),
    )


def link_items_to_event(conn: sqlite3.Connection, event_id: str, item_ids: list[str]) -> None:
    conn.executemany(
        "INSERT OR IGNORE INTO event_items (event_id, item_id) VALUES (?,?)",
        [(event_id, iid) for iid in item_ids],
    )


def get_recent_events(conn: sqlite3.Connection, hours: int = 72, limit: int = 200) -> list[dict]:
    rows = conn.execute(
        """SELECT * FROM events
           WHERE datetime(first_seen) >= datetime('now', ?)
           ORDER BY first_seen DESC LIMIT ?""",
        (f"-{hours} hours", limit),
    ).fetchall()
    return [dict(r) for r in rows]


def get_event_by_id(conn: sqlite3.Connection, event_id: str) -> Optional[dict]:
    row = conn.execute("SELECT * FROM events WHERE event_id = ?", (event_id,)).fetchone()
    return dict(row) if row else None


def get_items_for_event(conn: sqlite3.Connection, event_id: str) -> list[dict]:
    rows = conn.execute(
        """SELECT i.* FROM items i
           JOIN event_items ei ON i.item_id = ei.item_id
           WHERE ei.event_id = ?
           ORDER BY i.published_at DESC""",
        (event_id,),
    ).fetchall()
    return [dict(r) for r in rows]


def get_all_events(conn: sqlite3.Connection, limit: int = 1000) -> list[dict]:
    rows = conn.execute(
        "SELECT * FROM events ORDER BY first_seen DESC LIMIT ?", (limit,)
    ).fetchall()
    return [dict(r) for r in rows]


# ── Outlook helpers ───────────────────────────────────────────────────────────

def save_outlook_snapshot(conn: sqlite3.Connection, snap: OutlookSnapshot) -> None:
    conn.execute(
        """INSERT INTO outlook_history (ts, scenario_name, probability, evidence_json)
           VALUES (?,?,?,?)""",
        (snap.ts.isoformat(), snap.scenario_name, snap.probability, snap.evidence_json),
    )


def get_outlook_history(
    conn: sqlite3.Connection,
    scenario_name: Optional[str] = None,
    limit: int = 200,
) -> list[dict]:
    if scenario_name:
        rows = conn.execute(
            """SELECT * FROM outlook_history WHERE scenario_name = ?
               ORDER BY ts DESC LIMIT ?""",
            (scenario_name, limit),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM outlook_history ORDER BY ts DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(r) for r in rows]


def get_latest_outlook(conn: sqlite3.Connection) -> dict[str, dict]:
    """Return the most-recent snapshot per scenario."""
    rows = conn.execute(
        """SELECT oh.* FROM outlook_history oh
           INNER JOIN (
               SELECT scenario_name, MAX(ts) AS max_ts
               FROM outlook_history GROUP BY scenario_name
           ) latest ON oh.scenario_name = latest.scenario_name AND oh.ts = latest.max_ts
           ORDER BY oh.scenario_name"""
    ).fetchall()
    result: dict[str, dict] = {}
    for r in rows:
        d = dict(r)
        result[d["scenario_name"]] = d
    return result


# ── App state ─────────────────────────────────────────────────────────────────

def get_app_state(conn: sqlite3.Connection, key: str) -> Optional[str]:
    row = conn.execute("SELECT value FROM app_state WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else None


def set_app_state(conn: sqlite3.Connection, key: str, value: str) -> None:
    conn.execute(
        "INSERT OR REPLACE INTO app_state (key, value) VALUES (?,?)", (key, value)
    )
