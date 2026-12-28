import json
from datetime import datetime, timedelta
from test_engine import LEX, N, START, add, do, fail, game, task
from test_welt import H, done, reich
from custom_components.heldenhaus.engine import Game

T = lambda n: N + timedelta(days=n)
keys = lambda g: [s["k"] for s in g.state["story"]]
DATA = {"name": "Der Tapetendämon", "icon": "ogre", "wo": "Flur renovieren", "schritte": ["Abkratzen", "Spachteln", "Streichen"]}

def besiege(g, i, now):
    do(g, "n", "boss_start", now, boss=i); steps = [t for t in g.state["tasks"] if task(g, t)["boss"] and not task(g, t)["archived"]]
    for t in steps[:-1]: done(g, "n", t, now)
    g.state["boss"]["hp"] = 20; return done(g, "n", steps[-1], now)

def test_prolog_und_anekdoten():
    g = game(); assert keys(g) == [f"prolog{i}" for i in range(1, 5)] and H(g, "n")["unread"] == [f"prolog{i}" for i in range(1, 5)]
    do(g, "n", "story_read", ids=H(g, "n")["unread"][:]); v = g.view("n", N); assert not any(s["neu"] for s in v["story"]) and all(s["neu"] for s in g.view("m", N)["story"])
    assert done(g, "n", add(g))["story"]; assert keys(g)[-1] == "anekdote1"; assert not done(g, "n", add(g), T(1))["story"]; done(g, "n", add(g), T(2)); assert keys(g)[-1] == "anekdote2"
    r = done(g, "n", add(g), T(4)); do(g, "n", "undo", T(4), log=r["log"]); assert keys(g)[-1] == "anekdote2"
    for i in range(3, 80): done(g, "n", add(g), T(2 * i))
    assert sum(k.startswith("anek") for k in keys(g)) == LEX["anekdoten"] == 16; assert all(k in LEX["geschichten"] for k in keys(g))
    H(g, "n")["count"]["gehoert"] = 0; assert do(g, "n", "story_read", ids=H(g, "n")["unread"][:])["badges"] == ["g_stammtisch"]

def test_ganze_geschichte():
    g = game(); alle = [b["id"] for b in LEX["bosse"] if not b.get("end")]; assert "unordnung" not in [b["id"] for b in g.boss_list(N.date())]; fail("ruht", do, g, "n", "boss_start", boss="unordnung")
    for i, b in enumerate(alle[:6]):
        r = besiege(g, b, T(i)); assert r["boss"]["dead"]; assert keys(g)[-2:] == [f"nach:{b}", f"geheimnis{i + 1}"] and f"vor:{b}" in keys(g) and {f"mitte:{b}:{n}" for n in (1, 2, 3)} <= {*keys(g), *(f"mitte:{b}:{n}" for n in (3,))}
    assert "unordnung" in [b["id"] for b in g.boss_list(T(6).date())]; do(g, "n", "boss_start", T(6), boss="unordnung"); assert g.state["boss"]["hp"] == 420
    for t in [t for t in list(g.state["tasks"]) if task(g, t)["boss"] and not task(g, t)["archived"]]:
        g.state["boss"]["hp"] = min(g.state["boss"]["hp"], 60); r = done(g, "m", t, T(6))
    if not r["boss"]["dead"]: g.state["boss"]["hp"] = 1; r = done(g, "m", add(g), T(6))
    assert r["boss"]["dead"] and keys(g)[-1] == "nach:unordnung" and "g_unordnung" in H(g, "n")["badges"]; assert len(g.yearbook("2026")["wins"]) + len(g.yearbook("2027")["wins"]) == 7
    # Ein zweites Mal denselben Boss verrät nichts Neues
    besiege(g, alle[0], T(70)); assert keys(g).count("geheimnis1") == 1 and keys(g)[-1] == f"nach:{alle[0]}"

