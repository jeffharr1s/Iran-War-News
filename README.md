# Iran War News — Local Intelligence Awareness Tool

**Informational use only.** This tool automatically ingests public news sources,
clusters them into events, scores them, and displays an evolving narrative timeline.
It does not provide emergency, evacuation, or safety advice.

---

## Setup (Windows PowerShell)

### 1. Activate the virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Configure credentials

```powershell
Copy-Item .env.example .env
```

Open `.env` and fill in:
- `REDDIT_CLIENT_ID` / `REDDIT_CLIENT_SECRET` — create a "script" app at https://www.reddit.com/prefs/apps
- `YOUTUBE_API_KEY` — create a project at https://console.cloud.google.com/ and enable YouTube Data API v3

RSS/Atom, GDELT, and official RSS sources work without any API key.

### 4. Run a single refresh cycle

```powershell
python -m src.app refresh-once
```

This fetches all sources, deduplicates, clusters into events, scores confidence/impact,
and updates scenario probabilities. The SQLite database is created automatically at
`data/iran_news.db`.

### 5. Start the web dashboard

```powershell
python -m src.app serve
```

Then open http://127.0.0.1:8000 in your browser.

### 6. Run in continuous mode (background polling)

```powershell
python -m src.app run --interval 300
```

Polls every 5 minutes (or whatever `POLL_INTERVAL_SECONDS` is set to). Press Ctrl+C to stop.

---

## CLI Commands

```
python -m src.app refresh-once          # Single ingest pass
python -m src.app run [--interval N]    # Continuous scheduler
python -m src.app serve [--port 8000]   # FastAPI web UI
python -m src.app export [--hours 72] [--out exports/latest.json]
```

## Web Dashboard Pages

| URL | Description |
|-----|-------------|
| `/brief` | Top 5 events by impact x confidence + scenario probabilities + risk watchlist |
| `/timeline` | All events in reverse chronological order with citations |
| `/event/{id}` | Event detail: items, confidence reasoning, impact keywords |
| `/sources` | Raw ingested items with source type / keyword filters |
| `/outlook` | Scenario probability history with evidence breakdowns |
| `/context` | Background primer: actors, locations, key terms |

---

## Architecture

```
src/
app.py                  CLI entry (typer): run | refresh-once | serve | export
config.py               Env vars + YAML loader
db.py                   SQLite schema + idempotent query helpers
models.py               Pydantic: NormalizedItem, Event, OutlookSnapshot
ingest/
  base.py               BaseConnector ABC
  rss.py                RSS/Atom (feedparser)
  reddit.py             Reddit via PRAW
  gdelt.py              GDELT 2.1 DOC API (no key needed)
  official_statements.py  Aggregates official RSS sources
  youtube.py            YouTube Data API v3
  x_under_development.py  PLACEHOLDER - raises NotImplementedError
cluster/
  dedupe.py             Exact (hash/URL) + similarity (rapidfuzz) dedup
  cluster.py            Time-window + keyword-overlap event clustering
narrative/
  timeline.py           Chronological narrative with citations
  briefing.py           "What matters now" top-5 + risk watchlist
  context.py            Background primer for newcomers
outlook/
  scenarios.py          Scenario definitions (triggers, weights, floors)
  model.py              Rule-based probability computation + history
web/
  main.py               FastAPI routes
  templates/            Jinja2 HTML (dark theme)
  static/style.css      CSS

config/
  feeds.yaml            RSS/Atom feed list
  sources.yaml          Reddit subreddits + GDELT query
  official_sources.yaml Official govt/org sources
  youtube.yaml          YouTube channel IDs
  watchlists.yaml       Keywords, entities, locations, scenario triggers

data/                   SQLite database (auto-created)
exports/                JSON exports (auto-created)
tests/                  pytest unit tests
```

## Running Tests

```powershell
pytest tests/ -v
```

## Configuration Quick Reference

Edit YAML files in `config/` to add/remove feeds, subreddits, or watchlist keywords.
Changes take effect on the next poll cycle without restarting.

| File | Controls |
|------|----------|
| `config/feeds.yaml` | RSS/Atom feeds |
| `config/sources.yaml` | Reddit subreddits + GDELT query |
| `config/official_sources.yaml` | Official govt/org RSS sources |
| `config/youtube.yaml` | YouTube channel IDs |
| `config/watchlists.yaml` | Keywords, entities, locations, scenario triggers |

## Confidence Scale

| Status | Score | Meaning |
|--------|-------|---------|
| Unconfirmed | < 0.40 | Single source, typically social media |
| Developing | 0.40-0.69 | Multiple sources or credible single source |
| Confirmed | >= 0.70 | Official source or strong multi-source corroboration |

## Caveats

- This is a rule-based system, not a trained model. Scenario probabilities are keyword-weighted estimates.
- Source quality varies widely. Always verify claims independently.
- GDELT may return articles in non-English languages.
- Reddit ingestion is skipped if credentials are not configured.
- YouTube ingestion is skipped if YOUTUBE_API_KEY is not set.
