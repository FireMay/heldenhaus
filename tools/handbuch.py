"""Ein Handbuch, drei Ausgaben: App (handbuch.js), GitHub (HANDBUCH.md) und Webseite (docs/index.html)."""
import html, json, pathlib, shutil, sys
import bau, feudel, lexikon as lx

wurzel = pathlib.Path(__file__).parent.parent
RAW = "https://raw.githubusercontent.com/FireMay/heldenhaus/main/bilder/"
klassen = [(k["name"], f"Fachgebiet: {k['gebiet']}. Kraft „{k['kraft']}“: {k['wirkung']}") for k in lx.KLASSEN]
wetter = [(e[1], e[3]) for e in feudel.EREIGNISSE]
saison = [(s["name"], "Vom {} bis {}.".format(*(f"{int(x[3:])}.{int(x[:2])}." for x in (s["von"], s["bis"])))) for s in lx.SAISON]

# id, Titel, Bild, Reiter in der App, Foto, was Opa Feudel sagt, [(Stichwort, Erklärung)]
K = [
 ("start", "In fünf Minuten zum Helden", "black-knight-helm", None, "quests", "Das Ganze ist einfacher, als es aussieht, Kinder. Ihr macht genau das, was ihr sowieso machen müsst. Nur klatscht diesmal jemand.", [
  ("Held wählen", "Jeder spielt auf seinem eigenen Handy mit seinem eigenen Home-Assistant-Zugang. Name und Helm lassen sich später unter „Held“ ändern."),
  ("Aufgaben aussuchen", "Der Erste wählt im Startpaket aus, was es bei euch gibt. Alle anderen steigen einfach ein."),
  ("Loslegen", "Unter „Quests“ steht, was heute dran ist. Erledigt? Dann auf den goldenen Knopf tippen."),
  ("Klasse wählen", "Sie bringt mehr Punkte in deinem Fachgebiet. Wechseln kannst du einmal im Monat."),
  ("Einen Boss herausfordern", "Unter „Team“ sucht ihr euch eine große Aufgabe aus und besiegt sie gemeinsam."),
 ]),
 ("quests", "Quests", "tied-scroll", "Quests", None, "Eine Quest ist eine ganz normale Aufgabe, die endlich einen guten Werbetexter gefunden hat.", [
  ("Erledigen", "Goldenen Knopf antippen, fertig. Die Zahl darauf sind deine Punkte, alle Boni schon eingerechnet."),
  ("Liegen geblieben", "Jeder Tag Verspätung macht eine Quest um 10 % wertvoller, bis höchstens 50 %. Strafen gibt es keine."),
  ("Vertippt?", "Eine halbe Stunde lang lässt sie sich zurücknehmen, gleich in der Meldung unten oder später in der Chronik. Nicht mehr geht es, wenn sie einen Boss besiegt oder eine Mission beendet hat oder das Gold daraus schon ausgegeben ist."),
  ("Zusammen gemacht", "Quest antippen und den Mitstreiter wählen. Stimmt er zu, bekommt jeder die Hälfte der Punkte."),
  ("Team-Quests", "Für alles, was man besser zu zweit macht, zum Beispiel Fenster putzen. Hak beim Bearbeiten „Machen wir zusammen“ an. Erledigt ihr sie gemeinsam, bekommt jeder die vollen Punkte."),
  ("Kopfgeld", "Keine Lust auf eine Quest? Leg 5 bis 200 Gold drauf. Wer sie erledigt, bekommt es. Machst du sie doch selbst, bekommst du dein Gold zurück."),
  ("Rettung", "Schaffst du etwas nicht, ruf über die Quest um Hilfe. Der Retter bekommt alle Punkte, du die Hälfte dazu."),
  ("Ohne Netz", "Abhaken geht auch im Keller. Die App trägt es nach, sobald sie wieder Verbindung hat."),
 ]),
 ("pool", "Der Pool", "cog", "Pool", None, "Hier schlafen die Aufgaben. Geht bitte auf Zehenspitzen, sonst wachen sie alle gleichzeitig auf und wollen gebügelt werden.", [
  ("Fester Rhythmus", "Kommt im festen Abstand wieder, auf Wunsch immer am selben Wochentag."),
  ("Ab Erledigung", "Die Zeit läuft erst, wenn ihr die Aufgabe erledigt habt. Gut für Staubsaugen und Fenster."),
  ("Zufällig", "Taucht ungefähr in eurem Abstand auf. Überraschung!"),
  ("Bei Bedarf", "Schläft, bis sie jemand hervorholt."),
  ("Einmalig", "Für alles, was nur einmal ansteht. Danach ist sie weg."),
  ("Meldet das Haus", "Eine Automation in Home Assistant holt sie hervor, zum Beispiel wenn der Trockner fertig ist."),
  ("Eigene Aufgaben", "Mit Name, Punkten, Bild und eigenen Sprüchen. Faustregel: 10 Punkte für Kleinkram, 20 bis 30 für Normales, ab 50 für große Brocken."),
  ("Pausieren", "Der Rasen wächst im Winter nicht. Pausierte Aufgaben tauchen nicht auf, bleiben aber erhalten."),
 ]),
 ("stufen", "Punkte, Gold und Stufen", "crown", None, None, "Zu meiner Zeit bekam man fürs Putzen nur einen feuchten Händedruck. Und ich muss es wissen, der Händedruck war ich.", [
  ("Punkte", "Sie bringen dich auf die nächste Stufe. Verlieren kannst du sie nicht."),
  ("Gold", "Halb so viel wie die Grundpunkte, dazu Boni. Damit kaufst du im Laden ein."),
  ("Bis zur nächsten Stufe", "Von Stufe 1 auf 2 brauchst du 100 Punkte, von 2 auf 3 schon 200, von 3 auf 4 dann 300 und so weiter."),
  ("Stufe 3", "Deine Kraft ist frei."), ("Stufe 5", "Du kannst drei Beutekarten anlegen."), ("Stufe 8", "Ein Begleiter zieht bei dir ein."),
  ("Stufe 10", "Du wählst eine Meisterklasse."), ("Stufe 15", "Du lernst eine zweite Kraft."), ("Stufe 20", "Der große Wunsch: ein Gutschein für etwas Richtiges."),
  ("Serie", "Zählt die Tage in Folge, an denen du mindestens eine Quest geschafft hast. Dafür gibt es Abzeichen."),
 ]),
 ("klassen", "Klassen und Kräfte", "wizard-staff", "Held", "held", "Nehmt die Klasse, die zu euch passt. Oder nehmt die, vor deren Arbeit ihr euch sonst immer drückt. Aber das macht ja doch wieder keiner.", [
  ("Was eine Klasse bringt", "25 % mehr Punkte in deinem Fachgebiet und ab Stufe 3 eine eigene Kraft. Jede Kraft geht einmal pro Woche und ist montags wieder da."),
  *klassen,
  ("Meisterklasse", "Ab Stufe 10 wählst du eine von zwei Vertiefungen deiner Klasse. Neu wählen geht nur mit einem Klassenwechsel."),
  ("Begleiter", "Ab Stufe 8 zieht einer von fünf Gefährten ein und wächst mit deinen Quests. Er bringt erst Gold, dann mehr Beute, dann mehr Punkte. Die Wahl gilt für immer."),
  ("Abzeichen", "20 stehen offen da, 13 sind geheim. Tipp sie an, dann siehst du, was fehlt oder einen Hinweis."),
 ]),
 ("beute", "Beute und Album", "card-pick", None, "beute", "Es ist nicht alles Gold, was glänzt. Manches ist einfach nur frisch gewischt.", [
  ("Karten finden", "Bei etwa jeder dritten Quest steckt eine Karte drin. Nach fünf Nieten kommt sicher eine."),
  ("60 Karten", "36 gewöhnliche, 18 seltene und 6 legendäre. Acht davon gibt es nur in ihrer Jahreszeit."),
  ("Anlegen", "Ab Stufe 5 trägst du bis zu drei Karten. Sie wirken dauerhaft."),
  ("Ausspielen", "Legendäre Karten spielst du aus, zum Beispiel für einen Tag doppelte Punkte. Danach ruhen sie 30 Tage. Weg sind sie nie."),
  ("Tauschen und verkaufen", "Geht, sobald du eine Karte doppelt hast. Eine doppelte bringt 5, 15 oder 50 Gold."),
 ]),
 ("bosse", "Bosse", "spiked-dragon-head", "Team", "boss", "Ich kenne die Bosse alle persönlich. Die meisten schulden mir noch Geld, und einer schuldet mir eine Entschuldigung.", [
  ("Was ein Boss ist", "Eine große Aufgabe, die ihr sonst ewig vor euch herschiebt, zerlegt in Teile. Jeder Teil wird eine eigene Quest."),
  ("Schaden", "Ein Teil macht 40 Schaden. Auch jede normale Quest trifft ihn, mit einem Zehntel ihrer Punkte."),
  ("Kombo", "Trefft ihr ihn am selben Tag alle, gibt es 15 Schaden extra."),
  ("Wann er fällt", "Erst wenn alle Teile erledigt sind. Vorher klammert er sich an die letzten 10 Lebenspunkte. Teile, die es bei euch nicht gibt, könnt ihr löschen."),
  ("Belohnung", "Für jeden 50 Punkte, 60 Gold und mindestens eine seltene Karte. Nach 60 Tagen könnt ihr denselben Boss wieder herausfordern."),
  ("Jahreszeiten", "Vier Bosse kommen nur zu ihrer Zeit: im Frühling, im Sommer, im Herbst und nach Weihnachten."),
  ("Eigene Bosse", "Macht aus einem echten Projekt einen Gegner. Ihr bestimmt Name, Bild, Geschichte und drei bis zehn Teile. Je mehr Teile, desto zäher."),
  ("Boss-Briefe", "Ignoriert ihr einen Boss drei Tage lang, schreibt er. Meistens beleidigt."),
 ]),
 ("karte", "Die Landkarte", "compass", None, "karte", "Ich wohne seit über dreißig Jahren hier und habe mich trotzdem im Sockensumpf verlaufen. Gerettet hat mich ein Wäschekorb.", [
  ("Das besetzte Haus", "Unter „Team“ seht ihr euer Haus als Landkarte. Jeder Raum ist ein Land, und in jedem sitzt ein Boss. Tippt ein Land an, um ihn kennenzulernen und herauszufordern."),
  ("Eure Räume", "Beim Einrichten fragt die App, was ihr habt: Keller, Dachboden, Garage, Waschküche, Kinderzimmer, Wintergarten, Garten, Büro oder ein zweites Bad. Fehlt ein Raum, fehlt auch sein Boss. Umbauen geht jederzeit unter „Held“."),
  ("Die Farben", "Rot ist besetzt, glühend ist umkämpft, grün mit Fahne ist befreit. In grauen Ländern mit dem schwebenden „Z“ schläft der Boss. Tippt das Land an, dann seht ihr, wann er aufwacht."),
  ("Befreien", "Fällt der Boss, gehört das Land euch. Jede Quest aus dem passenden Bereich bringt dann 1 Gold extra, für die Küche zum Beispiel alle Quests im Bereich „Küche“."),
  ("Dunkle Wolken", "Nach 60 Tagen darf ein Boss es noch einmal versuchen. Das Land bleibt trotzdem eures, auch wenn ihr ihn warten lasst."),
  ("Neue Inseln", "Baut ihr einen eigenen Boss, taucht er als Insel im Meer auf. Die Karte zeigt die sechs neuesten."),
  ("Das ganze Haus", "Sind alle eure Länder frei, gibt es ein Fest und einen Titel. Weil vier Bosse nur zu ihrer Jahreszeit kommen, dauert das fast ein Jahr."),
  ("Das Land mit dem Fragezeichen", "Dazu sagt Opa Feudel nichts."),
 ]),
 ("bauen", "Bauplätze", "brick-pile", None, None, "Ich habe einmal beim Bau einer Sauna geholfen. Danach war ich nie wieder so entspannt und nie wieder so nass.", [
  ("Wo ihr bauen könnt", "Auf jedem befreiten Land. Tippt es unter „Team“ auf der Karte an."),
  ("Die Baukasse", "Alle zahlen Gold ein, und davon wird gebaut. Was einmal drin ist, bleibt drin."),
  ("Stufe 1, 100 Gold", "Das Bauwerk steht auf der Karte, und Quests aus dem Bereich bringen 1 Gold extra."),
  ("Stufe 2, 250 Gold", "Es wird größer, und die Quests bringen dazu 5 % mehr Punkte."),
  ("Stufe 3, 500 Gold", "Es wird prächtig und bekommt eine Besonderheit. Manche wirken von allein, andere setzt ihr einmal pro Woche ein."),
  *[(b[0], f"{lx.LAND[k][1]}: {b[4]}") for k, b in bau.BAUTEN.items()],
  ("Kommt der Boss zurück?", "Das Bauwerk bleibt stehen. So viel Anstand haben sie."),
 ]),
 ("loeffel", "Die verirrten Teelöffel", "spoon", None, None, "Sagt nichts gegen Teelöffel. Ich kannte einen, der hat mehr von der Welt gesehen als ich.", [
  ("Was da glänzt", "Alle paar Tage taucht auf der Karte ein Teelöffel auf. Wo er liegt, steht auch über euren Quests."),
  ("Aufheben", "Wer die nächste Quest im passenden Bereich erledigt, findet ihn und bekommt 5 Gold extra."),
  ("Er wandert", "Bleibt er fünf Tage liegen, zieht er in ein anderes Zimmer um."),
  ("Dreizehn sollen es sein", "Mit jedem Fund füllt sich die Schublade. Sind alle da, erzählt Opa Feudel, wo sie gewesen sind."),
 ]),
 ("angriffe", "Wenn ein Boss sich langweilt", "splash", None, None, "Ein gelangweilter Boss ist wie ein Kleinkind mit Joghurt. Man merkt es erst, wenn es still wird.", [
  ("Was passiert", "Trefft ihr einen Boss zwei Tage lang nicht, stellt er etwas an und macht euch die Quests schmutzig."),
  ("Wegwischen", "Einfach mit dem Finger sauber wischen, jeder auf seinem Handy. Keine Lust? Unten ist ein Knopf zum Wegzaubern."),
  ("Kostet das etwas?", "Nein. Punkte, Gold und Quests bleiben, wie sie sind. In der Schonzeit lässt er euch ganz in Ruhe."),
 ]),
 ("missionen", "Missionen", "stopwatch", None, None, "Zu zweit geht alles schneller. Nur die Frage, wer anfängt, dauert doppelt so lange.", [
  ("Doppelschlag", "Ihr wählt zwei offene Quests. Erledigt heute jeder eine davon, gibt es für alle 25 Punkte extra. Einmal am Tag."),
  ("Blitzaktion", "20 Minuten auf Zeit, und ihr seht live, was der andere schafft. Jede Quest bringt am Ende allen 5 Punkte extra. Einmal am Tag."),
  ("Raubzug", "Schafft zusammen 15 Quests bis Sonntagabend. Dann gibt es für jeden 40 Gold und eine Karte. Einmal pro Woche."),
 ]),
 ("laden", "Laden, Truhe und Händler", "shopping-bag", "Laden", "laden", "„Anfassen heißt putzen“, sagt der Wirt immer. Ich hänge direkt neben ihm und kann das leider bestätigen.", [
  ("Belohnungen", "Ihr legt selbst fest, was es gibt und was es kostet. Vorschläge hat der Wirt genug."),
  ("Freigeben", "Was den anderen betrifft, kommt erst ins Regal, wenn alle zugestimmt haben."),
  ("Gutscheine", "Gekauftes liegt oben im Laden. Einlösen, wann du willst."),
  ("Schatztruhe", "Ihr spart gemeinsam auf etwas Großes. Ist sie voll, bekommt jeder den Gutschein. Löst ihr sie auf, bekommt jeder sein Gold zurück."),
  ("Krämer Knisterbart", "Steht etwa jedes zweite Wochenende vor der Tür, mit seltenen Karten, Streichen und Titeln. Montag ist er weg."),
 ]),
 ("streiche", "Streiche", "jester-hat", None, None, "Wer beim Wischen noch nie gelacht hat, der ist auch noch nie auf dem nassen Boden ausgerutscht.", [
  ("Woher sie kommen", "Eine Streichkarte hast du von Anfang an, jeden Montag kommt eine dazu, und manchmal steckt eine in einer Quest."),
  ("Reinlegen", "Unter „Team“ die Karte antippen und ein Opfer aussuchen. Pro Held läuft immer nur ein Streich."),
  ("Mitmachen oder kneifen", "Wer mitmacht, bekommt 10 bis 20 Gold, der Anstifter 5. Kneifen kostet nichts, und nach zwei Tagen verfällt der Streich."),
 ]),
 ("haus", "Das Haus spielt mit", "sun", None, None, "Dieses Haus lebt, Kinder! Meistens knarzt es nur, aber manchmal hat es auch etwas zu sagen.", [
  ("Was ist das?", "Home Assistant kann melden, was draußen los ist. Dann gilt für alle ein Bonus. Welche es bei euch gibt, hängt von euren Automationen ab."),
  *wetter, *saison,
 ]),
 ("geschichte", "Geschichte und Jahrbuch", "open-book", "Chronik", "chronik", "Über mich steht da übrigens auch etwas. Es stimmt fast alles, und den Rest habe ich selbst diktiert.", [
  ("Opa Feudel", "Er führt durch das Abenteuer und erzählt vor, während und nach jedem Bosskampf. Alles lässt sich überspringen und unter „Geschichten“ nachlesen."),
  ("Das Geheimnis", "Mit jedem neuen Boss, den ihr besiegt, verrät er ein Stück mehr. Mehr steht hier nicht. Er hört mit."),
  ("Heldensage", "Jeden Montag schreibt sich ein Kapitel aus dem, was ihr in der Woche wirklich geschafft habt."),
  ("Jahrbuch", "Helden, Siege und alle Geschichten eines Jahres als kleines Buch, zum Drucken oder als PDF."),
 ]),
 ("schonzeit", "Schonzeit und Neuanfang", "sofa", None, None, "Auch ein Lappen braucht einmal eine Pause. Ich hänge hier seit Mittwoch und habe noch kein bisschen schlechtes Gewissen.", [
  ("Schonzeit", "Bei Krankheit oder Urlaub, für dich oder für alle. Zu finden unter „Held“. Deine Serie bleibt stehen, und niemand kann dir einen Streich spielen."),
  ("Danach", "Es wartet kein Berg. Verpasste Durchgänge stapeln sich nicht."),
  ("Neu anfangen", "Entweder nur Punkte und Chronik oder wirklich alles. Es gilt für alle Helden und lässt sich eine Woche lang zurückholen."),
 ]),
 ("widget", "Widget für den Startbildschirm", "castle", None, None, "Früher musste man eine Tür öffnen, um zu sehen, ob es dahinter schlimm aussieht.", [
  ("Was es zeigt", "Eure offenen Quests, den aktuellen Boss mit seinen Lebenspunkten und wie viele Länder schon frei sind."),
  ("Hinzufügen", "Lange auf eine freie Stelle des Startbildschirms drücken, „Widgets“ wählen und Heldenhaus auf den Bildschirm ziehen. Ziehst du es größer, siehst du auch die nächsten Quests."),
  ("Wie aktuell ist es?", "Nach jeder Änderung in der App sofort, sonst ungefähr alle halbe Stunde. Ein Tipp darauf öffnet die App."),
 ]),
 ("aufkleber", "NFC-Aufkleber", "radar-sweep", None, None, "Früher hat man durchs ganze Haus gebrüllt, wenn man fertig war. Heute hält man ein Telefon an den Mülleimer. Und da sagen die Leute, ich sei wunderlich.", [
  ("Wozu?", "Aufkleber an den Mülleimer kleben, entsperrtes Handy dranhalten, Quest erledigt. Ganz freiwillig."),
  ("Beschreiben", "Im Pool eine Aufgabe antippen, „Aufkleber dafür beschreiben“ wählen und den leeren Aufkleber hinten ans Handy halten."),
  ("Was draufsteht", "Nur eine Zufallszahl, keine Namen und keine Adresse. Er funktioniert auf den Handys aller Helden."),
 ]),
 ("fragen", "Wenn etwas hakt", "life-buoy", None, None, "Setzt euch erst einmal hin und atmet tief durch. Meistens geht es danach von allein wieder, und ihr könnt behaupten, ihr hättet es repariert.", [
  ("„Keine Verbindung“", "Die App zeigt den letzten Stand und meldet sich von selbst wieder an. Hilft das nicht, prüfe, ob du Home Assistant über dieselbe Adresse im Browser erreichst."),
  ("„Home Assistant hinkt hinterher“", "Die App ist neuer als der Teil in Home Assistant. Aktualisiere Heldenhaus im Marketplace und starte Home Assistant einmal neu."),
  ("Eine Quest taucht nicht auf", "Schau im Pool nach, wann sie dran ist und ob sie pausiert ist."),
  ("Neues Handy", "App installieren und mit demselben Zugang anmelden. Dein Held ist sofort wieder da."),
  ("Zu viel Bewegung?", "Animationen lassen sich unter „Held“ bei den Einstellungen abschalten."),
 ]),
]

