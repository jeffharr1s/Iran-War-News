"""Source bias classification and credibility labeling.

Every source gets:
  - A bias_key (state-iran | state-us | state-west | state-gulf |
                 state-israel | regional | independent | social | aggregated)
  - A display label and color class
  - A plain-English note explaining what the bias means

Every event gets a credibility tier based on confidence_score + source mix.

None of this is editorial opinion about which side is "right" —
it is a transparent description of who produced the information and
what institutional interests they represent.
"""
from __future__ import annotations

import json
from typing import Optional

# ── Source → bias mapping ─────────────────────────────────────────────────────
# Matched by substring on source_name (case-insensitive).
# First match wins; order matters — put more specific patterns first.

_BIAS_PATTERNS: list[tuple[str, str]] = [
    # Iranian state / regime-aligned
    ("irna",           "state-iran"),
    ("tehran times",   "state-iran"),
    ("press tv",       "state-iran"),
    ("tasnim",         "state-iran"),
    ("fars",           "state-iran"),
    ("mehr",           "state-iran"),

    # US government / military
    ("state department", "state-us"),
    ("department of state", "state-us"),
    ("centcom",        "state-us"),
    ("pentagon",       "state-us"),
    ("department of defense", "state-us"),
    ("dod",            "state-us"),
    ("white house",    "state-us"),
    ("us army",        "state-us"),
    ("us air force",   "state-us"),
    ("us navy",        "state-us"),

    # Israeli government / military
    ("idf",            "state-israel"),
    ("israel ministry","state-israel"),

    # Western governments / alliances
    ("uk foreign",     "state-west"),
    ("foreign commonwealth", "state-west"),
    ("nato",           "state-west"),
    ("european union", "state-west"),

    # Gulf state media
    ("wam",            "state-gulf"),
    ("al arabiya",     "state-gulf"),
    ("saudi",          "state-gulf"),

    # International organizations (neutral mandate)
    ("united nations", "neutral"),
    ("un news",        "neutral"),
    ("iaea",           "neutral"),
    ("icrc",           "neutral"),
    ("red cross",      "neutral"),

    # Regional / mixed
    ("al jazeera",     "regional"),
    ("middle east eye","regional"),
    ("iran international", "independent"),  # exile opposition media, editorially independent

    # Independent journalism / OSINT
    ("bbc",            "independent"),
    ("reuters",        "independent"),
    ("associated press","independent"),
    ("ap news",        "independent"),
    ("defense news",   "independent"),
    ("the drive",      "independent"),
    ("war zone",       "independent"),
    ("bellingcat",     "independent"),
    ("haaretz",        "independent"),
    ("guardian",       "independent"),
    ("new york times", "independent"),
    ("washington post","independent"),
    ("the economist",  "independent"),

    # Social / unverified
    ("r/",             "social"),
    ("reddit",         "social"),

    # News aggregator
    ("gdelt",          "aggregated"),
]

# ── Bias metadata ─────────────────────────────────────────────────────────────

