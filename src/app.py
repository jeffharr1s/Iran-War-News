"""Iran War News — CLI entry point.

Commands:
  python -m src.app run            Continuous scheduler (Ctrl+C to stop)
  python -m src.app refresh-once   Single ingest + cluster + outlook pass
  python -m src.app export         Export events to JSON
  python -m src.app serve          Start the FastAPI web server
"""
from __future__ import annotations

import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import typer
import uvicorn
from apscheduler.schedulers.blocking import BlockingScheduler

from src.cluster.cluster import build_or_update_event, cluster_new_items
from src.cluster.dedupe import deduplicate
from src.config import config
from src.db import (
    get_all_events,
    get_all_item_ids_and_urls,
    get_conn,
    get_recent_events,
    get_recent_items,
    init_db,
    link_items_to_event,
    set_app_state,
    upsert_event,
    upsert_item,
)
from src.ingest.gdelt import GDELTConnector
from src.ingest.official_statements import OfficialStatementsConnector
from src.ingest.reddit import RedditConnector
from src.ingest.rss import build_rss_connectors
from src.ingest.youtube import YouTubeConnector
from src.ingest.x_under_development import XConnector
from src.models import NormalizedItem
from src.outlook.model import run_outlook_update

app = typer.Typer(help="Iran War News — local intelligence awareness tool.")

_LOG_FORMAT = "%(asctime)s %(levelname)-8s [%(name)s] %(message)s"


def _setup_logging(level: str = "INFO") -> None:
    logging.basicConfig(
        stream=sys.stdout,
        level=getattr(logging, level.upper(), logging.INFO),
        format=_LOG_FORMAT,
    )
    # Quiet down noisy libraries
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("prawcore").setLevel(logging.WARNING)


def _build_connectors():
    connectors = []
    connectors.extend(build_rss_connectors())
    connectors.append(GDELTConnector())
    connectors.append(OfficialStatementsConnector())
    connectors.append(RedditConnector())
    connectors.append(YouTubeConnector())
    # X is under development — always added but safe_fetch() returns [] unless enabled
    connectors.append(XConnector())
    return connectors


def _ingest_cycle(db_path: str) -> dict:
    """Run one full ingest + dedup + cluster + outlook cycle. Returns stats."""
    logger = logging.getLogger("ingest_cycle")
    stats = {
        "fetched": 0,
        "new_items": 0,
        "new_events": 0,
        "updated_events": 0,
        "ts": datetime.now(timezone.utc).isoformat(),
    }

    # ── Fetch from all connectors ────────────────────────────────────────────
    connectors = _build_connectors()
    raw_items: list[NormalizedItem] = []
    for c in connectors:
        raw_items.extend(c.safe_fetch())
    stats["fetched"] = len(raw_items)
    logger.info("Fetched %d raw item(s) from %d connector(s)", len(raw_items), len(connectors))

    if not raw_items:
        return stats

    # ── Deduplicate ──────────────────────────────────────────────────────────
    with get_conn(db_path) as conn:
        existing = get_all_item_ids_and_urls(conn)

    existing_ids = {eid for eid, _ in existing}
    existing_urls = {url for _, url in existing if url}

    # Build reference titles from recent items for similarity check
    with get_conn(db_path) as conn:
        recent = get_recent_items(conn, hours=config.cluster_time_window_hours * 2, limit=2000)
    ref_titles = [r["title"] for r in recent if r.get("title")]

    unique_items = deduplicate(raw_items, existing_ids, existing_urls, ref_titles)
    stats["new_items"] = len(unique_items)
    logger.info("After dedup: %d new unique item(s)", len(unique_items))

    if not unique_items:
        _save_fetch_time(db_path)
        return stats

    # ── Store new items ──────────────────────────────────────────────────────
    with get_conn(db_path) as conn:
        for item in unique_items:
            upsert_item(conn, item)

    # ── Cluster into events ──────────────────────────────────────────────────
    with get_conn(db_path) as conn:
        existing_events = get_recent_events(conn, hours=config.cluster_time_window_hours * 3, limit=500)

    assignments = cluster_new_items(unique_items, existing_events)

    with get_conn(db_path) as conn:
        for existing_event_id, item_group in assignments:
            if not item_group:
                continue

            if existing_event_id:
                # Update existing event
                ev_row = next((e for e in existing_events if e["event_id"] == existing_event_id), None)
                event = build_or_update_event(item_group, ev_row)
                upsert_event(conn, event)
                link_items_to_event(conn, event.event_id, [it.item_id for it in item_group])
                stats["updated_events"] += 1
            else:
                # Create new event
                event = build_or_update_event(item_group, None)
                upsert_event(conn, event)
                link_items_to_event(conn, event.event_id, [it.item_id for it in item_group])
                stats["new_events"] += 1

    logger.info(
        "Events: %d new, %d updated", stats["new_events"], stats["updated_events"]
    )

    # ── Update scenario outlook ──────────────────────────────────────────────
    run_outlook_update(db_path)

    _save_fetch_time(db_path)
    return stats


