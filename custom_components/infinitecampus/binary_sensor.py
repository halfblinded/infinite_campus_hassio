"""School day binary sensor: on when today is an instructional day."""
from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import DOMAIN, SCAN_INT
from .schoolday import day_event_name

SCAN_INTERVAL = SCAN_INT


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up one School Day sensor per student."""
    hub = hass.data[DOMAIN][config_entry.entry_id]
    info = await hub.poll_school_days()
    async_add_entities(
        [SchoolDaySensor(hub, pid, data["name"]) for pid, data in info.items()],
        True,
    )


class SchoolDaySensor(BinarySensorEntity):
    """On when today is a school day for the student."""

    _attr_icon = "mdi:school"

    def __init__(self, hub, person_id: int, name: str) -> None:
        self._hub = hub
        self._pid = person_id
        self._attr_name = f"{name} School Day"
        self._attr_unique_id = f"ic_school_day_{person_id}"
        self._attrs: dict[str, Any] = {}

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return self._attrs

    async def async_update(self) -> None:
        info = (await self._hub.poll_school_days()).get(self._pid)
        if not info or not info["days"]:
            self._attr_available = False
            return
        self._attr_available = True
        today = dt_util.now().date()
        days: list[str] = info["days"]
        iso = today.isoformat()
        self._attr_is_on = iso in days
        upcoming_end = (today + timedelta(days=13)).isoformat()
        self._attrs = {
            "reason": day_event_name(info["events"], today),
            "next_school_day": next((d for d in days if d > iso), None),
            "upcoming_school_days": [d for d in days if iso <= d <= upcoming_end],
            "first_day": days[0],
            "last_day": days[-1],
        }
