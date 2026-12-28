import json
from datetime import timedelta
import pytest
from test_engine import LEX, N, START, add, do, game, task
from test_welt import H, done
from custom_components.heldenhaus.engine import Game
from custom_components.heldenhaus.fehler import GameError

def fail(code, *a, **k):
    with pytest.raises(GameError) as e: do(*a, **k)
    assert e.value.code == code, e.value.code

def frei(g, **stufen):
    for land, n in stufen.items():
        g.state["boss_done"][land] = {"n": 1, "last": "2026-01-01"}
        if n: g.state["builds"][land] = n

def test_bauen():
    g = game(); H(g, "n")["gold"] = 900
    fail("besetzt", g, "n", "build", land="fettfleck"); frei(g, fettfleck=0)
    fail("gold", g, "n", "build", land="fettfleck"); fail("gold", g, "n", "fund_give", gold=901); fail("ungueltig", g, "n", "fund_give", gold=True)
    do(g, "n", "fund_give", gold=850); assert g.state["fund"] == 850 and H(g, "n")["gold"] == 50
    gewinn = lambda: g._gain("n", {"area": "Küche", "boss": None}, 20, N)
    a = gewinn(); do(g, "n", "build", land="fettfleck"); b = gewinn(); assert b == (a[0], a[1] + 1)
    do(g, "m", "build", land="fettfleck"); assert gewinn() == (a[0] + 1, a[1] + 1); do(g, "n", "build", land="fettfleck")
    assert g.state["fund"] == 0 and g.state["builds"] == {"fettfleck": 3}; fail("fertig", g, "n", "build", land="fettfleck")
    v = g.view("n", N)["bau"]; assert v["ready"] == ["fettfleck"] and v["prices"] == [100, 250, 500]
    m = H(g, "m")["gold"]; do(g, "n", "special", land="fettfleck"); assert H(g, "m")["gold"] == m + 15; fail("verbraucht", g, "m", "special", land="fettfleck")
    do(g, "m", "special", N + timedelta(days=7), land="fettfleck"); assert H(g, "m")["gold"] == m + 30

def test_besonderheiten():
    g = game(); alle = [b["id"] for b in LEX["bauten"]]; frei(g, **{k: 2 for k in alle})
    for b in LEX["bauten"]: assert not g._built(b["art"])
    fail("stufe", g, "n", "special", land="kalkulus"); fail("ungueltig", g, "n", "special", land="staubdrache")
    basis = g._gain("n", {"area": "X", "boss": None}, 20, N)[0]; frei(g, **{k: 3 for k in alle})
    assert g._gain("n", {"area": "X", "boss": None}, 20, N)[0] == basis + 5
    done(g, "n", add(g, area="X")); assert g._gain("n", {"area": "X", "boss": None}, 20, N)[0] == basis and g._gain("m", {"area": "X", "boss": None}, 20, N)[0] == basis + 5
    H(g, "n")["power_used"] = {"krieger": ["x", 1]}; do(g, "m", "special", land="kalkulus"); assert H(g, "n")["power_used"] == {}
    n = sum(H(g, "m")["pranks"].values()); do(g, "n", "special", land="laubhart"); assert sum(H(g, "m")["pranks"].values()) == n + 1
    do(g, "n", "special", land="giersch"); assert g.state["cheer_day"] == N.date().isoformat()
    H(g, "n")["cards"] = {"handschuhe": 2}; r = do(g, "n", "special", land="sockenhydra", card="handschuhe"); assert H(g, "n")["cards"] == {"handschuhe": 1, r["card"]: 1}
    assert "sockenhydra" not in g.view("n", N)["bau"]["ready"] and "sockenhydra" in g.view("m", N)["bau"]["ready"]
    d = N + timedelta(days=(3 - N.weekday()) % 7); assert g.view("n", d)["bau"]["forecast"] == bool(g.dealer(d + timedelta(days=2))) and g.view("n", d + timedelta(days=2))["bau"]["forecast"] is None

def test_loeffel():
    g = game(); add(g, area="Küche"); g.tick(N); s = g.state["spoon"]; assert s["land"] is None and s["next"]
    now = N + timedelta(days=1); g.tick(now); assert g.state["spoon"]["land"] == "fettfleck"
    r = done(g, "n", add(g, area="Bad"), now); assert r["spoon"] is None
    r = done(g, "n", add(g, area="Küche"), now); assert r["spoon"] == 1 and g.state["story"][-1]["k"] == "loeffel1" and g.view("n", now)["bau"]["spoon"]["land"] is None
    do(g, "n", "undo", now, log=r["log"]); assert g.state["spoon"]["land"] == "fettfleck" and g.state["spoon"]["n"] == 0 and g.state["story"][-1]["k"] != "loeffel1"
    r = done(g, "n", add(g, area="Küche"), now); g.state["spoon"].update(land="kalkulus"); fail("zu_spaet", g, "n", "undo", now, log=r["log"])
    g.state["spoon"].update(n=12, land="fettfleck"); r = done(g, "m", add(g, area="Küche"), now); assert r["spoon"] == 13 and all("Silberne Spürnase" in h["titles"] for h in g.state["heroes"].values())
    fail("zu_spaet", g, "m", "undo", now, log=r["log"]); g.tick(now + timedelta(days=30)); assert g.state["spoon"]["land"] is None