BIAS_META: dict[str, dict] = {
    "state-iran": {
        "label": "Iranian State Media",
        "short": "IR State",
        "css": "bias-iran",
        "note": (
            "Produced by or aligned with the Islamic Republic of Iran. "
            "Reflects official Tehran narratives. May downplay military losses, "
            "frame events to legitimize regime actions, or amplify anti-Western messaging. "
            "Treat factual claims as unverified until corroborated by independent sources."
        ),
    },
    "state-us": {
        "label": "US Government / Military",
        "short": "US Gov",
        "css": "bias-us",
        "note": (
            "Official US government or military statement. "
            "Reflects current US policy and strategic communication goals. "
            "May frame events to justify US actions or build allied support. "
            "Factual content is generally accurate but framing is institutional."
        ),
    },
    "state-israel": {
        "label": "Israeli Government / Military",
        "short": "IL Gov",
        "css": "bias-israel",
        "note": (
            "Official Israeli government or IDF statement. "
            "Reflects Israeli security and political positions. "
            "Strategic communications are designed to shape international perception "
            "of Israeli military operations."
        ),
    },
    "state-west": {
        "label": "Western Government / NATO",
        "short": "NATO/West",
        "css": "bias-west",
        "note": (
            "Official statement from a Western government or NATO alliance body. "
            "Reflects the collective Western/NATO geopolitical position and may "
            "align closely with US framing."
        ),
    },
    "state-gulf": {
        "label": "Gulf State Media",
        "short": "Gulf State",
        "css": "bias-gulf",
        "note": (
            "State-affiliated Gulf media (Saudi, UAE, etc.). "
            "Gulf states have complex relationships with both the US and Iran. "
            "Coverage may reflect Gulf monarchy interests, which sometimes diverge "
            "from both Washington and Tehran."
        ),
    },
    "neutral": {
        "label": "International Organization",
        "short": "Intl Org",
        "css": "bias-neutral",
        "note": (
            "Official communication from an international body (UN, IAEA, ICRC). "
            "These organizations have a mandate of neutrality, though member-state "
            "political pressure can influence statements. Generally more balanced "
            "than government sources."
        ),
    },
    "regional": {
        "label": "Regional Media",
        "short": "Regional",
        "css": "bias-regional",
        "note": (
            "Regional media outlet with ties to specific governments or political actors. "
            "Al Jazeera is Qatari state-funded; Middle East Eye is UK-registered with "
            "pro-Islamist-movement leanings per critics. Cross-reference with other sources."
        ),
    },
    "independent": {
        "label": "Independent Journalism / OSINT",
        "short": "Independent",
        "css": "bias-independent",
        "note": (
            "Editorially independent outlet or open-source investigative journalism. "
            "Applies professional editorial standards and fact-checking. "
            "All journalism involves framing choices, but these outlets are not "
            "directly controlled by any government."
        ),
    },
    "social": {
        "label": "Social Media — Unverified",
        "short": "Social / UNV",
        "css": "bias-social",
        "note": (
            "Crowdsourced social media content with no editorial vetting. "
            "May contain misinformation, propaganda, or deliberate disinformation. "
            "Treat as unconfirmed rumor until corroborated by established news outlets."
        ),
    },
    "aggregated": {
        "label": "News Aggregator",
        "short": "Aggregated",
        "css": "bias-aggregated",
        "note": (
            "Automated aggregation across multiple news sources. "
            "Credibility depends entirely on the underlying articles. "
            "Check the original source URL for full context."
        ),
    },
}

# ── Credibility tiers ─────────────────────────────────────────────────────────

CREDIBILITY_TIERS: list[tuple[float, str, str, str]] = [
    # (min_score, label, description, css_class)
    (0.80, "Strongly Corroborated",
     "Multiple independent credible sources confirm this. High factual confidence.",
     "cred-5"),
    (0.60, "Credibly Reported",
     "At least 2 credible independent sources. Factual basis is likely; details may still develop.",
     "cred-4"),
    (0.40, "Partially Corroborated",
     "Limited independent corroboration. May be accurate but treat with some skepticism.",
     "cred-3"),
    (0.20, "Single Source / Unverified",
     "Only one source, or source reliability is low. Cannot be independently confirmed.",
     "cred-2"),
    (0.00, "Unverified / Possible Propaganda",
     "No independent corroboration. Source has known state or political bias. "
     "Treat as an uncorroborated claim.",
     "cred-1"),
]


# ── Public API ────────────────────────────────────────────────────────────────

def get_source_bias(source_name: str, source_type: str) -> dict:
    """Return the bias metadata dict for a given source."""
    name_lower = (source_name or "").lower()

    # source_type shortcuts
    if source_type == "reddit":
        return BIAS_META["social"]
    if source_type == "gdelt":
        return BIAS_META["aggregated"]
    if source_type == "official":
        # Narrow down by name
        pass

    for pattern, bias_key in _BIAS_PATTERNS:
        if pattern in name_lower:
            return {**BIAS_META[bias_key], "bias_key": bias_key}

    # Default: unknown → treat as independent with caveat
    return {
        **BIAS_META["independent"],
        "label": "Unknown Source",
        "short": "Unknown",
        "note": "Source origin not recognized. Apply standard news-reading skepticism.",
        "bias_key": "independent",
    }


