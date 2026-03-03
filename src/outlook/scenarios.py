"""Scenario definitions for the outlook model.

Each scenario has:
- display_name, description
- base_probability: prior before any evidence
- positive_triggers: keywords that raise probability
- negative_triggers: keywords that lower probability
- positive_weight / negative_weight: per-event adjustment
- max_boost: maximum cumulative boost above base
- min_floor: probability cannot fall below this
"""
from __future__ import annotations

SCENARIOS: dict[str, dict] = {
    "regional_escalation": {
        "display_name": "Regional Escalation",
        "description": (
            "The conflict broadens to involve additional regional actors, "
            "territories, or escalates in intensity beyond current hostilities."
        ),
        "base_probability": 0.35,
        "positive_triggers": [
            "strike", "attack", "missile", "airstrike", "retaliation",
            "escalate", "bomb", "explosion", "invasion", "deployed",
            "naval strike", "bombardment", "warship", "mobilized",
        ],
        "negative_triggers": [
            "ceasefire", "negotiations", "talks", "de-escalation",
            "agreement", "diplomatic", "withdraw", "truce",
        ],
        "positive_weight": 0.05,
        "negative_weight": 0.04,
        "max_boost": 0.45,
        "min_floor": 0.05,
    },
    "us_allied_retaliation": {
        "display_name": "Retaliation Against US / Allied Assets",
        "description": (
            "Iranian proxies or Iran directly conducts attacks on US military "
            "installations, personnel, or allied assets in the region."
        ),
        "base_probability": 0.25,
        "positive_triggers": [
            "US forces", "american military", "military base", "aircraft carrier",
            "drone attack", "Houthi", "Hezbollah", "proxy attack",
            "base attack", "CENTCOM", "Al Udeid",
        ],
        "negative_triggers": [
            "ceasefire", "withdrawal", "de-escalation", "truce", "diplomacy",
        ],
        "positive_weight": 0.06,
        "negative_weight": 0.03,
        "max_boost": 0.45,
        "min_floor": 0.05,
    },
    "de_escalation": {
        "display_name": "De-escalation / Ceasefire Signals",
        "description": (
            "Credible diplomatic progress, ceasefire initiatives, or signals "
            "that reduce the immediate risk of armed conflict."
        ),
        "base_probability": 0.20,
        "positive_triggers": [
            "ceasefire", "negotiations", "talks", "diplomatic", "agreement",
            "withdraw", "truce", "envoy", "summit", "resolution", "sanctions relief",
        ],
        "negative_triggers": [
            "strike", "attack", "missile", "escalate", "retaliation", "invasion",
        ],
        "positive_weight": 0.06,
        "negative_weight": 0.04,
        "max_boost": 0.40,
        "min_floor": 0.02,
    },
    "regime_instability": {
        "display_name": "Regime Instability",
        "description": (
            "Internal political or social pressure within Iran that could affect "
            "the regime's decision-making or cohesion. [ANALYSIS]"
        ),
        "base_probability": 0.18,
        "positive_triggers": [
            "protest", "unrest", "uprising", "opposition", "crackdown",
            "dissent", "instability", "riot", "revolution", "strike",
        ],
        "negative_triggers": [
            "stability", "unity", "consolidation", "order restored",
        ],
        "positive_weight": 0.05,
        "negative_weight": 0.03,
        "max_boost": 0.35,
        "min_floor": 0.05,
    },
}
