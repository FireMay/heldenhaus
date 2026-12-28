"""Spielregeln von Heldenhaus, ohne Abhängigkeit von Home Assistant.

Alle Änderungen laufen über `Game.apply`. Wer handelt, bestimmt immer der
Aufrufer (uid des angemeldeten Benutzers), nie der Inhalt der Anfrage.
"""

from __future__ import annotations

import copy
from datetime import date, datetime, timedelta
import random
from typing import Any
import uuid

from .const import (
    MAX_HEROES,
    MAX_LOG,
    MAX_TASKS,
    MODES,
    POINTS_MAX,
    POINTS_MIN,
    RESET_DAYS,
    UNDO_MINUTES,
)
from .fehler import GameError
from .welt import HERO, WORLD, Welt

TITLES = (
    (1, "Neuling mit Lappen"),
    (2, "Knappe der Spülmaschine"),
    (4, "Bezwinger der Gelben Tonne"),
    (6, "Schrecken der Wollmäuse"),
    (8, "Hüter der Restwärme"),
    (10, "Meister des Mopps"),
    (13, "Fürst der Fugen"),
    (16, "Bändiger des Spannbettlakens"),
    (20, "Legende des Haushalts"),
)


def level_info(xp: int) -> tuple[int, int, int]:
    """Stufe, Punkte in der Stufe und Punkte bis zur nächsten Stufe."""
    level = 1
    rest = xp
    while rest >= level * 100:
        rest -= level * 100
        level += 1
    return level, rest, level * 100


def title_for(level: int) -> str:
    return [name for minimum, name in TITLES if level >= minimum][-1]


def _day(value: str | None) -> date | None:
    return date.fromisoformat(value) if value else None


def _text(value: Any, limit: int, what: str, required: bool = True) -> str:
    if not isinstance(value, str):
        if value is None and not required:
            return ""
        raise GameError("ungueltig", f"{what} fehlt.")
    value = " ".join(value.split())[:limit]
    if required and not value:
        raise GameError("ungueltig", f"{what} fehlt.")
    return value


