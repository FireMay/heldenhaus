"""Helden, Laden, Beute, Bosse, Missionen und Heldensage.

Wie in engine.py gilt: Wer handelt, bestimmt immer der Aufrufer (uid).
"""

from __future__ import annotations

import copy
from datetime import date, datetime, time, timedelta
import random
import re
from typing import Any
import uuid

from .fehler import GameError
from .bau import SPOON_GOLD, SPOONS, Bau
from .geschichte import Geschichte
from .sage import kapitel

HERO = {
    "cls": None, "cls_since": None, "master": None, "second": None, "second_since": None,
    "power_used": {}, "strike": False, "nose": False, "gold_day": None,
    "cards": {}, "equipped": [], "played": {}, "pity": 0,
    "companion": None, "comp_done": 0, "badges": [], "count": {},
    "titles": [], "title": None, "wish": False,
    "unread": None, "pranks": {"kompliment": 1},
}
WORLD = {
    "rewards": None, "vouchers": [], "boss": None, "boss_done": {}, "missions": {}, "mission_last": {},
    "chapters": [], "week": None, "trades": {}, "tags": {}, "xp_day": None, "team_gold_day": None, "cheer_day": None,
    "own_bosses": {}, "story": None, "omens": {}, "pranks": {}, "chest": None, "dealer_bought": {}, "annals": None, "house_free": None, "rooms": None, "rooms_seen": None,
    "fund": 0, "builds": {}, "specials": {}, "spoon": {"land": None, "n": 0, "next": None}, "attack": None,
}
HP_PER_STEP, BOSS_STEP, BOSS_REST, COMBO = 60, 40, 10, 15
RAID_GOAL, BLITZ_MINUTES = 15, 20
RARITY = (("gewöhnlich", 70), ("selten", 25), ("legendär", 5))
SELL = {"gewöhnlich": 5, "selten": 15, "legendär": 50}
WAIT_DAYS = 30
HOUSE_TITLE = "Hausmacht"
FIRST_ROOMS = ("keller", "dach", "garage", "wasch", "kind", "winter", "garten")  # danach fragte Version 0.7
TEAM_TASKS = ("fenster", "garage", "keller")  # Startpaket-Aufgaben, die schon vor Version 0.7 da waren


def monday(day: date) -> date:
    return day - timedelta(days=day.weekday())


