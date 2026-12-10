# Rogo APAC Account Radar

A working territory tool for Rogo's APAC go-to-market team. It ranks about 40 APAC banks, Japanese securities houses, private equity firms, sovereign and pension funds and asset managers by **fit** and **timing** for Rogo, then tells the rep who to approach (by title), which play to run and why this month.

Built by Chirag Kode as part of my application for Rogo's GTM roles in Singapore.

**Live dashboard:** open `index.html` (a copy of `site/index.html`, so GitHub Pages can serve it from the repo root). It is one self-contained file.

## What a GTM head gets

- **Tier A / B / C** for every account, with the score split into six factors you can see and re-weight live.
- **Routing** that mirrors Rogo's open APAC roles: Enterprise AE, Commercial AE, or Client Strategy for accounts that already use Rogo.
- **Trigger feed:** fund closes, AI rollouts and in-house builds, each with its public source and date. Triggers lose half their value every 120 days.
- **Entry personas by title** and a **play per segment** (no personal data).
- **Market x segment heatmap** to see where the territory is hot.
- **Pipeline maths:** Tier A seats x win share x seat price, all editable.
- **The 90-day APAC plan** (also in `docs/PLAN.md`).

## Run it

Needs Python 3.10+ and nothing else (standard library only).

```bash
python -m radar.build                # offline: seed accounts + verified triggers
python -m radar.build --live         # also pull public news and job-board signals
python -m radar.build --today 2026-12-10   # score as of a fixed date
```

It writes `data/radar.json`, `data/radar.csv` (for a CRM import) and `site/index.html`.

## How it is built

| File | What it does |
|---|---|
| `data/seed_accounts.json` | The account list and verified triggers, each with a source link |
| `radar/config.py` | Every weight and assumption in one place: segment fit, market priority, trigger weights, half-life, tiers, personas, plays |
| `radar/collectors.py` | Live collectors: Google News RSS per account (tagged into trigger types) and public Greenhouse / Lever / Ashby job boards for AI hiring. Checks robots.txt, caches for a day, waits between calls |
| `radar/score.py` | Turns accounts and triggers into an explainable 0-100 score, tier, route, play and angle |
| `radar/build.py` | Runs it all and renders the dashboard |
| `radar/template.html` | The dashboard (vanilla JS, no build step) |

## Scoring in one line

score = segment fit 30 + scale 20 + timing 20 + market priority 15 + reference pull 10 + build risk 5. Change any of them in `radar/config.py` or with the sliders.

## Data rules

- Firm-level public data only: press, news feeds, company job boards, regulator registers.
- No LinkedIn scraping, no personal emails or phone numbers.
- robots.txt is respected; anything disallowed is skipped.
- "Customer (reported)" means named in press but not confirmed by the firm. Scale bands and seat counts are planning assumptions, marked as such.

## Next steps if Rogo used it

1. Swap the seed list for Rogo's CRM accounts and push tiers back as a field.
2. Add Rogo's own signals: product usage at existing clients, inbound form fills, event attendance.
3. Run `--live` weekly and review new Tier A triggers in the Monday pipeline meeting.
