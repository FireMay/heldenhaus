"""Bauplätze auf befreiten Ländern, die verirrten Teelöffel und die Angriffe vernachlässigter Bosse."""

# Boss: (Bauwerk, Bild, [Stufe 1 bis 3 in Worten], Art der Besonderheit, was sie bringt, Knopf oder None)
BAUTEN = dict(
 fettfleck=("Wirtshaus", "tavern-sign", ["Eine Bretterbude mit einem einzigen Krug. Der Krug hat einen Sprung, aber auch Charakter.", "Es gibt jetzt Stühle! Bisher haben alle so getan, als stünden sie gern.", "Ein stolzes Gasthaus mit Balkon. Der Wirt trägt eine Fliege, und diesmal ist sie nicht aus der Suppe."], "runde", "Einmal pro Woche gibt der Wirt einen aus: 15 Gold für jeden.", "Der Wirt gibt einen aus"),
 kalkulus=("Springbrunnen", "water-fountain", ["Es tröpfelt. Der Baumeister nennt es „meditativ“.", "Das Wasser kommt jetzt oben heraus und nicht mehr aus dem Bauplan.", "Ein Brunnen wie im Schlosspark. Tauben sind schon da, Rechnungen auch."], "kraefte", "Einmal pro Woche sind alle eure Kräfte sofort wieder wach.", "Aus dem Brunnen trinken"),
 staubdrache=("Schatzkammer", "open-treasure-chest", ["Ein Loch mit Tür. Die Tür ist sehr sicher, nur die Wand daneben fehlt noch.", "Jetzt mit Wand! Und mit einem Schloss, dessen Schlüssel sogar passt.", "Gold bis unter die Decke. Der Staub darauf ist vermutlich echt antik."], "beute", "Ihr findet immer etwas öfter Beutekarten.", None),
 muellionaer=("Werkstatt", "anvil", ["Eine Werkbank und ein Hammer. Der Hammer ist geliehen, seit 2011.", "Alles hängt an seinem Platz. Der Müllionär kommt manchmal vorbei und weint leise.", "Eine Werkstatt, in der man auf Anhieb den Zehnerschlüssel findet. Pilger reisen an."], "schaden", "Jeder Treffer gegen einen Boss macht 5 Schaden mehr.", None),
 sockenhydra=("Sockenbörse", "socks", ["Ein Klapptisch mit der Aufschrift „Tausche Links gegen Rechts“.", "Es gibt jetzt feste Kurse. Tennissocken fallen, Wollsocken steigen.", "Ein Börsensaal mit Glocke. Um neun wird eröffnet, um zehn wird gebügelt."], "tausch", "Einmal pro Woche tauschst du eine doppelte Karte gegen eine zufällige andere vom selben Rang.", "Karte eintauschen"),
 filterhexe=("Sternwarte", "observatory", ["Ein Fernrohr aus zwei Küchenrollen. Man sieht damit immerhin die Küche.", "Das Dach lässt sich öffnen. Leider auch, wenn es regnet.", "Eine echte Sternwarte. Man sieht den Saturn und, wenn man leicht schwenkt, was die Nachbarn grillen."], "vorschau", "Schon am Donnerstag seht ihr, ob am Wochenende der Händler kommt.", None),
 laubhart=("Baumhaus", "treehouse", ["Drei Bretter und ein Schild: „Erwachsene nur mit Keksen“.", "Es hat jetzt eine Leiter. Bisher musste man springen.", "Zwei Stockwerke, Seilrutsche und Aussicht. Der Igel wohnt im Erdgeschoss zur Miete."], "streiche", "Einmal pro Woche heckt ihr dort etwas aus: eine Streichkarte für jeden.", "Etwas aushecken"),
 nadelgeist=("Kaminzimmer", "fireplace", ["Ein Kamin ohne Schornstein. Man gewöhnt sich an das Husten.", "Mit Schornstein! Und mit einem Sessel, den keiner mehr freiwillig verlässt.", "Es knistert, es duftet, und niemand weiß mehr, wo die Fernbedienung liegt. Niemanden stört es."], "zusammen", "Quests, die ihr zusammen erledigt, bringen jedem 5 Punkte extra.", None),
 pollenkoenigin=("Himmelbett", "bed", ["Ein Feldbett mit Regenschirm. Der Himmel ist da, das Bett kommt noch.", "Vier Pfosten und ein Vorhang. Dahinter schnarcht schon jemand, wir wissen nur nicht, wer.", "Ein Bett für Könige. Wer hier aufwacht, macht freiwillig den Abwasch. Einmal ist das wirklich passiert."], "ausgeschlafen", "Deine erste Quest am Tag bringt 5 Punkte extra.", None),
 giersch=("Kräutergarten", "greenhouse", ["Ein Topf Schnittlauch. Er gibt sich große Mühe.", "Minze, Salbei und Thymian. Die Minze hat schon einen Plan für den Rest.", "Ein Glashaus voller Düfte. Der Giersch darf auch mitmachen, aber nur in Handschellen."], "tee", "Einmal pro Woche kocht ihr Kräutertee: 25 % mehr Punkte für alle bis Mitternacht.", "Tee aufsetzen"),
)