def test_eigener_boss():
    g = game(); b = do(g, "n", "boss_add", data=DATA)["boss"]; fail("ungueltig", do, g, "n", "boss_add", data={**DATA, "schritte": ["a", "b"]}); fail("ungueltig", do, g, "n", "boss_add", data={**DATA, "schritte": ["a", "A", "b"]})
    do(g, "m", "boss_edit", boss=b, data={**DATA, "schritte": ["Abkratzen", "Spachteln", "Streichen", "Aufräumen"]}); do(g, "m", "boss_start", boss=b); assert g.state["boss"]["hp"] == 240; fail("kampf", do, g, "n", "boss_edit", boss=b, data=DATA); fail("kampf", do, g, "n", "boss_delete", boss=b)
    assert g.state["story"][-1]["b"] == "Der Tapetendämon" and keys(g)[-1] == "vor:eigen"; do(g, "n", "boss_flee"); assert "g_taktiker" in H(g, "n")["badges"]
    r = besiege(g, b, N); assert r["boss"]["dead"] and "Tapetendämon" in r["boss"]["end"] and keys(g)[-1] == "nach:eigen" and not any(k.startswith("geheimnis") for k in keys(g))
    assert g.view("n", N)["own"][0]["won"] == 1; do(g, "n", "boss_delete", boss=b); assert not g.view("n", N)["own"]; do(g, "n", "boss_add", data=DATA); do(g, "n", "reset", scope="punkte"); assert g.state["own_bosses"] and keys(g) == [f"prolog{i}" for i in range(1, 5)]

def test_briefe():
    g = game(); do(g, "n", "boss_start", boss="kalkulus"); assert not g._letters(T(2)); g.tick(T(3)); assert keys(g)[-1] == "brief1"; g.tick(T(4)); assert keys(g)[-1] == "brief1"; g.tick(T(6)); assert keys(g)[-1] == "brief2"
    done(g, "m", add(g), T(7)); g.tick(T(9)); assert keys(g)[-1] == "brief2"; do(g, "n", "team_rest", T(9), on=True); g.tick(T(30)); assert "brief3" not in keys(g)

def test_haus_spielt_mit():
    g = game(); assert g.omen("sonne", 3, N) and not g.omen("sonne", 3, N + timedelta(hours=1)); assert done(g, "n", add(g, area="Wäsche"))["gold"] == 15 and done(g, "n", add(g))["gold"] == 10
    assert done(g, "n", add(g, area="Wäsche"), N + timedelta(hours=5))["gold"] == 10; g.tick(N + timedelta(hours=5)); assert not g.state["omens"]; fail("ungueltig", g.omen, "schnee", 3, N); fail("verboten", do, g, "n", "omen")
    g.omen("regen", 3, N); g.omen("frost", 3, N); assert done(g, "n", add(g, area="Wohnen"))["points"] == 24 == done(g, "n", add(g, area="Küche"))["points"]
    do(g, "n", "boss_start", boss="kalkulus"); g.omen("gewitter", 3, N); assert done(g, "n", add(g))["boss"]["damage"] == 3; assert len(g.view("n", N)["omens"]) == 3
    assert sum(e.get("kind") == "haus" for e in g.state["log"]) == 4

def test_streiche():
    g = game(); fail("keine_karte", do, g, "n", "prank", prank="singen", **{"with": "h1"}); do(g, "n", "prank", prank="kompliment", **{"with": "h1"}); p = next(iter(g.state["pranks"])); H(g, "n")["pranks"] = {"witz": 1}
    fail("schon_da", do, g, "n", "prank", prank="witz", **{"with": "h1"}); fail("verboten", do, g, "n", "prank_yes", id=p); assert do(g, "m", "prank_yes", id=p)["gold"] == 10 and H(g, "m")["gold"] == 10 and H(g, "n")["gold"] == 5
    do(g, "n", "prank", prank="witz", **{"with": "h1"}); g.tick(T(1)); assert g.state["pranks"]; g.tick(T(2) + timedelta(hours=1)); assert not g.state["pranks"]
    g.tick(T(0)); vorher = sum(H(g, "n")["pranks"].values()); g.tick(T(7)); assert sum(H(g, "n")["pranks"].values()) == vorher + 1

def test_truhe():
    g = game(); reich(g, "n", 100); reich(g, "m", 30); fail("ungueltig", do, g, "n", "chest_set", name="X", goal=1); do(g, "n", "chest_set", name="Tierpark", goal=100); do(g, "m", "chest_give", gold=30); fail("gold", do, g, "n", "chest_open"); assert do(g, "n", "chest_give", gold=500)["gold"] == 70
    assert g.view("n", N)["chest"] == {"name": "Tierpark", "goal": 100, "sum": 100, "given": {"h0": 70, "h1": 30}}; do(g, "m", "chest_open"); assert len(g.state["vouchers"]) == 2 and not g.state["chest"]
    do(g, "n", "chest_set", name="Y", goal=50); do(g, "n", "chest_give", gold=20); do(g, "m", "chest_stop"); assert H(g, "n")["gold"] == 30

