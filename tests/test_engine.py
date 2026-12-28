from datetime import datetime, timedelta
import json, pathlib, itertools
import pytest
from custom_components.heldenhaus.engine import Game, level_info
from custom_components.heldenhaus.fehler import GameError

START = json.loads((pathlib.Path(__file__).parents[1] / "custom_components/heldenhaus/startpaket.json").read_text())
LEX = json.loads((pathlib.Path(__file__).parents[1] / "custom_components/heldenhaus/lexikon.json").read_text())
N = datetime.fromisoformat("2026-12-28T10:00:00+01:00")  # Montag
c = itertools.count()

def do(g, uid, op, now=N, **k):
    return g.apply(uid, {"op": op, "op_id": f"x{next(c)}", **k}, now)

def game():
    g = Game(None, START, LEX)
    do(g, "n", "join", name="Anton", icon="a"); do(g, "m", "join", name="Berta", icon="b")
    return g

def add(g, **k):
    d = {"name": "Test", "area": "A", "icon": "i", "points": 20, "mode": "nach", "every": 7, **k}
    return do(g, "n", "task_add", data=d)["task"]

def task(g, t): return g.state["tasks"][t]
def fail(code, f, *a, **k):
    with pytest.raises(GameError) as e: f(*a, **k)
    assert e.value.code == code

def test_level():
    assert level_info(0) == (1, 0, 100); assert level_info(100) == (2, 0, 200)
    assert level_info(1000)[0] == 5; assert level_info(4500)[0] == 10; assert level_info(19000)[0] == 20

def test_done_and_identity():
    g = game(); t = add(g); due = task(g, t)["due"]
    r = do(g, "n", "done", task=t, due=due)
    assert r["points"] == 20 and g.state["heroes"]["n"]["xp"] == 20 and g.state["heroes"]["m"]["xp"] == 0
    assert task(g, t)["due"] == "2027-01-04"
    fail("erledigt", do, g, "m", "done", task=t, due=due)
    fail("kein_held", do, g, "fremd", "done", task=t, due=due)
    # Eine mitgeschickte fremde Kennung ändert nichts
    t2 = add(g); do(g, "m", "done", task=t2, due=task(g, t2)["due"], hero="h0", who="n")
    assert g.state["heroes"]["n"]["xp"] == 20 and g.state["heroes"]["m"]["xp"] == 20

def test_duplicate_op():
    g = game(); t = add(g); op = {"op": "done", "op_id": "gleich", "task": t, "due": task(g, t)["due"]}
    g.apply("n", op, N); assert g.apply("n", op, N) == {"duplicate": True}
    assert g.state["heroes"]["n"]["xp"] == 20

def test_overdue():
    g = game(); t = add(g); due = task(g, t)["due"]
    assert do(g, "n", "done", N + timedelta(days=2), task=t, due=due)["points"] == 24
    t = add(g); assert g.task_points(task(g, t), (N + timedelta(days=30)).date()) == 30

def test_modes():
    g = game()
    t = add(g, mode="fest", every=7, weekday=5); assert task(g, t)["due"] == "2027-01-02"
    late = N + timedelta(days=7)
    do(g, "n", "done", late, task=t, due="2027-01-02"); assert task(g, t)["due"] == "2027-01-09"
    t = add(g, mode="einmalig"); do(g, "n", "done", task=t, due=task(g, t)["due"])
    assert all(x["id"] != t for x in g.view("n", N)["tasks"])
    t = add(g, mode="bedarf"); assert task(g, t)["due"] is None
    fail("erledigt", do, g, "n", "done", task=t, due=None)
    do(g, "n", "open", task=t); do(g, "n", "done", task=t, due=task(g, t)["due"]); assert task(g, t)["due"] is None
    t = add(g, mode="zufall", every=10); do(g, "n", "open", task=t); do(g, "n", "done", task=t, due=task(g, t)["due"])
    assert 5 <= (datetime.fromisoformat(task(g, t)["due"]).date() - N.date()).days <= 15
    fail("ungueltig", add, g, mode="fest", every=10, weekday=1); fail("ungueltig", add, g, points=9999); fail("ungueltig", add, g, name=" ")

def test_together():
    g = game(); t = add(g, points=25); due = task(g, t)["due"]
    do(g, "n", "together", task=t, due=due, **{"with": "h1"}); p = next(iter(g.state["pending"]))
    fail("wartet", do, g, "m", "done", task=t, due=due); fail("verboten", do, g, "n", "confirm", id=p)
    do(g, "m", "confirm", id=p)
    assert g.state["heroes"]["n"]["xp"] == g.state["heroes"]["m"]["xp"] == 13
    v = g.view("n", N); assert v["log"][-1]["undo"]; do(g, "m", "undo", log=v["log"][-1]["id"])
    assert g.state["heroes"]["n"]["xp"] == 0 and task(g, t)["due"] == due
    do(g, "n", "together", task=t, due=due, **{"with": "h1"}); do(g, "m", "decline", id=next(iter(g.state["pending"])))
    do(g, "m", "done", task=t, due=due)

