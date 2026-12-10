"""Turn accounts + triggers into a ranked, explainable list."""
from __future__ import annotations

from datetime import date

from . import config


def decay(days_old: int) -> float:
    return 0.5 ** (max(days_old, 0) / config.HALF_LIFE_DAYS)


def score_account(acc: dict, triggers: list[dict], all_accounts: list[dict], today: date) -> dict:
    w = config.WEIGHTS
    seg = config.SEGMENT_FIT.get(acc["segment"], 0.5)
    mkt = config.MARKET_PRIORITY.get(acc["market"], 0.5)
    scale = acc["scale_band"] / 5

    pts = 0.0
    mine = []
    for t in triggers:
        if t["account"] != acc["id"]:
            continue
        age = (today - date.fromisoformat(t["date"])).days
        v = config.TRIGGER_WEIGHT.get(t["type"], 0.3) * decay(age)
        pts += v
        mine.append({**t, "days_old": age, "points": round(v, 2)})
    timing = max(0.0, min(pts / config.TIMING_CAP, 1.0))

    named = [a for a in all_accounts if a["rogo_status"].startswith("customer") and a["id"] != acc["id"]]
    if acc["rogo_status"].startswith("customer"):
        ref = 1.0
    elif any(a["market"] == acc["market"] and a["segment"] == acc["segment"] for a in named):
        ref = 1.0
    elif any(a["market"] == acc["market"] or a["segment"] == acc["segment"] for a in named):
        ref = 0.5
    else:
        ref = 0.0
    build = 0.0 if acc.get("ai_build") else 1.0

    parts = {
        "segment_fit": seg * w["segment_fit"],
        "scale": scale * w["scale"],
        "timing": timing * w["timing"],
        "market_priority": mkt * w["market_priority"],
        "reference_pull": ref * w["reference_pull"],
        "build_risk": build * w["build_risk"],
    }
    total = round(sum(parts.values()), 1)
    tier = next(t for cut, t in config.TIERS if total >= cut)
    top = max(mine, key=lambda t: t["points"], default=None)
    seats = config.SEATS_BY_SCALE[acc["scale_band"]]
    return {
        **acc,
        "segment_label": config.SEGMENT_LABEL[acc["segment"]],
        "market_label": config.MARKET_LABEL[acc["market"]],
        "score": total,
        "tier": tier,
        "parts": {k: round(v, 1) for k, v in parts.items()},
        "factors": {"segment_fit": seg, "scale": scale, "timing": round(timing, 3), "market_priority": mkt,
                    "reference_pull": ref, "build_risk": build},
        "motion": "Expand" if acc["rogo_status"].startswith("customer") else "New logo",
        "route": config.route_for(acc["scale_band"], acc["rogo_status"]),
        "personas": config.PERSONAS[acc["segment"]],
        "play": config.PLAYS[acc["segment"]],
        "angle": config.TRIGGER_ANGLE[top["type"]] if top else "No live trigger: nurture with a market insight, re-check monthly.",
        "triggers": sorted(mine, key=lambda t: t["date"], reverse=True),
        "seat_estimate": seats,
        "register": config.REGULATOR_REGISTER[acc["market"]],
    }


def rank(accounts: list[dict], triggers: list[dict], today: date) -> list[dict]:
    rows = [score_account(a, triggers, accounts, today) for a in accounts]
    rows.sort(key=lambda r: r["score"], reverse=True)
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    return rows
