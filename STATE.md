# STATE — plant-bot

<!-- Machine-maintained by save-session Step 6b. Do not hand-edit. -->

Status: active
Last touched: 2026-08-13

## What
Weekly plant-watering reminders posted to Discord `#plants`. cron-job.org fires a
GitHub Actions `workflow_dispatch` on Sundays 08:30 Berlin; the Action computes
which plants came due and POSTs one webhook message. No server, no database, no
state written back. Repo: `Sumanthreddy-DE/plant-bot` (private for now).

## Done
- v1 shipped end-to-end 2026-08-13 (e34eabb, d5ab155, dd1ae38)
- Discord message verified landing in `#plants` via manual Actions dispatch
- 19 pytest tests green in CI: cadence, DST crossing, leap day, weekly windowing
- `DISCORD_PLANT_WEBHOOK` secret set; Tests + Plant Check workflows both passing

## Doing
- Waiting on the first cron-job.org-triggered run (Sunday 2026-08-16 08:30) to
  prove the PAT + dispatch endpoint. The Actions-tab run proves nothing about it.

## Pipeline
- Delete the `Smoke Test` entry from `plants.json` once cron-job.org has fired once
- Real plants: user sends photos → ask pot size/material, drainage holes, window
  direction, room temp, floor heating → write the real `plants.json`
- Acknowledgement loop (✅ react → advance `anchor_date` from reality) — needs
  inbound polling + committed state, deliberately deferred from v1
- Seasonal multiplier (winter intervals stretch 2–3×); today it's a hand-edit twice a year
- Travel/pause mode
- Deadman: nothing notices if cron-job.org stops firing
- Flip repo to public once history is eyeballed — no personal data in it

## Resume here
Ask whether the Sunday run fired. If yes, drop the Smoke Test entry and collect
plant photos. If no, debug cron-job.org first: its own execution history, then
`gh run list --repo Sumanthreddy-DE/plant-bot`.

## Landmines
- `run_every_days` in `plants.json` MUST match the cron-job.org cadence. Nothing
  enforces this. Too low → plants silently skipped; too high → nagged early.
- A missed weekly trigger loses a full week — window is 7 days, real gap becomes 14.
- Discord's Cloudflare edge 403s (error 1010) the default `Python-urllib` agent.
  The explicit `User-Agent` in `notify.py` is load-bearing, not decoration.
- The cron-job.org PAT expires. On expiry it 401s silently and reminders just stop.
- Reminders say *check the soil*, never *water now* — overwatering kills more
  houseplants than drought. Keep that framing.
