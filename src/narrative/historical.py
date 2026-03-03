"""Curated historical milestones explaining the Iran conflict arc.

These are factual, documented events drawn from public record.
Each milestone includes why it matters to the current situation.
Categories: nuclear | military | political | economic | proxy
"""
from __future__ import annotations

# ── Categories ────────────────────────────────────────────────────────────────

CATEGORIES: dict[str, dict] = {
    "nuclear":   {"label": "Nuclear",    "css": "cat-nuclear",   "icon": "☢"},
    "military":  {"label": "Military",   "css": "cat-military",  "icon": "⚔"},
    "political": {"label": "Political",  "css": "cat-political", "icon": "🏛"},
    "economic":  {"label": "Economic",   "css": "cat-economic",  "icon": "💰"},
    "proxy":     {"label": "Proxy War",  "css": "cat-proxy",     "icon": "🕸"},
}

# ── Milestones ────────────────────────────────────────────────────────────────
# significance: "critical" | "major" | "context"

MILESTONES: list[dict] = [
    {
        "year": "1953",
        "date": "1953-08-19",
        "headline": "CIA/MI6 Coup Overthrows Iran's Elected Government",
        "category": "political",
        "significance": "critical",
        "actors": ["USA", "UK", "Iran"],
        "summary": (
            "Operation Ajax — the CIA and MI6 overthrow democratically-elected "
            "Prime Minister Mohammad Mossadegh after he nationalized Anglo-Iranian "
            "Oil Company (now BP). The Shah is restored to power and rules with a "
            "brutal secret police (SAVAK) until 1979."
        ),
        "why_it_matters": (
            "This single event is the root of Iranian anti-Americanism. "
            "It is taught in every Iranian school. When Iranians chant "
            "'Death to America,' this is the wound underneath. "
            "The US removed a democratic leader to protect British oil interests — "
            "a fact officially acknowledged by the CIA in 2013."
        ),
    },
    {
        "year": "1979",
        "date": "1979-02-11",
        "headline": "Islamic Revolution — Shah Overthrown, Khomeini Returns",
        "category": "political",
        "significance": "critical",
        "actors": ["Iran", "Ayatollah Khomeini"],
        "summary": (
            "Ayatollah Khomeini returns from exile. The Shah flees. "
            "Iran becomes an Islamic Republic — the world's first modern theocracy. "
            "Revolutionary ideology is explicitly anti-American ('Great Satan') "
            "and anti-Israeli ('Little Satan')."
        ),
        "why_it_matters": (
            "Every single thing Iran does today flows from this revolution's ideology. "
            "The IRGC (Islamic Revolutionary Guard Corps), created to protect the revolution, "
            "now controls 30-40% of Iran's entire economy and runs all proxy militias. "
            "The revolution made Iran a permanent adversary of the US-led order."
        ),
    },
    {
        "year": "1979",
        "date": "1979-11-04",
        "headline": "US Embassy Hostage Crisis Begins — 444 Days",
        "category": "political",
        "significance": "critical",
        "actors": ["Iran", "USA"],
        "summary": (
            "Iranian students seize the US Embassy in Tehran, taking 52 Americans "
            "hostage. They hold them for 444 days. Carter's failed rescue attempt "
            "(Operation Eagle Claw) deeply embarrasses the US. Hostages are released "
            "minutes after Reagan is inaugurated — Iran humiliating Carter one last time."
        ),
        "why_it_matters": (
            "The US and Iran have had zero formal diplomatic relations since 1980. "
            "Every negotiation happens through back-channels (Swiss, Omanis). "
            "The hostage crisis created a permanent institutional distrust that "
            "no single deal has ever fully overcome."
        ),
    },
    {
        "year": "1980",
        "date": "1980-09-22",
        "headline": "Iran-Iraq War Begins — US Secretly Backs Saddam",
        "category": "military",
        "significance": "major",
        "actors": ["Iraq", "Iran", "USA"],
        "summary": (
            "Saddam Hussein invades Iran. The war lasts 8 years, kills ~500,000 people "
            "on each side, and ends in stalemate. The US covertly provides Iraq with "
            "intelligence and helps Iraq source chemical weapons used against Iranian troops. "
            "The US also accidentally shoots down Iran Air Flight 655 (290 civilians) "
            "in 1988 and never formally apologizes."
        ),
        "why_it_matters": (
            "Iran fought a modern war with chemical weapons deployed against them — "
            "with US intelligence support. This left a generational trauma about US-backed "
            "WMD attacks. It also explains why Iran views nuclear weapons as the ultimate "
            "national survival guarantee: 'If we had nuclear weapons, Saddam couldn't have "
            "used chemical weapons against us.'"
        ),
    },
    {
        "year": "1986",
        "date": "1986-11-03",
        "headline": "Iran-Contra Affair: Reagan Admin Secretly Arms Iran",
        "category": "political",
        "significance": "context",
        "actors": ["USA", "Iran", "Israel"],
        "summary": (
            "The Reagan administration secretly sells weapons to Iran (violating an arms embargo) "
            "and uses profits to fund Nicaraguan Contras. Israel serves as the conduit. "
            "This proves that US-Iran relations have always had secret back-channels "
            "separate from official policy."
        ),
        "why_it_matters": (
            "Shows the deep hypocrisy in US-Iran relations: officially adversaries, "
            "secretly trading. Also implicates Israel in arms deals with Iran — "
            "the same Iran that calls for Israel's destruction. "
            "The 'back-channel' tradition continues: Oman still hosts US-Iran talks today."
        ),
    },
    {
        "year": "2002",
        "date": "2002-01-29",
        "headline": "Bush 'Axis of Evil' Speech — Iran Named Enemy",
        "category": "political",
        "significance": "major",
        "actors": ["USA", "Iran", "Iraq", "North Korea"],
        "summary": (
            "President Bush names Iran, Iraq, and North Korea as an 'Axis of Evil' "
            "in his State of the Union. In August 2002, an Iranian exile group reveals "
            "Iran's secret nuclear program — underground enrichment facility at Natanz "
            "and a heavy water reactor at Arak."
        ),
        "why_it_matters": (
            "Iran watches the US invade Iraq (a country WITHOUT nukes) and leave "
            "North Korea (WITH nukes) alone. The lesson Iran drew: nuclear weapons = regime survival. "
            "The 'Axis of Evil' speech ended Iran's post-9/11 cooperation with the US "
            "on Afghanistan. Iran had actually been sharing intelligence on Al-Qaeda."
        ),
    },
    {
        "year": "2003",
        "date": "2003-03-20",
        "headline": "US Invades Iraq — Accidentally Gifts Iran Regional Power",
        "category": "military",
        "significance": "critical",
        "actors": ["USA", "Iraq", "Iran"],
        "summary": (
            "The US removes Saddam Hussein — Iran's most dangerous neighbor who fought "
            "an 8-year war against them. Iraq's Shia majority (aligned with Iran) "
            "takes power. Iran's influence in Iraq expands massively. "
            "Iran-backed militias eventually kill more US soldiers in Iraq than any other factor."
        ),
        "why_it_matters": (
            "The US unintentionally created the conditions for Iranian regional expansion. "
            "Before 2003: Iran was surrounded by adversaries. After 2003: Iran has influence "
            "in Iraq, Syria, Lebanon, Yemen, Gaza. This is the 'Axis of Resistance' — "
            "Iran's proxy network that now encircles Israel and pressures US forces."
        ),
    },
    {
        "year": "2010",
        "date": "2010-09-01",
        "headline": "Stuxnet: US & Israel Destroy 1,000 Iranian Centrifuges via Cyberattack",
        "category": "nuclear",
        "significance": "critical",
        "actors": ["USA", "Israel", "Iran"],
        "summary": (
            "The Stuxnet worm — developed jointly by US NSA and Israeli Unit 8200 — "
            "infiltrates Iran's Natanz nuclear facility and physically destroys ~1,000 "
            "centrifuges by making them spin at destructive speeds while showing normal "
            "readings to operators. First known cyberweapon to cause physical destruction."
        ),
        "why_it_matters": (
            "Set back Iran's nuclear program by 2-3 years. But also proved to Iran that "
            "its nuclear facilities are under constant attack — hardening their resolve "
            "and pushing enrichment underground (literally — Fordow is buried 90m underground "
            "specifically to survive airstrikes). Iran responded by building a world-class "
            "cyber warfare capability."
        ),
    },
    {
        "year": "2015",
        "date": "2015-07-14",
        "headline": "JCPOA Signed — The Iran Nuclear Deal",
        "category": "nuclear",
        "significance": "critical",
        "actors": ["Iran", "USA", "UK", "France", "Germany", "Russia", "China"],
        "summary": (
            "The Joint Comprehensive Plan of Action: Iran agrees to reduce centrifuges "
            "from 19,000 to 5,060, limit enrichment to 3.67% (bomb-grade = 90%), "
            "reduce uranium stockpile by 98%, and allow IAEA inspections. "
            "In return, Iran gets ~$150 billion in sanctions relief and access to global banking."
        ),
        "why_it_matters": (
            "The deal worked — Iran's 'breakout time' (time to build one bomb) went from "
            "2-3 months to 12+ months. IAEA confirmed compliance. "
            "But it had no sunset clauses on missiles, no language on proxy warfare, "
            "and critics (Israel, Saudi Arabia, Republicans) called it a giveaway. "
            "This debate defines US Iran policy to this day."
        ),
    },
    {
        "year": "2018",
        "date": "2018-05-08",
        "headline": "Trump Withdraws from JCPOA — 'Maximum Pressure' Begins",
        "category": "political",
        "significance": "critical",
        "actors": ["USA", "Iran"],
        "summary": (
            "President Trump withdraws from the JCPOA, calling it 'the worst deal ever negotiated.' "
            "He reimposed all sanctions plus new ones — oil, banking, shipping, metals. "
            "Iranian oil exports fell from 2.5 million barrels/day to ~300,000/day. "
            "The rial lost 60% of its value. Iran's economy contracted sharply."
        ),
        "why_it_matters": (
            "This is the direct pivot to the current crisis. Iran's response: "
            "gradually exceed every JCPOA limit. Enrichment went from 3.67% to 20% to 60% to 84%. "
            "Iran's breakout time went from 12 months back to under 2 weeks. "
            "The JCPOA was effectively dead. All subsequent crises flow from this decision."
        ),
    },
    {
        "year": "2019",
        "date": "2019-09-14",
        "headline": "Attack on Saudi Aramco Abqaiq — Largest Oil Supply Shock in History",
        "category": "military",
        "significance": "major",
        "actors": ["Iran", "Houthis", "Saudi Arabia", "USA"],
        "summary": (
            "Drone and cruise missile strikes knock out 5.7 million barrels/day of Saudi oil production "
            "— more than 5% of global supply — in a single morning. US/Saudi Arabia blame Iran. "
            "Oil prices spike 15% instantly. The attack demonstrated that Iran could threaten "
            "the global oil supply with precision weapons."
        ),
        "why_it_matters": (
            "This was Iran's demonstration that 'maximum pressure' has a cost for the West too. "
            "The attack also exposed how vulnerable Gulf oil infrastructure is to drone/missile attack — "
            "a lesson the Houthis have applied to Red Sea shipping ever since. "
            "The US did not militarily respond, which Iran interpreted as weakness."
        ),
    },
    {
        "year": "2020",
        "date": "2020-01-03",
        "headline": "US Kills Gen. Qasem Soleimani — Most Consequential Strike in Decades",
        "category": "military",
        "significance": "critical",
        "actors": ["USA", "Iran", "Iraq"],
        "summary": (
            "A US drone strike at Baghdad airport kills IRGC Quds Force commander "
            "Qasem Soleimani — the architect of Iran's entire proxy network across the Middle East. "
            "He was arguably the second most powerful person in Iran after Khamenei. "
            "Iran retaliates 5 days later, firing 15 ballistic missiles at Al-Asad airbase in Iraq, "
            "injuring over 100 US troops with traumatic brain injuries."
        ),
        "why_it_matters": (
            "The killing was a massive shock to Iran — no one thought the US would cross that line. "
            "Iran's retaliation was calibrated: enough to save face, not enough to trigger a war. "
            "It proved both sides have a rough red line: strategic pain without direct war. "
            "Soleimani's successor is less charismatic but the IRGC structure survived intact."
        ),
    },
    {
        "year": "2021",
        "date": "2021-04-10",
        "headline": "Iran Begins 60% Uranium Enrichment — No Civilian Justification",
        "category": "nuclear",
        "significance": "critical",
        "actors": ["Iran", "IAEA"],
        "summary": (
            "Iran begins enriching uranium to 60% purity. For context: civilian power reactors "
            "need 3-5% enriched uranium. Research reactors need ~20%. Nuclear weapons require 90%. "
            "There is no civilian application for 60% enriched uranium — it exists on the "
            "weapons-development pathway. Iran now enriches at Fordow, buried 90m underground, "
            "beyond the reach of all but the most powerful bunker-buster bombs."
        ),
        "why_it_matters": (
            "Breakout time — the time needed to produce enough weapons-grade uranium for one bomb — "
            "is now estimated at 1-2 weeks. Iran is a 'threshold nuclear state.' "
            "It has not assembled a weapon (yet), but all the pieces are present. "
            "This is the core reason the US and Israel remain on hair-trigger alert."
        ),
    },
    {
        "year": "2022",
        "date": "2022-09-16",
        "headline": "Mahsa Amini Protests — 'Woman, Life, Freedom'",
        "category": "political",
        "significance": "major",
        "actors": ["Iran", "Iranian civil society"],
        "summary": (
            "Mahsa Amini, 22, dies in morality police custody after being arrested for "
            "improper hijab. Nationwide protests erupt — the largest since 1979. "
            "The regime kills ~500 protesters, arrests 15,000+. The protests spread globally "
            "among the Iranian diaspora. Women burn headscarves publicly."
        ),
        "why_it_matters": (
            "Reveals the profound illegitimacy of the regime domestically. "
            "A large portion of Iran's own population despises the government. "
            "This matters geopolitically: the regime needs external conflict to distract "
            "from internal pressure. The nuclear program and 'Axis of Resistance' serve as "
            "nationalist rallying points for a government with little domestic support."
        ),
    },
    {
        "year": "2023",
        "date": "2023-03-10",
        "headline": "Saudi Arabia and Iran Restore Diplomatic Relations — China Brokers Deal",
        "category": "political",
        "significance": "major",
        "actors": ["Saudi Arabia", "Iran", "China"],
        "summary": (
            "After 7 years of severed relations, Saudi Arabia and Iran agree to restore "
            "diplomatic ties in a deal brokered by China in Beijing. "
            "The deal was stunning — these two rivals fund opposing sides in Yemen, "
            "Syria, Lebanon, Iraq. US completely excluded from the negotiation."
        ),
        "why_it_matters": (
            "Signals China's growing role as a Middle East power broker at US expense. "
            "The deal complicated Saudi Arabia's relationship with Israel (the Abraham Accords "
            "normalization was stalled). It also helped Iran reduce pressure on multiple fronts "
            "— freeing bandwidth to focus on its nuclear program and Gaza support."
        ),
    },
    {
        "year": "2023",
        "date": "2023-10-07",
        "headline": "Hamas Attacks Israel — 1,200 Killed. Gaza War Begins.",
        "category": "proxy",
        "significance": "critical",
        "actors": ["Hamas", "Israel", "Iran", "Gaza"],
        "summary": (
            "Hamas launches a coordinated surprise attack from Gaza — paragliders, tunnel breaches, "
            "mass rocket barrages. 1,200 Israelis killed (mostly civilians), 250 taken hostage. "
            "Worst attack on Jews since the Holocaust. Israel declares war. "
            "Iran funds Hamas (~$100M+/year) and trained fighters, but publicly denies direct coordination. "
            "The attack derailed Saudi-Israel normalization talks that would have been a major geopolitical shift."
        ),
        "why_it_matters": (
            "This is what activated Iran's entire 'Axis of Resistance' simultaneously: "
            "Hezbollah opens a second front from Lebanon, Houthis blockade Red Sea shipping, "
            "Iranian-backed militias attack US bases 170+ times in Iraq and Syria. "
            "The conflict is no longer Israel vs. Hamas — it's a regional proxy war "
            "with Iran orchestrating multiple simultaneous pressure campaigns."
        ),
    },
    {
        "year": "2024",
        "date": "2024-04-01",
        "headline": "Israel Strikes Iranian Consulate in Damascus — Kills IRGC Generals",
        "category": "military",
        "significance": "major",
        "actors": ["Israel", "Iran", "Syria"],
        "summary": (
            "Israel strikes the Iranian consulate annex in Damascus, killing 2 IRGC generals "
            "including Mohammad Reza Zahedi, the commander of IRGC Quds Force in Syria/Lebanon. "
            "This is a massive escalation — attacking a diplomatic building kills ambassadors-level figures."
        ),
        "why_it_matters": (
            "This forced Iran to respond directly — they could not let the killing of senior generals "
            "in a diplomatic building go unanswered without looking weak to their own military. "
            "The April 13 direct attack on Israel was the response. "
            "For the first time in history, Iran attacked Israel directly from Iranian soil."
        ),
    },
    {
        "year": "2024",
        "date": "2024-04-13",
        "headline": "Iran Directly Attacks Israel for the First Time — 300+ Drones & Missiles",
        "category": "military",
        "significance": "critical",
        "actors": ["Iran", "Israel", "USA", "UK", "Jordan", "Saudi Arabia"],
        "summary": (
            "Iran launches 170 Shahed drones, 30 cruise missiles, and 120 ballistic missiles "
            "directly at Israel from Iranian territory. US, UK, Jordanian, and Saudi forces "
            "help Israel intercept >99% of them. Israel's Arrow 3 system intercepts ballistic "
            "missiles in space. Total interception cost to Israel/allies: estimated $1-1.3 billion. "
            "Iran spent ~$100M on the attack."
        ),
        "why_it_matters": (
            "History was made — Iran crossed a 45-year red line and attacked Israel directly. "
            "The asymmetry is telling: Iran spent $100M, Israel/allies spent $1B+ to defend. "
            "Iran can repeat this endlessly; missile defense is orders of magnitude more expensive "
            "than offense. The attack also demonstrated that Saudi Arabia and Jordan quietly "
            "cooperated with Israel's defense — the Arab-Israeli alignment against Iran is real."
        ),
    },
    {
        "year": "2024",
        "date": "2024-09-27",
        "headline": "Israel Kills Hezbollah Chief Hassan Nasrallah",
        "category": "military",
        "significance": "critical",
        "actors": ["Israel", "Hezbollah", "Iran"],
        "summary": (
            "Israel drops 80 bombs on Hezbollah's Beirut headquarters, killing "
            "Hassan Nasrallah — Hezbollah's leader for 32 years and the most powerful "
            "non-state military commander in the world. Israel had been hunting him for decades. "
            "This follows a series of 'pager and radio' explosions that killed/maimed "
            "thousands of Hezbollah operatives in a single day — one of the greatest "
            "intelligence operations in modern history."
        ),
        "why_it_matters": (
            "Hezbollah is Iran's most valuable strategic asset — 100,000+ rockets, "
            "trained fighters, political control of Lebanon. Losing Nasrallah is Iran "
            "losing its most capable proxy leader. Iran also stored weapons in Lebanon "
            "as a deterrent against Israeli strikes — that deterrent is now weakened. "
            "This dramatically shifts the balance of power against Iran."
        ),
    },
    {
        "year": "2024",
        "date": "2024-10-01",
        "headline": "Iran's Second Direct Attack — 180 Ballistic Missiles at Israel",
        "category": "military",
        "significance": "critical",
        "actors": ["Iran", "Israel", "USA"],
        "summary": (
            "Iran launches ~180 ballistic missiles at Israel in retaliation for "
            "Nasrallah's killing and continued pressure. Most are intercepted by "
            "Israel's layered defenses (Iron Dome, David's Sling, Arrow 2/3) and US Navy ships. "
            "Several impact near military bases and population areas. "
            "Israel promises a severe response."
        ),
        "why_it_matters": (
            "Iran is now willing to engage in direct, open missile warfare with Israel. "
            "This is no longer 'plausible deniability' proxy warfare — it's overt. "
            "The question the world is asking: how many direct exchanges before "
            "this becomes a full regional war, and at what point does Iran's nuclear "
            "program become the target of a preemptive strike?"
        ),
    },
    {
        "year": "2024",
        "date": "2024-12-08",
        "headline": "Assad Regime Collapses in Syria — Iran Loses Its Land Bridge",
        "category": "proxy",
        "significance": "critical",
        "actors": ["Syria", "Iran", "Hezbollah", "Israel", "Russia"],
        "summary": (
            "Syrian rebel groups (led by Hayat Tahrir al-Sham) capture Damascus in 11 days. "
            "President Bashar al-Assad flees to Russia. The regime that Iran spent "
            "billions and thousands of Hezbollah lives protecting is gone. "
            "Israel immediately strikes hundreds of Syrian military targets to prevent "
            "weapons falling into extremist hands."
        ),
        "why_it_matters": (
            "Syria was Iran's critical 'land bridge' — the route through which Iran "
            "moved weapons from Iran to Iraq to Syria to Lebanon (to Hezbollah). "
            "This supply line is severed. Hezbollah is already weakened from the Israeli campaign. "
            "Iran has lost two major assets simultaneously: Nasrallah + the Syrian supply corridor. "
            "This is the worst strategic setback for Iran in decades."
        ),
    },
    {
        "year": "2025",
        "date": "2025-01-20",
        "headline": "Trump Returns — 'Maximum Pressure 2.0' and Nuclear Ultimatum",
        "category": "political",
        "significance": "critical",
        "actors": ["USA", "Iran"],
        "summary": (
            "Donald Trump returns to the presidency. He immediately reinstates and expands "
            "maximum pressure sanctions on Iran, tightens enforcement of oil export restrictions, "
            "and issues an ultimatum: negotiate a new, comprehensive nuclear deal or face "
            "military action. Iran's economy is under severe stress. The regime is "
            "simultaneously weakened abroad (Hezbollah, Syria) and under domestic pressure."
        ),
        "why_it_matters": (
            "This is where we are now. Iran faces its worst strategic position since the "
            "Islamic Revolution. Its proxies are degraded, its economy is crippled, "
            "its nuclear program is intact but isolated. The options are: "
            "(1) negotiate from weakness, (2) accelerate to a nuclear weapon as the ultimate deterrent, "
            "or (3) use the Houthis and remaining proxies to keep pressure on without triggering direct war. "
            "This decision will define the next decade."
        ),
    },
]


