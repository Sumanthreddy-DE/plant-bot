# plant-bot

Posts a Discord reminder on the days my plants need checking. No server, no
database, no state.

## How it works

```
cron-job.org  ──POST──>  GitHub Actions  ──webhook──>  Discord #plants
  Sundays 08:30          python -m src.main
```

Each plant in `plants.json` has an `anchor_date` and an `interval_days`. Because
the cadence is recomputed from scratch on every run, there is nothing to write
back and nothing that can drift out of sync.

The polling schedule is coarser than some plants' watering cadence, so "due"
cannot mean "the cadence lands exactly on today" — that would silently skip any
plant whose due date falls between two runs, with the workflow still reporting
success. Instead a plant is reported if it came due at any point in the window
since the last run:

```
(today - anchor_date) % interval_days  <  run_every_days
```

`run_every_days` in `plants.json` **must match the cron-job.org cadence.** Set
it to 7 for a weekly trigger, 1 for a daily one. Too low and plants fall through
the gap; too high and plants get reported before they're due.

The message reports how overdue each plant is, since with weekly polling a plant
may have come due several days before you hear about it.

When nothing is due, the bot stays silent. A bot that pings regardless gets
muted, and a muted bot may as well not exist.

### What weekly polling costs

Anything on a cadence shorter than about a week gets reported on every run,
which is the best a weekly poll can do — you check it weekly rather than when
it's actually thirsty. Fine for most houseplants (10–14 days in winter, 5–7 in
summer); thin for fast-drying herbs in a hot room. Move `run_every_days` and the
cron-job.org schedule to daily together if that becomes a problem.

## The message says *check*, not *water*

Overwatering kills more houseplants than drought. The schedule is a memory aid;
the finger test is the actual decision. So the reminder reads:

> **Plant check — 2 plants**
>
> - **Monstera** (living room) — due 3 days ago
> - **Basil** (kitchen) — due today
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
3. cron-job.org: Sundays 08:30 Europe/Berlin, `POST` to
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
