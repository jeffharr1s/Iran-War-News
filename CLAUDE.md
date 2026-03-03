# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Environment Setup

```bash
# Activate virtual environment (bash/Git Bash on Windows)
source .venv/Scripts/activate

# Install dependencies
pip install -r requirements.txt

# Copy env template
cp .env.example .env  # then fill in API keys
```

## Common Commands

```bash
# Single ingest + cluster + outlook pass
python -m src.app refresh-once

# Continuous scheduler (Ctrl+C to stop)
python -m src.app run --interval 300

# Start the web dashboard (http://127.0.0.1:8000)
python -m src.app serve

# Export recent events to JSON
python -m src.app export --hours 72 --out exports/latest.json

# Run all tests
pytest tests/ -v

# Run a single test file
pytest tests/test_dedupe.py -v

# Run a single test by name
pytest tests/test_outlook.py::test_de_escalation_rises_with_talks -v
```

## Architecture

**Data flow:** Connectors → Dedup → Cluster → Score → Narrative → FastAPI UI

```
src/
  app.py                 CLI (typer): refresh-once | run | serve | export
  config.py              AppConfig class; YAML loaders and env vars
  db.py                  SQLite schema + all query helpers (idempotent)
  models.py              NormalizedItem, Event, OutlookSnapshot (Pydantic v2)

  ingest/
    base.py              BaseConnector ABC with safe_fetch() error wrapper
    rss.py               feedparser; one RSSConnector per feeds.yaml entry
    reddit.py            PRAW; searches subreddits from sources.yaml
    gdelt.py             GDELT 2.1 DOC API (no key required)
    official_statements.py  Wraps enabled official RSS sources as source_type="official"
    youtube.py           YouTube Data API v3; skipped if YOUTUBE_API_KEY absent
    x_under_development.py  Scaffold only — raises NotImplementedError

  cluster/
    dedupe.py            Pass 1: exact (item_id/URL hash). Pass 2: rapidfuzz similarity.
    cluster.py           Greedy time-window + keyword-overlap grouping into Events.
                         Also: compute_confidence(), compute_impact(), status_from_confidence()

  narrative/
    timeline.py          generate_timeline() → list[dict] + Markdown export
    briefing.py          generate_briefing() → top-5 events + scenarios + risk watchlist
    context.py           generate_context() → actors, locations, key terms

  outlook/
    scenarios.py         SCENARIOS dict: triggers, weights, base_probability, floor, max_boost
    model.py             compute_probabilities() + run_outlook_update() (DB persist)

  web/
    main.py              FastAPI: /brief /timeline /event/{id} /sources /outlook /context
    templates/           Jinja2; base.html inherited by all pages
    static/style.css     Dark-theme CSS (no external CDN required)

config/                  YAML files — reload on next poll without restart
  feeds.yaml             RSS/Atom feed list
  sources.yaml           Reddit subreddits + GDELT query terms
  official_sources.yaml  Official govt/org sources (disabled entries have TODO comments)
  youtube.yaml           YouTube channel IDs
  watchlists.yaml        Keywords (high/medium/low impact), entities, locations, scenario_triggers

data/iran_news.db        SQLite (auto-created). Tables: items, events, event_items,
                         outlook_history, app_state
tests/                   pytest; uses tempfile DBs — no live network calls required
```

## Key Design Decisions

- **item_id**: SHA-256 of URL (if present) or `title|source_name|published_at`. Ensures idempotent ingestion.
- **Confidence base**: `max(source_weight)` over all items in event, not average. Corroboration adds up to +0.25 on top.
- **Source weights**: official=1.0, rss=0.8, gdelt=0.6, youtube=0.55, reddit=0.3, x=0.2.
- **Status thresholds**: Unconfirmed < 0.40, Developing 0.40–0.69, Confirmed ≥ 0.70 (env-configurable).
- **Scenario model**: purely rule-based keyword counting; no ML. Probability = base + Σ(trigger hits × weight), clamped to [floor, base+max_boost].
- **X connector**: always registered but `safe_fetch()` catches `NotImplementedError` and returns []. Enable via `X_CONNECTOR_ENABLED=true`.
- **DB writes**: all `INSERT OR IGNORE` / `INSERT OR REPLACE` — safe to re-run.
- **Web server runs independently of the scheduler** — run `serve` and `run` in separate terminals.

## Environment Variables (key ones)

| Variable | Default | Notes |
|----------|---------|-------|
| `REDDIT_CLIENT_ID/SECRET` | — | Required for Reddit |
| `YOUTUBE_API_KEY` | — | Required for YouTube |
| `POLL_INTERVAL_SECONDS` | 300 | Scheduler interval |
| `CLUSTER_TIME_WINDOW_HOURS` | 6 | Event grouping window |
| `DEDUPE_SIMILARITY_THRESHOLD` | 85 | rapidfuzz score 0-100 |
| `CONFIDENCE_CONFIRMED` | 0.70 | Threshold for Confirmed status |
| `DB_PATH` | data/iran_news.db | SQLite file location |
