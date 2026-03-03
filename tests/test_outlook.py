"""Tests: scenario outlook model."""
import shutil
import tempfile

from src.db import init_db, get_conn, upsert_event
from src.models import Event, make_event_id
from src.outlook.model import compute_probabilities
from src.outlook.scenarios import SCENARIOS
from datetime import datetime, timezone


def _now():
    return datetime.now(timezone.utc)


def _make_event(headline: str, summary: str = "") -> dict:
    eid = make_event_id([headline])
    return {
        "event_id": eid,
        "headline": headline,
        "summary": summary,
        "first_seen": _now().isoformat(),
        "last_seen": _now().isoformat(),
        "confidence_score": 0.5,
        "status": "Developing",
        "impact_score": 0.5,
        "entities_json": "[]",
        "locations_json": "[]",
        "reasoning_json": "{}",
    }


def test_compute_probabilities_returns_all_scenarios():
    snapshots = compute_probabilities([])
    names = {s.scenario_name for s in snapshots}
    assert names == set(SCENARIOS.keys()), "Must produce one snapshot per scenario"


def test_base_probability_with_no_events():
    snapshots = compute_probabilities([])
    for snap in snapshots:
        defn = SCENARIOS[snap.scenario_name]
        assert snap.probability == defn["base_probability"], (
            f"{snap.scenario_name}: expected base {defn['base_probability']}, got {snap.probability}"
        )


def test_escalation_rises_with_attack_events():
    events = [
        _make_event("Iran fires missile strike at Israeli base"),
        _make_event("Large explosion reported near military base attack"),
    ]
    snapshots = compute_probabilities(events)
    esc = next(s for s in snapshots if s.scenario_name == "regional_escalation")
    assert esc.probability > SCENARIOS["regional_escalation"]["base_probability"], (
        "Attack events should raise escalation probability above base"
    )


def test_de_escalation_rises_with_talks():
    events = [
        _make_event("Iran and US resume ceasefire negotiations in Geneva"),
        _make_event("Diplomatic talks underway for potential agreement"),
    ]
    snapshots = compute_probabilities(events)
    deesc = next(s for s in snapshots if s.scenario_name == "de_escalation")
    assert deesc.probability > SCENARIOS["de_escalation"]["base_probability"]


def test_probability_clamped_to_max():
    # Flood with many positive triggers
    events = [_make_event("massive missile strike attack invasion bomb explosion") for _ in range(100)]
    snapshots = compute_probabilities(events)
    esc = next(s for s in snapshots if s.scenario_name == "regional_escalation")
    defn = SCENARIOS["regional_escalation"]
    assert esc.probability <= defn["base_probability"] + defn["max_boost"]


def test_probability_never_below_floor():
    # Flood with many negative triggers
    events = [_make_event("ceasefire agreement diplomatic talks withdrawal truce") for _ in range(100)]
    snapshots = compute_probabilities(events)
    for snap in snapshots:
        defn = SCENARIOS[snap.scenario_name]
        assert snap.probability >= defn["min_floor"], (
            f"{snap.scenario_name} probability {snap.probability} below floor {defn['min_floor']}"
        )


def test_evidence_contains_matching_events():
    events = [_make_event("Iran fires missile strike at US base")]
    snapshots = compute_probabilities(events)
    esc = next(s for s in snapshots if s.scenario_name == "regional_escalation")
    assert len(esc.evidence.get("positive_events", [])) > 0


def test_outlook_db_roundtrip():
    tmpdir = tempfile.mkdtemp()
    db_path = tmpdir + "/test.db"
    try:
        init_db(db_path)
        from src.db import save_outlook_snapshot, get_outlook_history
        from src.models import OutlookSnapshot
        snap = OutlookSnapshot(
            scenario_name="regional_escalation",
            probability=0.55,
            evidence={"test": True},
        )
        with get_conn(db_path) as conn:
            save_outlook_snapshot(conn, snap)
            history = get_outlook_history(conn, scenario_name="regional_escalation")
        assert len(history) == 1
        assert abs(history[0]["probability"] - 0.55) < 0.001
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
