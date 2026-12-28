"""Heldenhaus: der Haushalt als Rollenspiel."""

from __future__ import annotations

from pathlib import Path

from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType
import voluptuous as vol

from .const import DOMAIN
from .fehler import GameError
from .geschichte import EVENT_HOURS
from .hub import Hub
from .ws import async_register

PLATFORMS = [Platform.SENSOR]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Schnittstelle für die App und die Aktion für Automationen anmelden."""
    async_register(hass)
    # Die Landkarte fürs Dashboard, als Ressource /heldenhaus_karte/heldenhaus-landkarte.js einzutragen
    await hass.http.async_register_static_paths(
        [StaticPathConfig("/heldenhaus_karte", str(Path(__file__).parent / "www"), False)]
    )

    async def open_quest(call: ServiceCall) -> ServiceResponse:
        hub: Hub | None = hass.data.get(DOMAIN)
        if hub is None:
            raise ServiceValidationError("Heldenhaus ist nicht eingerichtet.")
        found = await hub.async_open_by_name(call.data["name"])
        if found is None:
            raise ServiceValidationError(f"Aufgabe „{call.data['name']}“ nicht gefunden.")
        return {"hervorgeholt": found}

    hass.services.async_register(
        DOMAIN,
        "quest_oeffnen",
        open_quest,
        schema=vol.Schema({vol.Required("name"): cv.string}),
        supports_response=SupportsResponse.OPTIONAL,
    )

    async def house_event(call: ServiceCall) -> None:
        hub: Hub | None = hass.data.get(DOMAIN)
        if hub is None:
            raise ServiceValidationError("Heldenhaus ist nicht eingerichtet.")
        try:
            await hub.async_omen(call.data["art"], call.data["stunden"])
        except GameError as err:
            raise ServiceValidationError(err.message) from err

    hass.services.async_register(
        DOMAIN,
        "ereignis",
        house_event,
        schema=vol.Schema({vol.Required("art"): cv.string, vol.Optional("stunden", default=3): vol.All(vol.Coerce(int), vol.Range(*EVENT_HOURS))}),
    )
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Spielstand laden."""
    hub = Hub(hass)
    await hub.async_load()
    hass.data[DOMAIN] = hub
    entry.async_on_unload(hub.async_start())
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Spielstand sichern und abmelden."""
    if unloaded := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        await hass.data.pop(DOMAIN).async_save_now()
    return unloaded