def get_credibility(confidence_score: float, source_bias_list: list[dict]) -> dict:
    """Return the credibility tier dict for an event."""
    # Penalty if ALL sources are state media (no independent voice)
    bias_keys = [b.get("bias_key", "independent") for b in source_bias_list]
    all_state = all(k.startswith("state-") or k == "social" for k in bias_keys) and len(bias_keys) > 0

    score = confidence_score
    if all_state:
        score = max(0.0, score - 0.20)

    for min_score, label, description, css in CREDIBILITY_TIERS:
        if score >= min_score:
            flags = []
            if all_state:
                flags.append("All sources carry government or state-media bias — no independent corroboration.")
            if "social" in bias_keys:
                flags.append("Includes social media claims — not editorially verified.")

            return {
                "label": label,
                "description": description,
                "css": css,
                "score": round(score, 3),
                "flags": flags,
            }

    return {
        "label": "Unverified",
        "description": "No reliable sourcing.",
        "css": "cred-1",
        "score": 0.0,
        "flags": [],
    }


def generate_event_writeup(event: dict, items: list[dict], source_biases: list[dict]) -> str:
    """
    Produce a 3-5 sentence plain-English write-up for an event.
    Cites sources, labels bias, notes corroboration status.
    """
    headline = event.get("headline", "")
    status = event.get("status", "Unconfirmed")
    confidence = event.get("confidence_score", 0.0)
    summary = event.get("summary", "")

    try:
        entities = json.loads(event.get("entities_json") or "[]")[:4]
        locations = json.loads(event.get("locations_json") or "[]")[:3]
    except Exception:
        entities, locations = [], []

    source_count = len(items)
    unique_source_names = list(dict.fromkeys(it.get("source_name", "") for it in items))[:4]
    bias_keys = {b.get("bias_key", "") for b in source_biases}

    parts: list[str] = []

    # ── Lead sentence ─────────────────────────────────────────────────────────
    if status == "Confirmed":
        parts.append(f"Multiple credible sources confirm: {headline}.")
    elif status == "Developing":
        parts.append(f"Developing reports indicate: {headline}.")
    else:
        parts.append(f"Unconfirmed reports claim: {headline}.")

    # ── Summary if available ──────────────────────────────────────────────────
    if summary and summary != headline[:len(summary)]:
        parts.append(summary.rstrip(".") + ".")

    # ── Source corroboration ──────────────────────────────────────────────────
    if source_count == 1:
        src = unique_source_names[0] if unique_source_names else "one outlet"
        parts.append(
            f"This report originates from a single source ({src}) "
            "and has not been independently corroborated at this time."
        )
    elif source_count <= 3:
        parts.append(
            f"Reported by {source_count} sources: {', '.join(unique_source_names)}."
        )
    else:
        parts.append(
            f"Corroborated by {source_count} sources including "
            f"{', '.join(unique_source_names[:3])} and others."
        )

    # ── Geographic / actor context ────────────────────────────────────────────
    ctx: list[str] = []
    if entities:
        ctx.append(f"Key actors: {', '.join(entities)}")
    if locations:
        ctx.append(f"locations mentioned: {', '.join(locations)}")
    if ctx:
        parts.append(". ".join(ctx) + ".")

    # ── Bias / propaganda caution ─────────────────────────────────────────────
    if "state-iran" in bias_keys and ("state-us" in bias_keys or "independent" in bias_keys):
        parts.append(
            "Note: Sources include both Iranian state media and Western/independent outlets — "
            "claims from each carry different institutional biases. Cross-reference carefully."
        )
    elif "state-iran" in bias_keys and len(bias_keys) == 1:
        parts.append(
            "Caution: All reporting on this event originates from Iranian state media. "
            "Independent corroboration is absent. Treat factual claims as unverified."
        )
    elif "social" in bias_keys and source_count <= 2:
        parts.append(
            "Caution: This claim is based primarily on social media posts with "
            "no mainstream editorial corroboration."
        )

    return " ".join(parts)


def enrich_items_with_bias(items: list[dict]) -> list[dict]:
    """Add 'bias' key to each item dict in-place (returns new list of dicts)."""
    enriched = []
    for it in items:
        d = dict(it)
        d["bias"] = get_source_bias(d.get("source_name", ""), d.get("source_type", ""))
        enriched.append(d)
    return enriched
