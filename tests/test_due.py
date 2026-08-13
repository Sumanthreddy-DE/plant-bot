from datetime import date

import pytest

from src.due import due_plants, format_message, is_due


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


def test_due_plants_filters_the_list():
    plants = [
        {"name": "Weekly", "anchor_date": "2026-08-13", "interval_days": 7},
        {"name": "Fortnightly", "anchor_date": "2026-08-13", "interval_days": 14},
    ]
    due = due_plants(date(2026, 8, 20), plants)
    assert [p["name"] for p in due] == ["Weekly"]


def test_message_names_every_due_plant():
    plants = [
        {"name": "Monstera", "location": "living room",
         "anchor_date": "2026-08-13", "interval_days": 7},
        {"name": "Basil", "anchor_date": "2026-08-13", "interval_days": 7},
    ]
    message = format_message(plants)
    assert "Monstera" in message
    assert "living room" in message
    assert "Basil" in message
    assert "2 plants" in message


def test_message_says_check_not_water():
    message = format_message([{"name": "Monstera", "anchor_date": "2026-08-13",
                               "interval_days": 7}])
    assert "dry" in message.lower()
