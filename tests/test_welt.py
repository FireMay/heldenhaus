import copy, json, random
from datetime import datetime, timedelta
from test_engine import LEX, N, START, add, do, fail, game, task
from custom_components.heldenhaus.engine import Game
from custom_components.heldenhaus.fehler import GameError

H = lambda g, u: g.state["heroes"][u]
def done(g, u, t, now=N, **k): return do(g, u, "done", now, task=t, due=task(g, t)["due"], **k)
def reich(g, u, gold=1000, xp=0): H(g, u).update(gold=gold, xp=xp)

def test_klasse_und_kraft():
    g = game(); t = add(g, name="Dusche putzen", area="Bad"); do(g, "n", "cls", cls="alchemist")
    v = next(x for x in g.view("n", N)["tasks"] if x["id"] == t); assert v["mine"] == 25 and v["fits"] and g.view("m", N)["tasks"][0]["mine"] == 20
    assert done(g, "n", t)["points"] == 25
    fail("wartezeit", do, g, "n", "cls", cls="barde"); do(g, "n", "cls", N + timedelta(days=30), cls="barde"); fail("stufe", do, g, "n", "power", power="barde")
    reich(g, "n", 0, 400); do(g, "n", "power", power="barde"); fail("verbraucht", do, g, "n", "power", power="barde"); fail("ungueltig", do, g, "n", "power", power="magier")
    t = add(g); assert done(g, "m", t)["points"] == 25  # Anfeuern gilt für alle
    fail("verbraucht", do, g, "n", "power", N + timedelta(days=6), power="barde"); do(g, "n", "power", N + timedelta(days=7), power="barde")

def test_kraefte_einzeln():
    g = game(); reich(g, "n", 0, 400)
    H(g, "n")["cls"] = "magier"; t = add(g, mode="fest", every=7, weekday=0); do(g, "n", "power", power="magier", task=t); assert task(g, t)["due"] == "2026-12-29"
    done(g, "n", t, N + timedelta(days=1)); assert task(g, t)["due"] == "2027-01-04"
    H(g, "n")["cls"] = "waldlaeufer"; do(g, "n", "power", power="waldlaeufer"); assert done(g, "n", add(g))["card"]
    H(g, "n")["cls"] = "alchemist"; do(g, "n", "power", power="alchemist"); assert done(g, "n", add(g))["gold"] == 20
    H(g, "n")["cls"] = "krieger"; fail("kein_boss", do, g, "n", "power", power="krieger")
    do(g, "n", "boss_start", boss="kalkulus"); do(g, "n", "power", power="krieger"); assert done(g, "n", add(g))["boss"]["damage"] == 4

def test_boss_faellt_erst_mit_allen_teilen():
    g = game(); do(g, "n", "boss_start", boss="staubdrache"); fail("schon_da", do, g, "m", "boss_start", boss="kalkulus")
    steps = [t for t in g.state["tasks"] if task(g, t)["boss"]]; assert len(steps) == 5
    r = done(g, "n", steps[0]); assert r["boss"]["damage"] == 40 and not r["boss"]["combo"]
    r = done(g, "m", steps[1]); assert r["boss"]["damage"] == 55 and r["boss"]["combo"]
    g.state["boss"]["hp"] = 11; assert done(g, "n", steps[2])["boss"]["damage"] == 1 and g.state["boss"]["hp"] == 10
    do(g, "n", "task_delete", task=steps[3]); r = done(g, "n", steps[4]); assert r["boss"]["dead"] and r["boss"]["card"] and "saugen" in r["boss"]["end"]
    assert g.state["boss"] is None and H(g, "m")["gold"] == 75 and "boss1" in H(g, "m")["badges"]
    v = g.view("n", N); assert [e["kind"] for e in v["log"]][-2:] == [None, "sieg"] and not any(e["undo"] for e in v["log"])
    fail("ruht", do, g, "n", "boss_start", boss="staubdrache"); do(g, "n", "boss_start", N + timedelta(days=61), boss="staubdrache"); do(g, "n", "boss_flee", N + timedelta(days=61))
    assert not any(t["boss"] and not t["archived"] for t in g.state["tasks"].values())