def _save_fetch_time(db_path: str) -> None:
    with get_conn(db_path) as conn:
        set_app_state(conn, "last_global_fetch", datetime.now(timezone.utc).isoformat())


# ── CLI Commands ──────────────────────────────────────────────────────────────

@app.command("refresh-once")
def refresh_once(
    log_level: str = typer.Option("INFO", envvar="LOG_LEVEL", help="Log level"),
):
    """Run one ingest + cluster + outlook cycle, then exit."""
    _setup_logging(log_level)
    logger = logging.getLogger("refresh-once")

    init_db(config.db_path)
    logger.info("Starting single refresh cycle ...")
    stats = _ingest_cycle(config.db_path)
    logger.info(
        "Done. fetched=%d new_items=%d new_events=%d updated_events=%d",
        stats["fetched"], stats["new_items"], stats["new_events"], stats["updated_events"],
    )


@app.command("run")
def run_continuous(
    interval: int = typer.Option(
        None, "--interval", "-i",
        help="Poll interval in seconds (overrides POLL_INTERVAL_SECONDS)",
    ),
    log_level: str = typer.Option("INFO", envvar="LOG_LEVEL"),
):
    """Run the ingest scheduler continuously (Ctrl+C to stop)."""
    _setup_logging(log_level)
    logger = logging.getLogger("scheduler")

    poll_interval = interval or config.poll_interval
    init_db(config.db_path)

    logger.info("Continuous mode - polling every %ds (Ctrl+C to stop)", poll_interval)

    # Run once immediately before handing off to scheduler
    _ingest_cycle(config.db_path)

    scheduler = BlockingScheduler()
    scheduler.add_job(
        _ingest_cycle,
        "interval",
        seconds=poll_interval,
        args=[config.db_path],
        id="ingest_cycle",
        max_instances=1,
        coalesce=True,
    )
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler stopped.")


@app.command("serve")
def serve(
    host: str = typer.Option(None, help="Bind host (default from config)"),
    port: int = typer.Option(None, help="Bind port (default from config)"),
    log_level: str = typer.Option("info", envvar="LOG_LEVEL"),
    reload: bool = typer.Option(False, "--reload", help="Auto-reload on code change"),
):
    """Start the FastAPI web dashboard (http://127.0.0.1:8000 by default)."""
    _setup_logging(log_level.upper())
    init_db(config.db_path)
    uvicorn.run(
        "src.web.main:app",
        host=host or config.host,
        port=port or config.port,
        log_level=log_level.lower(),
        reload=reload,
    )


@app.command("export")
def export_data(
    fmt: str = typer.Option("json", "--format", "-f", help="Output format (json)"),
    out: Path = typer.Option(
        Path("exports/latest.json"),
        "--out", "-o",
        help="Output file path",
    ),
    hours: int = typer.Option(72, "--hours", help="Event window to export"),
    log_level: str = typer.Option("INFO", envvar="LOG_LEVEL"),
):
    """Export recent events and their items to JSON."""
    _setup_logging(log_level)
    logger = logging.getLogger("export")

    init_db(config.db_path)

    with get_conn(config.db_path) as conn:
        events = get_recent_events(conn, hours=hours, limit=1000)
        output = []
        for ev in events:
            from src.db import get_items_for_event
            items = get_items_for_event(conn, ev["event_id"])
            ev_dict = dict(ev)
            ev_dict["items"] = [dict(it) for it in items]
            output.append(ev_dict)

    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(
            {
                "exported_at": datetime.now(timezone.utc).isoformat(),
                "event_count": len(output),
                "hours": hours,
                "events": output,
            },
            fh,
            indent=2,
            default=str,
        )
    logger.info("Exported %d event(s) to %s", len(output), out)


if __name__ == "__main__":
    app()
