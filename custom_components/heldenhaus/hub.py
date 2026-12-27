"""Verbindet die Spielregeln mit Home Assistant."""

from __future__ import annotations

from collections.abc import Callable
import json
import logging
from pathlib import Path
from typing import Any

from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import STORAGE_KEY, STORAGE_VERSION
from .engine import Game


_LOGGER = logging.getLogger(__name__)


def _starter() -> list[dict[str, Any]]:
    return json.loads(Path(__file__).with_name("startpaket.json").read_text(encoding="utf-8"))


class Hub:
    """Hält den Spielstand und meldet Änderungen."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self.store: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, STORAGE_KEY, private=True, atomic_writes=True
        )
        self.game: Game
        self.listeners: set[Callable[[], None]] = set()

    async def async_load(self) -> None:
        starter = await self.hass.async_add_executor_job(_starter)
        self.game = Game(await self.store.async_load(), starter)

    @callback
    def async_start(self) -> CALLBACK_TYPE:
        """Kurz nach Mitternacht werden neue Quests fällig."""
        return async_track_time_change(
            self.hass, lambda _now: self.hass.loop.call_soon_threadsafe(self.async_notify), hour=0, minute=0, second=3
        )

    @callback
    def async_listen(self, listener: Callable[[], None]) -> CALLBACK_TYPE:
        self.listeners.add(listener)
        return lambda: self.listeners.discard(listener)

    @callback
    def async_notify(self) -> None:
        for listener in list(self.listeners):
            try:
                listener()
            except Exception:  # Anzeigefehler dürfen das Spiel nie aufhalten
                _LOGGER.exception("Eine Anzeige konnte nicht aktualisiert werden")

    def view(self, uid: str) -> dict[str, Any]:
        return self.game.view(uid, dt_util.now())

    async def async_apply(self, uid: str, op: dict[str, Any]) -> dict[str, Any]:
        """Aktion ausführen und sofort speichern, damit nichts verloren geht."""
        result = self.game.apply(uid, op, dt_util.now())
        try:
            await self.async_save_now()
        finally:
            self.async_notify()
        return result

    async def async_open_by_name(self, name: str) -> bool | None:
        wanted = name.strip().casefold()
        task = next(
            (t for t in self.game.state["tasks"].values() if not t["archived"] and t["name"].casefold() == wanted),
            None,
        )
        if task is None:
            return None
        opened = self.game.open_task(task, dt_util.now().date())
        self.async_notify()
        await self.async_save_now()
        return opened

    async def async_save_now(self) -> None:
        await self.store.async_save(self.game.state)
