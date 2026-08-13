"""Which plants need checking on this run.

Deliberately pure: takes a date, returns a list. No I/O, no clock, no network —
so the tests can drive it across DST boundaries and leap years without mocking.

The bot polls on a schedule (`run_every_days`) that is coarser than some plants'
watering cadence, so "due" cannot mean "the cadence lands exactly on today" —
that would silently skip any plant whose due date falls between two runs. It
means "the cadence came up at some point in the window since the last run".
"""
from datetime import date


def days_overdue(today: date, anchor_date: date, interval_days: int) -> int | None:
    """Days since this plant's most recent due date. 0 means due today.

    Returns None if the plant's anchor is still in the future.
    """
    if interval_days < 1:
        raise ValueError(f"interval_days must be >= 1, got {interval_days}")
    if today < anchor_date:
        return None
    return (today - anchor_date).days % interval_days


def is_due(today: date, anchor_date: date, interval_days: int,
           window_days: int = 1) -> bool:
    """True if the plant came due within the last `window_days` days.

    `window_days` is the polling cadence. At 1 (daily runs) this reduces to an
    exact match on the due date; at 7 it catches anything that came due since
    the previous weekly run.
    """
    if window_days < 1:
        raise ValueError(f"window_days must be >= 1, got {window_days}")
    overdue = days_overdue(today, anchor_date, interval_days)
    return overdue is not None and overdue < window_days


def due_plants(today: date, plants: list[dict], window_days: int = 1) -> list[dict]:
    """Plants due on this run, most overdue first, each tagged with its lateness."""
    due = []
    for p in plants:
        anchor = date.fromisoformat(p["anchor_date"])
        if is_due(today, anchor, p["interval_days"], window_days):
            due.append({**p, "days_overdue": days_overdue(today, anchor, p["interval_days"])})
    return sorted(due, key=lambda p: p["days_overdue"], reverse=True)


def _lateness(days: int) -> str:
    if days == 0:
        return "due today"
    if days == 1:
        return "due yesterday"
    return f"due {days} days ago"


def format_message(plants: list[dict]) -> str:
    """Build the Discord message body.

    Phrased as *check the soil*, not *water now*. Overwatering kills more
    houseplants than drought, so the schedule is a memory aid — the finger test
    is the actual decision.
    """
    if len(plants) == 1:
        header = "**Plant check**"
    else:
        header = f"**Plant check — {len(plants)} plants**"

    lines = [header, ""]
    for p in plants:
        location = f" ({p['location']})" if p.get("location") else ""
        lines.append(f"- **{p['name']}**{location} — {_lateness(p['days_overdue'])}")
    lines.append("")
    lines.append("_Poke a finger 2cm into the soil. Water only if it comes out dry._")
    return "\n".join(lines)
