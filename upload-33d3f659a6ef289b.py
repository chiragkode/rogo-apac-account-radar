"""Every assumption the GTM team might want to argue with lives here, in one place.

Change a weight, re-run `python -m radar.build`, and the ranking and dashboard update.
"""

# How the 0-100 score is split. Must add up to 100.
WEIGHTS = {
    "segment_fit": 30,      # how close the firm is to Rogo's proven buyer (banker / investor seats)
    "scale": 20,            # size of the deal and investment teams = seat potential
    "timing": 20,           # recent public triggers (fund close, AI rollout, deal surge), decayed by age
    "market_priority": 15,  # where Rogo is building teams now (Singapore hub, Tokyo, Sydney)
    "reference_pull": 10,   # a named Rogo user in the same market and segment makes the next deal easier
    "build_risk": 5,        # firms building their own LLM stack score lower here
}

SEGMENT_FIT = {
    "ib_global": 1.00,     # global banks' APAC investment banking
    "broker_jp": 1.00,     # Japanese securities houses (Nomura and Daiwa already named users)
    "ib_regional": 0.95,   # regional and boutique advisers: Rogo's mid-market sweet spot
    "pe": 0.90,            # private equity deal teams
    "swf_pension": 0.80,   # direct-investing sovereign and pension funds
    "asset_mgmt": 0.75,    # fundamental research teams
    "bank_cib": 0.70,      # corporate and commercial banking: Rogo's stated APAC expansion area
}

SEGMENT_LABEL = {
    "ib_global": "Global IB (APAC desk)",
    "broker_jp": "Japanese securities house",
    "ib_regional": "Regional / boutique IB",
    "pe": "Private equity",
    "swf_pension": "Sovereign / pension fund",
    "asset_mgmt": "Asset manager",
    "bank_cib": "Corporate & institutional bank",
}

# Singapore is the APAC hub; Tokyo and Sydney are named hiring markets (press, Aug 2026).
MARKET_PRIORITY = {"SG": 1.00, "JP": 0.95, "AU": 0.90, "HK": 0.85, "IN": 0.70}
MARKET_LABEL = {"SG": "Singapore", "JP": "Japan", "AU": "Australia", "HK": "Hong Kong", "IN": "India"}

# Trigger weights. A trigger's value halves every HALF_LIFE_DAYS.
TRIGGER_WEIGHT = {
    "fund_close": 1.0,        # new money = new deal teams and diligence volume
    "ai_adoption": 0.8,       # a firm already buying AI tools has budget and a sponsor
    "deal_activity": 0.7,     # mandates, IPO pipeline, large deals in the news
    "ai_hiring": 0.6,         # open AI / innovation / data roles
    "leadership_change": 0.6, # new head of IB / COO / CIO in the region
    "rogo_reference": 0.5,    # the firm is named as a Rogo user (expansion signal)
    "competitor_signal": 0.5, # mentions a competing tool: displacement or comparison opening
    "in_house_build": -0.5,   # building its own stack: harder sale
}
HALF_LIFE_DAYS = 120
TIMING_CAP = 1.6  # trigger points above this count as a full timing score

# Rough seats per scale band (deal and research professionals in APAC), for pipeline sizing only.
SEATS_BY_SCALE = {1: 10, 2: 25, 3: 60, 4: 150, 5: 350}
# Default seat price for pipeline maths. Sacra's public estimate (Aug 2026); edit in the dashboard.
DEFAULT_SEAT_PRICE_USD = 3300

TIERS = [(72, "A"), (58, "B"), (0, "C")]

# Who works the account, mirroring Rogo's open APAC roles (Enterprise AE, Commercial AE).
def route_for(scale_band: int, rogo_status: str) -> str:
    if rogo_status.startswith("customer"):
        return "Client Strategy (expand)"
    return "Enterprise AE" if scale_band >= 4 else "Commercial AE"

