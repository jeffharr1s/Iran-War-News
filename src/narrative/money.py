"""Follow-the-money analysis: defense contractors, energy interests, financial beneficiaries.

All data is drawn from public sources: SEC filings, DSCA announcements,
SIPRI arms transfer database, company investor relations pages.
This is factual financial journalism — not investment advice.
"""
from __future__ import annotations


# ── Defense Contractors ────────────────────────────────────────────────────────

DEFENSE_CONTRACTORS: list[dict] = [
    # ── US Contractors ──────────────────────────────────────────────────────────
    {
        "name": "RTX (Raytheon Technologies)",
        "ticker": "RTX",
        "country": "us",
        "country_label": "USA",
        "category": "missiles_air_defense",
        "category_label": "Missiles & Air Defense",
        "role": (
            "Patriot missile systems (PAC-2 and PAC-3 interceptors), "
            "Tomahawk cruise missiles, AIM-120 AMRAAM air-to-air missiles, "
            "Iron Dome Tamir interceptor components, SM-3 naval interceptors, "
            "StormBreaker glide bombs, Coyote counter-drone systems."
        ),
        "why_relevant": (
            "Every Patriot intercept of an Iranian ballistic missile is RTX hardware. "
            "Israel, UAE, Saudi Arabia, Jordan, and Kuwait all operate Patriot batteries. "
            "The April 2024 Iranian missile attack alone consumed hundreds of interceptors "
            "at ~$3-6M each. Production backlogs now extend 3-4 years."
        ),
        "keywords": ["raytheon", "rtx", "patriot", "tomahawk", "amraam", "stormbreaker"],
    },
    {
        "name": "Lockheed Martin",
        "ticker": "LMT",
        "country": "us",
        "country_label": "USA",
        "category": "aircraft_missiles",
        "category_label": "Aircraft & Precision Strike",
        "role": (
            "F-35 Lightning II fighter jets (Israel, UAE, others operate them), "
            "PAC-3 MSE interceptors (the 'kill vehicle' inside Patriot), "
            "HIMARS multiple rocket systems, JASSM/LRASM cruise missiles, "
            "Hellfire missiles, THAAD components."
        ),
        "why_relevant": (
            "Israel's F-35 fleet is the most advanced in the region and was used "
            "in strikes on Iranian targets in Syria. Backlog exceeds $165 billion. "
            "Every Israeli strike and Iranian interception drives new orders from allies "
            "watching the conflict and updating their own defense requirements."
        ),
        "keywords": ["lockheed", "f-35", "himars", "pac-3", "jassm", "hellfire", "thaad"],
    },
    {
        "name": "Northrop Grumman",
        "ticker": "NOC",
        "country": "us",
        "country_label": "USA",
        "category": "radar_surveillance",
        "category_label": "Radar, Surveillance & Bombers",
        "role": (
            "AN/TPY-2 radar (the eyes of the THAAD system), "
            "E-2D Hawkeye surveillance aircraft, B-21 Raider stealth bomber, "
            "F/A-18 electronic warfare systems, satellite systems."
        ),
        "why_relevant": (
            "A THAAD battery was deployed by the US military to Israel after "
            "the October 2024 Iranian missile barrage — the first time THAAD "
            "was operated in an active conflict zone. Every intercept validates "
            "the system and strengthens sales to Gulf states and Asia."
        ),
        "keywords": ["northrop", "thaad", "an/tpy", "e-2d", "b-21"],
    },
    {
        "name": "L3Harris Technologies",
        "ticker": "LHX",
        "country": "us",
        "country_label": "USA",
        "category": "intelligence_comms",
        "category_label": "Intelligence & Communications",
        "role": (
            "Electronic warfare systems, signals intelligence equipment, "
            "military communications (SINCGARS, MIDS), night vision devices, "
            "ISR (intelligence, surveillance, reconnaissance) platforms."
        ),
        "why_relevant": (
            "The intelligence infrastructure enabling precision targeting of IRGC leaders "
            "and Hezbollah commanders — including Soleimani's killing and Nasrallah's strike "
            "— relies heavily on ISR systems. High-tempo operations drive rapid consumption."
        ),
        "keywords": ["l3harris", "l3 harris", "electronic warfare", "sincgars"],
    },
    {
        "name": "General Dynamics",
        "ticker": "GD",
        "country": "us",
        "country_label": "USA",
        "category": "vehicles_munitions",
        "category_label": "Vehicles & Munitions",
        "role": (
            "M1 Abrams tanks, Stryker armored vehicles, Virginia-class submarines, "
            "Ohio-class guided-missile submarines (deployed to Gulf as deterrent signals), "
            "Ordnance and tactical systems — high volumes of ammunition."
        ),
        "why_relevant": (
            "US submarine presence in the Persian Gulf is the most visible deterrent "
            "signal against Iran. Ohio-class submarines carry up to 154 Tomahawk missiles. "
            "High-tempo operations in the region burn through ammunition at rates "
            "that create multi-year production contracts."
        ),
        "keywords": ["general dynamics", "abrams", "stryker", "virginia class"],
    },
    {
        "name": "Boeing Defense",
        "ticker": "BA",
        "country": "us",
        "country_label": "USA",
        "category": "aircraft_missiles",
        "category_label": "Aircraft & Precision Strike",
        "role": (
            "Harpoon anti-ship missiles (critical for Strait of Hormuz scenarios), "
            "Apache attack helicopters, JDAM precision bomb guidance kits (used extensively in Gaza), "
            "F-15EX fighters (Saudi Arabia's primary air superiority platform), "
            "KC-46 tankers (enables long-range strike missions)."
        ),
        "why_relevant": (
            "Saudi Arabia is Boeing's largest defense customer. "
            "JDAMs convert unguided bombs to precision weapons — Israel and the US "
            "have used enormous quantities in Gaza operations. "
            "Harpoon anti-ship missiles are the primary weapon for blocking Strait closure."
        ),
        "keywords": ["boeing defense", "harpoon", "apache", "jdam", "f-15", "kc-46"],
    },
    # ── Israeli Firms ────────────────────────────────────────────────────────────
    {
        "name": "Elbit Systems",
        "ticker": "ESLT",
        "country": "israel",
        "country_label": "Israel",
        "category": "drones_electronics",
        "category_label": "Drones & Electronics",
        "role": (
            "Hermes/Heron surveillance drones, thermal imaging and electro-optics, "
            "artillery systems (LYNX), electronic warfare, Skylark mini-drones, "
            "naval systems, soldier modernization programs."
        ),
        "why_relevant": (
            "Publicly traded Israeli defense firm. Revenue grew ~20% after Oct 7 2023. "
            "Combat-proven systems in real conflict are immediately marketable globally. "
            "India, Germany, and the UK are major export customers. "
            "The 'combat tested in Gaza' marketing is real and drives export demand."
        ),
        "keywords": ["elbit", "hermes drone", "heron", "skylark"],
    },
    {
        "name": "Rafael Advanced Defense Systems",
        "ticker": None,
        "country": "israel",
        "country_label": "Israel (State-Owned)",
        "category": "missiles_air_defense",
        "category_label": "Missiles & Air Defense",
        "role": (
            "Iron Dome interceptor system (Tamir missiles), David's Sling missile defense, "
            "Spike family anti-tank missiles (most widely exported Israeli weapon), "
            "Spice precision glide bombs, Trophy active protection system for tanks, "
            "Typhoon naval gun system."
        ),
        "why_relevant": (
            "Iron Dome is now the most famous air defense system in the world. "
            "Every Iranian drone and Hamas rocket that gets intercepted is an advertisement. "
            "The US has purchased Iron Dome batteries. Spike missiles are in service "
            "in 40+ countries. State-owned, but exports drive hard currency earnings for Israel."
        ),
        "keywords": ["rafael", "iron dome", "tamir", "david's sling", "spike missile", "spice bomb"],
    },
    {
        "name": "Israel Aerospace Industries (IAI)",
        "ticker": None,
        "country": "israel",
        "country_label": "Israel (State-Owned)",
        "category": "missiles_air_defense",
        "category_label": "Missiles & Air Defense",
        "role": (
            "Arrow 2 and Arrow 3 ballistic missile defense (Arrow 3 intercepts in space), "
            "Barak naval air defense, Heron TP MALE drones, "
            "Harop loitering munition ('kamikaze drone'), LORA precision ballistic missile."
        ),
        "why_relevant": (
            "Arrow 3 intercepted Iranian ballistic missiles outside Earth's atmosphere "
            "during the April and October 2024 attacks — the first ever exo-atmospheric "
            "combat intercepts. This capability has already driven sales inquiries from "
            "Germany and South Korea. State-owned, but technology has massive export value."
        ),
        "keywords": ["israel aerospace", "iai", "arrow missile", "harop", "heron tp"],
    },
    # ── Energy ──────────────────────────────────────────────────────────────────
    {
        "name": "Saudi Aramco / Gulf Oil Producers",
        "ticker": "2222.SR",
        "country": "gulf",
        "country_label": "Gulf States",
        "category": "energy",
        "category_label": "Energy / Oil",
        "role": "World's largest oil producer. Sells ~10M barrels/day.",
        "why_relevant": (
            "Every $1 rise in oil price = ~$2 billion/year in additional revenue for Saudi Arabia. "
            "Conflict anxiety is literally a revenue generator for Gulf oil monarchies. "
            "The Strait of Hormuz threat premium is built into every barrel's price. "
            "Saudi Arabia benefits financially from tension that stops short of actual war."
        ),
        "keywords": ["aramco", "oil price", "brent crude", "wti", "opec", "strait of hormuz"],
    },
    {
        "name": "US LNG Exporters (Cheniere Energy)",
        "ticker": "LNG",
        "country": "us",
        "country_label": "USA",
        "category": "energy",
        "category_label": "Energy / LNG",
        "role": "US liquefied natural gas exports — the fast-growing alternative to Gulf energy.",
        "why_relevant": (
            "Every Middle East supply disruption accelerates European and Asian contracts "
            "for US LNG. The Ukraine war already made Europe desperate for non-Russian gas. "
            "Middle East conflict makes Gulf gas unreliable too — benefiting US LNG exporters."
        ),
        "keywords": ["cheniere", "lng", "liquefied natural gas", "freeport lng"],
    },
    # ── Intelligence / Cyber ─────────────────────────────────────────────────────
    {
        "name": "Palantir Technologies",
        "ticker": "PLTR",
        "country": "us",
        "country_label": "USA",
        "category": "ai_intelligence",
        "category_label": "AI & Intelligence",
        "role": (
            "AI-driven battlefield intelligence, targeting systems, "
            "data fusion for military and intelligence operations, "
            "Gotham platform (defense intelligence), Maven Smart System (US Army AI targeting)."
        ),
        "why_relevant": (
            "Deployed with the IDF and US military. Military AI/data analysis is "
            "the fastest-growing defense segment. The Gaza conflict has been described "
            "as the first large-scale deployment of AI-assisted military targeting. "
            "Revenue from government/defense contracts is classified but growing."
        ),
        "keywords": ["palantir", "gotham", "maven"],
    },
    {
        "name": "Booz Allen Hamilton",
        "ticker": "BAH",
        "country": "us",
        "country_label": "USA",
        "category": "ai_intelligence",
        "category_label": "AI & Intelligence",
        "role": (
            "US intelligence community contractor — NSA, CIA, DIA, defense agencies. "
            "Employs ~34,000 cleared personnel. Builds and operates classified systems."
        ),
        "why_relevant": (
            "Intelligence work expands dramatically during active conflict. "
            "Classified contracts grow opaquely — visible only in quarterly revenue beats. "
            "The conflict drives demand for signals intelligence, cyber operations, "
            "and human intelligence infrastructure."
        ),
        "keywords": ["booz allen", "booz"],
    },
]

