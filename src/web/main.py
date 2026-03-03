"""FastAPI web application — Iran War News local dashboard."""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from src.config import config
from src.db import (
    get_conn,
    get_event_by_id,
    get_items_for_event,
    get_latest_outlook,
    get_outlook_history,
    get_recent_events,
    get_recent_items,
)
from src.narrative.bias import (
    enrich_items_with_bias,
    generate_event_writeup,
    get_credibility,
    get_source_bias,
)
from src.narrative.briefing import generate_briefing
from src.narrative.context import generate_context
from src.narrative.historical import CATEGORIES, EXPLAINERS, get_milestones_by_category
from src.narrative.money import (
    ARMS_EXPORTERS,
    DEFENSE_CONTRACTORS,
    FINANCIAL_IMPACT,
    count_contractor_mentions,
)
from src.narrative.timeline import generate_timeline
from src.outlook.scenarios import SCENARIOS

logger = logging.getLogger(__name__)

_HERE = Path(__file__).parent
app = FastAPI(title="Iran War News", docs_url=None, redoc_url=None)
app.mount("/static", StaticFiles(directory=str(_HERE / "static")), name="static")
templates = Jinja2Templates(directory=str(_HERE / "templates"))


def _db():
    return config.db_path


# ── Helpers ───────────────────────────────────────────────────────────────────

def _items_by_event(conn, events: list[dict]) -> dict[str, list[dict]]:
    result: dict[str, list[dict]] = {}
    for ev in events:
        result[ev["event_id"]] = get_items_for_event(conn, ev["event_id"])
    return result


def _parse_json_field(row: dict, field: str) -> list:
    try:
        return json.loads(row.get(field) or "[]")
    except Exception:
        return []


def _enrich_event(ev: dict) -> dict:
    ev = dict(ev)
    ev["entities"] = _parse_json_field(ev, "entities_json")
    ev["locations"] = _parse_json_field(ev, "locations_json")
    reasoning_raw = ev.get("reasoning_json") or "{}"
    try:
        ev["reasoning"] = json.loads(reasoning_raw)
    except Exception:
        ev["reasoning"] = {}
    return ev


def _add_bias_and_credibility(ev: dict, items: list[dict]) -> dict:
    """Attach bias info, credibility tier, and write-up to an event dict."""
    enriched_items = enrich_items_with_bias(items)
    source_biases = [it["bias"] for it in enriched_items]
    ev["items_enriched"] = enriched_items
    ev["credibility"] = get_credibility(ev.get("confidence_score", 0.0), source_biases)
    ev["writeup"] = generate_event_writeup(ev, items, source_biases)

    # Dominant bias: most common bias_key among sources
    from collections import Counter
    bias_counts = Counter(b.get("bias_key", "independent") for b in source_biases)
    dominant_key = bias_counts.most_common(1)[0][0] if bias_counts else "independent"
    from src.narrative.bias import BIAS_META
    ev["dominant_bias"] = BIAS_META.get(dominant_key, BIAS_META["independent"])
    ev["dominant_bias"]["key"] = dominant_key

    return ev


# ── Routes ────────────────────────────────────────────────────────────────────

@app.get("/", include_in_schema=False)
async def root():
    return RedirectResponse(url="/brief")


@app.get("/brief", response_class=HTMLResponse)
async def brief(request: Request):
    with get_conn(_db()) as conn:
        events_raw = get_recent_events(conn, hours=72, limit=100)
        ibe = _items_by_event(conn, events_raw)
        outlook_latest = get_latest_outlook(conn)
        watchlists = config.watchlists()

    events = [_enrich_event(e) for e in events_raw]
    briefing = generate_briefing(events, ibe, outlook_latest, watchlists)

    # Enrich top events with bias + write-up
    enriched_top: list[dict] = []
    for ev_brief in briefing["top_events"]:
        ev_full = next((e for e in events if e["event_id"] == ev_brief["event_id"]), None)
        if ev_full:
            items = ibe.get(ev_brief["event_id"], [])
            ev_full = _add_bias_and_credibility(ev_full, items)
            ev_brief = {**ev_brief, **{
                "credibility": ev_full["credibility"],
                "writeup": ev_full["writeup"],
                "dominant_bias": ev_full["dominant_bias"],
                "items_enriched": ev_full["items_enriched"],
            }}
        enriched_top.append(ev_brief)
    briefing["top_events"] = enriched_top

    return templates.TemplateResponse(
        "brief.html",
        {"request": request, "briefing": briefing, "page": "brief"},
    )