def test_saison():
    g = game(); s = lambda d: (g.season(datetime.fromisoformat(d).date()) or {}).get("id")
    assert [s(x) for x in ("2026-12-28", "2027-01-31", "2027-02-01", "2027-03-01", "2027-08-31", "2027-09-15")] == ["weihnacht", "weihnacht", None, "fruehling", "garten", "laub"]
    fail("ruht", do, g, "n", "boss_start", boss="giersch"); do(g, "n", "boss_start", boss="nadelgeist")

def test_laden():
    g = game(); reich(g, "n", 200); buy = lambda u, r, p, **k: do(g, u, "buy", reward=r, price=p, **k)
    fail("freigabe", buy, "n", "film", 60); do(g, "n", "reward_ok", reward="film"); fail("freigabe", buy, "n", "film", 60); do(g, "m", "reward_ok", reward="film")
    fail("preis", buy, "n", "film", 1); buy("n", "film", 60); assert H(g, "n")["gold"] == 140
    v = g.state["vouchers"][0]["id"]; fail("verboten", do, g, "m", "redeem", id=v); do(g, "n", "redeem", id=v); fail("weg", do, g, "n", "redeem", id=v)
    buy("n", "titel_puempel", 30); assert g.view("n", N)["heroes"][0]["title"] == "Hüter des Pümpels"; fail("schon_da", buy, "n", "titel_puempel", 30); fail("gold", buy, "m", "titel_puempel", 30)
    do(g, "m", "reward_edit", reward="film", data={"name": "Film", "icon": "tv", "price": 5, "text": "", "beide": True}); fail("freigabe", buy, "n", "film", 5)
    assert do(g, "n", "reward_add", ids=["eis", "eis", "film", 3])["added"] == 1; fail("ungueltig", do, g, "n", "reward_add", data={"name": "X", "icon": "i", "price": 0})
    do(g, "n", "title", title=None); assert g.view("n", N)["heroes"][0]["title"] == "Neuling mit Lappen"

def test_karten():
    g = game(); reich(g, "n", 0, 1000); H(g, "n")["cards"] = {"handschuhe": 2, "krone": 1, "socken": 1, "salz": 1, "tasse": 1}
    for c in ("handschuhe", "socken", "salz"): do(g, "n", "equip", card=c, on=True)
    fail("voll", do, g, "n", "equip", card="tasse", on=True); fail("ungueltig", do, g, "n", "equip", card="krone", on=True); fail("keine_karte", do, g, "m", "equip", card="krone", on=True)
    assert done(g, "n", add(g, area="Bad"))["points"] == 22 and done(g, "n", add(g, area="Wäsche"))["gold"] == 12
    fail("keine_karte", do, g, "n", "card_sell", card="tasse"); H(g, "m")["cards"] = {"ente": 1}; do(g, "n", "trade", **{"with": "h1", "give": "handschuhe", "want": "ente"})
    k = next(iter(g.state["trades"])); fail("verboten", do, g, "n", "trade_yes", id=k); do(g, "m", "trade_yes", id=k)
    assert H(g, "m")["cards"] == {"handschuhe": 1} and H(g, "n")["cards"]["ente"] == 1 and H(g, "n")["cards"]["handschuhe"] == 1
    do(g, "n", "play", card="krone"); assert done(g, "m", add(g))["points"] == 40; fail("wartezeit", do, g, "n", "play", N + timedelta(days=29), card="krone")

def test_beute_nach_fuenf_nieten():
    g = game(); nieten = best = 0
    for i in range(300):
        c = done(g, "n", add(g, mode="einmalig"))["card"] if i % 200 or not i else done(g, "n", add(g, mode="einmalig"))["card"]
        nieten = 0 if c else nieten + 1; best = max(best, nieten)
    n = sum(H(g, "n")["cards"].values()); assert best <= 5 and 90 < n < 170, (best, n)
    # Zurücknehmen und neu erledigen zieht dieselbe Karte
    t = add(g); a = done(g, "n", t); do(g, "n", "undo", log=a["log"]); assert done(g, "n", t)["card"] == a["card"]