def test_haendler():
    g = game(); tage = [T(d) for d in range(365)]; da = [d for d in tage if g.dealer(d)]; assert all(d.weekday() >= 5 for d in da) and 30 < len(da) < 75; d = da[0]; h = g.dealer(d); assert h == g.dealer(d)
    reich(g, "n", 500); fail("weg", do, g, "n", "dealer_buy", d + timedelta(days=3), item=0, week=h["week"])
    for i in range(4): r = do(g, "n", "dealer_buy", d, item=i, week=h["week"]); assert r["typ"] == h["wares"][i]["typ"]
    fail("schon_da", do, g, "n", "dealer_buy", d, item=0, week=h["week"]); assert H(g, "n")["title"] == h["wares"][3]["id"] and sum(H(g, "n")["cards"].values()) == 2; assert g.view("n", d)["dealer"]["bought"] == [0, 1, 2, 3] and g.view("m", d)["dealer"]["bought"] == []

def test_geheime_abzeichen():
    g = game(); nacht = N.replace(hour=1); assert "g_geisterstunde" in done(g, "n", add(g), nacht)["badges"]
    for i in range(3): done(g, "m", add(g), N + timedelta(minutes=i))
    done(g, "m", add(g), N + timedelta(minutes=4)); t = add(g); r = done(g, "m", t, N + timedelta(minutes=5)); assert {"g_wirbelwind", "g_leergefegt"} & set(r["badges"]) or "g_wirbelwind" in H(g, "m")["badges"]; assert "g_leergefegt" in H(g, "m")["badges"]
    t = add(g); assert "g_archaeologe" in done(g, "n", t, T(10))["badges"]; f = datetime.fromisoformat("2027-08-13T12:00:00+02:00"); assert "g_freitag" in done(g, "n", add(g), f)["badges"]; assert "g_silvester" in done(g, "n", add(g), datetime.fromisoformat("2026-12-31T20:00:00+01:00"))["badges"]
    reich(g, "n", 30); assert "g_blank" in do(g, "n", "buy", reward="titel_puempel", price=30)["badges"]

def test_jahrbuch_und_alter_stand():
    g = game(); done(g, "n", add(g)); done(g, "m", add(g)); b = g.yearbook("2026"); assert [h["quests"] for h in b["heroes"]] == [1, 1] and b["areas"] == [("A", 2)] and g.yearbook("1999") is None; json.dumps(b)
    s = json.loads(json.dumps(g.state))
    for k in ("own_bosses", "story", "omens", "pranks", "chest", "dealer_bought", "annals"): s.pop(k)
    for h in s["heroes"].values(): h.pop("unread"); h.pop("pranks")
    for e in s["log"]:
        for old in e.get("back", {}).values(): old.pop("prank", None)  # gab es damals noch nicht
    s["boss"] = {"id": "kalkulus", "hp": 100, "max": 300, "start": N.isoformat(), "hits": {}, "combo": None}
    g = Game(s, START, LEX); assert g.yearbook("2026")["heroes"][0]["quests"] == 1 and len(H(g, "m")["unread"]) == 4; do(g, "n", "undo", log=[e for e in g.state["log"] if e["who"] == ["n"]][0]["id"]); r = done(g, "n", add(g)); do(g, "n", "undo", log=r["log"]); assert g.state["boss"]["last"] is None


def test_landkarte():
    g = game(); laender = [b for b in LEX["bosse"] if not b.get("end")]
    kueche = lambda: g._gain("n", {"area": "Küche", "boss": None}, 20, N)[1]
    vorher = kueche(); g.state["boss_done"] = {b["id"]: {"n": 1, "last": "2026-01-01"} for b in laender if b["id"] not in ("kalkulus", "abflussnixe")}
    assert kueche() == vorher + 1 and g._land_gold()["Draußen"] == 3 and "Bad" not in g._land_gold()
    assert not any(b["bereich"] for b in LEX["bosse"] if b.get("end"))
    g.state["boss_done"]["abflussnixe"] = {"n": 1, "last": "2026-01-01"}
    def sieg():
        g.state["boss"] = {"id": "kalkulus", "hp": 5, "max": 300, "start": N.isoformat(), "hits": {}, "combo": None, "last": None}
        return g._hit_boss({"n": 40}, N)
    r = sieg(); assert r["dead"] and r["house"] and r["id"] == "kalkulus" and g.state["house_free"] == N.date().isoformat()
    assert all(h["titles"].count("Hausmacht") == 1 for h in g.state["heroes"].values()) and g.state["story"][-1]["k"] == "haus_frei" and "haus_frei" in LEX["geschichten"]
    assert not sieg().get("house") and sum(s["k"] == "haus_frei" for s in g.state["story"]) == 1
    alt = json.loads(json.dumps(g.state)); alt.pop("house_free"); assert Game(alt, START, LEX).state["house_free"] is None
