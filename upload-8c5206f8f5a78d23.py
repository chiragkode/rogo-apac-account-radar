"""Build the radar: python -m radar.build [--live] [--today YYYY-MM-DD]

Offline (default): scores the seed accounts and the verified triggers in data/seed_accounts.json.
--live: also runs the public news and job-board collectors and merges new triggers.
Writes data/radar.json, data/radar.csv and site/index.html (open it in any browser).
"""
from __future__ import annotations

import argparse
import csv
import html
import json
import re
from datetime import date, datetime, timezone
from pathlib import Path

from . import config, score

ROOT = Path(__file__).resolve().parent.parent


def md_to_html(md: str) -> str:
    """Small Markdown subset: headings, bullets, numbered lists, bold, links, tables, paragraphs."""
    out, in_ul, in_ol, table = [], False, False, []

    def inline(t: str) -> str:
        t = html.escape(t)
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        t = re.sub(r"\[(.+?)\]\((https?://[^)]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', t)
        return t

    def close():
        nonlocal in_ul, in_ol, table
        if in_ul: out.append("</ul>"); in_ul = False
        if in_ol: out.append("</ol>"); in_ol = False
        if table:
            rows = [r for r in table if not re.match(r"^\|\s*-", r)]
            cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
            h = "".join(f"<th>{inline(c)}</th>" for c in cells[0])
            b = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in cells[1:])
            out.append(f"<table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>")
            table = []

    for line in md.splitlines():
        s = line.rstrip()
        if s.startswith("|"):
            if in_ul or in_ol: close()
            table.append(s); continue
        if table: close()
        if not s:
            close(); continue
        m = re.match(r"^(#{1,4})\s+(.*)", s)
        if m:
            close(); n = len(m.group(1)) + 1
            out.append(f"<h{n}>{inline(m.group(2))}</h{n}>"); continue
        if re.match(r"^[-*]\s+", s):
            if not in_ul: close(); out.append("<ul>"); in_ul = True
            out.append(f"<li>{inline(s[2:].strip())}</li>"); continue
        if re.match(r"^\d+\.\s+", s):
            if not in_ol: close(); out.append("<ol>"); in_ol = True
            out.append(f"<li>{inline(re.sub(r'^\d+\.\s+', '', s))}</li>"); continue
        close(); out.append(f"<p>{inline(s)}</p>")
    close()
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--live", action="store_true", help="run public news and job-board collectors")
    ap.add_argument("--today", default=None, help="score as of this date (YYYY-MM-DD)")
    args = ap.parse_args()

    seed = json.loads((ROOT / "data" / "seed_accounts.json").read_text())
    accounts, triggers = seed["accounts"], [dict(t, origin=t.get("origin", "verified_seed")) for t in seed["triggers"]]
    if args.live:
        from . import collectors
        seen = {(t["account"], t["title"].lower()) for t in triggers}
        for t in collectors.collect(accounts):
            if (t["account"], t["title"].lower()) not in seen:
                triggers.append(t); seen.add((t["account"], t["title"].lower()))
    today = date.fromisoformat(args.today) if args.today else date.today()
    rows = score.rank(accounts, triggers, today)

    meta = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "as_of": today.isoformat(),
        "mode": "live" if args.live else "offline (seed + verified triggers)",
        "weights": config.WEIGHTS,
        "half_life_days": config.HALF_LIFE_DAYS,
        "seat_price": config.DEFAULT_SEAT_PRICE_USD,
        "tiers": config.TIERS,
        "markets": config.MARKET_LABEL,
        "segments": config.SEGMENT_LABEL,
    }
    out = {"meta": meta, "accounts": rows}
    (ROOT / "data" / "radar.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))

    with open(ROOT / "data" / "radar.csv", "w", newline="") as f:
        wtr = csv.writer(f)
        wtr.writerow(["rank", "account", "market", "segment", "tier", "score", "motion", "route",
                      "top_trigger", "trigger_date", "entry_persona", "play", "seat_estimate"])
        for r in rows:
            t = r["triggers"][0] if r["triggers"] else {}
            wtr.writerow([r["rank"], r["name"], r["market_label"], r["segment_label"], r["tier"], r["score"],
                          r["motion"], r["route"], t.get("title", ""), t.get("date", ""), r["personas"][0],
                          r["play"], r["seat_estimate"]])

    plan = md_to_html((ROOT / "docs" / "PLAN.md").read_text())
    tpl = (ROOT / "radar" / "template.html").read_text()
    page = (tpl.replace("/*__DATA__*/null", json.dumps(out, ensure_ascii=False).replace("</", "<\\/"))
               .replace("<!--__PLAN__-->", plan))
    (ROOT / "site").mkdir(exist_ok=True)
    (ROOT / "site" / "index.html").write_text(page)

    tiers = {t: sum(1 for r in rows if r["tier"] == t) for _, t in config.TIERS}
    print(f"scored {len(rows)} accounts as of {today}: tiers {tiers}")
    for r in rows[:10]:
        print(f"  {r['rank']:>2}. {r['name']:<45} {r['tier']} {r['score']:>5}  {r['route']}")
    print("wrote data/radar.json, data/radar.csv, site/index.html")


if __name__ == "__main__":
    main()
