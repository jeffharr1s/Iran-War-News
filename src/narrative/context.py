"""Context primer generator.

Produces an evolving background summary for newcomers:
- Active actors (entities with >= N mentions in recent events)
- Key locations
- Key terms from the watchlist that have appeared recently
- Labeled as [ANALYSIS] where interpretive
"""
from __future__ import annotations

import json
import logging
from collections import Counter
from datetime import datetime

logger = logging.getLogger(__name__)

_ANALYSIS_LABEL = "[ANALYSIS — interpretive summary, not a factual claim]"

_ACTOR_DESCRIPTIONS: dict[str, str] = {
    "Iran": "Islamic Republic of Iran; government led by Supreme Leader Khamenei.",
    "IRGC": "Islamic Revolutionary Guard Corps — Iran's ideological military force.",
    "Hezbollah": "Lebanese Shia militant group and political party; Iranian proxy.",
    "Houthi": "Yemeni Houthi movement (Ansar Allah); controls northern Yemen.",
    "Hamas": "Palestinian militant group controlling Gaza; designated terrorist org by US/EU.",
    "Israel": "State of Israel; IDF is its military force.",
    "IDF": "Israel Defense Forces.",
    "United States": "US military presence via CENTCOM; key regional actor.",
    "CENTCOM": "US Central Command — oversees US military operations in the Middle East.",
    "NATO": "North Atlantic Treaty Organization; includes US and key European allies.",
    "IAEA": "International Atomic Energy Agency — monitors Iran's nuclear program.",
    "Russia": "Provides diplomatic cover to Iran; arms supplier.",
    "China": "Major Iranian oil customer; provides economic lifeline under sanctions.",
    "Saudi Arabia": "Regional rival to Iran; Sunni-led Gulf monarchy.",
    "UAE": "United Arab Emirates; Gulf state with US military bases.",
}

_LOCATION_DESCRIPTIONS: dict[str, str] = {
    "Strait of Hormuz": "Critical oil chokepoint — ~20% of global oil supply transits here.",
    "Persian Gulf": "Enclosed sea; hosts US Fifth Fleet and major Gulf state oil infrastructure.",
    "Red Sea": "Key shipping lane from Suez Canal; Houthi attacks have targeted it.",
    "Natanz": "Primary Iranian uranium enrichment facility.",
    "Fordow": "Iranian enrichment site buried underground; harder to strike.",
    "Isfahan": "Major Iranian city; hosts defense industries.",
    "Al Udeid Air Base": "USAF's largest Middle East base, in Qatar.",
    "Bab el-Mandeb": "Strait connecting Red Sea to Gulf of Aden; shipping chokepoint.",
}

_TERM_DESCRIPTIONS: dict[str, str] = {
    "nuclear": "Iran's nuclear program; JCPOA negotiations have stalled.",
    "JCPOA": "Joint Comprehensive Plan of Action — 2015 nuclear deal, currently non-functional.",
    "sanctions": "US and EU sanctions targeting Iran's economy, especially oil exports.",
    "proxy": "Iran arms and funds proxy forces (Hezbollah, Hamas, Houthis, Iraqi militias).",
    "ballistic": "Ballistic missiles — Iran has one of the largest arsenals in the region.",
    "drone": "Iran manufactures and exports armed drones (Shahed series).",
}


def generate_context(events: list[dict], watchlists: dict) -> dict:
    """
    Return a context primer dict:
      - active_actors: list of {name, description, mention_count}
      - key_locations: list of {name, description, mention_count}
      - key_terms: list of {term, description}
      - note
    """
    entity_counter: Counter = Counter()
    location_counter: Counter = Counter()
    keyword_counter: Counter = Counter()

    for ev in events:
        try:
            ents = json.loads(ev.get("entities_json") or "[]")
            locs = json.loads(ev.get("locations_json") or "[]")
        except Exception:
            ents, locs = [], []
        entity_counter.update(ents)
        location_counter.update(locs)

        # Count keyword hits from headline+summary
        text = f"{ev.get('headline', '')} {ev.get('summary', '')}".lower()
        for term in _TERM_DESCRIPTIONS:
            if term.lower() in text:
                keyword_counter[term] += 1

    active_actors = []
    for name, cnt in entity_counter.most_common(15):
        if cnt < 1:
            continue
        active_actors.append(
            {
                "name": name,
                "description": _ACTOR_DESCRIPTIONS.get(name, ""),
                "mention_count": cnt,
            }
        )

    key_locations = []
    for name, cnt in location_counter.most_common(10):
        if cnt < 1:
            continue
        key_locations.append(
            {
                "name": name,
                "description": _LOCATION_DESCRIPTIONS.get(name, ""),
                "mention_count": cnt,
            }
        )

    key_terms = [
        {"term": term, "description": desc}
        for term, desc in _TERM_DESCRIPTIONS.items()
        if keyword_counter.get(term, 0) >= 1
    ]

    return {
        "active_actors": active_actors,
        "key_locations": key_locations,
        "key_terms": key_terms,
        "generated_at": datetime.utcnow().isoformat(),
        "note": f"{_ANALYSIS_LABEL} Actor descriptions are static reference data. "
                "Mention counts reflect recent event clusters only.",
    }