def test_angriff():
    g = game(); do(g, "n", "boss_start", boss="fettfleck"); g.tick(N + timedelta(hours=47)); sicht = lambda t: g.view("n", t)["bau"]["attack"]; assert g.state["attack"] is None
    t = N + timedelta(hours=49); g.tick(t); a = sicht(t); assert a["boss"] == "fettfleck"; g.tick(t + timedelta(hours=5)); assert sicht(t + timedelta(hours=5)) == a and sicht(t + timedelta(hours=24)) is None
    done(g, "n", add(g), t + timedelta(hours=1)); assert sicht(t + timedelta(hours=2)) is None
    g.tick(t + timedelta(hours=60)); assert sicht(t + timedelta(hours=60))["id"] != a["id"]; do(g, "n", "boss_flee", t + timedelta(hours=61)); assert sicht(t + timedelta(hours=61)) is None
    do(g, "n", "rest", t, on=True); do(g, "m", "rest", t, on=True); assert not g._tick_attack(t + timedelta(days=9))

def test_alter_stand():
    g = game(); s = json.loads(json.dumps(g.state)); [s.pop(k) for k in ("fund", "builds", "specials", "spoon", "attack")]
    g = Game(s, START, LEX); json.dumps(g.view("n", N)); done(g, "n", add(g))

def test_raeume():
    g = game(); ids = lambda: {b["id"] for b in g.view("n", N)["bosses"]}; assert g.view("n", N)["rooms"] is None and len(ids()) == 16
    fail("ungueltig", g, "n", "rooms", rooms=["turm"]); do(g, "n", "rooms", rooms=["wasch"]); assert ids() == {"kalkulus", "sockenhydra", "fettfleck", "nadelgeist", "pollenkoenigin", "schnarchula", "latschone"}
    fail("ruht", g, "n", "boss_start", boss="staubdrache"); do(g, "n", "rooms", rooms=["keller", "kind"]); do(g, "n", "boss_start", boss="staubdrache"); fail("besetzt", g, "n", "rooms", rooms=["kind"])
    do(g, "n", "boss_flee"); frei(g, **{k: 0 for k in ids() - {"kuddelmuddel"}}); r = do(g, "n", "rooms", rooms=["keller"]); assert r["house"] and g.state["house_free"]
    assert not do(g, "n", "rooms", rooms=[z["id"] for z in LEX["zimmer"]])["house"] and g.view("n", N)["rooms"][0] == "keller"
    g = game(); assert not do(g, "n", "rooms", rooms=[])["house"] and len(g.lands()) == 7

def test_team_quest():
    g = game(); t = add(g, area="X", team=True); do(g, "n", "together", task=t, due=task(g, t)["due"], **{"with": "h1"}); r = do(g, "m", "confirm", id=list(g.state["pending"])[0])
    assert H(g, "n")["xp"] == H(g, "m")["xp"] == 20 and r["points"] == 20
    t = add(g, area="X"); do(g, "n", "together", task=t, due=task(g, t)["due"], **{"with": "h1"}); do(g, "m", "confirm", id=list(g.state["pending"])[0]); assert H(g, "n")["xp"] == 30
    d = {**{k: task(g, t)[k] for k in ("name", "area", "icon", "points", "mode", "every", "weekday", "jokes", "cheer")}, "team": True}; do(g, "n", "task_edit", task=t, data=d); assert task(g, t)["team"]
    d.pop("team"); do(g, "n", "task_edit", task=t, data=d); assert task(g, t)["team"]  # ältere App kennt das Feld nicht
    do(g, "n", "starter", ids=["fenster", "saugen"]); s = json.loads(json.dumps(g.state)); [x.pop("team") for x in s["tasks"].values()]; g = Game(s, START, LEX); assert {x["source"]: x["team"] for x in g.state["tasks"].values() if x["source"]} == {"fenster": True, "saugen": False}

def test_neue_besonderheiten():
    g = game(); frei(g, schlierenstein=3, kuddelmuddel=3, pollenkoenigin=3); t = add(g, area="X"); do(g, "n", "special", land="schlierenstein", task=t); assert task(g, t)["due"] == (N.date() + timedelta(days=1)).isoformat()
    fail("verbraucht", g, "n", "special", land="schlierenstein", task=add(g)); do(g, "m", "special", land="schlierenstein", task=add(g)); do(g, "n", "special", land="kuddelmuddel"); assert H(g, "m")["nose"]
    q = {"area": "X", "boss": None, "due": N.date().isoformat()}; a = g._gain("n", q, 20, N)[0]; assert g._gain("n", {**q, "due": "2026-12-01"}, 20, N)[0] == a + 5

def test_neue_raeume_nachfragen():
    g = game(); assert g.view("n", N)["rooms_new"] == []; g.state["rooms"] = ["keller"]; assert g.view("n", N)["rooms_new"] == ["buero", "bad2"] and {"stapelius", "abflussnixe", "staubdrache"} <= {b["id"] for b in g.lands()} and g.present_rooms() == ["keller", "buero", "bad2"]
    do(g, "n", "rooms", rooms=["keller", "bad2"]); assert g.view("n", N)["rooms_new"] == [] and "stapelius" not in {b["id"] for b in g.lands()} and g.present_rooms() == ["keller", "bad2"]

def test_tor_therme_bibliothek():
    g = game(); frei(g, latschone=3, abflussnixe=3); do(g, "n", "special", land="latschone"); assert g.state["fund"] == 30; do(g, "n", "special", land="abflussnixe"); assert g.state["team_gold_day"] == N.date().isoformat()
    H(g, "n")["cls"] = "alchemist"; q = {"name": "Dusche", "area": "Bad", "boss": None}; a = g._gain("n", q, 100, N)[0]; frei(g, stapelius=3); assert g._gain("n", q, 100, N)[0] == a + 10