# ── Arms Exporters / State-Level Arms Trade ────────────────────────────────────

ARMS_EXPORTERS: list[dict] = [
    {
        "name": "United States",
        "flag": "🇺🇸",
        "role": "ally",
        "detail": (
            "World's largest arms exporter (~40% of global arms sales). "
            "$65B+ in Gulf arms deals pending. Foreign Military Sales (FMS) "
            "revenue rises with regional tension. DSCA publicly announces every major deal."
        ),
    },
    {
        "name": "Russia",
        "flag": "🇷🇺",
        "role": "iran_supplier",
        "detail": (
            "Supplies Iran with S-300/S-400 air defense systems. "
            "Receives Iranian Shahed drones in an arms-for-drones exchange used in Ukraine. "
            "Bypasses Western sanctions through Iran as intermediary. "
            "Russia benefits from Iran keeping the US distracted in the Middle East."
        ),
    },
    {
        "name": "China",
        "flag": "🇨🇳",
        "role": "iran_supporter",
        "detail": (
            "Buys ~85% of Iran's sanctioned oil exports (at discounted prices). "
            "Signed a 25-year, $400B strategic cooperation agreement with Iran in 2021. "
            "Provides dual-use technology (components usable in weapons). "
            "Brokered Saudi-Iran normalization — positioning itself as the alternative to US hegemony."
        ),
    },
    {
        "name": "North Korea",
        "flag": "🇰🇵",
        "role": "iran_supplier",
        "detail": (
            "Suspected to transfer ballistic missile technology and munitions to Iran via Russia. "
            "Both face US sanctions — cooperation is mutually beneficial. "
            "North Korea's missile designs appear in Iran's Shahab/Ghadr ballistic missile family."
        ),
    },
    {
        "name": "Israel",
        "flag": "🇮🇱",
        "role": "key_player",
        "detail": (
            "Both a major arms recipient (from the US) and a major arms exporter. "
            "Elbit, Rafael, and IAI export combat-proven systems to 130+ countries. "
            "The Gaza/Lebanon conflicts serve as live combat testing — "
            "systems that work in combat sell internationally. "
            "Defense exports ~$14B/year — one of Israel's largest industries."
        ),
    },
]

