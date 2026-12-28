"""Bauplätze, verirrte Teelöffel und Angriffe gelangweilter Bosse."""

from __future__ import annotations

from datetime import date, datetime, timedelta
import random
from typing import Any
import uuid

from .fehler import GameError

BUILD_PRICES = (100, 250, 500)
TOLL = 30
SPOONS, SPOON_GOLD, SPOON_STAY = 13, 5, 5
SPOON_TITLE = "Silberne Spürnase"
PERSONAL = ("tausch", "aufschub")  # diese Besonderheiten hat jeder Held für sich
ATTACK_AFTER, ATTACK_HOURS = timedelta(days=2), timedelta(hours=24)


def _monday(day: date) -> str:
    return (day - timedelta(days=day.weekday())).isoformat()


class Bau:
    """Wird in Game eingemischt."""

    state: dict[str, Any]
    lex: dict[str, Any]

    # ---------------------------------------------------------- Bauplätze

    def _area(self, land: str) -> str:
        return next(b["bereich"] for b in self.lex["bosse"] if b["id"] == land)

    def _built(self, art: str) -> bool:
        """Steht das Bauwerk mit dieser Besonderheit schon in voller Pracht?"""
        return any(b["art"] == art and self.state["builds"].get(b["id"], 0) >= 3 for b in self.lex["bauten"])

    def _build_gold(self, area: str) -> int:
        return sum(self._area(land) == area for land in self.state["builds"])

    def _build_percent(self, area: str) -> int:
        return 5 * sum(level >= 2 and self._area(land) == area for land, level in self.state["builds"].items())

    def _first_today(self, uid: str, now: datetime) -> bool:
        return not any(uid in e["who"] and datetime.fromisoformat(e["ts"]).date() == now.date() for e in self.state["log"][-200:])

    def _op_fund_give(self, uid: str, op: dict[str, Any], now: datetime) -> dict[str, Any]:
        hero, gold = self.state["heroes"][uid], op.get("gold")
        if isinstance(gold, bool) or not isinstance(gold, int) or gold < 1:
            raise GameError("ungueltig", "Wie viel Gold soll in die Baukasse?")
        if hero["gold"] < gold:
            raise GameError("gold", f"So viel Gold hast du nicht. In deinem Beutel klimpern {hero['gold']}.")
        hero["gold"] -= gold
        self.state["fund"] += gold
        return {"gold": gold}

    def _op_build(self, uid: str, op: dict[str, Any], now: datetime) -> dict[str, Any]:
        item = self._lex("bauten", op.get("land"), "Diesen Bauplatz")
        land, builds = item["id"], self.state["builds"]
        if land not in self.state["boss_done"]:
            raise GameError("besetzt", "Hier sitzt noch ein Boss auf dem Bauplatz.")
        level = builds.get(land, 0)
        if level >= len(BUILD_PRICES):
            raise GameError("fertig", "Prächtiger wird es nicht. Der Baumeister hat schon Feierabend.")
        price = BUILD_PRICES[level]
        if self.state["fund"] < price:
            raise GameError("gold", f"In der Baukasse fehlen noch {price - self.state['fund']} Gold.")
        self.state["fund"] -= price
        builds[land] = level + 1
        said = f"{item['name']}, Stufe {level + 1}: {item['stufen'][level]}"
        self._event("bau", item["name"], said, now)
        return {"land": land, "level": level + 1}

    def _special_free(self, uid: str, item: dict[str, Any], today: date) -> bool:
        key = f"{item['id']}:{uid}" if item["art"] in PERSONAL else item["id"]
        return self.state["specials"].get(key) != _monday(today)

    def _op_special(self, uid: str, op: dict[str, Any], now: datetime) -> dict[str, Any]:
        item, today, result = self._lex("bauten", op.get("land"), "Dieses Bauwerk"), now.date(), {}
        if not item["knopf"]:
            raise GameError("ungueltig", "Das wirkt ganz von allein.")
        if self.state["builds"].get(item["id"], 0) < 3:
            raise GameError("stufe", "Das geht erst, wenn das Bauwerk Stufe 3 hat.")
        if not self._special_free(uid, item, today):
            raise GameError("verbraucht", "Das geht erst am Montag wieder.")
        heroes, art = self.state["heroes"], item["art"]
        name = heroes[uid]["name"]
        if art == "runde":
            for key in heroes:
                self._add_xp(key, 0, 15)
            said = f"{name} hat den Wirt überredet. Er gibt einen aus: 15 Gold für jeden."
        elif art == "kraefte":
            for hero in heroes.values():
                hero["power_used"] = {}
            said = "Ihr habt aus dem Springbrunnen getrunken. Alle Kräfte sind wieder wach."
        elif art == "tausch":
            card = self._own(uid, op.get("card"), 2)
            pool = [c["id"] for c in self.lex["karten"] if c["rang"] == card["rang"] and c["id"] != card["id"]]
            fresh = [c for c in pool if not heroes[uid]["cards"].get(c)] or pool
            new = random.choice(fresh)
            self._take_card(uid, card["id"])
            heroes[uid]["cards"][new] = heroes[uid]["cards"].get(new, 0) + 1
            result = {"card": new, "badges": self._badges(uid)}
            said = f"{name} hat an der Sockenbörse eine Karte eingetauscht. Der Kurs stand günstig."
        elif art == "aufschub":
            task = self._open_free(op)
            if not self.is_open(task, today):
                raise GameError("erledigt", "Verschieben lässt sich nur, was gerade offen ist.")
            self._postpone(task, today)
            said = f"{name} hat „{task['name']}“ in der Orangerie bis morgen vergessen."
        elif art == "zoll":
            self.state["fund"] += TOLL
            said = f"{name} hat am Stadttor Wegezoll kassiert. {TOLL} Gold liegen in der Baukasse."
        elif art == "goldtag":
            if self.state["team_gold_day"] == today.isoformat():
                raise GameError("schon_da", "Heute gibt es schon doppeltes Gold. Mehr passt nicht in den Beutel.")
            self.state["team_gold_day"] = today.isoformat()
            said = f"{name} hat die Therme geöffnet. Doppeltes Gold für alle bis Mitternacht."
        elif art == "schatzsuche":
            for hero in heroes.values():
                hero["nose"] = True
            said = f"{name} hat die Segel gesetzt. Die nächste Quest bringt jedem sicher Beute."
        elif art == "streiche":
            for key in heroes:
                self._give_prank(key, random.Random())
            said = f"{name} hat im Baumhaus geflüstert. Jetzt hat jeder eine Streichkarte mehr."
        else:
            if self.state["cheer_day"] == today.isoformat():
                raise GameError("schon_da", "Heute seid ihr schon angefeuert. Der Tee wäre verschwendet.")
            self.state["cheer_day"] = today.isoformat()
            said = f"{name} hat Kräutertee gekocht. 25 % mehr Punkte für alle bis Mitternacht."
        self.state["specials"][f"{item['id']}:{uid}" if art in PERSONAL else item["id"]] = _monday(today)
        self._event("bau", item["name"], said, now)
        return {"said": said, **result}

    # ----------------------------------------------------------- Teelöffel

    def _spoon_lands(self) -> list[str]:
        """Nur Länder, für deren Bereich es überhaupt Aufgaben gibt."""
        areas = {t["area"] for t in self.state["tasks"].values() if not t["archived"] and not t["paused"] and not t["boss"]}
        return [b["id"] for b in self.lands() if b["bereich"] in areas and b["id"] != self.state["spoon"]["land"]]

    def _tick_spoon(self, now: datetime) -> bool:
        spoon, today = self.state["spoon"], now.date()
        if spoon["n"] >= SPOONS or not self.state["heroes"]:
            return False
        if spoon["next"] is None:
            spoon["next"] = (today + timedelta(days=1)).isoformat()
            return True
        if today < date.fromisoformat(spoon["next"]):
            return False
        rng = random.Random(f"loeffel{spoon['n']}{today}")
        lands = self._spoon_lands()
        if not lands:
            return False
        # Liegt er zu lange, wandert er weiter
        spoon.update(land=rng.choice(lands), next=(today + timedelta(days=SPOON_STAY)).isoformat())
        return True

    def _find_spoon(self, who: list[str], area: str, now: datetime) -> dict[str, Any] | None:
        """Gibt den Stand davor zurück, damit sich der Fund zurücknehmen lässt."""
        spoon = self.state["spoon"]
        if not spoon["land"] or self._area(spoon["land"]) != area:
            return None
        before = dict(spoon)
        number = spoon["n"] + 1
        days = random.Random(f"weiter{number}{now.date()}").randint(2, 4)
        spoon.update(n=number, land=None, next=(now.date() + timedelta(days=days)).isoformat())
        if f"loeffel{number}" in self.lex["geschichten"]:
            self._tell(f"loeffel{number}", now)
        if number == SPOONS:
            for hero in self.state["heroes"].values():
                if SPOON_TITLE not in hero["titles"]:
                    hero["titles"].append(SPOON_TITLE)
            self._event("bau", "Alle dreizehn", "Alle dreizehn Teelöffel sind wieder da. Die Kuchengabel tut überrascht.", now)
        return before

    # ------------------------------------------------------------ Angriffe

    def _tick_attack(self, now: datetime) -> bool:
        """Wird ein Boss zwei Tage nicht getroffen, stellt er etwas an. Es kostet nie etwas."""
        boss, last = self.state["boss"], self.state["attack"]
        if not boss or self.state["team_rest"] or all(h["rest"] for h in self.state["heroes"].values()):
            return False
        since = [datetime.fromisoformat(boss.get("last") or boss["start"])]
        if last:
            since.append(datetime.fromisoformat(last["ts"]))
        if now - max(since) < ATTACK_AFTER:
            return False
        item = self._boss_item(boss["id"])
        text = self._attack_text(item)
        self.state["attack"] = {"id": uuid.uuid4().hex[:12], "boss": boss["id"], "start": boss["start"], "ts": now.isoformat()}
        self._event("boss", item["name"], text["titel"].replace("{b}", item["name"]) + " " + text["text"], now)
        return True

    def _attack_text(self, item: dict[str, Any]) -> dict[str, Any]:
        texts = {a["id"]: a for a in self.lex["angriffe"]}
        return texts.get(item["id"], texts["eigen"])

    def _attack(self, now: datetime) -> dict[str, Any] | None:
        """Der Schmutz bleibt einen Tag, oder bis der Boss wieder getroffen wird."""
        item, boss = self.state["attack"], self.state["boss"]
        if not item or not boss or item["start"] != boss["start"] or now - datetime.fromisoformat(item["ts"]) >= ATTACK_HOURS:
            return None
        if boss.get("last") and datetime.fromisoformat(boss["last"]) > datetime.fromisoformat(item["ts"]):
            return None
        return {"id": item["id"], "boss": item["boss"]}

    # ------------------------------------------------------------ Anzeigen

    def _bau_view(self, uid: str, now: datetime) -> dict[str, Any]:
        today, saturday = now.date(), now + timedelta(days=5 - now.weekday())
        return {
            "bau": {
                "fund": self.state["fund"],
                "builds": self.state["builds"],
                "prices": list(BUILD_PRICES),
                "ready": [b["id"] for b in self.lex["bauten"] if b["knopf"] and self.state["builds"].get(b["id"], 0) >= 3 and self._special_free(uid, b, today)],
                "spoon": {"land": self.state["spoon"]["land"], "n": self.state["spoon"]["n"], "all": SPOONS},
                "attack": self._attack(now),
                "forecast": bool(self.dealer(saturday)) if now.weekday() in (3, 4) and self._built("vorschau") else None,
            }
        }