@app.get("/timeline", response_class=HTMLResponse)
async def timeline(
    request: Request,
    hours: int = Query(72, ge=1, le=720),
    cat: str = Query("all"),
):
    with get_conn(_db()) as conn:
        events_raw = get_recent_events(conn, hours=hours, limit=300)
        ibe = _items_by_event(conn, events_raw)

    events = [_enrich_event(e) for e in events_raw]
    entries = generate_timeline(events, ibe)

    # Attach bias + write-up to each timeline entry
    ev_lookup = {e["event_id"]: e for e in events}
    enriched_entries: list[dict] = []
    for entry in entries:
        ev = ev_lookup.get(entry["event_id"], {})
        items = ibe.get(entry["event_id"], [])
        entry = dict(entry)
        entry["credibility"] = get_credibility(
            ev.get("confidence_score", 0.0),
            [get_source_bias(it.get("source_name", ""), it.get("source_type", "")) for it in items],
        )
        entry["writeup"] = generate_event_writeup(ev, items, [
            get_source_bias(it.get("source_name", ""), it.get("source_type", "")) for it in items
        ])
        entry["items_enriched"] = enrich_items_with_bias(items)
        enriched_entries.append(entry)

    # Historical arc (static milestones)
    milestones = get_milestones_by_category(cat)

    # Scenario outlook for "What's Next" section
    with get_conn(_db()) as conn:
        outlook_latest = get_latest_outlook(conn)
    from src.narrative.briefing import _build_scenario_display
    scenario_display = _build_scenario_display(outlook_latest)

    return templates.TemplateResponse(
        "timeline.html",
        {
            "request": request,
            "entries": enriched_entries,
            "hours": hours,
            "page": "timeline",
            "milestones": milestones,
            "categories": CATEGORIES,
            "selected_cat": cat,
            "explainers": EXPLAINERS,
            "scenarios": scenario_display,
        },
    )


@app.get("/event/{event_id}", response_class=HTMLResponse)
async def event_detail(request: Request, event_id: str):
    with get_conn(_db()) as conn:
        ev = get_event_by_id(conn, event_id)
        if not ev:
            raise HTTPException(status_code=404, detail="Event not found")
        items = get_items_for_event(conn, event_id)

    ev = _enrich_event(ev)
    ev = _add_bias_and_credibility(ev, items)
    conf_reasoning = ev["reasoning"].get("confidence", {})
    impact_reasoning = ev["reasoning"].get("impact", {})

    return templates.TemplateResponse(
        "event_detail.html",
        {
            "request": request,
            "event": ev,
            "items": ev["items_enriched"],
            "conf_reasoning": conf_reasoning,
            "impact_reasoning": impact_reasoning,
            "page": "timeline",
        },
    )


@app.get("/sources", response_class=HTMLResponse)
async def sources(
    request: Request,
    source_type: Optional[str] = Query(None),
    keyword: Optional[str] = Query(None),
    hours: int = Query(24, ge=1, le=720),
    limit: int = Query(200, ge=1, le=1000),
):
    with get_conn(_db()) as conn:
        rows = get_recent_items(conn, hours=hours, source_type=source_type, limit=limit)

    if keyword:
        kw = keyword.lower()
        rows = [r for r in rows if kw in (r.get("title") or "").lower() or kw in (r.get("text") or "").lower()]

    source_types = sorted({r.get("source_type", "") for r in rows if r.get("source_type")})
    enriched = enrich_items_with_bias(rows)

    return templates.TemplateResponse(
        "sources.html",
        {
            "request": request,
            "items": enriched,
            "source_types": source_types,
            "selected_type": source_type,
            "keyword": keyword or "",
            "hours": hours,
            "page": "sources",
        },
    )


@app.get("/outlook", response_class=HTMLResponse)
async def outlook(request: Request):
    with get_conn(_db()) as conn:
        latest = get_latest_outlook(conn)
        history_by_scenario: dict[str, list[dict]] = {}
        for scenario_name in SCENARIOS:
            history_by_scenario[scenario_name] = get_outlook_history(
                conn, scenario_name=scenario_name, limit=50
            )

    scenario_display = []
    for name, defn in SCENARIOS.items():
        snap = latest.get(name, {})
        history = history_by_scenario.get(name, [])
        sparkline = [round(h["probability"] * 100) for h in reversed(history[:20])]
        evidence = {}
        try:
            evidence = json.loads(snap.get("evidence_json") or "{}")
        except Exception:
            pass
        scenario_display.append({
            "name": name,
            "display_name": defn["display_name"],
            "description": defn["description"],
            "probability": snap.get("probability", defn["base_probability"]),
            "probability_pct": f"{snap.get('probability', defn['base_probability']) * 100:.0f}%",
            "ts": snap.get("ts", ""),
            "sparkline": sparkline,
            "evidence": evidence,
        })

    return templates.TemplateResponse(
        "outlook.html",
        {"request": request, "scenarios": scenario_display, "page": "outlook"},
    )


@app.get("/context", response_class=HTMLResponse)
async def context_page(request: Request):
    with get_conn(_db()) as conn:
        events_raw = get_recent_events(conn, hours=168, limit=500)

    events = [_enrich_event(e) for e in events_raw]
    watchlists = config.watchlists()
    ctx = generate_context(events, watchlists)

    return templates.TemplateResponse(
        "context.html",
        {"request": request, "ctx": ctx, "page": "context"},
    )


@app.get("/money", response_class=HTMLResponse)
async def money(request: Request):
    with get_conn(_db()) as conn:
        recent_items = get_recent_items(conn, hours=168, limit=500)

    contractors_with_mentions = count_contractor_mentions(recent_items)

    return templates.TemplateResponse(
        "money.html",
        {
            "request": request,
            "contractors": contractors_with_mentions,
            "arms_exporters": ARMS_EXPORTERS,
            "financial_impact": FINANCIAL_IMPACT,
            "page": "money",
        },
    )


@app.get("/api/status")
async def api_status():
    with get_conn(_db()) as conn:
        from src.db import get_app_state
        item_count = conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]
        event_count = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
        latest_fetch = get_app_state(conn, "last_global_fetch")

    return JSONResponse({
        "status": "ok",
        "items": item_count,
        "events": event_count,
        "last_fetch": latest_fetch,
        "db_path": config.db_path,
    })
