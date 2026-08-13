from datetime import date

import pytest

from src.due import days_overdue, due_plants, format_message, is_due


# --- cadence, daily polling (window_days=1) ---------------------------------

def test_anchor_day_is_due():
    assert is_due(date(2026, 8, 13), date(2026, 8, 13), 7)


def test_day_before_anchor_is_never_due():
    assert not is_due(date(2026, 8, 12), date(2026, 8, 13), 7)


def test_fires_on_each_interval():
    anchor = date(2026, 8, 13)
    assert is_due(date(2026, 8, 20), anchor, 7)
    assert is_due(date(2026, 8, 27), anchor, 7)


def test_quiet_between_intervals():
    anchor = date(2026, 8, 13)
    for offset in (1, 3, 6, 8):
        day = date.fromordinal(anchor.toordinal() + offset)
        assert not is_due(day, anchor, 7), f"should be quiet {offset} days in"


def test_daily_interval_always_due():
    assert is_due(date(2026, 12, 25), date(2026, 8, 13), 1)


def test_spans_dst_change_without_drifting():
    # Germany leaves DST on 2026-10-25. Date arithmetic must not care.
    anchor = date(2026, 10, 18)
    assert is_due(date(2026, 10, 25), anchor, 7)
    assert is_due(date(2026, 11, 1), anchor, 7)


def test_spans_leap_day():
    anchor = date(2028, 2, 26)
    assert is_due(date(2028, 3, 4), anchor, 7)  # 2028 is a leap year


def test_rejects_zero_interval():
    with pytest.raises(ValueError):
        is_due(date(2026, 8, 13), date(2026, 8, 13), 0)


def test_rejects_zero_window():
    with pytest.raises(ValueError):
        is_due(date(2026, 8, 13), date(2026, 8, 13), 7, window_days=0)


# --- weekly polling: nothing may fall through the gap -----------------------

def test_weekly_poll_catches_plant_due_midweek():
    # Anchor Monday, 10-day cadence, job runs Saturdays. The plant comes due on
    # a Thursday. Daily polling would have caught it; weekly must too.
    anchor = date(2026, 8, 3)      # Monday
    due_day = date(2026, 8, 13)    # Thursday, 10 days later
    assert is_due(due_day, anchor, 10, window_days=1)

    next_run = date(2026, 8, 15)   # Saturday
    assert not is_due(next_run, anchor, 10, window_days=1), "exact-match would skip it"
    assert is_due(next_run, anchor, 10, window_days=7), "window must catch it"


def test_weekly_poll_still_quiet_for_a_long_cadence():
    # 30-day plant, anchored today, must not be reported next week.
    anchor = date(2026, 8, 13)
    assert not is_due(date(2026, 8, 20), anchor, 30, window_days=7)


def test_weekly_poll_reports_weekly_plant_every_run():
    anchor = date(2026, 8, 13)
    for weeks in range(1, 5):
        day = date.fromordinal(anchor.toordinal() + 7 * weeks)
        assert is_due(day, anchor, 7, window_days=7)


# --- lateness ---------------------------------------------------------------

def test_days_overdue_counts_from_last_due_date():
    anchor = date(2026, 8, 3)
    assert days_overdue(date(2026, 8, 13), anchor, 10) == 0   # due today
    assert days_overdue(date(2026, 8, 15), anchor, 10) == 2   # due 2 days ago


def test_days_overdue_is_none_before_anchor():
    assert days_overdue(date(2026, 8, 1), date(2026, 8, 13), 7) is None


# --- selection and formatting ----------------------------------------------

def test_due_plants_filters_the_list():
    plants = [
        {"name": "Weekly", "anchor_date": "2026-08-13", "interval_days": 7},
        {"name": "Monthly", "anchor_date": "2026-08-13", "interval_days": 30},
    ]
    due = due_plants(date(2026, 8, 20), plants, window_days=7)
    assert [p["name"] for p in due] == ["Weekly"]


def test_due_plants_sorts_most_overdue_first():
    plants = [
        {"name": "Barely", "anchor_date": "2026-08-13", "interval_days": 7},
        {"name": "Very", "anchor_date": "2026-08-10", "interval_days": 7},
    ]
    due = due_plants(date(2026, 8, 13), plants, window_days=7)
    assert [p["name"] for p in due] == ["Very", "Barely"]
    assert due[0]["days_overdue"] == 3
    assert due[1]["days_overdue"] == 0


def test_message_names_every_due_plant_with_lateness():
    plants = [
        {"name": "Monstera", "location": "living room",
         "anchor_date": "2026-08-10", "interval_days": 7},
        {"name": "Basil", "anchor_date": "2026-08-13", "interval_days": 7},
    ]
    message = format_message(due_plants(date(2026, 8, 13), plants, window_days=7))
    assert "Monstera" in message
    assert "living room" in message
    assert "due 3 days ago" in message
    assert "Basil" in message
    assert "due today" in message
    assert "2 plants" in message


def test_message_says_yesterday_not_one_day_ago():
    plants = [{"name": "Fern", "anchor_date": "2026-08-12", "interval_days": 7}]
    message = format_message(due_plants(date(2026, 8, 13), plants, window_days=7))
    assert "due yesterday" in message


def test_message_says_check_not_water():
    plants = [{"name": "Monstera", "anchor_date": "2026-08-13", "interval_days": 7}]
    message = format_message(due_plants(date(2026, 8, 13), plants, window_days=7))
    assert "dry" in message.lower()
