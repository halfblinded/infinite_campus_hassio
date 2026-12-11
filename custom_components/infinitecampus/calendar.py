"""School calendar: one all-day event per weekday without school."""
from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import DOMAIN, SCAN_INT
from .schoolday import no_school_days

SCAN_INTERVAL = SCAN_INT


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up one School Calendar per student."""
    hub = hass.data[DOMAIN][config_entry.entry_id]
    info = await hub.poll_school_days()
    async_add_entities(
        [SchoolCalendar(hub, pid, data["name"]) for pid, data in info.items()],
        True,
    )


def _to_date(value: date | datetime) -> date:
    if isinstance(value, datetime):
        return dt_util.as_local(value).date()
    return value


class SchoolCalendar(CalendarEntity):
    """No-school days (holidays, breaks, staff days) for a student."""

    _attr_icon = "mdi:calendar-remove"

    def __init__(self, hub, person_id: int, name: str) -> None:
        self._hub = hub
        self._pid = person_id
        self._attr_name = f"{name} School Calendar"
        self._attr_unique_id = f"ic_school_calendar_{person_id}"
        self._info: dict[str, Any] = {}

    def _events(self, start: date, end: date) -> list[CalendarEvent]:
        return [
            CalendarEvent(start=d, end=d + timedelta(days=1), summary=name)
            for d, name in no_school_days(self._info, start, end)
        ]

    @property
    def event(self) -> CalendarEvent | None:
        today = dt_util.now().date()
        upcoming = self._events(today, today + timedelta(days=60))
        return upcoming[0] if upcoming else None

    async def async_update(self) -> None:
        self._info = (await self._hub.poll_school_days()).get(self._pid) or {}

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        self._info = (await self._hub.poll_school_days()).get(self._pid) or self._info
        return self._events(_to_date(start_date), _to_date(end_date))