def _int(value: Any, low: int, high: int, what: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise GameError("ungueltig", f"{what} muss zwischen {low} und {high} liegen.")
    return value


def empty_state() -> dict[str, Any]:
    return {"heroes": {}, "tasks": {}, "log": [], "pending": {}, "ops": [], "team_rest": None, "before_reset": None, **copy.deepcopy(WORLD)}


class Game(Welt):
    """Der gemeinsame Spielstand."""

    def __init__(self, state: dict[str, Any] | None, starter: list[dict[str, Any]], lex: dict[str, Any]) -> None:
        self.lex = lex
        self.state = self._prepare({**empty_state(), **(state or {})})
        self.starter = {item["id"]: item for item in starter}

    # ---------------------------------------------------------------- Lesen

    def task_points(self, task: dict[str, Any], today: date) -> int:
        """Grundpunkte plus 10 % je überfälligem Tag, höchstens 50 %."""
        due = _day(task["due"])
        late = max(0, (today - due).days) if due else 0
        return round(task["points"] * (1 + min(late, 5) * 0.1))

    def is_open(self, task: dict[str, Any], today: date) -> bool:
        due = _day(task["due"])
        return (
            bool(due)
            and due <= today
            and not task["paused"]
            and not task["archived"]
            and not self.state["team_rest"]
        )

    def _pending_task(self, task_id: str) -> dict[str, Any] | None:
        return next((p for p in self.state["pending"].values() if p["task"] == task_id), None)

    def _streak(self, hero: dict[str, Any], today: date) -> int:
        last = _day(hero["last_day"])
        if not last:
            return 0
        gap = (today - last).days - self._rest_days(hero, today)
        return hero["streak"] if gap <= 1 else 0

    def _rest_days(self, hero: dict[str, Any], today: date) -> int:
        """Schontage seit der letzten erledigten Quest."""
        days = hero["rest_bank"]
        start = min(
            (d for d in (_day(hero["rest"]), _day(self.state["team_rest"])) if d),
            default=None,
        )
        return days + ((today - start).days if start else 0)

    def view(self, uid: str, now: datetime) -> dict[str, Any]:
        """Alles, was die App anzeigen darf. Benutzer-IDs bleiben draußen."""
        today = now.date()
        ids = list(self.state["heroes"])
        ref = {key: f"h{index}" for index, key in enumerate(ids)}
        heroes = []
        for key in ids:
            hero = self.state["heroes"][key]
            level, inside, need = level_info(hero["xp"])
            heroes.append(
                {
                    "ref": ref[key],
                    "name": hero["name"],
                    "icon": hero["icon"],
                    "level": level,
                    "inside": inside,
                    "need": need,
                    "xp": hero["xp"],
                    "gold": hero["gold"],
                    "done": hero["done"],
                    "streak": self._streak(hero, today),
                    "title": hero["title"] or title_for(level),
                    "rest": bool(hero["rest"]),
                    **self._hero_view(key, today),
                }
            )
        tasks = []
        for task in self.state["tasks"].values():
            if task["archived"]:
                continue
            tasks.append(
                {
                    **{k: v for k, v in task.items() if k not in ("archived", "last_by", "bounty", "help")},
                    "bounty": task["bounty"] and {"by": ref.get(task["bounty"]["by"]), "gold": task["bounty"]["gold"]},
                    "help": ref.get(task["help"]),
                    "mine": self._gain(uid, task, self.task_points(task, today), now)[0] if uid in ids else None,
                    "fits": uid in ids and self._class_match(self.state["heroes"][uid], task),
                    "open": self.is_open(task, today),
                    "now": self.task_points(task, today),
                    "waiting": bool(self._pending_task(task["id"])),
                }
            )
        pending = [
            {
                "id": p["id"],
                "task": p["task"],
                "name": p["name"],
                "from": ref.get(p["from"]),
                "to": ref.get(p["to"]),
                "points": p["points"],
            }
            for p in self.state["pending"].values()
        ]
        log = [
            {
                "id": e["id"],
                "ts": e["ts"],
                "who": [ref[w] for w in e["who"] if w in ref],
                "name": e["name"],
                "points": e["points"],
                "said": e["said"],
                "undo": self._can_undo(e, uid, now),
                "kind": e.get("kind"),
                "cards": {ref[u]: b["card"] for u, b in e.get("back", {}).items() if b["card"] and u in ref},
            }
            for e in self.state["log"][-150:]
        ]
        return {
            "today": today.isoformat(),
            "me": ref.get(uid),
            "heroes": heroes,
            "tasks": tasks,
            "pending": pending,
            "log": log,
            "team_rest": bool(self.state["team_rest"]),
            "reset": self._reset_info(uid, now),
            **self._world_view(uid, ref, now),
        }

    # -------------------------------------------------------------- Handeln

    def apply(self, uid: str, op: dict[str, Any], now: datetime) -> dict[str, Any]:
        """Führt eine Aktion aus. Bei einem Fehler bleibt alles unverändert."""
        op_id = _text(op.get("op_id"), 64, "Kennung")
        mark = f"{uid}:{op_id}"
        if mark in self.state["ops"]:
            return {"duplicate": True}
        kind = op.get("op")
        handler = getattr(self, f"_op_{kind}", None) if isinstance(kind, str) else None
        if handler is None:
            raise GameError("unbekannt", "Diese Aktion kenne ich nicht.")
        if kind == "unreset":
            if not self._reset_info(uid, now):
                raise GameError("zu_spaet", "Hier gibt es nichts mehr zurückzuholen.")
        elif kind != "join" and uid not in self.state["heroes"]:
            raise GameError("kein_held", "Du hast noch keinen Helden.")
        self.tick(now)
        before = copy.deepcopy(self.state)
        try:
            result = handler(uid, op, now) or {}
        except Exception:
            self.state = before
            raise
        self.state["ops"] = [*self.state["ops"], mark][-500:]
        return result

    def _op_join(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        if uid in self.state["heroes"]:
            raise GameError("schon_da", "Du hast schon einen Helden.")
        if len(self.state["heroes"]) >= MAX_HEROES:
            raise GameError("voll", "Die Heldengruppe ist voll.")
        self.state["heroes"][uid] = {
            "name": self._hero_name(uid, op),
            "icon": _text(op.get("icon"), 40, "Bild"),
            "xp": 0,
            "gold": 0,
            "done": 0,
            "streak": 0,
            "last_day": None,
            "rest": None,
            "rest_bank": 0,
            "joined": now.isoformat(),
            **copy.deepcopy(HERO),
            "unread": self._prologue(),
        }

    def _hero_name(self, uid: str, op: dict[str, Any]) -> str:
        name = _text(op.get("name"), 20, "Name")
        for key, hero in self.state["heroes"].items():
            if key != uid and hero["name"].casefold() == name.casefold():
                raise GameError("name", "Diesen Namen trägt schon ein anderer Held.")
        return name

    def _op_hero(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        hero = self.state["heroes"][uid]
        hero["name"] = self._hero_name(uid, op)
        hero["icon"] = _text(op.get("icon"), 40, "Bild")

    def _task(self, op: dict[str, Any]) -> dict[str, Any]:
        task = self.state["tasks"].get(op.get("task")) if isinstance(op.get("task"), str) else None
        if not task or task["archived"]:
            raise GameError("weg", "Diese Aufgabe gibt es nicht mehr.")
        return task

    def _open_task(self, uid: str, op: dict[str, Any], now: datetime) -> dict[str, Any]:
        """Prüft, dass genau dieser Durchgang der Aufgabe noch offen ist."""
        if self.state["heroes"][uid]["rest"] or self.state["team_rest"]:
            raise GameError("schonzeit", "Du hast Schonzeit. Der Lappen auch.")
        task = self._task(op)
        if op.get("due") != task["due"] or not self.is_open(task, now.date()):
            by = self.state["heroes"].get(task["last_by"] or "")
            if by and task["last_by"] != uid:
                raise GameError("erledigt", f"{by['name']} war schneller: „{task['name']}“ ist schon erledigt.")
            raise GameError("erledigt", f"„{task['name']}“ ist gerade nicht offen.")
        if self._pending_task(task["id"]):
            raise GameError("wartet", f"„{task['name']}“ wartet schon auf eine Bestätigung.")
        return task

    def _level(self, uid: str) -> int:
        return level_info(self.state["heroes"][uid]["xp"])[0]

    def _open_free(self, op: dict[str, Any]) -> dict[str, Any]:
        """Eine offene Aufgabe, die auf keine Bestätigung wartet."""
        task = self._task(op)
        if not task["due"] or task["paused"] or self._pending_task(task["id"]):
            raise GameError("erledigt", f"„{task['name']}“ ist gerade nicht offen.")
        return task

    def _finish(self, who: list[str], task: dict[str, Any], points: int, said: str, now: datetime) -> dict[str, Any]:
        today, tail = now.date(), len(self.state["log"])
        known = {s["id"] for s in self.state["story"]}
        previous = {k: task[k] for k in ("due", "last_done", "last_by", "archived")}
        # Team-Quests sind für zwei gedacht: Jeder bekommt die vollen Punkte
        share = points if len(who) == 1 or task["team"] else -(-points // len(who))
        levels = {uid: self._level(uid) for uid in self.state["heroes"]}
        gold_before = {uid: self.state["heroes"][uid]["gold"] for uid in who}
        heroes_before = {}
        for uid in who:
            hero = self.state["heroes"][uid]
            heroes_before[uid] = {k: hero[k] for k in ("streak", "last_day", "rest_bank")}
            streak = self._streak(hero, today)
            if hero["last_day"] != today.isoformat():
                hero["streak"] = streak + 1
                hero["last_day"] = today.isoformat()
                hero["rest_bank"] = 0
            hero["done"] += 1
        extra = self._reward(who, task, share, now)
        task["last_done"] = today.isoformat()
        task["last_by"] = who[0]
        self._schedule(task, today)
        gains, hit = extra.pop("gains"), None
        if self.state["boss"]:
            hit = self._hit_boss({u: self._strike(u, task, gains[u]["xp"], len(who), now) for u in who}, now)
            extra["final"] = extra["final"] or hit["dead"]
            extra["hit"] = {k: hit[k] for k in ("start", "hits", "combo", "last", "damage")}
        ups = []
        for uid, hero in self.state["heroes"].items():
            new = self._level(uid)
            if new > levels[uid]:
                ups.append({"name": hero["name"], "level": new, "title": title_for(new)})
            if new >= 20 and not hero["wish"]:
                hero["wish"] = extra["final"] = True
                self._voucher(uid, "Der große Wunsch", "crown", "Stufe 20! Wünsch dir etwas Richtiges. Ihr verhandelt, der Staubdrache ist Zeuge.", now)
        badges = {uid: self._badges(uid) for uid in self.state["heroes"]}
        for uid in who:
            badges[uid] += self._secret_quest(uid, now, previous["due"])
            extra["back"][uid]["badges"] = badges[uid]
        self._annals(who, task["area"], now)
        self._anecdote(now)
        extra["told"] = [s["id"] for s in self.state["story"] if s["id"] not in known]
        first = gains[who[0]]
        entry = {
            "id": uuid.uuid4().hex,
            "ts": now.isoformat(),
            "who": who,
            "task": task["id"],
            "area": task["area"],
            "name": task["name"],
            "points": first["xp"] if len(who) == 1 else share,
            "said": said,
            "prev": previous,
            "prev_heroes": heroes_before,
            "after_due": task["due"],
            **extra,
        }
        for old_entry in self.state["log"][-60:-30]:
            for key in ("prev", "prev_heroes", "back", "hit", "told", "spoon"):
                old_entry.pop(key, None)
        # Der Eintrag kommt vor das, was er ausgelöst hat (Sieg, Mission).
        self.state["log"] = [*self.state["log"][:tail], entry, *self.state["log"][tail:]][-MAX_LOG:]
        me = who[-1]
        return {
            "points": gains[me]["xp"],
            "gold": self.state["heroes"][me]["gold"] - gold_before[me],
            "ups": ups,
            "log": entry["id"],
            "card": gains[me]["card"],
            "badges": badges[me],
            "prank": gains[me]["prank"],
            "story": bool(extra["told"]),
            "spoon": self.state["spoon"]["n"] if extra["spoon"] else None,
            "bounty": bool(extra["bounty"]),
            "rescue": bool(extra["rescued"]),
            "boss": hit and {
                "name": hit["name"], "damage": hit["damage"], "combo": hit["combo_now"], "dead": hit["dead"],
                "id": hit["id"], "house": bool(hit.get("house")),
                "says": hit.get("says"), "end": hit.get("end"), "card": hit.get("cards", {}).get(me),
            },
        }

    def _schedule(self, task: dict[str, Any], today: date) -> None:
        """Legt fest, wann eine erledigte Aufgabe wieder auftaucht."""
        mode, every = task["mode"], task["every"]
        if mode == "nach":
            due: date | None = today + timedelta(days=every)
        elif mode == "zufall":
            due = today + timedelta(days=random.randint(max(1, every // 2), max(1, every * 3 // 2)))
        elif mode == "fest":
            due = _day(task["due"]) or today
            while due <= today:
                due += timedelta(days=every)
            if task["weekday"] is not None:  # ein verschobener Durchgang verrückt den Wochentag nicht
                due -= timedelta(days=(due.weekday() - task["weekday"]) % 7)
                if due <= today:
                    due += timedelta(days=7)
        else:
            due = None
            if mode == "einmalig":
                task["archived"] = True
        task["due"] = due.isoformat() if due else None

    def _op_done(self, uid: str, op: dict[str, Any], now: datetime) -> dict[str, Any]:
        task = self._open_task(uid, op, now)
        said = _text(op.get("said"), 160, "Spruch", required=False)
        return self._finish([uid], task, self.task_points(task, now.date()), said, now)

    def _hero_by_ref(self, value: Any) -> str:
        for index, key in enumerate(self.state["heroes"]):
            if value == f"h{index}":
                return key
        raise GameError("ungueltig", "Diesen Helden gibt es nicht.")

    def _op_together(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        task = self._open_task(uid, op, now)
        other = self._hero_by_ref(op.get("with"))
        if other == uid:
            raise GameError("ungueltig", "Allein ist nicht zusammen.")
        key = uuid.uuid4().hex
        self.state["pending"][key] = {
            "id": key,
            "task": task["id"],
            "name": task["name"],
            "due": task["due"],
            "from": uid,
            "to": other,
            "points": self.task_points(task, now.date()),
            "said": _text(op.get("said"), 160, "Spruch", required=False),
        }

    def _pending(self, op: dict[str, Any]) -> dict[str, Any]:
        item = self.state["pending"].get(op.get("id")) if isinstance(op.get("id"), str) else None
        if not item:
            raise GameError("weg", "Diese Anfrage gibt es nicht mehr.")
        return item

    def _op_confirm(self, uid: str, op: dict[str, Any], now: datetime) -> dict[str, Any]:
        item = self._pending(op)
        if item["to"] != uid:
            raise GameError("verboten", "Das kann nur der andere Held bestätigen.")
        del self.state["pending"][item["id"]]
        task = self._task({"task": item["task"]})
        return self._finish([item["from"], uid], task, item["points"], item["said"], now)

    def _op_decline(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        item = self._pending(op)
        if uid not in (item["to"], item["from"]):
            raise GameError("verboten", "Diese Anfrage gehört dir nicht.")
        del self.state["pending"][item["id"]]

    def _can_undo(self, entry: dict[str, Any], uid: str, now: datetime) -> bool:
        if uid not in entry["who"] or "prev" not in entry:
            return False
        if now - datetime.fromisoformat(entry["ts"]) > timedelta(minutes=UNDO_MINUTES):
            return False
        task = self.state["tasks"].get(entry["task"])
        if not task or task["due"] != entry["after_due"] or not self._reward_undo_ok(entry):
            return False
        later = self.state["log"][self.state["log"].index(entry) + 1 :]
        return not any(set(e["who"]) & set(entry["who"]) for e in later)

    def _op_undo(self, uid: str, op: dict[str, Any], now: datetime) -> dict[str, Any]:
        entry = next((e for e in self.state["log"] if e["id"] == op.get("log")), None)
        if not entry or not self._can_undo(entry, uid, now):
            raise GameError("zu_spaet", "Das lässt sich nicht mehr zurücknehmen.")
        task = self.state["tasks"][entry["task"]]
        task.update(entry["prev"])
        if "back" in entry:
            self._reward_undo(entry, task)
        for key in entry["who"]:
            hero = self.state["heroes"][key]
            if "back" not in entry:  # Eintrag aus Version 0.1
                hero["xp"] -= entry["points"]
                hero["gold"] -= entry["points"] // 2
            hero["done"] -= 1
            hero.update(entry["prev_heroes"][key])
        self.state["log"].remove(entry)
        self._count(uid, "zurueck")
        return {"badges": self._secret(uid, "g_moment", self.state["heroes"][uid]["count"]["zurueck"] >= 5)}

    # ------------------------------------------------------------ Neuanfang

    def _reset_info(self, uid: str, now: datetime) -> dict[str, Any] | None:
        """Wer neu angefangen hat, solange sich das noch zurückholen lässt."""
        saved = self.state["before_reset"]
        if not saved or uid not in saved["state"]["heroes"]:
            return None
        if now - datetime.fromisoformat(saved["ts"]) > timedelta(days=RESET_DAYS):
            return None
        return {"by": saved["by"], "ts": saved["ts"], "scope": saved["scope"]}

    def _op_reset(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        """Fängt neu an. Der alte Stand bleibt eine Woche lang aufgehoben."""
        scope = op.get("scope")
        if scope not in ("punkte", "alles"):
            raise GameError("ungueltig", "Bitte wählen, was zurückgesetzt wird.")
        old = {k: v for k, v in copy.deepcopy(self.state).items() if k not in ("ops", "before_reset")}
        saved = {"by": self.state["heroes"][uid]["name"], "ts": now.isoformat(), "scope": scope, "state": old}
        fresh = {**empty_state(), "ops": self.state["ops"], "before_reset": saved}
        fresh["week"] = self.state["week"]
        if scope == "punkte":
            fresh["rewards"] = self.state["rewards"]
            fresh["own_bosses"] = self.state["own_bosses"]
            fresh["rooms"] = self.state["rooms"]
            fresh["rooms_seen"] = self.state["rooms_seen"]
            fresh["tasks"] = {
                k: {**t, "last_done": None, "last_by": None, "bounty": None, "help": None}
                for k, t in self.state["tasks"].items()
                if not t["archived"] and not t["boss"]
            }
            fresh["tags"] = {k: v for k, v in self.state["tags"].items() if v in fresh["tasks"]}
            zero = {"xp": 0, "gold": 0, "done": 0, "streak": 0, "last_day": None, "rest": None, "rest_bank": 0, **HERO}
            fresh["heroes"] = {k: {**h, **copy.deepcopy(zero)} for k, h in self.state["heroes"].items()}
        self.state = self._prepare(fresh)

    def _op_unreset(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        self.state = self._prepare({**empty_state(), **self.state["before_reset"]["state"], "ops": self.state["ops"]})

    # ------------------------------------------------------------- Aufgaben

    def _clean_task(self, data: Any, today: date, old: dict[str, Any] | None = None) -> dict[str, Any]:
        if not isinstance(data, dict):
            raise GameError("ungueltig", "Die Aufgabe ist leer.")
        mode = data.get("mode")
        if mode not in MODES:
            raise GameError("ungueltig", "Dieser Rhythmus ist unbekannt.")
        every = _int(data.get("every", 7), 1, 366, "Der Abstand")
        weekday = data.get("weekday")
        if weekday is not None:
            weekday = _int(weekday, 0, 6, "Der Wochentag")
        if mode != "fest":
            weekday = None
        if weekday is not None and every % 7:
            raise GameError("ungueltig", "Mit festem Wochentag geht nur ein Abstand in ganzen Wochen.")
        jokes = data.get("jokes") or []
        if not isinstance(jokes, list):
            raise GameError("ungueltig", "Die Sprüche sind unlesbar.")
        task = {
            "name": _text(data.get("name"), 60, "Der Name"),
            "area": _text(data.get("area"), 30, "Der Bereich"),
            "icon": _text(data.get("icon"), 40, "Das Bild"),
            "points": _int(data.get("points"), POINTS_MIN, POINTS_MAX, "Die Punktzahl"),
            "mode": mode,
            "every": every,
            "weekday": weekday,
            "jokes": [j for j in (_text(j, 160, "Spruch", False) for j in jokes[:5]) if j],
            "cheer": _text(data.get("cheer"), 160, "Spruch", required=False),
            "team": bool(data.get("team", old["team"] if old else False)),
        }
        rhythm = ("mode", "every", "weekday")
        if old and all(old[k] == task[k] for k in rhythm):
            return task
        if mode in ("haus", "bedarf"):
            due = _day(old["due"]) if old and self.is_open(old, today) else None
        elif weekday is not None:
            due = today + timedelta(days=(weekday - today.weekday()) % 7)
        elif mode == "zufall":
            due = today + timedelta(days=random.randint(0, every))
        elif old and old["last_done"] and mode == "nach":
            due = max(today, date.fromisoformat(old["last_done"]) + timedelta(days=every))
        else:
            due = today
        task["due"] = due.isoformat() if due else None
        return task

    def _add(self, clean: dict[str, Any], source: str | None = None) -> dict[str, Any]:
        if sum(not t["archived"] for t in self.state["tasks"].values()) >= MAX_TASKS:
            raise GameError("voll", "Mehr Aufgaben schafft selbst eine Legende nicht.")
        key = uuid.uuid4().hex[:12]
        task = {
            "id": key,
            "due": None,
            "paused": False,
            "archived": False,
            "last_done": None,
            "last_by": None,
            "source": source,
            "bounty": None,
            "help": None,
            "boss": None,
            "team": False,
            **clean,
        }
        self.state["tasks"][key] = task
        return task

    def _op_task_add(self, uid: str, op: dict[str, Any], now: datetime) -> dict[str, Any]:
        return {"task": self._add(self._clean_task(op.get("data"), now.date()))["id"]}

    def _op_task_edit(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        task = self._task(op)
        if self._pending_task(task["id"]):
            raise GameError("wartet", "Erst die offene Bestätigung klären, dann ändern.")
        task.update(self._clean_task(op.get("data"), now.date(), task))

    def _op_task_delete(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        task = self._task(op)
        self._drop_task(task)

    def _drop_task(self, task: dict[str, Any]) -> None:
        for key in [k for k, p in self.state["pending"].items() if p["task"] == task["id"]]:
            del self.state["pending"][key]
        self._refund(task)
        self.state["tags"] = {k: v for k, v in self.state["tags"].items() if v != task["id"]}
        if (duo := self.state["missions"].get("doppelschlag")) and task["id"] in duo["tasks"]:
            del self.state["missions"]["doppelschlag"]
        del self.state["tasks"][task["id"]]

    def _clean_reward(self, data: Any) -> dict[str, Any]:
        if not isinstance(data, dict):
            raise GameError("ungueltig", "Die Belohnung ist leer.")
        return {
            "name": _text(data.get("name"), 60, "Der Name"),
            "icon": _text(data.get("icon"), 40, "Das Bild"),
            "price": _int(data.get("price"), 5, 5000, "Der Preis"),
            "text": _text(data.get("text"), 160, "Spruch", required=False),
            "beide": bool(data.get("beide", True)),
        }

    def _op_pause(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        task = self._task(op)
        paused = bool(op.get("on"))
        if task["paused"] and not paused and task["due"] and _day(task["due"]) < now.date():
            task["due"] = self._next_slot(task, now.date()).isoformat()
        task["paused"] = paused

    def _next_slot(self, task: dict[str, Any], today: date) -> date:
        if task["weekday"] is not None:
            return today + timedelta(days=(task["weekday"] - today.weekday()) % 7)
        return today

    def _op_open(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        self.open_task(self._task(op), now.date())

    def open_task(self, task: dict[str, Any], today: date) -> bool:
        """Holt eine Aufgabe sofort hervor; auch Automationen nutzen das."""
        task["paused"] = False
        if task["due"] and _day(task["due"]) <= today:
            return False
        task["due"] = today.isoformat()
        return True

    def _op_starter(self, uid: str, op: dict[str, Any], now: datetime) -> dict[str, Any]:
        """Übernimmt Aufgaben aus dem Startpaket, über die Tage verteilt."""
        wanted = op.get("ids")
        if not isinstance(wanted, list):
            raise GameError("ungueltig", "Die Auswahl ist leer.")
        present = {t["source"] for t in self.state["tasks"].values()}
        added = 0
        for item_id in wanted:
            item = self.starter.get(item_id) if isinstance(item_id, str) else None
            if not item or item_id in present:
                continue
            present.add(item_id)
            task = self._add(self._clean_task(item, now.date()), item_id)
            if task["mode"] in ("nach", "zufall") and task["every"] > 1:
                spread = 1 + int((added * 0.618) % 1 * (min(task["every"], 30) - 1)) if added % 5 else 0
                task["due"] = (now.date() + timedelta(days=spread)).isoformat()
            added += 1
        return {"added": added}

    # ------------------------------------------------------------ Schonzeit

    def _op_rest(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        hero, today = self.state["heroes"][uid], now.date()
        if bool(op.get("on")) == bool(hero["rest"]):
            return
        if op.get("on"):
            hero["rest"] = today.isoformat()
        else:
            if not self.state["team_rest"]:
                hero["rest_bank"] += (today - _day(hero["rest"])).days
            hero["rest"] = None

    def _op_team_rest(self, uid: str, op: dict[str, Any], now: datetime) -> None:
        today = now.date()
        if bool(op.get("on")) == bool(self.state["team_rest"]):
            return
        if op.get("on"):
            self.state["team_rest"] = today.isoformat()
            return
        start = _day(self.state["team_rest"])
        days = (today - start).days
        for hero in self.state["heroes"].values():
            own = _day(hero["rest"])
            hero["rest_bank"] += (today - min(start, own)).days if own else days
            if own:
                hero["rest"] = today.isoformat()
        for task in self.state["tasks"].values():
            if not task["due"] or not days:
                continue
            due = _day(task["due"]) + timedelta(days=days)
            if task["weekday"] is not None:
                due += timedelta(days=(task["weekday"] - due.weekday()) % 7)
            task["due"] = due.isoformat()
        self.state["pending"] = {
            k: {**p, "due": self.state["tasks"][p["task"]]["due"]}
            for k, p in self.state["pending"].items()
        }
        self.state["team_rest"] = None

    # --------------------------------------------- Prüfen von Eingaben

    def _clean_boss(self, data: Any) -> dict[str, Any]:
        if not isinstance(data, dict) or not isinstance(data.get("schritte"), list):
            raise GameError("ungueltig", "Dem Boss fehlen seine Schwachstellen.")
        steps = [s for s in (_text(s, 60, "Schritt", False) for s in data["schritte"][:10]) if s]
        if not 3 <= len(steps) <= 10:
            raise GameError("ungueltig", "Ein Boss braucht drei bis zehn Schwachstellen.")
        if len({s.casefold() for s in steps}) < len(steps):
            raise GameError("ungueltig", "Zwei Schwachstellen heißen gleich.")
        name = _text(data.get("name"), 40, "Der Name")
        return {
            "name": name,
            "icon": _text(data.get("icon"), 40, "Das Bild"),
            "wo": _text(data.get("wo"), 60, "Das Projekt"),
            "intro": _text(data.get("intro"), 600, "Geschichte", False) or f"{name}. Niemand weiß, woher er kam. Eines Tages war da einfach dieses Projekt, und es ging nicht wieder weg.",
            "ende": _text(data.get("ende"), 300, "Ende", False) or f"{name} wurde besiegt, aufgewischt und nie wieder erwähnt.",
            "schritte": steps,
        }

    def _clean_chest(self, op: dict[str, Any]) -> dict[str, Any]:
        return {"name": _text(op.get("name"), 60, "Der Name"), "goal": _int(op.get("goal"), 50, 10000, "Das Ziel")}