class Welt(Bau, Geschichte):
    """Alles rund um die Helden; wird in Game eingemischt."""

    state: dict[str, Any]
    lex: dict[str, Any]

    # ---------------------------------------------------------- Grundlagen

    def _prepare(self, state: dict[str, Any]) -> dict[str, Any]:
        """Ergänzt ältere Spielstände um alles, was neu dazukam."""
        for key, value in WORLD.items():
            state.setdefault(key, copy.deepcopy(value))
        for hero in state["heroes"].values():
            for key, value in HERO.items():
                hero.setdefault(key, copy.deepcopy(value))
        for task in state["tasks"].values():
            for key in ("bounty", "help", "boss"):
                task.setdefault(key, None)
            task.setdefault("team", task["source"] in TEAM_TASKS)
        if state["rewards"] is None:
            state["rewards"] = {r["id"]: self._reward_from(r) for r in self.lex["laden"] if r["start"]}
        self.state = state
        self._prepare_story()
        return state

    @staticmethod
    def _reward_from(item: dict[str, Any]) -> dict[str, Any]:
        return {**{k: item[k] for k in ("id", "name", "icon", "price", "text", "beide", "titel")}, "ok": []}

    def _lex(self, part: str, key: Any, what: str) -> dict[str, Any]:
        item = next((x for x in self.lex[part] if x["id"] == key), None)
        if item is None:
            raise GameError("ungueltig", f"{what} gibt es nicht.")
        return item

    def season(self, today: date) -> dict[str, Any] | None:
        now = today.strftime("%m-%d")
        for item in self.lex["saison"]:
            inside = item["von"] <= now <= item["bis"] if item["von"] <= item["bis"] else now >= item["von"] or now <= item["bis"]
            if inside:
                return item
        return None

    def _event(self, kind: str, name: str, said: str, now: datetime) -> None:
        """Ein Eintrag in der Chronik, der keine Quest ist."""
        self.state["log"].append(
            {"id": uuid.uuid4().hex, "ts": now.isoformat(), "who": [], "task": None, "name": name, "points": 0, "said": said, "kind": kind}
        )

    def _add_xp(self, uid: str, xp: int, gold: int = 0) -> None:
        hero = self.state["heroes"][uid]
        hero["xp"] += xp
        hero["gold"] += gold

    def _count(self, uid: str, key: str, step: int = 1) -> None:
        count = self.state["heroes"][uid]["count"]
        count[key] = max(0, count.get(key, 0) + step)

    # --------------------------------------------------------- Belohnungen

    def _class_match(self, hero: dict[str, Any], task: dict[str, Any]) -> bool:
        if not hero["cls"]:
            return False
        text = f"{task['name']} {task['area']}".casefold()
        return any(w in text for w in self._lex("klassen", hero["cls"], "Diese Klasse")["woerter"])

    def _master_art(self, hero: dict[str, Any]) -> str | None:
        return self._lex("meister", hero["master"], "Diese Meisterklasse")["art"] if hero["master"] else None

    def _companion_stage(self, hero: dict[str, Any]) -> int:
        if not hero["companion"]:
            return -1
        return max(i for i, s in enumerate(self.lex["begleiter_stufen"]) if hero["comp_done"] >= s["ab"])

    def _worn(self, hero: dict[str, Any], art: str, area: str) -> int:
        cards = (self._lex("karten", c, "Diese Karte") for c in hero["equipped"] if hero["cards"].get(c))
        return sum(c["wert"] for c in cards if c["art"] == art and c["bereich"] in ("*", area))

    def _gain(self, uid: str, task: dict[str, Any], share: int, now: datetime) -> tuple[int, int]:
        """Punkte und Gold für einen Helden, mit allen Boni."""
        hero, day = self.state["heroes"][uid], now.date().isoformat()
        master = self._master_art(hero)
        factor = 100 + self._worn(hero, "xp", task["area"])
        if self._class_match(hero, task):
            factor += 40 if master == "bonus" else 25
            factor += 10 if self._built("wissen") else 0
        if self._companion_stage(hero) >= 2:
            factor += 5
        factor += self._build_percent(task["area"])
        if self.state["cheer_day"] == day:
            factor += 25
        if (task["area"] == "Wohnen" and self._omen("regen", now)) or (task["area"] == "Küche" and self._omen("frost", now)):
            factor += 20
        if self.state["xp_day"] == day:
            factor *= 2
        gold = share // 2 + self._worn(hero, "gold", task["area"])
        gold += (self._companion_stage(hero) >= 0) + (3 if master == "gold" else 0)
        gold += self._land_gold().get(task["area"], 0) + self._build_gold(task["area"])
        gold += 5 if task["area"] == "Wäsche" and self._omen("sonne", now) else 0
        if day in (hero["gold_day"], self.state["team_gold_day"]):
            gold *= 2
        fresh = 5 if self._built("ausgeschlafen") and self._first_today(uid, now) else 0
        if task.get("due") and task["due"] < day and self._built("fleiss"):
            fresh += 5
        return (share * factor + 50) // 100 + fresh, gold

    def _land_gold(self) -> dict[str, int]:
        """Jedes befreite Land bringt 1 Gold extra für Quests aus seinem Bereich."""
        gold: dict[str, int] = {}
        for item in self.lex["bosse"]:
            if item["bereich"] and item["id"] in self.state["boss_done"]:
                gold[item["bereich"]] = gold.get(item["bereich"], 0) + 1
        return gold

    def _draw(self, uid: str, rng: random.Random, now: datetime, sure: bool = False, rare: bool = False) -> str | None:
        """Zieht vielleicht eine Karte. Nach fünf Nieten kommt sicher eine."""
        hero = self.state["heroes"][uid]
        chance = 33 + self._worn(hero, "beute", "*") + (8 if self._companion_stage(hero) >= 1 else 0)
        chance += (15 if self._master_art(hero) == "beute" else 0) + (15 if self._omen("vollmond", now) else 0) + (5 if self._built("beute") else 0)
        if not sure and hero["pity"] < 5 and rng.random() * 100 >= chance:
            hero["pity"] += 1
            return None
        season = self.season(now.date())
        weights = [(r, w) for r, w in RARITY if not rare or r != "gewöhnlich"]
        rank = rng.choices([r for r, _ in weights], [w for _, w in weights])[0]
        pool = [c for c in self.lex["karten"] if c["rang"] == rank and c["saison"] in (None, season and season["id"])]
        card = rng.choice(pool)["id"]
        hero["pity"] = 0
        hero["cards"][card] = hero["cards"].get(card, 0) + 1
        return card

    def _badges(self, uid: str) -> list[str]:
        hero, new = self.state["heroes"][uid], []
        for badge in self.lex["abzeichen"]:
            if badge["id"] in hero["badges"]:
                continue
            key = badge["zaehler"]
            value = hero["streak"] if key == "serie" else sum(n > 0 for n in hero["cards"].values()) if key == "karten" else hero["count"].get(key, 0)
            if value >= badge["ziel"]:
                hero["badges"].append(badge["id"])
                new.append(badge["id"])
        return new

    def _reward(self, who: list[str], task: dict[str, Any], share: int, now: datetime) -> dict[str, Any]:
        """Alles, was eine erledigte Quest auslöst. `back` macht es umkehrbar."""
        today, back, gains, final = now.date(), {}, {}, False
        bounty, helped = task["bounty"], task["help"]
        task["bounty"] = task["help"] = None
        spoon = self._find_spoon(who, task["area"], now)
        for index, uid in enumerate(who):
            hero = self.state["heroes"][uid]
            keep = {k: hero[k] for k in ("pity", "strike", "nose")}
            xp, gold = self._gain(uid, task, share, now)
            xp += 5 if len(who) > 1 and self._built("zusammen") else 0
            gold += SPOON_GOLD if spoon else 0
            counts = ["quests", f"bereich:{task['area']}"]
            if now.time() < time(7) and now.hour >= 4:
                counts.append("frueh")
            if now.hour >= 22 or now.hour < 4:
                counts.append("spaet")
            if len(who) > 1:
                counts.append("zusammen")
            if bounty:
                part = bounty["gold"] // len(who) + (bounty["gold"] % len(who) if index == 0 else 0)
                gold += part
                if bounty["by"] not in who:
                    counts.append("kopfgeld")
            if helped and helped not in who:
                counts.append("rettung")
            self._add_xp(uid, xp, gold)
            for key in counts:
                self._count(uid, key)
            if hero["companion"]:
                hero["comp_done"] += 1
            rng = random.Random(f"{task['id']}{task['due']}{uid}{hero['done']}{now.date()}")
            card = self._draw(uid, rng, now, sure=hero["nose"])
            hero["nose"] = False
            prank = self._give_prank(uid, rng) if rng.random() < 0.1 else None
            gains[uid] = {"xp": xp, "gold": gold, "card": card, "prank": prank}
            back[uid] = {**keep, "xp": xp, "gold": gold, "card": card, "prank": prank, "counts": counts, "comp": bool(hero["companion"])}
        rescued = None
        if helped and helped not in who and helped in self.state["heroes"]:
            rescued = (share + 1) // 2
            self._add_xp(helped, rescued)
        mission_note, mission_final = self._mission_progress(who, task, now)
        return {"back": back, "gains": gains, "bounty": bounty, "help": helped, "rescued": rescued, "missions": mission_note, "spoon": spoon, "final": final or mission_final or bool(spoon and self.state["spoon"]["n"] >= SPOONS)}

    def _reward_undo_ok(self, entry: dict[str, Any]) -> bool:
        if entry.get("final") or entry.get("kind"):
            return False
        for uid, old in entry.get("back", {}).items():
            hero = self.state["heroes"].get(uid)
            if not hero or hero["gold"] < old["gold"] or (old["card"] and hero["cards"].get(old["card"], 0) < 1):
                return False
            if old.get("prank") and not hero["pranks"].get(old["prank"]):
                return False
        if (found := entry.get("spoon")) and (self.state["spoon"]["land"] or self.state["spoon"]["n"] != found["n"] + 1):
            return False
        hit = entry.get("hit")
        boss = self.state["boss"]
        if hit and (not boss or boss["start"] != hit["start"]):
            return False
        return all(m in self.state["missions"] for m in entry.get("missions", []))

    def _reward_undo(self, entry: dict[str, Any], task: dict[str, Any]) -> None:
        for uid, old in entry["back"].items():
            hero = self.state["heroes"][uid]
            self._add_xp(uid, -old["xp"], -old["gold"])
            hero.update({k: old[k] for k in ("pity", "strike", "nose")})
            for key in old["counts"]:
                self._count(uid, key, -1)
            if old["comp"]:
                hero["comp_done"] = max(0, hero["comp_done"] - 1)
            if old["card"]:
                self._take_card(uid, old["card"])
            if old.get("prank"):
                self._drop_prank(uid, old["prank"])
            hero["badges"] = [b for b in hero["badges"] if b not in old.get("badges", [])]
        task["bounty"], task["help"] = entry["bounty"], entry["help"]
        if entry["rescued"] and entry["help"] in self.state["heroes"]:
            self._add_xp(entry["help"], -entry["rescued"])
        if entry.get("spoon"):
            self.state["spoon"] = dict(entry["spoon"])
        if hit := entry.get("hit"):
            boss = self.state["boss"]
            boss["hp"] = min(boss["max"], boss["hp"] + hit["damage"])
            boss["hits"], boss["combo"], boss["last"] = hit["hits"], hit["combo"], hit.get("last")
        told = entry.get("told", [])
        self.state["story"] = [s for s in self.state["story"] if s["id"] not in told]
        for hero in self.state["heroes"].values():
            hero["unread"] = [i for i in hero["unread"] if i not in told]
        self._annals(entry["who"], entry["area"], datetime.fromisoformat(entry["ts"]), -1)
        for key in entry["missions"]:
            mission = self.state["missions"][key]
            if key == "raubzug":
                mission["count"] -= 1
            elif key == "blitz":
                for uid in entry["who"]:
                    mission["done"][uid] = max(0, mission["done"].get(uid, 0) - 1)
            else:
                mission["done"].pop(entry["task"], None)

    # -------------------------------------------------------------- Klassen

    def _level(self, uid: str) -> int:
        raise NotImplementedError

    def _need_level(self, uid: str, level: int) -> None:
        if self._level(uid) < level:
            raise GameError("stufe", f"Das geht erst ab Stufe {level}.")

    @staticmethod
    def _wait(since: str | None, today: date) -> None:
        if since:
            free = date.fromisoformat(since) + timedelta(days=WAIT_DAYS)
            if today < free:
                raise GameError("wartezeit", f"Wechseln geht wieder am {free.day}.{free.month}.")

    def _op_cls(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        hero, item = self.state["heroes"][uid], self._lex("klassen", op.get("cls"), "Diese Klasse")
        if hero["cls"] == item["id"]:
            return
        self._wait(hero["cls_since"], now.date())
        hero.update(cls=item["id"], cls_since=now.date().isoformat(), master=None)
        if hero["second"] == item["id"]:
            hero.update(second=None, second_since=None)

    def _op_master(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        self._need_level(uid, 10)
        hero, item = self.state["heroes"][uid], self._lex("meister", op.get("master"), "Diese Meisterklasse")
        if item["klasse"] != hero["cls"]:
            raise GameError("ungueltig", "Diese Meisterklasse gehört zu einer anderen Klasse.")
        if hero["master"]:
            raise GameError("schon_da", "Meister bist du schon. Neu wählen kannst du mit einem Klassenwechsel.")
        hero["master"] = item["id"]

    def _op_second(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        self._need_level(uid, 15)
        hero, item = self.state["heroes"][uid], self._lex("klassen", op.get("cls"), "Diese Klasse")
        if item["id"] == hero["cls"]:
            raise GameError("ungueltig", "Diese Kraft hast du schon.")
        self._wait(hero["second_since"], now.date())
        hero.update(second=item["id"], second_since=now.date().isoformat())

    def _power_left(self, hero: dict[str, Any], power: str, today: date) -> int:
        week, used = hero["power_used"].get(power, (None, 0))
        limit = 2 if self._master_art(hero) == "kraft" else 1
        return limit - (used if week == monday(today).isoformat() else 0)

    def _op_power(self, uid: str, op: dict[str, Any], now: datetime) -> dict[str, Any]:
        hero, power, today = self.state["heroes"][uid], op.get("power"), now.date()
        if not power or power not in (hero["cls"], hero["second"]):
            raise GameError("ungueltig", "Diese Kraft hast du nicht.")
        self._need_level(uid, 3 if power == hero["cls"] else 15)
        left = self._power_left(hero, power, today)
        if left < 1:
            raise GameError("verbraucht", "Diese Kraft schläft bis Montag.")
        day = today.isoformat()
        if power == "krieger":
            if not self.state["boss"]:
                raise GameError("kein_boss", "Erst einen Boss herausfordern, dann zuschlagen.")
            if hero["strike"]:
                raise GameError("schon_da", "Du hast schon ausgeholt.")
            hero["strike"] = True
        elif power == "magier":
            task = self._open_free(op)
            if not self.is_open(task, today):
                raise GameError("erledigt", "Verschieben lässt sich nur, was gerade offen ist.")
            self._postpone(task, today)
        elif power == "waldlaeufer":
            if hero["nose"]:
                raise GameError("schon_da", "Deine Nase zuckt schon.")
            hero["nose"] = True
        elif power == "alchemist":
            if hero["gold_day"] == day:
                raise GameError("schon_da", "Noch ein Schluck, und du siehst doppelt.")
            hero["gold_day"] = day
        else:
            if self.state["cheer_day"] == day:
                raise GameError("schon_da", "Heute wird schon angefeuert.")
            self.state["cheer_day"] = day
        hero["power_used"][power] = [monday(today).isoformat(), (2 if self._master_art(hero) == "kraft" else 1) - left + 1]
        return {"power": self._lex("klassen", power, "Diese Kraft")["kraft"]}

    def _open_free(self, op: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError

    @staticmethod
    def _postpone(task: dict[str, Any], today: date) -> None:
        task["due"] = (today + timedelta(days=1)).isoformat()

    # --------------------------------------------------------------- Karten

    def _take_card(self, uid: str, card: str) -> None:
        hero = self.state["heroes"][uid]
        hero["cards"][card] = hero["cards"].get(card, 0) - 1
        if hero["cards"][card] <= 0:
            hero["cards"].pop(card)
            hero["equipped"] = [c for c in hero["equipped"] if c != card]

    def _own(self, uid: str, key: Any, least: int = 1) -> dict[str, Any]:
        card = self._lex("karten", key, "Diese Karte")
        if self.state["heroes"][uid]["cards"].get(card["id"], 0) < least:
            raise GameError("keine_karte", "Dafür brauchst du die Karte doppelt." if least > 1 else "Diese Karte hast du nicht.")
        return card

    def _op_equip(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        hero, card = self.state["heroes"][uid], self._own(uid, op.get("card"))
        if not op.get("on"):
            hero["equipped"] = [c for c in hero["equipped"] if c != card["id"]]
            return
        self._need_level(uid, 5)
        if card["rang"] == "legendär":
            raise GameError("ungueltig", "Legendäre Karten werden ausgespielt, nicht angezogen.")
        if card["id"] in hero["equipped"]:
            return
        if len(hero["equipped"]) >= 3:
            raise GameError("voll", "Drei Karten sind genug. Leg erst eine ab.")
        hero["equipped"].append(card["id"])

    def _op_card_sell(self, uid: str, op: dict[str, Any], now: datetime) -> dict[str, Any]:
        card = self._own(uid, op.get("card"), 2)
        self._take_card(uid, card["id"])
        self._add_xp(uid, 0, SELL[card["rang"]])
        return {"gold": SELL[card["rang"]]}

    def _op_play(self, uid: str, op: dict[str, Any], now: datetime) -> dict[str, Any]:
        hero, card, today = self.state["heroes"][uid], self._own(uid, op.get("card")), now.date()
        if card["rang"] != "legendär":
            raise GameError("ungueltig", "Diese Karte lässt sich nicht ausspielen.")
        last = hero["played"].get(card["id"])
        if last:
            free = date.fromisoformat(last) + timedelta(days=WAIT_DAYS)
            if today < free:
                raise GameError("wartezeit", f"Diese Karte ruht noch bis zum {free.day}.{free.month}.")
        day, result = today.isoformat(), {}
        if card["art"] in ("tag_xp", "tag_gold"):
            key = "xp_day" if card["art"] == "tag_xp" else "team_gold_day"
            if self.state[key] == day:
                raise GameError("schon_da", "Das läuft heute schon.")
            self.state[key] = day
        elif card["art"] == "bosshieb":
            if not self.state["boss"]:
                raise GameError("kein_boss", "Gerade ist kein Boss da, der das verdient hätte.")
            result["boss"] = self._hit_boss({uid: card["wert"]}, now)
        elif card["art"] == "kraefte":
            hero["power_used"] = {}
        elif card["art"] == "karten":
            result["cards"] = {}
            for key in self.state["heroes"]:
                result["cards"][key] = self._draw(key, random.Random(), now, sure=True)
                self._badges(key)
            result = {"card": result["cards"][uid]}
        else:
            chosen = sorted(
                (t for t in self.state["tasks"].values() if self.is_open(t, today) and not t["boss"] and not self._pending_task(t["id"])),
                key=lambda t: -t["points"],
            )[: card["wert"]]
            if not chosen:
                raise GameError("nichts", "Es gibt nichts zu verschieben. Setz dich trotzdem.")
            for task in chosen:
                self._postpone(task, today)
            result["names"] = [t["name"] for t in chosen]
        hero["played"][card["id"]] = day
        self._event("karte", card["name"], f"{hero['name']} spielte „{card['name']}“ aus.", now)
        return result

    def _op_trade(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        other = self._hero_by_ref(op.get("with"))
        if other == uid:
            raise GameError("ungueltig", "Mit dir selbst tauschst du dich nur arm.")
        give = self._own(uid, op.get("give"), 2)["id"]
        want = op.get("want")
        if want is not None:
            want = self._own(other, want)["id"]
        if sum(t["from"] == uid for t in self.state["trades"].values()) >= 5:
            raise GameError("voll", "Fünf offene Angebote reichen. Das hier ist kein Basar.")
        key = uuid.uuid4().hex[:12]
        self.state["trades"][key] = {"id": key, "from": uid, "to": other, "give": give, "want": want}

    def _trade(self, op: dict[str, Any]) -> dict[str, Any]:
        item = self.state["trades"].get(op.get("id")) if isinstance(op.get("id"), str) else None
        if not item:
            raise GameError("weg", "Dieses Angebot gibt es nicht mehr.")
        return item

    def _op_trade_yes(self, uid: str, op: dict[str, Any], now: datetime) -> dict[str, Any]:
        item = self._trade(op)
        if item["to"] != uid:
            raise GameError("verboten", "Das Angebot gilt nicht dir.")
        self._own(item["from"], item["give"])
        if item["want"]:
            self._own(uid, item["want"])
        for source, target, card in ((item["from"], uid, item["give"]), (uid, item["from"], item["want"])):
            if card:
                self._take_card(source, card)
                cards = self.state["heroes"][target]["cards"]
                cards[card] = cards.get(card, 0) + 1
                self._badges(target)
        del self.state["trades"][item["id"]]
        return {"card": item["give"]}

    def _op_trade_no(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        item = self._trade(op)
        if uid not in (item["from"], item["to"]):
            raise GameError("verboten", "Dieses Angebot gehört dir nicht.")
        del self.state["trades"][item["id"]]

    # ------------------------------------------------------------ Begleiter

    def _op_companion(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        self._need_level(uid, 8)
        hero, item = self.state["heroes"][uid], self._lex("begleiter", op.get("companion"), "Diesen Begleiter")
        if hero["companion"]:
            raise GameError("schon_da", "Dein Begleiter bleibt. Er hat schon ausgepackt.")
        hero.update(companion=item["id"], comp_done=0)

    def _op_title(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        hero, title = self.state["heroes"][uid], op.get("title")
        if title is not None and title not in hero["titles"]:
            raise GameError("ungueltig", "Diesen Titel hast du nicht.")
        hero["title"] = title

    # ---------------------------------------------------------------- Laden

    def _reward_item(self, op: dict[str, Any]) -> dict[str, Any]:
        item = self.state["rewards"].get(op.get("reward")) if isinstance(op.get("reward"), str) else None
        if not item:
            raise GameError("weg", "Das gibt es im Laden nicht mehr.")
        return item

    def _for_sale(self, item: dict[str, Any]) -> bool:
        return not item["beide"] or all(uid in item["ok"] for uid in self.state["heroes"])

    def _clean_reward(self, data: Any) -> dict[str, Any]:
        raise NotImplementedError

    def _op_reward_add(self, uid: str, op: dict[str, Any], now: datetime) -> dict[str, Any]:
        if isinstance(op.get("ids"), list):
            fresh = [self._reward_from(r) for r in self.lex["laden"] if r["id"] in op["ids"] and r["id"] not in self.state["rewards"]]
        else:
            fresh = [{"id": uuid.uuid4().hex[:12], "titel": False, **self._clean_reward(op.get("data"))}]
        if len(self.state["rewards"]) + len(fresh) > 60:
            raise GameError("voll", "Die Regale sind voll. Räum erst eins leer.")
        for item in fresh:
            self.state["rewards"][item["id"]] = {**item, "ok": [uid]}
        return {"added": len(fresh)}

    def _op_reward_edit(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        item = self._reward_item(op)
        item.update(self._clean_reward(op.get("data")))
        item["ok"] = [uid]

    def _op_reward_delete(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        del self.state["rewards"][self._reward_item(op)["id"]]

    def _op_reward_ok(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        item = self._reward_item(op)
        item["ok"] = [u for u in item["ok"] if u != uid] + ([uid] if op.get("on", True) else [])

    def _op_buy(self, uid: str, op: dict[str, Any], now: datetime) -> dict[str, Any]:
        hero, item = self.state["heroes"][uid], self._reward_item(op)
        if op.get("price") != item["price"]:
            raise GameError("preis", "Der Preis hat sich gerade geändert. Schau noch einmal hin.")
        if not self._for_sale(item):
            raise GameError("freigabe", "Das müssen erst alle Helden freigeben.")
        if item["titel"] and item["name"].removeprefix("Titel: ") in hero["titles"]:
            raise GameError("schon_da", "Den Titel hast du schon. Doppelt klingt er nicht besser.")
        if hero["gold"] < item["price"]:
            raise GameError("gold", f"Dir fehlen {item['price'] - hero['gold']} Gold. Der Wirt zeigt stumm auf den Besen.")
        hero["gold"] -= item["price"]
        self._count(uid, "einkauf")
        if item["titel"]:
            title = item["name"].removeprefix("Titel: ")
            hero["titles"].append(title)
            hero["title"] = title
        else:
            self._voucher(uid, item["name"], item["icon"], item["text"], now)
        self._event("laden", item["name"], f"{hero['name']} erwarb „{item['name']}“ und verließ den Laden mit erhobenem Haupt.", now)
        return {"name": item["name"], "titel": item["titel"], "badges": [*self._badges(uid), *self._secret(uid, "g_blank", hero["gold"] == 0)]}

    def _voucher(self, uid: str, name: str, icon: str, text: str, now: datetime) -> None:
        self.state["vouchers"].append({"id": uuid.uuid4().hex[:12], "uid": uid, "name": name, "icon": icon, "text": text, "ts": now.isoformat(), "used": None})
        used = [v for v in self.state["vouchers"] if v["used"]][:-60]
        self.state["vouchers"] = [v for v in self.state["vouchers"] if v not in used]

    def _op_redeem(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        item = next((v for v in self.state["vouchers"] if v["id"] == op.get("id") and not v["used"]), None)
        if not item:
            raise GameError("weg", "Dieser Gutschein ist schon eingelöst.")
        if item["uid"] != uid:
            raise GameError("verboten", "Finger weg, der Gutschein gehört dir nicht.")
        item["used"] = now.isoformat()
        self._event("laden", item["name"], f"{self.state['heroes'][uid]['name']} löste „{item['name']}“ ein. Widerstand war zwecklos.", now)

    # ------------------------------------------------- Kopfgeld und Rettung

    def _refund(self, task: dict[str, Any]) -> None:
        bounty, task["bounty"] = task["bounty"], None
        if bounty and bounty["by"] in self.state["heroes"]:
            self._add_xp(bounty["by"], 0, bounty["gold"])

    def _op_bounty(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        task, gold = self._task(op), op.get("gold")
        if isinstance(gold, bool) or not isinstance(gold, int) or not (gold == 0 or 5 <= gold <= 200):
            raise GameError("ungueltig", "Ein Kopfgeld liegt zwischen 5 und 200 Gold.")
        if self._pending_task(task["id"]):
            raise GameError("wartet", "Hier wartet noch eine Bestätigung.")
        if task["bounty"] and task["bounty"]["by"] != uid:
            raise GameError("schon_da", "Auf diese Quest ist schon ein Kopfgeld ausgesetzt.")
        self._refund(task)
        if not gold:
            return
        hero = self.state["heroes"][uid]
        if hero["gold"] < gold:
            raise GameError("gold", f"So viel Gold hast du nicht. In deinem Beutel klimpern {hero['gold']}.")
        hero["gold"] -= gold
        task["bounty"] = {"by": uid, "gold": gold}

    def _op_help(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        task = self._task(op)
        if not op.get("on", True):
            if task["help"] == uid:
                task["help"] = None
            return
        if len(self.state["heroes"]) < 2:
            raise GameError("allein", "Weit und breit kein anderer Held. Du musst wohl selbst ran.")
        if not self.is_open(task, now.date()):
            raise GameError("erledigt", "Diese Quest ist gerade nicht offen.")
        if task["help"]:
            raise GameError("schon_da", "Hier ruft schon jemand um Hilfe.")
        if any(t["help"] == uid for t in self.state["tasks"].values()):
            raise GameError("schon_da", "Eine Rettung auf einmal. Auch Helden haben Stolz.")
        task["help"] = uid

    # ---------------------------------------------------------------- Bosse

    def boss_list(self, today: date) -> list[dict[str, Any]]:
        season, result = self.season(today), []
        for item in self.lex["bosse"]:
            if item.get("end") and not self._final_open():
                continue  # Der Endboss bleibt geheim. Auch ältere Apps kennen ihn nicht.
            if not self._has_room(item["zimmer"]):
                continue
            done = self.state["boss_done"].get(item["id"])
            free = not item["saison"] or bool(season and season["id"] == item["saison"])
            if item["id"] == "nadelgeist" and today.month == 12 and today.day < 27:
                free = False
            back = date.fromisoformat(done["last"]) + timedelta(days=365 if item.get("end") else 60) if done else None
            result.append({"id": item["id"], "free": free and not (back and today < back), "season": item["saison"], "won": done["n"] if done else 0, "back": back.isoformat() if back and today < back else None})
        return result

    def _op_boss_start(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        if self.state["boss"]:
            raise GameError("schon_da", "Ein Boss nach dem anderen. Wir sind ja nicht im Kino.")
        item, today = self._boss_item(op.get("boss")), now.date()
        if not item.get("own") and not next((b["free"] for b in self.boss_list(today) if b["id"] == item["id"]), False):
            raise GameError("ruht", "Dieser Boss ist gerade nicht zu Hause.")
        self.state["boss"] = {
            "id": item["id"], "hp": HP_PER_STEP * len(item["schritte"]), "max": HP_PER_STEP * len(item["schritte"]),
            "start": now.isoformat(), "hits": {}, "combo": None, "last": None,
        }
        for name in item["schritte"]:
            self._add(
                {"name": name, "area": "Boss", "icon": item["icon"], "points": 30, "mode": "einmalig", "every": 7, "weekday": None,
                 "jokes": [f"{item['name']} schaut dir dabei zu.", "Das tut ihm weh. Also ihm, nicht dir.", "Ein Teil vom großen Ganzen. Leider der staubige."],
                 "cheer": "Volltreffer!", "due": today.isoformat(), "boss": item["id"]}
            )
        self._event("boss", item["name"], f"{self.state['heroes'][uid]['name']} forderte „{item['name']}“ heraus. Es wurde still im Haus.", now)
        self._tell(self._story_key("vor", item), now, item["name"])

    def _op_boss_flee(self, uid: str, op: dict[str, Any], now: datetime) -> dict[str, Any]:
        boss = self.state["boss"]
        if not boss:
            raise GameError("kein_boss", "Hier ist niemand, vor dem du fliehen könntest.")
        name = self._boss_item(boss["id"])["name"]
        self._clear_boss()
        self._event("boss", "Rückzug", f"Die Helden traten den geordneten Rückzug an. „{name}“ kichert noch.", now)
        return {"badges": self._secret(uid, "g_taktiker", True)}

    def _clear_boss(self) -> None:
        self.state["boss"] = None
        for task in [t for t in self.state["tasks"].values() if t["boss"] and not t["archived"]]:
            self._drop_task(task)

    def _boss_steps(self) -> int:
        return sum(bool(t["boss"]) and not t["archived"] for t in self.state["tasks"].values())

    def _strike(self, uid: str, task: dict[str, Any], xp: int, parts: int, now: datetime) -> int:
        hero = self.state["heroes"][uid]
        damage = (BOSS_STEP // parts if task["boss"] else max(1, xp // 10)) + self._worn(hero, "boss", "*")
        if self._master_art(hero) == "schaden":
            damage = damage * 3 // 2
        damage += 5 if self._built("schaden") else 0
        if self._omen("gewitter", now):
            damage = damage * 3 // 2
        if hero["strike"]:
            damage, hero["strike"] = damage * 2, False
        return damage

    def _hit_boss(self, damage: dict[str, int], now: datetime) -> dict[str, Any]:
        """Schaden verbuchen. Solange noch Teilaufgaben offen sind, fällt er nicht."""
        boss, today = self.state["boss"], now.date().isoformat()
        item = self._boss_item(boss["id"])
        before = {"start": boss["start"], "hits": copy.deepcopy(boss["hits"]), "combo": boss["combo"], "last": boss.get("last")}
        boss["last"] = now.isoformat()
        old, stage = boss["hp"], self._boss_stage(boss)
        total = sum(damage.values())
        for uid, value in damage.items():
            hits = boss["hits"].setdefault(uid, {"day": today, "today": 0, "all": 0})
            if hits["day"] != today:
                hits.update(day=today, today=0)
            hits["today"] += value
            hits["all"] += value
        active = [u for u, h in self.state["heroes"].items() if not h["rest"]]
        combo = len(active) > 1 and boss["combo"] != today and all(boss["hits"].get(u, {}).get("day") == today and boss["hits"][u]["today"] > 0 for u in active)
        if combo:
            boss["combo"] = today
            total += COMBO
        steps = self._boss_steps()
        boss["hp"] = max(BOSS_REST if steps else 0, boss["hp"] - total)
        result = {**before, "damage": old - boss["hp"], "combo_now": combo, "dead": False, "id": item["id"], "name": item["name"]}
        if boss["hp"] > 0:
            for number in range(stage + 1, self._boss_stage(boss) + 1):
                self._tell(self._story_key("mitte", item, number), now, item["name"])
            if self._boss_stage(boss) > stage:
                result["says"] = item["worte"][self._boss_stage(boss)]
            return result
        result.update(dead=True, end=item["ende"], cards={})
        new = boss["id"] not in self.state["boss_done"]
        done = self.state["boss_done"].setdefault(boss["id"], {"n": 0, "last": today})
        done.update(n=done["n"] + 1, last=today)
        for uid in self.state["heroes"]:
            self._add_xp(uid, 50, 60)
            self._count(uid, "boss")
            result["cards"][uid] = self._draw(uid, random.Random(), now, sure=True, rare=True)
            if item.get("end"):
                self._secret(uid, "g_unordnung", True)
        self._clear_boss()
        self._event("sieg", item["name"], item["ende"], now)
        self._year(now)["wins"].append({"name": item["name"], "icon": item["icon"], "date": today, "end": item["ende"]})
        self._tell(self._story_key("nach", item), now, item["name"])
        known = self._different_bosses()
        if new and not item.get("own") and not item.get("end") and known <= len(self.lex["geheimnis"]):
            self._tell(self.lex["geheimnis"][known - 1], now)
        if self._house_done(now):
            result["house"] = True
        return result

    def _house_done(self, now: datetime) -> bool:
        """Sind alle Länder frei, die es in diesem Haus gibt? Gefeiert wird nur einmal."""
        if self.state["house_free"] or not all(b["id"] in self.state["boss_done"] for b in self.lands()):
            return False
        self.state["house_free"] = now.date().isoformat()
        for hero in self.state["heroes"].values():
            if HOUSE_TITLE not in hero["titles"]:
                hero["titles"].append(HOUSE_TITLE)
        self._event("sieg", "Das Haus ist frei", "In jedem Zimmer weht die Fahne der Helden. Die in der Küche ist ein Geschirrtuch.", now)
        self._tell("haus_frei", now)
        return True

    # --------------------------------------------------------------- Räume

    def _has_room(self, room: str | None) -> bool:
        """Solange niemand gefragt wurde, gibt es alle Räume."""
        return room is None or self.state["rooms"] is None or room in self.state["rooms"] or room in self.new_rooms()

    def new_rooms(self) -> list[str]:
        """Räume, die es bei der letzten Antwort noch nicht zur Auswahl gab."""
        if self.state["rooms"] is None:
            return []
        seen = self.state["rooms_seen"] or FIRST_ROOMS
        return [r["id"] for r in self.lex["zimmer"] if r["id"] not in seen]

    def present_rooms(self) -> list[str] | None:
        return None if self.state["rooms"] is None else [r["id"] for r in self.lex["zimmer"] if self._has_room(r["id"])]

    def lands(self) -> list[dict[str, Any]]:
        """Die Bosse aller Länder auf der Karte dieses Hauses, ohne den Endboss."""
        return [b for b in self.lex["bosse"] if not b.get("end") and self._has_room(b["zimmer"])]

    def _op_rooms(self, uid: str, op: dict[str, Any], now: datetime) -> dict[str, Any]:
        rooms, known = op.get("rooms"), [r["id"] for r in self.lex["zimmer"]]
        if not isinstance(rooms, list) or any(r not in known for r in rooms):
            raise GameError("ungueltig", "Diesen Raum gibt es nicht einmal auf dem Bauplan.")
        boss = self.state["boss"]
        needs = self._boss_item(boss["id"]).get("zimmer") if boss else None
        if needs and needs not in rooms:
            raise GameError("besetzt", "In diesem Raum wird gerade gekämpft. Erst den Boss besiegen, dann umbauen.")
        self.state["rooms"] = [r for r in known if r in rooms]
        self.state["rooms_seen"] = known
        return {"house": bool(self.state["boss_done"]) and self._house_done(now)}

    @staticmethod
    def _boss_stage(boss: dict[str, Any]) -> int:
        """0 bis 3, je nachdem, wie viel schon geschafft ist."""
        return min(3, int((1 - boss["hp"] / boss["max"]) * 4))

    # ------------------------------------------------------------ Missionen

    def _op_mission_start(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        item, today = self._lex("missionen", op.get("mission"), "Diese Mission"), now.date()
        key = item["id"]
        if key in ("kombo", "rettung"):
            raise GameError("ungueltig", "Diese Mission läuft von selbst mit.")
        if key in self.state["missions"]:
            raise GameError("schon_da", "Diese Mission läuft schon.")
        slot = monday(today).isoformat() if key == "raubzug" else today.isoformat()
        if self.state["mission_last"].get(key) == slot:
            raise GameError("verbraucht", "Diese Woche wurde schon geplündert." if key == "raubzug" else "Diese Mission gibt es nur einmal am Tag.")
        mission: dict[str, Any] = {"id": key, "start": now.isoformat()}
        if key == "doppelschlag":
            if len(self.state["heroes"]) < 2:
                raise GameError("allein", "Dafür braucht es zwei Helden. Einer davon bist du schon mal.")
            wanted = op.get("tasks")
            if not isinstance(wanted, list) or len(wanted) != 2 or wanted[0] == wanted[1]:
                raise GameError("ungueltig", "Such genau zwei Quests aus.")
            for task_id in wanted:
                if not self.is_open(self._task({"task": task_id}), today):
                    raise GameError("erledigt", "Beide Quests müssen offen sein.")
            mission.update(tasks=wanted, done={}, day=slot)
        elif key == "blitz":
            mission.update(ends=(now + timedelta(minutes=BLITZ_MINUTES)).isoformat(), done={})
        else:
            mission.update(week=slot, count=0, goal=RAID_GOAL)
        self.state["missions"][key] = mission
        self.state["mission_last"][key] = slot

    def _op_mission_stop(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        if self.state["missions"].pop(op.get("mission"), None) is None:
            raise GameError("weg", "Diese Mission läuft nicht.")

    def _mission_progress(self, who: list[str], task: dict[str, Any], now: datetime) -> tuple[list[str], bool]:
        missions, noted, final = self.state["missions"], [], False
        if (m := missions.get("blitz")) and now < datetime.fromisoformat(m["ends"]):
            noted.append("blitz")
            for uid in who:
                m["done"][uid] = m["done"].get(uid, 0) + 1
        if (m := missions.get("doppelschlag")) and task["id"] in m["tasks"] and m["day"] == now.date().isoformat():
            noted.append("doppelschlag")
            m["done"][task["id"]] = list(who)
            if len(m["done"]) == 2:
                final = True
                del missions["doppelschlag"]
                if len({u for part in m["done"].values() for u in part}) > 1:
                    for uid in self.state["heroes"]:
                        self._add_xp(uid, 25)
                    self._event("mission", "Doppelschlag", "Doppelschlag! Zwei Quests, zwei Helden, null Ausreden. 25 Punkte extra für alle.", now)
                else:
                    self._event("mission", "Doppelschlag", "Der Doppelschlag wurde zum Alleingang. Respekt, aber kein Bonus.", now)
        if m := missions.get("raubzug"):
            noted.append("raubzug")
            m["count"] += 1
            if m["count"] >= m["goal"]:
                final = True
                del missions["raubzug"]
                for uid in self.state["heroes"]:
                    self._add_xp(uid, 0, 40)
                    self._draw(uid, random.Random(), now, sure=True)
                self._event("mission", "Raubzug", "Die Truhe ist offen! 40 Gold und eine Karte für jeden. Der Wäschekorb wurde restlos geplündert.", now)
        return noted, final

    # ------------------------------------------------------------ Aufkleber

    @staticmethod
    def _tag(op: dict[str, Any]) -> str:
        tag = op.get("tag")
        if not isinstance(tag, str) or not re.fullmatch(r"[0-9a-f]{16,64}", tag):
            raise GameError("ungueltig", "Diesen Aufkleber kenne ich nicht.")
        return tag

    def _op_tag_set(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        tag, task = self._tag(op), self._task(op)
        if task["boss"] or task["mode"] == "einmalig":
            raise GameError("ungueltig", "Ein Aufkleber lohnt sich nur für Aufgaben, die wiederkommen.")
        if tag not in self.state["tags"] and len(self.state["tags"]) >= 100:
            raise GameError("voll", "Hundert Aufkleber! Man sieht die Möbel nicht mehr.")
        self.state["tags"][tag] = task["id"]

    def _op_tag_delete(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        self.state["tags"].pop(self._tag(op), None)

    def _op_tag_done(self, uid: str, op: dict[str, Any], now: datetime) -> dict[str, Any]:
        task_id = self.state["tags"].get(self._tag(op))
        if not task_id or task_id not in self.state["tasks"]:
            raise GameError("weg", "Dieser Aufkleber gehört zu keiner Aufgabe mehr.")
        task = self._task({"task": task_id})
        if task["mode"] in ("haus", "bedarf") and not self.is_open(task, now.date()) and not self.state["team_rest"]:
            self.open_task(task, now.date())
        if not self.is_open(task, now.date()) and not self.state["team_rest"] and not self.state["heroes"][uid]["rest"]:
            raise GameError("nicht_dran", f"„{task['name']}“ ist gerade nicht dran. Der Aufkleber schläft noch.")
        return {"name": task["name"], **self._op_done(uid, {**op, "task": task_id, "due": task["due"]}, now)}

    # ------------------------------------------------------------- Zeitlauf

    def tick(self, now: datetime) -> bool:
        """Beendet abgelaufene Missionen und schreibt montags die Heldensage."""
        today, changed, missions = now.date(), False, self.state["missions"]
        if (m := missions.get("blitz")) and now >= datetime.fromisoformat(m["ends"]):
            del missions["blitz"]
            changed, total = True, sum(m["done"].values())
            if total:
                for uid in self.state["heroes"]:
                    self._add_xp(uid, total * 5)
            self._event("mission", "Blitzaktion", f"20 Minuten, {total} {'Quest' if total == 1 else 'Quests'}, {total * 5} Punkte extra für alle. Der Lappen dampft." if total else "Die Blitzaktion war so schnell vorbei, dass niemand etwas gemerkt hat.", now)
        if (m := missions.get("doppelschlag")) and m["day"] != today.isoformat():
            del missions["doppelschlag"]
            changed = True
        for key in [k for k in self.state["omens"] if not self._omen(k, now)]:
            del self.state["omens"][key]
            changed = True
        for key in [k for k, p in self.state["pranks"].items() if now - datetime.fromisoformat(p["ts"]) > timedelta(days=2)]:
            del self.state["pranks"][key]
            changed = True
        changed = self._letters(now) or changed
        changed = self._tick_attack(now) or changed
        changed = self._tick_spoon(now) or changed
        week = monday(today)
        if (m := missions.get("raubzug")) and m["week"] != week.isoformat():
            del missions["raubzug"]
            changed = True
            self._event("mission", "Raubzug", f"Der Raubzug endete mit {m['count']} von {m['goal']} Quests. Die Truhe bleibt zu und grinst.", now)
        if self.state["week"] is None:
            self.state["week"] = week.isoformat()
            changed = changed or bool(self.state["heroes"])
        while date.fromisoformat(self.state["week"]) < week:
            start = date.fromisoformat(self.state["week"])
            end = start + timedelta(days=7)
            entries = [e for e in self.state["log"] if start <= datetime.fromisoformat(e["ts"]).date() < end]
            if any(e["who"] for e in entries):
                names = {uid: h["name"] for uid, h in self.state["heroes"].items()}
                areas = {t["id"]: t["area"] for t in self.state["tasks"].values()}
                boss = self.state["boss"]
                self.state["chapters"].append(
                    kapitel(len(self.state["chapters"]) + 1, start, entries, names, areas, self.season(start),
                            self._boss_item(boss["id"])["name"] if boss else None)
                )
                self.state["chapters"] = self.state["chapters"][-520:]
            self.state["week"] = end.isoformat()
            changed = True
            if end == week:
                for uid in self.state["heroes"]:
                    self._give_prank(uid, random.Random(f"{uid}{end}"))
        return changed

    # ------------------------------------------------------------- Anzeigen

    def _world_view(self, uid: str, ref: dict[str, str], now: datetime) -> dict[str, Any]:
        today, state = now.date(), self.state
        season, boss = self.season(today), state["boss"]
        me = state["heroes"].get(uid)
        day = today.isoformat()
        return {
            "v": 2,
            "season": season["id"] if season else None,
            "boost": {"xp": state["xp_day"] == day, "gold": state["team_gold_day"] == day, "cheer": state["cheer_day"] == day, "mygold": bool(me) and me["gold_day"] == day},
            "boss": boss and {
                **{k: boss[k] for k in ("id", "hp", "max")}, "stage": self._boss_stage(boss), "steps": self._boss_steps(), "combo": boss["combo"] == day,
                "hits": {ref[u]: {"today": h["today"] if h["day"] == day else 0, "all": h["all"]} for u, h in boss["hits"].items() if u in ref},
            },
            "bosses": self.boss_list(today),
            "house": {"gold": self._land_gold(), "free": state["house_free"]},
            "rooms": state["rooms"],
            "rooms_new": self.new_rooms(),
            "missions": {
                k: {**m, **({"done": {ref[u]: n for u, n in m["done"].items() if u in ref}} if k == "blitz" else {}),
                    **({"done": {t: [ref[u] for u in w if u in ref] for t, w in m["done"].items()}} if k == "doppelschlag" else {})}
                for k, m in state["missions"].items()
            },
            "mission_free": {k: state["mission_last"].get(k) != (monday(today).isoformat() if k == "raubzug" else day) for k in ("doppelschlag", "blitz", "raubzug")},
            "rewards": [
                {**{k: v for k, v in r.items() if k != "ok"}, "sale": self._for_sale(r), "ok": uid in r["ok"], "missing": [ref[u] for u in state["heroes"] if u not in r["ok"]] if r["beide"] else []}
                for r in state["rewards"].values()
            ],
            "vouchers": [{**{k: v for k, v in g.items() if k != "uid"}, "who": ref[g["uid"]]} for g in state["vouchers"] if g["uid"] in ref][-80:],
            "trades": [{**t, "from": ref[t["from"]], "to": ref[t["to"]]} for t in state["trades"].values() if t["from"] in ref and t["to"] in ref],
            "tags": [{"tag": k, "task": v} for k, v in state["tags"].items() if v in state["tasks"]],
            "chapters": state["chapters"][-6:],
            "chapter_count": len(state["chapters"]),
            **self._story_view(uid, ref, now),
            **self._bau_view(uid, now),
        }

    def _hero_view(self, uid: str, today: date) -> dict[str, Any]:
        hero = self.state["heroes"][uid]
        powers = [p for p in (hero["cls"], hero["second"]) if p]
        return {
            **{k: hero[k] for k in ("cls", "master", "second", "strike", "nose", "cards", "equipped", "badges", "titles", "pranks", "companion", "comp_done")},
            "stage": self._companion_stage(hero),
            "own_title": hero["title"],
            "powers": {p: self._power_left(hero, p, today) for p in powers},
            "cls_wait": (date.fromisoformat(hero["cls_since"]) + timedelta(days=WAIT_DAYS)).isoformat() if hero["cls_since"] else None,
            "played": {c: (date.fromisoformat(d) + timedelta(days=WAIT_DAYS)).isoformat() for c, d in hero["played"].items()},
            "count": hero["count"],
        }