def test_kopfgeld_und_rettung():
    g = game(); reich(g, "n", 50); t = add(g); do(g, "n", "bounty", task=t, gold=20); assert H(g, "n")["gold"] == 30
    fail("schon_da", do, g, "m", "bounty", task=t, gold=5); r = done(g, "m", t); assert r["gold"] == 30 and H(g, "m")["count"]["kopfgeld"] == 1
    do(g, "m", "undo", log=r["log"]); assert H(g, "m")["gold"] == 0 and task(g, t)["bounty"]["gold"] == 20
    do(g, "n", "task_delete", task=t); assert H(g, "n")["gold"] == 50
    t = add(g); do(g, "n", "help", task=t); fail("schon_da", do, g, "n", "help", task=add(g)); r = done(g, "m", t); assert r["rescue"] and H(g, "n")["xp"] == 10 and H(g, "m")["xp"] == 20
    do(g, "m", "undo", log=r["log"]); assert H(g, "n")["xp"] == 0 and task(g, t)["help"] == "n"

def test_missionen():
    g = game(); a, b = add(g), add(g); do(g, "n", "mission_start", mission="doppelschlag", tasks=[a, b]); done(g, "n", a); r = done(g, "m", b)
    assert H(g, "n")["xp"] == H(g, "m")["xp"] == 45 and not g.state["missions"]; fail("zu_spaet", do, g, "m", "undo", log=r["log"])
    fail("verbraucht", do, g, "n", "mission_start", mission="doppelschlag", tasks=[a, b])
    do(g, "n", "mission_start", mission="blitz"); done(g, "n", add(g)); done(g, "m", add(g), N + timedelta(minutes=19)); xp = H(g, "n")["xp"]
    assert g.tick(N + timedelta(minutes=20)) and H(g, "n")["xp"] == xp + 10 and not g.tick(N + timedelta(minutes=21))
    do(g, "n", "mission_start", mission="raubzug")
    for i in range(15): done(g, "nm"[i % 2], add(g), N + timedelta(minutes=30 + i))
    assert "raubzug" not in g.state["missions"] and H(g, "n")["cards"] and H(g, "m")["cards"]; fail("verbraucht", do, g, "n", "mission_start", mission="raubzug")

def test_begleiter_meister_legende():
    g = game(); fail("stufe", do, g, "n", "companion", companion="turbo"); reich(g, "n", 0, 4500); do(g, "n", "companion", companion="turbo"); assert done(g, "n", add(g))["gold"] == 11
    do(g, "n", "cls", cls="krieger"); fail("ungueltig", do, g, "n", "master", master="hofbarde"); do(g, "n", "master", master="kellerfuerst"); fail("stufe", do, g, "n", "second", cls="barde")
    reich(g, "n", 0, 18990); do(g, "n", "second", cls="barde"); do(g, "n", "power", power="barde"); r = done(g, "n", add(g)); assert r["ups"][0]["level"] == 20
    assert [v["name"] for v in g.state["vouchers"]] == ["Der große Wunsch"]; done(g, "n", add(g)); assert len(g.state["vouchers"]) == 1

def test_heldensage():
    g = game(); g.tick(N)
    for i in range(6): done(g, "nm"[i % 2], add(g, name=f"Tat {i}"), N + timedelta(days=i))
    assert not g.tick(N + timedelta(days=6, hours=13)); assert g.tick(N + timedelta(days=7)); k = g.state["chapters"]; assert len(k) == 1 and k[0]["quests"] == 6
    t = " ".join(k[0]["text"]); assert "Anton" in t and "Berta" in t and "dreimal" in t and "{" not in t; print(k[0])
    g.tick(N + timedelta(days=60)); assert len(k) == 1

