"""Opa Feudel, eigene Bosse, Haus-Ereignisse, Streiche, Schatztruhe, Händler und Jahrbuch.

Wie in engine.py gilt: Wer handelt, bestimmt immer der Aufrufer (uid).
"""

from __future__ import annotations

from collections import Counter
from datetime import date, datetime, timedelta
import random
from typing import Any
import uuid

from .fehler import GameError

EVENT_HOURS = (1, 24)
SECRET_MIN_BOSSES = 6


def _monday(day: date) -> date:
    return day - timedelta(days=day.weekday())


class Geschichte:
    """Wird in Game eingemischt."""

    state: dict[str, Any]
    lex: dict[str, Any]

    # ------------------------------------------------------------ Erzählen

    def _tell(self, key: str, now: datetime, boss: str | None = None) -> str:
        """Opa Feudel hat etwas Neues zu erzählen; für jeden Helden ungehört."""
        item = {"id": uuid.uuid4().hex[:12], "k": key, "ts": now.isoformat()}
        if boss:
            item["b"] = boss
        self.state["story"] = [*self.state["story"], item][-400:]
        for hero in self.state["heroes"].values():
            hero["unread"] = [*hero["unread"], item["id"]][-40:]
        return item["id"]

    def _prologue(self) -> list[str]:
        return [s["id"] for s in self.state["story"] if s["k"].startswith("prolog")]

    def _prepare_story(self) -> None:
        if self.state["story"] is None:
            self.state["story"] = [
                {"id": f"prolog{n}", "k": f"prolog{n}", "ts": None} for n in range(1, 5)
            ]
        for hero in self.state["heroes"].values():
            if hero["unread"] is None:
                hero["unread"] = self._prologue()
        if self.state["annals"] is None:
            self.state["annals"] = {}
            for entry in self.state["log"]:
                if entry["who"]:
                    self._annals(entry["who"], entry.get("area") or "Allerlei", datetime.fromisoformat(entry["ts"]))

    def _anecdote(self, now: datetime) -> None:
        """Höchstens alle zwei Tage eine Anekdote, und nur, wenn gespielt wird."""
        last = max((s["ts"] for s in self.state["story"] if s["ts"]), default=None)
        if last and now - datetime.fromisoformat(last) < timedelta(days=2):
            return
        told = sum(s["k"].startswith("anekdote") for s in self.state["story"])
        if told < self.lex["anekdoten"]:
            self._tell(f"anekdote{told + 1}", now)

    def _op_story_read(self, uid: str, op: dict[str, Any], now: datetime) -> dict[str, Any]:
        hero, ids = self.state["heroes"][uid], op.get("ids")
        if not isinstance(ids, list):
            raise GameError("ungueltig", "Opa Feudel hat den Faden verloren.")
        left = [i for i in hero["unread"] if i not in ids]
        self._count(uid, "gehoert", len(hero["unread"]) - len(left))
        hero["unread"] = left
        return {"badges": self._secret(uid, "g_stammtisch", hero["count"].get("gehoert", 0) >= 10)}

    # ------------------------------------------------------- Eigene Bosse

    def _boss_item(self, key: Any) -> dict[str, Any]:
        """Ein mitgelieferter oder ein selbst gebauter Boss."""
        item = self.state["own_bosses"].get(key) if isinstance(key, str) else None
        return {**item, "worte": self.lex["worte_eigen"], "saison": None} if item else self._lex("bosse", key, "Diesen Boss")

    def _story_key(self, part: str, boss: dict[str, Any], number: int | None = None) -> str:
        who = "eigen" if boss.get("own") else boss["id"]
        return f"{part}:{who}" + (f":{number}" if number else "")

    def _clean_boss(self, data: Any) -> dict[str, Any]:
        raise NotImplementedError

    def _own_boss(self, op: dict[str, Any]) -> dict[str, Any]:
        item = self.state["own_bosses"].get(op.get("boss")) if isinstance(op.get("boss"), str) else None
        if not item:
            raise GameError("weg", "Diesen Boss gibt es nicht mehr.")
        if self.state["boss"] and self.state["boss"]["id"] == item["id"]:
            raise GameError("kampf", "Mitten im Kampf wird nicht umgebaut.")
        return item

    def _op_boss_add(self, uid: str, op: dict[str, Any], now: datetime) -> dict[str, Any]:
        if len(self.state["own_bosses"]) >= 30:
            raise GameError("voll", "Dreißig eigene Bosse! Vielleicht erst mal einen besiegen.")
        key = f"eigen_{uuid.uuid4().hex[:10]}"
        self.state["own_bosses"][key] = {"id": key, "own": True, **self._clean_boss(op.get("data"))}
        return {"boss": key}

    def _op_boss_edit(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        self._own_boss(op).update(self._clean_boss(op.get("data")))

    def _op_boss_delete(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        del self.state["own_bosses"][self._own_boss(op)["id"]]

    def _final_open(self) -> bool:
        """Der Endboss zeigt sich, sobald sechs verschiedene Bosse besiegt sind."""
        return self._different_bosses() >= SECRET_MIN_BOSSES

    def _different_bosses(self) -> int:
        return sum(b["id"] in self.state["boss_done"] and not b.get("end") for b in self.lex["bosse"])

    def _letters(self, now: datetime) -> bool:
        """Ein vernachlässigter Boss schreibt alle drei Tage einen Brief."""
        boss = self.state["boss"]
        if not boss or self.state["team_rest"] or all(h["rest"] for h in self.state["heroes"].values()):
            return False
        last = max(boss.get("last") or boss["start"], boss.get("letter") or boss["start"])
        if now - datetime.fromisoformat(last) < timedelta(days=3):
            return False
        number = boss.get("letters", 0)
        self._tell(f"brief{number % self.lex['briefe'] + 1}", now, self._boss_item(boss["id"])["name"])
        boss.update(letter=now.isoformat(), letters=number + 1)
        return True

    # -------------------------------------------------- Geheime Abzeichen

    def _secret(self, uid: str, badge: str, earned: bool) -> list[str]:
        badges = self.state["heroes"][uid]["badges"]
        if not earned or badge in badges:
            return []
        badges.append(badge)
        return [badge]

    def _secret_quest(self, uid: str, now: datetime, due: str | None) -> list[str]:
        """Prüft nach einer Quest alles, was niemand vorher weiß."""
        own = [datetime.fromisoformat(e["ts"]) for e in self.state["log"][-80:] if uid in e["who"]]
        today = sum(t.date() == now.date() for t in own) + 1
        hour = sum(now - t < timedelta(hours=1) for t in own) + 1
        late = (now.date() - date.fromisoformat(due)).days if due else 0
        left = any(self.is_open(t, now.date()) for t in self.state["tasks"].values())
        tests = (
            ("g_geisterstunde", now.hour < 4),
            ("g_wirbelwind", hour >= 5),
            ("g_leergefegt", today >= 5 and not left),
            ("g_archaeologe", late >= 10),
            ("g_freitag", now.day == 13 and now.weekday() == 4),
            ("g_silvester", (now.month, now.day) in ((12, 31), (1, 1))),
            ("g_sonntag", now.weekday() == 6 and today >= 7),
        )
        return [b for key, earned in tests for b in self._secret(uid, key, earned)]

    # ----------------------------------------------------- Haus-Ereignisse

    def _omen(self, key: str, now: datetime) -> bool:
        until = self.state["omens"].get(key)
        return bool(until) and now < datetime.fromisoformat(until)

    def omen(self, key: str, hours: int, now: datetime) -> bool:
        """Eine Automation meldet, was draußen los ist. Liefert, ob es neu ist."""
        item = self._lex("ereignisse", key, "Dieses Ereignis")
        fresh = not self._omen(key, now)
        until = (now + timedelta(hours=hours)).isoformat()
        self.state["omens"][key] = max(until, self.state["omens"].get(key, until)) if not fresh else until
        today = now.date().isoformat()
        if fresh and not any(e.get("kind") == "haus" and e["name"] == item["name"] and e["ts"][:10] == today for e in self.state["log"][-60:]):
            self._event("haus", item["name"], f"{item['name']}! {item['text']}", now)
        return fresh

    def _op_omen(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        raise GameError("verboten", "Das Wetter macht das Haus, nicht der Held.")

    # ------------------------------------------------------------- Streiche

    def _give_prank(self, uid: str, rng: random.Random) -> str:
        prank = rng.choice(self.lex["streiche"])["id"]
        hand = self.state["heroes"][uid]["pranks"]
        hand[prank] = hand.get(prank, 0) + 1
        return prank

    def _drop_prank(self, uid: str, prank: str) -> None:
        hand = self.state["heroes"][uid]["pranks"]
        hand[prank] -= 1
        if hand[prank] <= 0:
            del hand[prank]

    def _op_prank(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        item, other = self._lex("streiche", op.get("prank"), "Diesen Streich"), self._hero_by_ref(op.get("with"))
        if other == uid:
            raise GameError("ungueltig", "Dich selbst reinzulegen ist zu einfach.")
        if not self.state["heroes"][uid]["pranks"].get(item["id"]):
            raise GameError("keine_karte", "Diese Streichkarte hast du nicht.")
        if self.state["team_rest"] or self.state["heroes"][other]["rest"]:
            raise GameError("schonzeit", "Wer Schonzeit hat, wird auch von Streichen verschont.")
        if any(p["to"] == other for p in self.state["pranks"].values()):
            raise GameError("schon_da", "Da läuft schon ein Streich. Einer nach dem anderen.")
        self._drop_prank(uid, item["id"])
        key = uuid.uuid4().hex[:12]
        self.state["pranks"][key] = {"id": key, "from": uid, "to": other, "prank": item["id"], "ts": now.isoformat()}

    def _prank(self, uid: str, op: dict[str, Any]) -> dict[str, Any]:
        item = self.state["pranks"].get(op.get("id")) if isinstance(op.get("id"), str) else None
        if not item:
            raise GameError("weg", "Dieser Streich ist schon vorbei.")
        if item["to"] != uid:
            raise GameError("verboten", "Dieser Streich gilt nicht dir.")
        return item

    def _op_prank_yes(self, uid: str, op: dict[str, Any], now: datetime) -> dict[str, Any]:
        item = self._prank(uid, op)
        lex, heroes = self._lex("streiche", item["prank"], "Diesen Streich"), self.state["heroes"]
        del self.state["pranks"][item["id"]]
        self._add_xp(uid, 0, lex["gold"])
        self._count(uid, "streich")
        if item["from"] in heroes:
            self._add_xp(item["from"], 0, 5)
        self._event("streich", lex["name"], f"„{lex['name']}“: {heroes[uid]['name']} hat wirklich mitgemacht. Das Haus klatscht noch.", now)
        return {"gold": lex["gold"], "badges": self._secret(uid, "g_spass", heroes[uid]["count"]["streich"] >= 5)}

    def _op_prank_no(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        del self.state["pranks"][self._prank(uid, op)["id"]]

    # --------------------------------------------------------- Schatztruhe

    def _chest(self) -> dict[str, Any]:
        if not self.state["chest"]:
            raise GameError("weg", "Es gibt gerade keine Schatztruhe.")
        return self.state["chest"]

    def _clean_chest(self, op: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError

    def _op_chest_set(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        if self.state["chest"]:
            raise GameError("schon_da", "Eine Truhe nach der anderen. Erst die hier voll machen.")
        self.state["chest"] = {**self._clean_chest(op), "given": {}}

    def _op_chest_give(self, uid: str, op: dict[str, Any], now: datetime) -> dict[str, Any]:
        chest, hero, gold = self._chest(), self.state["heroes"][uid], op.get("gold")
        if isinstance(gold, bool) or not isinstance(gold, int) or gold < 1:
            raise GameError("ungueltig", "Wie viel Gold soll hinein?")
        gold = min(gold, chest["goal"] - sum(chest["given"].values()))
        if gold < 1:
            raise GameError("voll", "Die Truhe ist schon voll. Macht sie auf!")
        if hero["gold"] < gold:
            raise GameError("gold", f"So viel Gold hast du nicht. In deinem Beutel klimpern {hero['gold']}.")
        hero["gold"] -= gold
        chest["given"][uid] = chest["given"].get(uid, 0) + gold
        return {"gold": gold}

    def _op_chest_open(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        chest = self._chest()
        if sum(chest["given"].values()) < chest["goal"]:
            raise GameError("gold", "Noch ist die Truhe nicht voll. Rütteln hilft nicht.")
        for key in self.state["heroes"]:
            self._voucher(key, chest["name"], "open-treasure-chest", "Aus der gemeinsamen Schatztruhe. Löst ihn zusammen ein.", now)
        self._event("truhe", chest["name"], f"Die Schatztruhe ist offen! Gemeinsam gespart, gemeinsam verdient: „{chest['name']}“.", now)
        self._year(now)["chests"].append(chest["name"])
        self.state["chest"] = None

    def _op_chest_stop(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        for key, gold in self._chest()["given"].items():
            if key in self.state["heroes"]:
                self._add_xp(key, 0, gold)
        self.state["chest"] = None

    # ------------------------------------------------------------- Händler

    def dealer(self, now: datetime) -> dict[str, Any] | None:
        """An etwa jedem zweiten Wochenende steht der Händler vor der Tür."""
        week = _monday(now.date()).isoformat()
        rng = random.Random(f"haendler{week}")
        if now.weekday() < 5 or rng.random() >= 0.5:
            return None
        season = self.season(now.date())
        cards = [c for c in self.lex["karten"] if c["saison"] in (None, season and season["id"])]
        first = "legendär" if rng.random() < 0.15 else "selten"
        pick = lambda rank: rng.choice([c for c in cards if c["rang"] == rank])["id"]
        return {
            "week": week,
            "says": rng.choice(self.lex["haendler"]["sprueche"]),
            "wares": [
                {"typ": "karte", "id": pick(first), "price": 200 if first == "legendär" else 70},
                {"typ": "karte", "id": pick("gewöhnlich"), "price": 20},
                {"typ": "streich", "id": rng.choice(self.lex["streiche"])["id"], "price": 15},
                {"typ": "titel", "id": rng.choice(self.lex["haendler"]["titel"]), "price": 45},
            ],
        }

    def _dealer_bought(self, uid: str, week: str) -> list[int]:
        bought = self.state["dealer_bought"]
        return bought.get(uid, []) if bought.get("week") == week else []

    def _op_dealer_buy(self, uid: str, op: dict[str, Any], now: datetime) -> dict[str, Any]:
        dealer, hero, index = self.dealer(now), self.state["heroes"][uid], op.get("item")
        if not dealer or op.get("week") != dealer["week"]:
            raise GameError("weg", "Der Händler ist weitergezogen. Man hört noch die Räder quietschen.")
        if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < len(dealer["wares"]):
            raise GameError("ungueltig", "Das führt er nicht. Nicht einmal unterm Mantel.")
        ware, bought = dealer["wares"][index], self._dealer_bought(uid, dealer["week"])
        if index in bought:
            raise GameError("schon_da", "Davon hat er nur eins pro Held. Sagt er.")
        if ware["typ"] == "titel" and ware["id"] in hero["titles"]:
            raise GameError("schon_da", "Den Titel hast du schon.")
        if hero["gold"] < ware["price"]:
            raise GameError("gold", f"Dir fehlen {ware['price'] - hero['gold']} Gold. Er hält die Hand trotzdem auf.")
        hero["gold"] -= ware["price"]
        if ware["typ"] == "karte":
            hero["cards"][ware["id"]] = hero["cards"].get(ware["id"], 0) + 1
        elif ware["typ"] == "streich":
            hero["pranks"][ware["id"]] = hero["pranks"].get(ware["id"], 0) + 1
        else:
            hero["titles"].append(ware["id"])
            hero["title"] = ware["id"]
        if self.state["dealer_bought"].get("week") != dealer["week"]:
            self.state["dealer_bought"] = {"week": dealer["week"]}
        self.state["dealer_bought"][uid] = [*bought, index]
        return {"typ": ware["typ"], "id": ware["id"], "badges": [*self._badges(uid), *self._secret(uid, "g_blank", hero["gold"] == 0)]}

    # ------------------------------------------------------------ Jahrbuch

    def _year(self, now: datetime) -> dict[str, Any]:
        return self.state["annals"].setdefault(str(now.year), {"quests": {}, "areas": {}, "together": 0, "wins": [], "chests": []})

    def _annals(self, who: list[str], area: str, now: datetime, step: int = 1) -> None:
        year = self._year(now)
        for uid in who:
            year["quests"][uid] = year["quests"].get(uid, 0) + step
        year["areas"][area] = year["areas"].get(area, 0) + step
        if len(who) > 1:
            year["together"] += step

    def yearbook(self, year: str) -> dict[str, Any] | None:
        data = self.state["annals"].get(year)
        if data is None:
            return None
        heroes = self.state["heroes"]
        return {
            "year": year,
            "heroes": [
                {"name": h["name"], "icon": h["icon"], "quests": data["quests"].get(u, 0), "cards": sum(n > 0 for n in h["cards"].values()), "badges": h["badges"]}
                for u, h in heroes.items()
            ],
            "areas": Counter({k: v for k, v in data["areas"].items() if v > 0}).most_common(6),
            "together": data["together"], "wins": data["wins"], "chests": data["chests"],
            "chapters": [c for c in self.state["chapters"] if c["start"][:4] == year],
            "story": [s for s in self.state["story"] if s["ts"] is None or s["ts"][:4] == year],
        }

    # ------------------------------------------------------------- Anzeigen

    def _story_view(self, uid: str, ref: dict[str, str], now: datetime) -> dict[str, Any]:
        state, dealer = self.state, self.dealer(now)
        hero, chest = state["heroes"].get(uid), state["chest"]
        return {
            "w": 3,
            "story": [{**s, "neu": bool(hero) and s["id"] in hero["unread"]} for s in state["story"][-150:]],
            "own": [{**b, "won": state["boss_done"].get(b["id"], {}).get("n", 0)} for b in state["own_bosses"].values()],
            "omens": [{"id": k, "until": v} for k, v in state["omens"].items() if self._omen(k, now)],
            "pranks": [{**p, "from": ref[p["from"]], "to": ref[p["to"]]} for p in state["pranks"].values() if p["from"] in ref and p["to"] in ref],
            "chest": chest and {**{k: chest[k] for k in ("name", "goal")}, "sum": sum(chest["given"].values()), "given": {ref[u]: n for u, n in chest["given"].items() if u in ref}},
            "dealer": dealer and {**dealer, "bought": self._dealer_bought(uid, dealer["week"])},
            "years": sorted(state["annals"], reverse=True),
        }
