"""Plant Bot — main orchestrator.

Runs once per day via GitHub Actions. Reads plants.json, works out which plants
are due, posts one Discord message. Holds no state: the cadence is computed from
each plant's anchor_date, so nothing is written back and nothing can drift.
"""
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from src.due import due_plants, format_message
from src.notify import send_discord

PLANTS_FILE = Path(__file__).parent.parent / "plants.json"


def main() -> None:
    webhook_url = os.environ.get("DISCORD_PLANT_WEBHOOK")
    if not webhook_url:
        print("ERROR: Missing environment variable: DISCORD_PLANT_WEBHOOK")
        sys.exit(1)

    try:
        config = json.loads(PLANTS_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print(f"ERROR: Could not read {PLANTS_FILE.name}: {e}")
        sys.exit(1)

    plants = config.get("plants", [])
    if not plants:
        print("No plants configured. Nothing to do.")
        return

    # "Today" means today where the plants are, not on the UTC runner.
    tz = ZoneInfo(config.get("timezone", "Europe/Berlin"))
    today = datetime.now(tz).date()

    # Must match the cron-job.org cadence. If the trigger fires weekly but this
    # says 1, every plant that comes due between runs is silently skipped.
    window_days = config.get("run_every_days", 1)

    try:
        due = due_plants(today, plants, window_days)
    except (KeyError, ValueError) as e:
        print(f"ERROR: Bad entry in {PLANTS_FILE.name}: {e}")
        sys.exit(1)

    print(f"{today}: {len(due)} of {len(plants)} plant(s) due.")

    if not due:
        # Staying quiet on quiet days is the point — a bot that pings daily
        # regardless gets muted, and then it may as well not exist.
        return

    message = format_message(due)
    try:
        send_discord(webhook_url, message)
    except RuntimeError as e:
        # Exit non-zero so the Actions run goes red and GitHub emails the failure.
        print(f"SEND FAILED: {e}")
        sys.exit(1)

    print(f"Sent: {', '.join(p['name'] for p in due)}")


if __name__ == "__main__":
    main()