def test_aufkleber():
    g = game(); t = add(g, mode="bedarf"); tag = "ab" * 16; do(g, "n", "tag_set", tag=tag, task=t); assert do(g, "m", "tag_done", tag=tag)["points"] == 20
    assert do(g, "n", "tag_done", tag=tag)["name"] == "Test"; t2 = add(g); do(g, "n", "tag_set", tag=tag, task=t2); do(g, "n", "tag_done", tag=tag); fail("nicht_dran", do, g, "m", "tag_done", tag=tag)
    fail("ungueltig", do, g, "n", "tag_done", tag="x"); do(g, "n", "task_delete", task=t2); fail("weg", do, g, "n", "tag_done", tag=tag)

def test_alter_spielstand():
    g = game(); t = add(g); s = copy.deepcopy(g.state)
    from custom_components.heldenhaus.welt import HERO, WORLD
    for k in WORLD: s.pop(k)
    for h in s["heroes"].values(): [h.pop(k) for k in HERO]
    for x in s["tasks"].values(): [x.pop(k) for k in ("bounty", "help", "boss")]
    s["heroes"]["n"].update(xp=20, gold=10, done=1, last_day="2026-12-28", streak=1); s["tasks"][t].update(due="2027-01-04")
    s["log"] = [{"id": "alt", "ts": N.isoformat(), "who": ["n"], "task": t, "name": "Test", "points": 20, "said": "", "prev": {"due": "2026-12-28", "last_done": None, "last_by": None, "archived": False}, "prev_heroes": {"n": {"streak": 0, "last_day": None, "rest_bank": 0}}, "after_due": "2027-01-04"}]
    g = Game(json.loads(json.dumps(s)), START, LEX); assert g.view("n", N)["log"][0]["undo"]; do(g, "n", "undo", log="alt"); assert H(g, "n")["xp"] == 0 and H(g, "n")["gold"] == 0; done(g, "n", t)

def test_reset_nimmt_welt_mit():
    g = game(); t = add(g); do(g, "n", "boss_start", boss="kalkulus"); do(g, "n", "tag_set", tag="cd" * 16, task=t); reich(g, "n", 50); do(g, "n", "bounty", task=t, gold=10); H(g, "n")["cards"]["krone"] = 1
    do(g, "m", "reset", scope="punkte"); assert g.state["boss"] is None and list(g.state["tasks"]) == [t] and not H(g, "n")["cards"] and task(g, t)["bounty"] is None and g.state["tags"]
    H(g, "n")["cards"]["krone"] = 5; assert not H(g, "m")["cards"]; do(g, "m", "unreset"); assert g.state["boss"] and H(g, "n")["cards"] == {"krone": 1}