def main(symbole):
    ids = [k[0] for k in K]; assert len(ids) == len(set(ids))
    for k in K: assert not k[4] or (wurzel / f"bilder/{k[4]}.jpg").exists(), k[4]
    (wurzel / "app/src/main/assets/handbuch.js").write_text("const HANDBUCH=" + json.dumps([dict(id=a, titel=b, icon=c, reiter=d, feudel=f, teile=g) for a, b, c, d, _, f, g in K], ensure_ascii=False, separators=(",", ":")) + ";\n")
    e = html.escape
    md = ["# Das Heldenhaus-Handbuch", "", "Alles, was ihr wissen müsst, erklärt mit Hilfe von Opa Feudel, dem ältesten Wischlappen im Haus. Dasselbe Handbuch steckt auch in der App, hinter dem Fragezeichen oben rechts.", "", "Wie ihr Heldenhaus installiert, steht in der [Projektbeschreibung](README.md#installieren).", "", "## Inhalt", ""]
    md += [f"{n}. [{b}](#{a})" for n, (a, b, *_) in enumerate(K, 1)]
    for a, b, _, _, foto, f, g in K:
        md += ["", f'<a id="{a}"></a>', "", f"## {b}", "", f"> „{f}“" if "„" not in f else f"> {f}", ""]
        if foto: md += [f'<img src="{RAW}{foto}.jpg" width="250" alt="{b}">', ""]
        md += [f"- **{x}{'' if x[-1] in '?!“' else ':'}** {y}" for x, y in g] + ["", "[Zurück zum Inhalt](#inhalt)"]
    (wurzel / "HANDBUCH.md").write_text("\n".join(md) + "\n")
    svg = lambda n, z: f'<svg aria-hidden="true" width="{z}" height="{z}" viewBox="0 0 512 512">{symbole[n]}</svg>'
    kap = "".join(f'<section id="{a}"><div class="kopf">{svg(c, 54)}<h2>{e(b)}</h2></div><blockquote>{svg("towel", 40)}<p>{e(f)}</p></blockquote><div class="{"mit" if foto else ""}">' + (f'<img src="{RAW}{foto}.jpg" width="590" height="1277" loading="lazy" alt="{e(b)} in der App">' if foto else "") + "<dl>" + "".join(f"<div><dt>{e(x)}</dt><dd>{e(y)}</dd></div>" for x, y in g) + "</dl></div></section>" for a, b, c, _, foto, f, g in K)
    nav = "".join(f'<a href="#{a}">{svg(c, 30)}<span>{e(b)}</span></a>' for a, b, c, *_ in K)
    vor = (wurzel / "tools/webseite.html").read_text()
    seite = vor.replace("{{NAV}}", nav).replace("{{KAPITEL}}", kap).replace("{{DRACHE}}", symbole["spiked-dragon-head"].replace("currentColor", "url(#g)")).replace("{{RAW}}", RAW)
    d = wurzel / "docs"; (d / "fonts").mkdir(parents=True, exist_ok=True); (d / "index.html").write_text(seite); (d / ".nojekyll").write_text("")
    for s in ("cinzel-latin-700", "spectral-latin-400", "spectral-latin-600"): shutil.copy(wurzel / f"app/src/main/assets/fonts/{s}.woff2", d / "fonts")
