# How to explain the radar in an interview (2 minutes)

1. **The problem.** Rogo is hiring fast in APAC. A new AE in Singapore or Tokyo needs to know which 40 firms to call first, who to ask for, and what to say. Today that lives in people's heads and spreadsheets.
2. **What it does.** It takes about 40 APAC banks, securities houses, PE firms, sovereign funds and asset managers and scores each from 0 to 100 on six things: how close the firm is to Rogo's proven buyer, its size, recent public triggers, market priority, whether a Rogo user nearby makes a good reference, and whether the firm builds its own AI.
3. **Why the triggers matter.** A fund close or an AI rollout is the reason to call this month. Each trigger fades with age (it halves every 120 days), so the list stays current.
4. **What the GTM head gets.** Tier A/B/C, the route (Enterprise AE, Commercial AE, or Client Strategy for expansion), the entry persona by title, the play, and a first-line angle. Plus a market by segment heatmap and pipeline maths they can change live.
5. **How it stays honest.** Firm-level public data only, sources linked on every trigger, robots.txt respected, no personal data scraped. All the weights live in one config file, so the team can argue with them.
6. **How it would run at Rogo.** Run it weekly with `--live`, push Tier A changes into Salesforce or HubSpot, and review the trigger feed on Monday mornings.

**If asked "is this a scraper?":** It is a collector. It reads public news feeds and public job boards for firm-level signals, and it is built so it never touches LinkedIn or personal contact data.