def test_zufall():
    """Wilde Folge von Aktionen: nichts stürzt ab, Gold wird nie negativ, Zurücknehmen stellt alles exakt wieder her."""
    lost, geschafft, zurueck = random.Random(7), 0, 0
    for runde in range(12):
        random.seed(runde); g = game(); now = N; do(g, "n", "starter", ids=[i["id"] for i in START])
        for h in g.state["heroes"].values(): h.update(xp=lost.choice([0, 600, 5000, 12500, 18900]), gold=300)
        for r in g.state["rewards"].values(): r["ok"] = ["n", "m"]
        g.state["boss_done"] = {b["id"]: {"n": 1, "last": "2026-01-01"} for b in LEX["bosse"][: runde]}; g.state["fund"] = 400 * runde; g.state["builds"] = {b["id"]: 2 + runde % 2 for b in LEX["bauten"][: runde] if b["id"] in g.state["boss_done"]}
        for _ in range(400):
            now += timedelta(minutes=lost.choice([1, 5, 40, 300])); u = lost.choice("nm"); ts = [t for t in g.state["tasks"] if not task(g, t)["archived"]]; t = lost.choice(ts); offen = [x for x in ts if g.is_open(task(g, x), now.date())]
            k = lambda teil: lost.choice(LEX[teil])["id"]
            op = lost.choice(["done"] * 8 + ["together", "confirm", "cls", "master", "second", "power", "equip", "play", "card_sell", "trade", "trade_yes", "companion", "buy", "redeem", "bounty", "help", "boss_start", "mission_start", "open", "rest", "team_rest", "tag_set", "tag_done", "prank", "prank_yes", "prank_no", "chest_set", "chest_give", "chest_open", "chest_stop", "dealer_buy", "boss_add", "boss_flee", "fund_give", "build", "special", "rooms", "story_read", "task_delete" if lost.random() < .1 else "open"])
            if offen and op in ("done", "together", "help", "power", "bounty"): t = lost.choice(offen)
            hero = H(g, u); own = list(hero["cards"]) or ["krone"]
            d = {"task": t, "due": task(g, t)["due"], "with": "h1" if u == "n" else "h0", "id": lost.choice([*g.state["pending"], *g.state["trades"], *g.state["pranks"], *[v["id"] for v in g.state["vouchers"]], "x"]), "cls": k("klassen"), "master": k("meister"),
                 "power": lost.choice([hero["cls"], hero["second"]]), "card": lost.choice(own), "give": lost.choice(own), "want": None, "companion": k("begleiter"), "reward": lost.choice(list(g.state["rewards"])), "gold": lost.choice([5, 20, 0]), "boss": lost.choice([k("bosse"), *g.state["own_bosses"]]), "prank": lost.choice(list(hero["pranks"]) or ["witz"]), "name": "Ausflug", "goal": 60, "week": (g.dealer(now) or {}).get("week"), "item": lost.randrange(4), "ids": hero["unread"][:2], "data": {"name": f"B{lost.random()}", "icon": "i", "wo": "W", "schritte": ["a", "b", "c", "d"]},
                 "mission": lost.choice(["blitz", "raubzug", "doppelschlag"]), "tasks": offen[:2], "land": k("bauten"), "rooms": [z["id"] for z in LEX["zimmer"] if lost.random() < .7], "on": lost.random() < .3, "tag": "ab" * 16}
            d["price"] = g.state["rewards"][d["reward"]]["price"]; g.tick(now); lost.random() < .05 and g.omen(k("ereignisse"), 5, now); vorher = json.dumps(g.state, sort_keys=True)
            try: r = do(g, u, op, now, **d)
            except GameError: assert json.dumps(g.state, sort_keys=True) == vorher; continue
            geschafft += 1; assert all(h["gold"] >= 0 and h["xp"] >= 0 for h in g.state["heroes"].values()); v = g.view(u, now); json.dumps(v)
            if op in ("done", "confirm") and lost.random() < .5 and any(e["undo"] and e["id"] == r["log"] for e in v["log"]):
                do(g, u, "undo", now, log=r["log"]); zurueck += 1; a, b = json.loads(vorher), json.loads(json.dumps(g.state)); a.pop("ops"); b.pop("ops"); a.pop("pending"); b.pop("pending")
                for x in (a, b):
                    for h in x["heroes"].values(): h["count"] = {q: n for q, n in h["count"].items() if n and q != "zurueck"}; h["badges"] = [q for q in h["badges"] if q != "g_moment"]
                    for j in x["annals"].values(): j["areas"] = {q: n for q, n in j["areas"].items() if n}; j["quests"] = {q: n for q, n in j["quests"].items() if n}
                    x["annals"] = {q: j for q, j in x["annals"].items() if j["areas"]}
                    if x["missions"].get("blitz"): x["missions"]["blitz"]["done"] = {q: n for q, n in x["missions"]["blitz"]["done"].items() if n}
                    for e in x["log"]: [e.pop(q, None) for q in ("prev", "prev_heroes", "back", "hit", "told", "spoon")]
                assert a == b, [(q, a[q], b[q]) for q in a if a[q] != b[q]]
    print(geschafft, zurueck); assert geschafft > 1500 and zurueck > 100