def test_undo_rules():
    g = game(); t = add(g); do(g, "n", "done", task=t, due=task(g, t)["due"]); e = g.state["log"][-1]["id"]
    fail("zu_spaet", do, g, "m", "undo", log=e); fail("zu_spaet", do, g, "n", "undo", N + timedelta(hours=1), log=e)
    do(g, "n", "undo", log=e); h = g.state["heroes"]["n"]
    assert (h["xp"], h["gold"], h["done"], h["streak"], h["last_day"]) == (0, 0, 0, 0, None) and not g.state["log"]

def test_streak_and_rest():
    g = game(); t = add(g, mode="fest", every=1); h = g.state["heroes"]["n"]
    for d in range(3): now = N + timedelta(days=d); do(g, "n", "done", now, task=t, due=task(g, t)["due"])
    assert h["streak"] == 3
    do(g, "n", "rest", N + timedelta(days=3), on=True)
    fail("schonzeit", do, g, "n", "done", N + timedelta(days=4), task=t, due=task(g, t)["due"])
    assert g._streak(h, (N + timedelta(days=9)).date()) == 3
    do(g, "n", "rest", N + timedelta(days=9), on=False)
    do(g, "n", "done", N + timedelta(days=9), task=t, due=task(g, t)["due"]); h = g.state["heroes"]["n"]; assert h["streak"] == 4
    assert g._streak(h, (N + timedelta(days=12)).date()) == 0

def test_team_rest():
    g = game(); a = add(g); b = add(g, mode="fest", every=7, weekday=5)
    do(g, "m", "team_rest", on=True); assert not any(x["open"] for x in g.view("n", N + timedelta(days=5))["tasks"])
    do(g, "n", "team_rest", N + timedelta(days=10), on=False)
    assert task(g, a)["due"] == "2027-01-07"; assert datetime.fromisoformat(task(g, b)["due"]).weekday() == 5

def test_starter():
    g = game(); r = do(g, "n", "starter", ids=[i["id"] for i in START] + ["quatsch", 5]); assert r["added"] == len(START)
    assert do(g, "m", "starter", ids=["klo"])["added"] == 0
    n = sum(x["open"] for x in g.view("n", N)["tasks"]); print("offen am ersten Tag", n); assert 4 <= n <= 12
    json.dumps(g.state)

def test_view_hides_ids():
    g = game(); t = add(g); do(g, "m", "done", task=t, due=task(g, t)["due"])
    v = g.view("n", N); assert v["me"] == "h0" and "last_by" not in json.dumps(v)

def test_error_keeps_state():
    g = game(); before = json.dumps(g.state); fail("unbekannt", do, g, "n", "__class__"); fail("unbekannt", do, g, "n", None); assert json.dumps(g.state) == before

def test_edit_pause_delete():
    g = game(); t = add(g); base = {"name": "Neu", "area": "A", "icon": "i", "points": 30}
    due = task(g, t)["due"]; do(g, "m", "task_edit", task=t, data={**base, "mode": "nach", "every": 7}); assert task(g, t)["due"] == due and task(g, t)["points"] == 30
    do(g, "n", "pause", task=t, on=True); assert not g.is_open(task(g, t), N.date()); do(g, "n", "pause", N + timedelta(days=4), task=t, on=False); assert task(g, t)["due"] == "2027-01-01"
    do(g, "n", "task_delete", task=t); fail("weg", do, g, "n", "open", task=t)

def test_reset():
    g = game(); t = add(g); do(g, "n", "done", task=t, due=task(g, t)["due"])
    do(g, "m", "reset", scope="punkte"); h = g.state["heroes"]
    assert [x["xp"] for x in h.values()] == [0, 0] and not g.state["log"] and t in g.state["tasks"]
    assert g.view("n", N)["reset"]["by"] == g.view("m", N)["heroes"][1]["name"]
    do(g, "n", "unreset"); assert g.state["heroes"]["n"]["xp"] == 20 and g.view("n", N)["reset"] is None
    do(g, "n", "reset", scope="alles"); assert not g.state["heroes"] and not g.state["tasks"]
    fail("kein_held", do, g, "n", "task_add", data={}); fail("zu_spaet", do, g, "fremd", "unreset")
    fail("zu_spaet", do, g, "n", "unreset", N + timedelta(days=8))
    do(g, "m", "join", name="Neu", icon="x"); do(g, "m", "unreset"); assert len(g.state["heroes"]) == 2 and g.state["heroes"]["n"]["xp"] == 20
    fail("ungueltig", do, g, "n", "reset", scope="x"); fail("kein_held", do, g, "fremd", "reset", scope="alles"); json.dumps(g.state)
