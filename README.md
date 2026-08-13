# plant-bot

Posts a Discord reminder on the days my plants need checking. No server, no
database, no state.

## How it works

```
cron-job.org  ──POST──>  GitHub Actions  ──webhook──>  Discord #plants
  07:40 Berlin           python -m src.main
```

Each plant in `plants.json` has an `anchor_date` and an `interval_days`. A plant
is due when `(today - anchor_date) % interval_days == 0`. That is the whole
algorithm — because the cadence is recomputed from scratch every run, there is
nothing to write back and nothing that can drift out of sync.

On days when nothing is due, the bot stays silent. A bot that pings every day
regardless gets muted, and a muted bot may as well not exist.

## The message says *check*, not *water*

Overwatering kills more houseplants than drought. The schedule is a memory aid;
the finger test is the actual decision. So the reminder reads:

> **Plant check**
>
> - **Monstera** (living room)
>
> _Poke a finger 2cm into the soil. Water only if it comes out dry._

## Adding a plant

Edit `plants.json`:

```json
{
  "name": "Monstera",
  "location": "living room",
  "anchor_date": "2026-08-13",
  "interval_days": 7
}
```

`anchor_date` is the day it was last watered. `interval_days` depends on far
more than species — pot size, drainage, light and room temperature all matter,
and the interval typically stretches 2–3× in winter.

## Setup

1. Discord: `#plants` → Channel Settings → Integrations → Webhooks → New.
2. `gh secret set DISCORD_PLANT_WEBHOOK --repo Sumanthreddy-DE/plant-bot`
3. cron-job.org: daily 07:40 Europe/Berlin, `POST` to
   `https://api.github.com/repos/Sumanthreddy-DE/plant-bot/actions/workflows/water.yml/dispatches`
   with a fine-grained PAT (Actions: write) and body `{"ref":"main"}`.

## Running locally

```bash
pip install -r requirements-dev.txt
pytest -q

DISCORD_PLANT_WEBHOOK="https://discord.com/api/webhooks/..." python -m src.main
```

## Not built yet

Deliberately deferred until the plants exist and the habit is proven:

- **Acknowledgement loop** — ✅ react to mark watered, so `anchor_date` advances
  from reality instead of assumption. Needs inbound polling and committed state.
- **Seasonal multiplier** — winter intervals stretch; right now that means
  hand-editing `interval_days` twice a year.
- **Travel pause.**
- **Deadman** — if cron-job.org stops firing, nothing currently notices.
