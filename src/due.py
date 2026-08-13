"""Which plants need checking today.

Deliberately pure: takes a date, returns a list. No I/O, no clock, no network —
so the tests can drive it across DST boundaries and leap years without mocking.
"""
from datetime import date


def is_due(today: date, anchor_date: date, interval_days: int) -> bool:
    """True if `today` falls on the plant's watering cadence.

    Cadence counts from `anchor_date` — the day the plant was last known to be
    watered. Days before the anchor are never due.
    """
    if interval_days < 1:
        raise ValueError(f"interval_days must be >= 1, got {interval_days}")
    if today < anchor_date:
        return False
    return (today - anchor_date).days % interval_days == 0


def due_plants(today: date, plants: list[dict]) -> list[dict]:
    """Filter a plant list down to the ones due on `today`."""
    return [
        p for p in plants
        if is_due(today, date.fromisoformat(p["anchor_date"]), p["interval_days"])
    ]


def format_message(plants: list[dict]) -> str:
    """Build the Discord message body.

    Phrased as *check the soil*, not *water now*. Overwatering kills more
    houseplants than drought does, so the schedule is a memory aid — the finger
    test is the actual decision.
    """
    if len(plants) == 1:
        header = "**Plant check**"
    else:
        header = f"**Plant check — {len(plants)} plants**"

    lines = [header, ""]
    for p in plants:
        location = f" ({p['location']})" if p.get("location") else ""
        lines.append(f"- **{p['name']}**{location}")
    lines.append("")
    lines.append("_Poke a finger 2cm into the soil. Water only if it comes out dry._")
    return "\n".join(lines)