ANGRIFFE = dict(
 staubdrache=("#8f8270", ["dust-cloud"], "Der Staubdrache hat geniest!", "Jetzt liegt überall Staub, und eure Quests liegen darunter.", "Da sind sie ja! Der Drache entschuldigt sich und niest schon wieder."),
 kalkulus=("#c9cfcb", ["drop"], "Sir Kalkulus hat alles verkalkt!", "Durch diese Scheibe hat schon lange keiner mehr gesehen.", "Klare Sicht! Im Bad hört man jemanden mit den Zähnen knirschen. Es klingt nach Kreide."),
 sockenhydra=("#5b5470", ["socks"], "Sockenregen!", "Die Hydra hat ihren gesamten Vorrat über euren Quests ausgeschüttet.", "Alle Socken eingesammelt. Es sind 37. Ja, eine ungerade Zahl. Natürlich."),
 fettfleck=("#a8782a", ["pizza-slice"], "Der Baron hat alles eingefettet!", "Eure Quests sind darunter noch da. Sie glänzen jetzt nur sehr.", "Weg ist das Fett! Der Baron spricht von mutwilliger Zerstörung eines Kunstwerks."),
 muellionaer=("#7d5f40", ["cardboard-box"], "Der Müllionär hat umgeräumt!", "Er wollte nur kurz ein paar Kartons abstellen. Auf euren Quests.", "Alles freigeräumt! In einem der Kartons war übrigens ein kleinerer Karton."),
 filterhexe=("#76707c", ["fog"], "Die Filterhexe hat ausgeatmet!", "Es war sehr viel Luft, und sie war sehr alt.", "Durchgelüftet! Man sieht wieder die Hand vor Augen und leider auch die Quests."),
 laubhart=("#8a5220", ["maple-leaf", "oak-leaf"], "Lord Laubhart gibt eine Zugabe!", "Niemand hat darum gebeten, aber jetzt liegt überall Laub.", "Ordentlich gefegt! Der Lord verbeugt sich. Ein Blatt fällt ihm vom Kopf."),
 nadelgeist=("#2f4d33", ["pine-tree"], "Der Nadelgeist hat sich geschüttelt!", "Er sagt, es sei ein Reflex. Es war Absicht.", "Alle Nadeln sind weg! Bis auf die eine, die ihr heute Abend mit dem Fuß findet."),
 pollenkoenigin=("#c9a52a", ["flower-emblem"], "Die Königin hat Hof gehalten!", "Alles ist gelb. Sie nennt es „eine Aufwertung“.", "Das Gelb ist weg! Ihre Majestät ist verschnupft. Endlich einmal sie."),
 giersch=("#3f5a25", ["thorny-vine"], "Graf Giersch ist über Nacht gewachsen!", "Nur ein kleines Stück. In alle Richtungen.", "Alles gerupft! Irgendwo unter euch beginnt jemand leise von vorn."),
 unordnung=("#4a3b38", ["spider-alt", "socks", "spoon"], "Sie hat die Schublade ausgekippt!", "Irgendwo darunter liegen eure Quests. Und ein Schlüssel, zu dem es keine Tür gibt.", "Alles wieder an seinem Platz! Den Schlüssel hebt ihr sicherheitshalber auf."),
 eigen=("#5a4336", ["splash"], "{b} hat sich gerächt!", "Ihr wart lange nicht da, und jetzt ist hier alles voll davon.", "Sauber! {b} schmollt und plant schon das nächste Mal."),
)

LOEFFEL = {
 "loeffel1": ("Der erste Löffel", ["Ihr habt einen Teelöffel gefunden! Zeigt einmal her. Ja, das ist einer von unseren. Ich erkenne ihn an dem leicht beleidigten Gesicht.", "Früher waren es dreizehn. Dann verschwand einer nach dem anderen, und zurück blieb nur die Kuchengabel, die nichts gesehen haben will. Haltet die Augen offen, Kinder. Wo einer ist, da sind auch die anderen."]),
 "loeffel7": ("Der Löffel packt aus", ["Das ist schon der siebte! Dieser hier hat geredet. Er sagt, sie seien nicht gestohlen worden. Sie seien gegangen.", "Freiwillig! Im Joghurtbecher sei es dunkel gewesen, und im Kindergarten habe man mit ihnen ein Loch zum Mittelpunkt der Erde gegraben. Ich habe ihm ein Glas Wasser gebracht. Er hat darin umgerührt. Alte Gewohnheit."]),
 "loeffel13": ("Alle dreizehn", ["Dreizehn! Es sind wirklich alle da! Sie liegen nebeneinander im Kasten und klimpern vor Freude.", "Wollt ihr wissen, wo sie die ganze Zeit waren? Sie haben eine Weltreise gemacht. Sie waren im Büro, im Handschuhfach und einmal sogar in einer Brotdose bis nach Bielefeld. Sie wollten nur einmal im Leben etwas anderes umrühren als Kaffee.", "Der dreizehnte hat mir übrigens Grüße aus Bielefeld ausgerichtet. Von einer Frotteedame mit Kapuze. Sie hängt dort in einem sehr schönen Badezimmer und denkt manchmal dienstags an mich.", "Entschuldigt mich bitte einen Moment, Kinder. Ich glaube, ich werde gerade ein bisschen feucht."]),
}


def teile():
    return dict(
        bauten=[dict(id=k, name=n, icon=i, stufen=s, art=a, wirkung=w, knopf=b) for k, (n, i, s, a, w, b) in BAUTEN.items()],
        angriffe=[dict(id=k, farbe=f, icons=i, titel=t, text=x, fertig=e) for k, (f, i, t, x, e) in ANGRIFFE.items()],
    )