# Entry personas by segment: titles only, never named people.
PERSONAS = {
    "ib_global": ["COO, APAC Investment Banking", "Head of IB Analyst & Associate programme", "Head of Strategy & Innovation, CIB APAC"],
    "broker_jp": ["Head of Investment Banking Division (Tokyo)", "COO, Global Investment Banking", "Head of Digital / DX Office"],
    "ib_regional": ["Managing Partner / CEO", "COO", "Head of ECM or M&A"],
    "pe": ["Operating Partner / Head of Portfolio Operations", "Principal running deal sourcing", "CFO / COO of the firm"],
    "swf_pension": ["Head of Investment Technology / Data", "Head of Direct / Private Markets", "Chief Investment Office COO"],
    "asset_mgmt": ["Head of Fundamental Research", "CIO, Equities", "Head of Investment Data & Technology"],
    "bank_cib": ["Group Head of Institutional Banking (office)", "Head of Credit / RM Productivity", "Chief Data & Transformation Officer, CIB"],
}

# What to lead with, by segment. Rogo workflows from its public product pages.
PLAYS = {
    "ib_global": "Analyst hours: comps, CIM and pitchbook first drafts inside Excel/PowerPoint. Land one coverage group in APAC, expand by region.",
    "broker_jp": "Follow the Nomura and Daiwa path: bilingual research and pitch prep for cross-border M&A. Offer a Tokyo pilot with one sector team.",
    "ib_regional": "Small teams doing bulge-bracket work: one seat replaces hours of junior grind per deal. Fast mid-market cycle, Commercial AE motion.",
    "pe": "Diligence speed after a fund close: screen targets, summarise data rooms, build first-cut models. Start with the newest fund's deal team.",
    "swf_pension": "Direct-deal and co-invest teams: faster first looks on co-invest offers. Security and single-tenant deployment lead the conversation.",
    "asset_mgmt": "Earnings prep and company profiles across APAC coverage. Pitch analyst coverage breadth per head.",
    "bank_cib": "RM and credit memo prep: account plans, client briefs, credit write-ups. Position as the finance layer next to in-house tools.",
}

TRIGGER_ANGLE = {
    "fund_close": "New fund just closed: more deals to screen with the same team.",
    "ai_adoption": "Already rolling out AI to bankers: Rogo adds finance-specific depth on top.",
    "deal_activity": "Deal volume up: analyst capacity is the bottleneck.",
    "ai_hiring": "Hiring AI / data roles: a sponsor exists, budget is forming.",
    "leadership_change": "New leader in seat: first 100 days are when tools get chosen.",
    "rogo_reference": "Existing Rogo user: expand to more teams and markets.",
    "competitor_signal": "Using or evaluating a competing tool: offer a side-by-side.",
    "in_house_build": "Building in-house: watch, and pitch only a narrow workflow gap.",
}

# Public registers to confirm a firm's licence before outreach (search pages, firm-level only).
REGULATOR_REGISTER = {
    "SG": "https://eservices.mas.gov.sg/fid",
    "HK": "https://apps.sfc.hk/publicregWeb/searchByName",
    "AU": "https://connectonline.asic.gov.au/",
    "JP": "https://www.fsa.go.jp/en/regulated/licensed/index.html",
    "IN": "https://www.sebi.gov.in/intermediaries.html",
}

# News keywords that tag a headline with a trigger type (used by the live collector).
NEWS_RULES = [
    ("fund_close", ["final close", "first close", "closes fund", "raises", "fundraise", "fund close"]),
    ("ai_adoption", ["generative ai", "genai", "agentic", "ai tools", "ai assistant", "copilot", "llm"]),
    ("leadership_change", ["appoints", "names new", "hires", "joins as", "head of"]),
    ("deal_activity", ["ipo", "acquire", "acquisition", "merger", "buyout", "mandate", "deal"]),
    ("competitor_signal", ["alphasense", "hebbia", "factset", "capital iq", "model ml", "bloomberg gpt"]),
]

AI_JOB_KEYWORDS = ["ai", "machine learning", "data scientist", "genai", "llm", "innovation", "automation", "prompt"]