# ── Who Benefits vs. Who Loses ─────────────────────────────────────────────────

FINANCIAL_IMPACT: dict[str, list[dict]] = {
    "benefits": [
        {
            "who": "US Defense Contractors",
            "how": "Multi-year production backlogs, record revenues, stock appreciation",
            "magnitude": "high",
        },
        {
            "who": "Gulf Oil Monarchies (Saudi Aramco, ADNOC)",
            "how": "Elevated oil prices from conflict-anxiety premium (~$5-10/barrel)",
            "magnitude": "high",
        },
        {
            "who": "Israeli Defense Industry (Elbit, Rafael, IAI)",
            "how": "Combat-proven systems drive global export demand",
            "magnitude": "high",
        },
        {
            "who": "US LNG Exporters",
            "how": "Europe and Asia accelerate contracts away from unstable Gulf supply",
            "magnitude": "medium",
        },
        {
            "who": "Intelligence / Cyber Contractors (Palantir, Booz Allen)",
            "how": "Classified government contracts expand during active conflict",
            "magnitude": "medium",
        },
        {
            "who": "Private Security Companies",
            "how": "Protection contracts for ships, oil infrastructure, personnel",
            "magnitude": "low",
        },
    ],
    "loses": [
        {
            "who": "Global Shipping (Maersk, MSC, CMA CGM)",
            "how": (
                "Houthi attacks forced rerouting around Cape of Good Hope — "
                "+10-14 days, +$1M+ per voyage. Insurance costs tripled."
            ),
            "magnitude": "high",
        },
        {
            "who": "Egypt (Suez Canal)",
            "how": "Red Sea diversion cut Suez Canal transit revenue ~40%",
            "magnitude": "high",
        },
        {
            "who": "Asian Manufacturers (Japan, S. Korea, China)",
            "how": "Import most of their oil through Strait of Hormuz — supply shock risk",
            "magnitude": "medium",
        },
        {
            "who": "European Consumers",
            "how": "Energy inflation compounds Ukraine war effects on cost of living",
            "magnitude": "medium",
        },
        {
            "who": "Iranian Middle Class",
            "how": "Rial collapsed 80%+, inflation >40%, sanctions cut off global trade",
            "magnitude": "high",
        },
        {
            "who": "Tech Supply Chains (semiconductors via Taiwan Strait concern)",
            "how": (
                "Middle East conflict resources distract US from Pacific deterrence, "
                "indirectly increasing Taiwan Strait risk and supply chain anxiety."
            ),
            "magnitude": "low",
        },
    ],
}


# ── DB mention counting ────────────────────────────────────────────────────────

def count_contractor_mentions(items: list[dict]) -> list[dict]:
    """Count how many ingested items mention each contractor by keyword."""
    results = []
    for contractor in DEFENSE_CONTRACTORS:
        count = 0
        matching_titles: list[str] = []
        for item in items:
            text = ((item.get("title") or "") + " " + (item.get("text") or "")).lower()
            if any(kw in text for kw in contractor["keywords"]):
                count += 1
                if item.get("title") and len(matching_titles) < 3:
                    matching_titles.append(item["title"])
        results.append({
            **contractor,
            "mention_count": count,
            "sample_titles": matching_titles,
        })
    return sorted(results, key=lambda x: x["mention_count"], reverse=True)
