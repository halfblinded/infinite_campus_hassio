"""Helpers for school days and no-school days."""
from __future__ import annotations

from datetime import date, timedelta
from typing import Any


def day_event_name(events: list[dict[str, Any]], day: date) -> str | None:
    """Names of the day events on a date, joined with ', ' (None if none)."""
    names = [
        str(e.get("name")).strip()
        for e in events
        if str(e.get("date"))[:10] == day.isoformat() and e.get("name")
    ]
    return ", ".join(dict.fromkeys(names)) or None


def no_school_days(
    info: dict[str, Any], start: date, end: date
) -> list[tuple[date, str]]:
    """Weekdays without instruction in [start, end), inside the school year."""
    days: list[str] = info.get("days") or []
    if not days:
        return []
    school = set(days)
    first = date.fromisoformat(days[0])
    last = date.fromisoformat(days[-1])
    out: list[tuple[date, str]] = []
    day = max(start, first)
    while day < end and day <= last:
        if day.weekday() < 5 and day.isoformat() not in school:
            out.append((day, day_event_name(info.get("events") or [], day) or "No school"))
        day += timedelta(days=1)
    return out
