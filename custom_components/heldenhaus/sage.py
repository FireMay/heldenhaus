"""Schreibt aus einer Woche Hausarbeit ein Kapitel Heldensage."""

from __future__ import annotations

from collections import Counter
from datetime import date, datetime
import random
from typing import Any

TITEL = (
    "Die Rückkehr der Krümel", "Im Schatten des Wäschebergs", "Der Lappen und die Ehre", "Von Helden und Haushaltsreinigern",
    "Das Geheimnis der dritten Schublade", "Eine Woche wie ein nasser Schwamm", "Der lange Marsch zur Tonne", "Staub zu Staub",
    "Die Stille nach dem Schleudergang", "Zwei Eimer für ein Halleluja", "Das Lied vom Flusensieb", "Wer zuletzt wischt",
    "Der Fleck, der bleiben wollte", "Die Nacht der leeren Klorolle", "Unter dem Sofa beginnt das Abenteuer", "Der Preis der sauberen Spüle",
)
SAISON_AUFTAKT = {
    "fruehling": ("Draußen sangen die Vögel. Drinnen sangen die Fensterscheiben, aber sehr schmutzig.", "Der Frühling klopfte an und hinterließ Fingerabdrücke."),
    "garten": ("Die Sonne stand hoch, das Unkraut höher.", "Es war warm. Selbst der Lappen schwitzte."),
    "laub": ("Die Blätter fielen, und mit ihnen die gute Laune.", "Nebel lag über der Einfahrt. Darunter lag Laub. Sehr viel Laub."),
    "weihnacht": ("Es roch nach Tannengrün, Zimt und ein bisschen nach Abfluss.", "Draußen war es kalt, und drinnen nadelte es."),
}
AUFTAKT = (
    "Es war eine finstere Woche. Im Keller hustete es, und auf dem Sofa lagen Helden, die das sehr gut hören konnten.",
    "Die Chronisten sind sich einig: So eine Woche hatte das Haus lange nicht gesehen. Es war auch lange niemand hinter dem Schrank.",
    "Am Montag herrschte noch Frieden. Dann öffnete jemand die Spülmaschine.",
    "Man erzählt sich, in dieser Woche habe der Wäschekorb zum ersten Mal den Boden gesehen.",
    "Diese Woche begann wie alle großen Sagen: mit der Frage, wer das da hingestellt hat.",
)
HELD = (
    "{n} zog {q} aus und kehrte jedes Mal zurück, meist hungrig. Besonders „{t}“ wird noch lange besungen, vor allem von {n} selbst.",
    "Von {n} heißt es, {q} habe die Hand den Lappen geführt. Im Reich „{b}“ spricht man den Namen seither nur noch flüsternd aus.",
    "{n} bestand {q}. Zeugen wollen gesehen haben, wie dabei „{t}“ einfach aufgab.",
    "Und {n}? Trat {q} an, seufzte dabei höchstens jedes zweite Mal und behauptet bis heute, „{t}“ habe Spaß gemacht.",
    "{n} trat {q} an, davon auffallend oft im Reich „{b}“. Der Gegner nennt es Verfolgung, {n} nennt es Dienstag.",
)
EINMAL = (
    "{n} erledigte genau eine Quest, nämlich „{t}“. Qualität vor Quantität, sagt {n}.",
    "Auch {n} griff einmal zum Lappen. „{t}“ hat es nicht kommen sehen.",
)
GEMEINSAM = (
    "{k} kämpften sie Seite an Seite. Gestritten wurde kaum, und wenn, dann nur über die richtige Technik.",
    "{k} zogen sie gemeinsam los. Es ging doppelt so schnell und war halb so ordentlich, aber es war schön.",
    "{k} teilten sie sich eine Quest. So entstehen Legenden. Oder Diskussionen.",
)
BOSS_LEBT = (
    "Doch irgendwo im Haus wartet noch „{b}“. Man hört Atem. Es könnte auch die Heizung sein.",
    "„{b}“ ist angezählt, aber nicht besiegt. Er schläft schlecht, und das ist gut so.",
)
SIEG = (
    "Und dann fiel „{b}“. {s}",
    "Der größte Augenblick der Woche gehörte dem Sieg über „{b}“. {s}",
)
LADEN = (
    "Im Laden klingelte die Kasse, als „{b}“ den Besitzer wechselte.",
    "Es wurde auch Gold ausgegeben, und zwar für „{b}“. Die Chronisten enthalten sich eines Urteils.",
)
SCHLUSS = (
    "So endete die Woche. Das Haus war sauber. Ungefähr bis Montag, 7:40 Uhr.",
    "Am Sonntagabend war es still. Dann fiel irgendwo ein Löffel.",
    "Was bleibt, ist der Duft von Zitrone und das Gefühl, etwas vergessen zu haben.",
    "Die Helden ruhten. Der Staub auch. Aber nur einer von beiden stand wieder auf.",
    "Und wenn sie nicht gestorben sind, dann räumen sie noch die Spülmaschine aus.",
)


def _mal(n: int) -> str:
    return "einmal" if n == 1 else "zweimal" if n == 2 else "dreimal" if n == 3 else f"{n}-mal"


def kapitel(
    nummer: int, start: date, entries: list[dict[str, Any]], names: dict[str, str], areas: dict[str, str],
    saison: dict[str, Any] | None, boss: str | None,
) -> dict[str, Any]:
    """Immer dieselbe Woche ergibt immer denselben Text."""
    rng = random.Random(f"{start}{nummer}")
    text = [rng.choice(SAISON_AUFTAKT[saison["id"]] if saison and rng.random() < 0.5 else AUFTAKT)]
    quests = [e for e in entries if e["who"]]
    muster = rng.sample(HELD, len(HELD))
    for index, uid in enumerate(u for u in names if any(u in e["who"] for e in quests)):
        own = [e for e in quests if uid in e["who"]]
        reich = Counter(e.get("area") or areas.get(e["task"]) or "Allerlei" for e in own if e.get("area") != "Boss").most_common(1)
        reich = reich[0][0] if reich else "Boss"
        satz = EINMAL[index % 2] if len(own) == 1 else muster[index % len(muster)]
        text.append(satz.format(n=names[uid], q=_mal(len(own)), t=rng.choice(own)["name"], b=reich))
    pairs = sum(len(e["who"]) > 1 for e in quests)
    if pairs:
        line = rng.choice(GEMEINSAM).format(k=_mal(pairs))
        text.append(line[0].upper() + line[1:])
    sieg = next((e for e in entries if e.get("kind") == "sieg"), None)
    if sieg:
        text.append(rng.choice(SIEG).format(b=sieg["name"], s=sieg["said"]))
    elif boss:
        text.append(rng.choice(BOSS_LEBT).format(b=boss))
    kauf = next((e for e in entries if e.get("kind") == "laden"), None)
    if kauf:
        text.append(rng.choice(LADEN).format(b=kauf["name"]))
    text.append(rng.choice(SCHLUSS))
    day = datetime.fromisoformat(quests[0]["ts"]).date()
    return {"nr": nummer, "start": start.isoformat(), "week": day.isocalendar()[1], "title": TITEL[(nummer - 1 + start.toordinal() // 7) % len(TITEL)], "text": text, "quests": len(quests)}
