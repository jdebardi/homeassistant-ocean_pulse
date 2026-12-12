"""Development-card refresh requests reuse the paired production coordinator."""
from __future__ import annotations

from datetime import timedelta
import logging
from time import monotonic
from typing import Any

import voluptuous as vol
from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv, entity_registry as er
from homeassistant.helpers.event import async_call_later, async_track_time_interval
from homeassistant.helpers.service import async_register_admin_service

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)
_SERVICE = "command_refresh"
_WINDOWS = f"{DOMAIN}_command_refresh_windows"


class RefreshWindow:
    """Bounded requests to an older coordinator; never create an API client."""

    def __init__(self, hass: Any, coordinator: Any, device_id: str | None = None) -> None:
        self.hass = hass
        self.coordinator = coordinator
        self.deadline = 0.0
        self.inflight = False
        self._interval = None
        self._expiry = None
        self._generation = 0
        self.device_id = device_id
        self.requests: set[str] = set()
        self._feedback_remove = None

    @callback
    def start(self, request_id: str | None = None) -> None:
        if request_id:
            self.requests.add(request_id)
        if self.device_id and self._feedback_remove is None and callable(getattr(self.coordinator, "async_add_listener", None)):
            self._feedback_remove = self.coordinator.async_add_listener(self.feedback)
        self._generation += 1
        generation = self._generation
        self.deadline = monotonic() + 120
        if self._expiry:
            self._expiry()
        if self._interval is None:
            self._interval = async_track_time_interval(self.hass, self.tick, timedelta(seconds=10))
        @callback
        def finish(_now: Any) -> None:
            if generation == self._generation:
                self.cancel()
        self._expiry = async_call_later(self.hass, 120, finish)

    async def tick(self, _now: Any) -> None:
        if monotonic() >= self.deadline or self.coordinator not in self.hass.data.get("ocean_pulse", {}).values():
            self.cancel()
            return
        if self.inflight:
            return
        native_interval = getattr(self.coordinator, "update_interval", None)
        if isinstance(native_interval, timedelta) and native_interval.total_seconds() <= 10:
            return
        self.inflight = True
        try:
            await self.coordinator.async_request_refresh()
        except Exception:
            _LOGGER.warning("Temporary development command refresh failed")
        finally:
            self.inflight = False

    @callback
    def feedback(self) -> None:
        """Publish only command readouts from successful production updates."""
        if not getattr(self.coordinator, "last_update_success", False):
            return
        data = self.coordinator.data or {}
        levels = {4: "Off", 3: "Low", 2: "Medium", 1: "High"}
        values = {key: levels.get(data.get(key)) for key in (
            "SEAT_HEAT_DRIVER", "SEAT_HEAT_PASSENGER", "SEAT_HEAT_REAR_LEFT", "SEAT_HEAT_REAR_RIGHT")}
        raw = data.get("STEERING_WHEEL_HEAT")
        values["STEERING_WHEEL_HEAT"] = None if raw is None else "on" if raw else "off"
        self.hass.bus.async_fire("ocean_dash_dev_command_feedback", {
            "device_id": self.device_id, "request_ids": sorted(self.requests), "values": values,
        })

    @callback
    def cancel(self) -> None:
        self._generation += 1
        self.deadline = 0.0
        self.requests.clear()
        if self._feedback_remove:
            self._feedback_remove()
            self._feedback_remove = None
        if self._interval:
            self._interval()
            self._interval = None
        if self._expiry:
            self._expiry()
            self._expiry = None


async def async_register_command_refresh(hass: Any) -> None:
    """Only admins may request a short refresh window for a real command entity."""
    windows = hass.data.setdefault(_WINDOWS, {})
    async def handle(call: Any) -> None:
        row = er.async_get(hass).async_get(call.data["entity_id"])
        if row is None or row.platform != "ocean_pulse" or row.entity_id.split(".")[0] not in ("button", "switch", "lock", "select", "number"):
            raise HomeAssistantError("Choose an existing Ocean Pulse command entity")
        coordinator = hass.data.get("ocean_pulse", {}).get(row.config_entry_id)
        if coordinator is None:
            raise HomeAssistantError("The paired Ocean Pulse integration is unavailable")
        if getattr(getattr(coordinator, "config_entry", None), "pref_disable_polling", False):
            return
        if callable(getattr(coordinator, "async_begin_command_polling", None)):
            coordinator.async_begin_command_polling()
        window = windows.setdefault(row.config_entry_id, RefreshWindow(hass, coordinator, getattr(row, "device_id", None)))
        if window.coordinator is not coordinator:
            window.cancel()
            window = windows[row.config_entry_id] = RefreshWindow(hass, coordinator, getattr(row, "device_id", None))
        window.start(call.data.get("request_id"))
    async_register_admin_service(hass, DOMAIN, _SERVICE, handle, schema=vol.Schema({vol.Required("entity_id"):cv.entity_id,vol.Optional("request_id"):cv.string}))


@callback
def async_unload_command_refresh(hass: Any) -> None:
    for window in hass.data.pop(_WINDOWS, {}).values():
        window.cancel()
    hass.services.async_remove(DOMAIN, _SERVICE)