# ── Key background questions ───────────────────────────────────────────────────

EXPLAINERS: list[dict] = [
    {
        "question": "Why is Israel involved?",
        "answer": (
            "Iran's Islamic Republic was built on an ideology that explicitly calls for the end of Israel. "
            "Since 1979, 'Death to Israel' has been official state rhetoric — not just a slogan. "
            "Iran funds Hamas ($100M+/year), Hezbollah ($700M+/year), Palestinian Islamic Jihad, "
            "and arms the Houthis — all with the stated goal of surrounding and ultimately destroying Israel. "
            "Hezbollah alone has 150,000+ rockets pointed at Israeli cities. "
            "For Israel, a nuclear-armed Iran is an existential threat — not a theoretical one. "
            "That's why Israel has conducted covert operations (Stuxnet, assassinations of nuclear scientists, "
            "strikes on Iranian facilities in Syria) that no other country would dare attempt. "
            "Israel's security is directly tied to the outcome of every Iran negotiation."
        ),
    },
    {
        "question": "Is it just about nuclear weapons?",
        "answer": (
            "No — nuclear weapons are the tip of the iceberg. The deeper conflict is about: "
            "(1) IDEOLOGY: Iran's revolutionary government defines itself by opposition to the US-led order. "
            "The nuclear program is a symbol of defiance and sovereignty. "
            "(2) REGIONAL DOMINANCE: Iran wants to be the preeminent power in the Middle East. "
            "The US, Israel, and Gulf Arab monarchies want to prevent that. "
            "(3) OIL AND ECONOMICS: Iran sits on the world's second-largest natural gas reserves "
            "and the fourth-largest oil reserves. Sanctions keep them from selling it freely — "
            "lifting sanctions would transform Iran into a regional economic powerhouse. "
            "(4) SHIA vs. SUNNI PROXY WAR: Iran (Shia) vs. Saudi Arabia (Sunni) "
            "is fought through Yemen, Lebanon, Iraq, Bahrain. The nuclear program gives Iran "
            "deterrence while it fights this proxy war. "
            "(5) REGIME SURVIVAL: Nuclear weapons = the North Korea model. No one invades nuclear states."
        ),
    },
    {
        "question": "What did Trump demand, and why did Iran refuse?",
        "answer": (
            "In 2018, Trump withdrew from the JCPOA and demanded a 'better deal' covering: "
            "(1) nuclear program — permanent, not 10-15 year limits; "
            "(2) ballistic missile program — Iran has 3,000+ missiles, many capable of reaching Europe; "
            "(3) proxy warfare — Iran must stop funding Hezbollah, Hamas, Houthis. "
            "Iran's refusal is rooted in the fact that these three things ARE Iran's power. "
            "The proxy network is how Iran projects influence without conventional military power. "
            "Ballistic missiles are Iran's main deterrent against US/Israeli attack. "
            "Surrendering both under economic pressure would look like capitulation to the enemy — "
            "potentially threatening the regime's domestic legitimacy. "
            "From Iran's perspective: why negotiate when you watched the US destroy Libya "
            "after Gaddafi voluntarily gave up his WMD program?"
        ),
    },
    {
        "question": "Why is oil so central to this conflict?",
        "answer": (
            "The Strait of Hormuz is a 21-mile-wide waterway between Iran and Oman "
            "through which 20% of the world's seaborne oil flows daily — roughly 17 million barrels. "
            "Iran can threaten to close it. The US 5th Fleet exists specifically to keep it open. "
            "If Iran closed the strait for even 48 hours, global oil prices would spike 30-50%, "
            "triggering recession in oil-importing economies. "
            "This is Iran's ultimate economic weapon — and why it has never fully used it: "
            "closing the strait would be an act of war that would justify US military action. "
            "Meanwhile, Gulf states (Saudi Arabia, UAE) benefit financially from every moment "
            "of tension — conflict anxiety keeps oil prices elevated, increasing their revenue. "
            "The financial incentive for Gulf monarchies to maintain tension (without full war) "
            "is a rarely-discussed dynamic."
        ),
    },
]


def get_milestones_by_category(category: str | None = None) -> list[dict]:
    if not category or category == "all":
        return MILESTONES
    return [m for m in MILESTONES if m["category"] == category]


def get_milestone_css(milestone: dict) -> str:
    cat = milestone.get("category", "political")
    sig = milestone.get("significance", "context")
    return f"milestone-{cat} significance-{sig}"
