"""Sensoren für das Dashboard, nur zum Anschauen."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .engine import level_info, title_for
from .hub import Hub


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    hub: Hub = hass.data[DOMAIN]
    async_add_entities([OpenQuests(hub, entry), BossSensor(hub, entry), FreeLands(hub, entry)])
    known: set[str] = set()

    @callback
    def add_heroes() -> None:
        known.intersection_update(hub.game.state["heroes"])
        new = [uid for uid in hub.game.state["heroes"] if uid not in known]
        known.update(new)
        if new:
            async_add_entities([HeroLevel(hub, entry, uid) for uid in new])

    add_heroes()
    entry.async_on_unload(hub.async_listen(add_heroes))


class HeldenhausSensor(SensorEntity):
    """Gemeinsame Grundlage."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, hub: Hub, entry: ConfigEntry, key: str) -> None:
        self.hub = hub
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)}, name="Heldenhaus", entry_type=DeviceEntryType.SERVICE
        )

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(self.hub.async_listen(self.async_write_ha_state))


class OpenQuests(HeldenhausSensor):
    """Zahl der offenen Quests, die Liste steht in den Attributen."""

    _attr_name = "Offene Quests"
    _attr_icon = "mdi:script-text-outline"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _unrecorded_attributes = frozenset({"quests", "zuletzt", "alle_aufgaben"})

    def __init__(self, hub: Hub, entry: ConfigEntry) -> None:
        super().__init__(hub, entry, "offen")

    def _open(self) -> list[dict[str, Any]]:
        today = dt_util.now().date()
        game = self.hub.game
        return [
            {"name": t["name"], "punkte": game.task_points(t, today), "bereich": t["area"]}
            for t in sorted(game.state["tasks"].values(), key=lambda t: t["due"] or "")
            if game.is_open(t, today)
        ]

    @property
    def native_value(self) -> int:
        return len(self._open())

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        state = self.hub.game.state
        heroes = state["heroes"]
        return {
            "quests": self._open()[:20],
            "zuletzt": [
                {
                    "wer": " und ".join(heroes[w]["name"] for w in e["who"] if w in heroes),
                    "was": e["name"],
                    "punkte": e["points"],
                    "wann": e["ts"],
                }
                for e in reversed([e for e in state["log"][-60:] if e["who"]][-5:])
            ],
            "alle_aufgaben": sorted(t["name"] for t in state["tasks"].values() if not t["archived"]),
            "schonzeit": bool(state["team_rest"]),
        }


class BossSensor(HeldenhausSensor):
    """Der Boss, gegen den gerade gekämpft wird, und das letzte Kapitel."""

    _attr_name = "Boss"
    _attr_icon = "mdi:skull-crossbones-outline"
    _unrecorded_attributes = frozenset({"spruch", "kapitel_text"})

    def __init__(self, hub: Hub, entry: ConfigEntry) -> None:
        super().__init__(hub, entry, "boss")

    def _item(self) -> dict[str, Any] | None:
        boss = self.hub.game.state["boss"]
        return self.hub.game._boss_item(boss["id"]) if boss else None

    @property
    def native_value(self) -> str:
        item = self._item()
        return item["name"] if item else "Keiner"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        game, item = self.hub.game, self._item()
        boss, chapters = game.state["boss"], game.state["chapters"]
        season = game.season(dt_util.now().date())
        return {
            "lebenspunkte": boss["hp"] if boss else None,
            "lebenspunkte_voll": boss["max"] if boss else None,
            "offene_teile": game._boss_steps() if boss else None,
            "spruch": item["worte"][game._boss_stage(boss)] if item else None,
            "besiegt": sum(d["n"] for d in game.state["boss_done"].values()),
            "jahreszeit": season["name"] if season else None,
            "ereignisse": [e["name"] for e in game.lex["ereignisse"] if game._omen(e["id"], dt_util.now())],
            "kapitel": chapters[-1]["title"] if chapters else None,
            "kapitel_text": " ".join(chapters[-1]["text"]) if chapters else None,
        }


class FreeLands(HeldenhausSensor):
    """Wie viele Länder der Landkarte befreit sind; die Karte selbst liest die Attribute."""

    _attr_name = "Befreite Länder"
    _attr_icon = "mdi:map-legend"
    _unrecorded_attributes = frozenset({"bosse", "eigene", "kampf", "bauten", "loeffel", "zimmer"})

    def __init__(self, hub: Hub, entry: ConfigEntry) -> None:
        super().__init__(hub, entry, "laender")

    @property
    def native_value(self) -> int:
        game = self.hub.game
        return sum(b["id"] in game.state["boss_done"] for b in game.lands())

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        game, boss = self.hub.game, self.hub.game.state["boss"]
        lex = {b["id"]: b for b in game.lex["bosse"]}
        starts = {s["id"]: s["von"] for s in game.lex["saison"]}
        return {
            "bosse": [
                {**{k: b[k] for k in ("id", "won", "free", "season")}, "name": lex[b["id"]]["name"], "icon": lex[b["id"]]["icon"], "ab": starts.get(b["season"])}
                for b in game.boss_list(dt_util.now().date())
            ],
            "eigene": [
                {"id": b["id"], "name": b["name"], "icon": b["icon"], "won": game.state["boss_done"].get(b["id"], {}).get("n", 0)}
                for b in list(game.state["own_bosses"].values())[-6:]
            ],
            "laender": len(game.lands()),
            "zimmer": game.present_rooms(),
            "bauten": dict(game.state["builds"]),
            "loeffel": {k: game.state["spoon"][k] for k in ("land", "n")},
            "kampf": {"id": boss["id"], "hp": boss["hp"], "max": boss["max"], "spruch": self._words(boss)} if boss else None,
        }

    def _words(self, boss: dict[str, Any]) -> str:
        item = self.hub.game._boss_item(boss["id"])
        return item["worte"][self.hub.game._boss_stage(boss)]


class HeroLevel(HeldenhausSensor):
    """Stufe eines Helden."""

    _attr_icon = "mdi:shield-sword-outline"
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, hub: Hub, entry: ConfigEntry, uid: str) -> None:
        super().__init__(hub, entry, f"held_{uid}")
        self.uid = uid

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(self.hub.async_listen(self._update))

    @callback
    def _update(self) -> None:
        """Nach einem Neuanfang verschwindet auch der Sensor des alten Helden."""
        if self.uid in self.hub.game.state["heroes"]:
            self.async_write_ha_state()
        elif self.registry_entry:
            er.async_get(self.hass).async_remove(self.entity_id)

    @property
    def available(self) -> bool:
        return self.uid in self.hub.game.state["heroes"]

    @property
    def _hero(self) -> dict[str, Any]:
        return self.hub.game.state["heroes"][self.uid]

    @property
    def name(self) -> str:
        hero = self.hub.game.state["heroes"].get(self.uid)
        return f"Stufe {hero['name']}" if hero else "Stufe"

    @property
    def native_value(self) -> int:
        return level_info(self._hero["xp"])[0]

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        hero = self._hero
        level, inside, need = level_info(hero["xp"])
        return {
            "held": hero["name"],
            "titel": hero["title"] or title_for(level),
            "klasse": next((c["name"] for c in self.hub.game.lex["klassen"] if c["id"] == hero["cls"]), None),
            "karten": sum(n > 0 for n in hero["cards"].values()),
            "punkte": inside,
            "punkte_bis_aufstieg": need,
            "gold": hero["gold"],
            "erledigt": hero["done"],
            "serie": self.hub.game._streak(hero, dt_util.now().date()),
            "schonzeit": bool(hero["rest"]),
        }
