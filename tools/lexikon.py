"""Alle Texte und Werte von Etappe 2 bis 5. Erzeugt custom_components/heldenhaus/lexikon.json."""
import json, pathlib
import bau
import feudel

# Schlüssel | Name | Bild | Stichwörter für das Fachgebiet | Kraft | Was sie tut | Spruch
KLASSEN = [
 dict(id="krieger", name="Krieger", icon="crossed-swords", gebiet="Müll, Keller, Garage, Draußen", woerter=["müll","tonne","keller","garage","draußen","holz","asche","altglas","getränke","schwer","schrott"],
  kraft="Wuchtschlag", wirkung="Dein nächster Treffer gegen den Boss zählt doppelt.", text="Trägt alles in einem Rutsch rein. Auch wenn die Tüten reißen."),
 dict(id="magier", name="Magier", icon="wizard-staff", gebiet="Wäsche, Technik, Papierkram", woerter=["wäsche","technik","filter","büro","schreibtisch","schlafzimmer","matratze","batterie","papier","post","trommel","trockner","computer","steuer"],
  kraft="Zeitzauber", wirkung="Verschiebt eine offene Quest auf morgen, ganz ohne schlechtes Gewissen.", text="Weiß, was die Symbole im Pulli bedeuten. Sagt es aber keinem."),
 dict(id="waldlaeufer", name="Waldläufer", icon="bow-arrow", gebiet="Pflanzen, Garten, Einkauf, Auto", woerter=["pflanze","garten","einkauf","rasen","laub","auto","gieß","blume","hecke","haustier"],
  kraft="Spürnase", wirkung="Deine nächste Quest bringt sicher eine Beutekarte.", text="Findet im Supermarkt alles. Außer den Ausgang ohne Schokolade."),
 dict(id="alchemist", name="Alchemist", icon="potion-ball", gebiet="Bad, Küche putzen, Böden", woerter=["bad","putzen","wischen","reinigen","dusche","toilette","herd","backofen","kühlschrank","spül","fenster"],
  kraft="Goldtrank", wirkung="Bis Mitternacht bringt dir jede Quest doppeltes Gold.", text="Mischt Essig und Zitrone und nennt es Magie."),
 dict(id="barde", name="Barde", icon="lyre", gebiet="Aufräumen, Kochen, Kinderzimmer", woerter=["wohnen","flur","schuhe","aufräum","kochen","spielzeug","kinder","betten","sortier","staub","vorlesen"],
  kraft="Anfeuern", wirkung="Bis Mitternacht bekommen alle Helden 25 % mehr Punkte.", text="Räumt nicht schneller auf, aber mit deutlich mehr Gesang."),
]
MEISTER = [
 ("krieger","tonnenmarschall","Tonnenmarschall","trophy","bonus","Dein Fachgebiet bringt 40 statt 25 % mehr.","Die Tonnen stehen stramm, wenn er vorbeigeht."),
 ("krieger","kellerfuerst","Kellerfürst","warhammer","schaden","Deine Bosstreffer machen immer 50 % mehr Schaden.","Kennt jede Spinne beim Vornamen."),
 ("magier","sockenseher","Sockenseher","crystal-ball","bonus","Dein Fachgebiet bringt 40 statt 25 % mehr.","Sieht in der Kugel, wo die zweite Socke ist. Es ist kompliziert."),
 ("magier","zeitweber","Zeitweber","time-trap","kraft","Du darfst jede Kraft zweimal pro Woche einsetzen.","War gestern schon fertig. Behauptet er."),
 ("waldlaeufer","gartengeist","Gartengeist","vine-flower","bonus","Dein Fachgebiet bringt 40 statt 25 % mehr.","Der Rasen wächst aus Respekt gerade."),
 ("waldlaeufer","schatzsucher","Schatzsucher","open-treasure-chest","beute","Du findest deutlich öfter Beute.","Findet sogar in der Krimskramsschublade etwas Brauchbares."),
 ("alchemist","seifensieder","Großer Seifensieder","soap-experiment","bonus","Dein Fachgebiet bringt 40 statt 25 % mehr.","Kalk flieht, wenn er nur die Flasche schüttelt."),
 ("alchemist","goldmacher","Goldmacher","gem-pendant","gold","Jede Quest bringt 3 Gold extra.","Macht aus Pfandflaschen ein Vermögen. Fast."),
 ("barde","hofbarde","Hofbarde","musical-notes","bonus","Dein Fachgebiet bringt 40 statt 25 % mehr.","Reimt Staubsaugen auf nichts. Singt trotzdem."),
 ("barde","taktgeber","Taktgeber","megaphone","kraft","Du darfst jede Kraft zweimal pro Woche einsetzen.","Klatscht auf eins und drei. Und die anderen putzen."),
]
W, B, K, O, D, T, G = "Wäsche", "Bad", "Küche", "Wohnen", "Draußen", "Technik und Pflanzen", "Organisation"
# g = gewöhnlich, s = selten, l = legendär. Wirkung: gold/xp mit Bereich, boss (Schaden), beute (Fundchance)
KARTEN = [
 # 36 gewöhnliche
 ("g","socken","Socken des Verschollenen","socks","gold",W,2,"Eine links, eine unbekannt verzogen."),
 ("g","klammer","Klammer der Standhaften","clothespin","xp",W,5,"Hält seit 1987. Der Rest der Leine nicht."),
 ("g","buegel","Bügel der Unordnung","hanger","gold",W,2,"Hängt sich immer mit allen anderen ein."),
 ("g","knopf","Nadel im Heuhaufen","sewing-needle","xp",W,5,"Gefunden. Mit dem Fuß."),
 ("g","shirt","Hemd ohne Eigenschaften","t-shirt","gold",W,2,"Knitterfrei, sagt das Etikett. Das Etikett lügt."),
 ("g","seife","Letztes Stück Seife","soap","gold",B,2,"Zu klein zum Benutzen, zu groß zum Wegwerfen."),
 ("g","ente","Ente der Tiefe","plastic-duck","xp",B,5,"Sie hat Dinge gesehen. In der Badewanne."),
 ("g","puempel","Pümpel der Gerechtigkeit","plunger","boss","*",2,"Für Fälle, über die man nicht spricht."),
 ("g","handtuch","Handtuch des Reisenden","towel","gold",B,2,"Wer weiß, wo sein Handtuch ist, hat schon halb gewonnen."),
 ("g","zahnbuerste","Zahnbürste für Fugen","toothbrush","xp",B,5,"Früher war sie mal für etwas anderes."),
 ("g","loeffel","Der eine gute Löffel","spoon","gold",K,2,"Es gibt zwölf. Alle wollen diesen."),
 ("g","tasse","Tasse mit Sprung","coffee-mug","xp",K,5,"Wird nie weggeworfen. Hat Gefühle."),
 ("g","schneebesen","Schneebesen des Chaos","whisk","gold",K,2,"Blockiert zuverlässig jede Schublade."),
 ("g","kaese","Käse der Vorzeit","cheese-wedge","boss","*",2,"Als Waffe zugelassen in drei Ländern."),
 ("g","brot","Brot von gestern","sliced-bread","xp",K,5,"Hart, aber herzlich."),
 ("g","salz","Prise Selbstvertrauen","salt-shaker","gold",K,2,"Da fehlt noch was. Da fehlt immer noch was."),
 ("g","kissen","Kissen der Entschlossenheit","pillow","xp",O,5,"Kurz hinsetzen. Nur kurz."),
 ("g","decke","Decke der Unsichtbarkeit","blanket","gold",O,2,"Wer drunterliegt, wird nicht gefragt."),
 ("g","kerze","Kerze der guten Absicht","candle-light","xp",O,5,"Riecht nach Vanille und nach Ausreden."),
 ("g","fernbedienung","Hut der Zerstreuung","party-hat","gold",O,2,"Wo war ich? Ach ja."),
 ("g","feder","Feder des Staubwedels","feather","xp",O,5,"Verteilt Staub gerecht im ganzen Raum."),
 ("g","buch","Buch, das alle lesen wollten","book-cover","gold",G,2,"Seite 12. Seit drei Jahren."),
 ("g","kuli","Kuli, der noch schreibt","scroll-quill","xp",G,5,"Einer von vierzig. Hüte ihn."),
 ("g","tuete","Tüte voller Tüten","shopping-bag","gold",G,2,"Niemand hat sie je geleert."),
 ("g","rucksack","Rucksack mit Krümeln","knapsack","xp",G,5,"Unten drin: eine Rosine. Oder war es mal eine Traube?"),
 ("g","stiefel","Stiefel der Pfützen","rubber-boot","gold",D,2,"Innen genauso nass wie außen."),
 ("g","harke","Harke des Schicksals","rake","boss","*",2,"Liegt immer genau da, wo du hintrittst."),
 ("g","schubkarre","Karre der Übertreibung","wheelbarrow","xp",D,5,"Einmal fahren reicht. Sagte er vor der dritten Fahrt."),
 ("g","kanne","Kanne der Hoffnung","watering-can","gold",T,2,"Die Palme erinnert sich noch an letztes Mal."),
 ("g","schraubenzieher","Der falsche Schraubendreher","screwdriver","xp",T,5,"Passt nie. Kommt immer mit."),
 ("g","birne","Birne der Erkenntnis","light-bulb","gold",T,2,"Falsche Fassung. Natürlich."),
 ("g","stecker","Kabel ohne Gerät","plug","xp",T,5,"Wird aufgehoben. Man weiß ja nie."),
 ("g","fruehlingsbiene","Biene im Dienst","bee","xp",T,5,"Sie arbeitet mehr als wir alle.","fruehling"),
 ("g","sonnenblume","Blume mit Meinung","sunflower","gold",D,2,"Dreht sich weg, wenn du Unkraut stehen lässt.","garten"),
 ("g","eichel","Eichel des Vergessens","acorn","gold",D,2,"Ein Eichhörnchen sucht sie noch.","laub"),
 ("g","schneeflocke","Flocke der Gemütlichkeit","snowflake-1","xp",O,5,"Einzigartig. So wie deine Ausreden im Winter.","weihnacht"),
 # 18 seltene
 ("s","handschuhe","Handschuhe der Furchtlosigkeit","gauntlet","xp",B,10,"Damit greifst du überall rein. Überall."),
 ("s","besen","Besen mit eigenem Willen","magic-broom","xp",O,10,"Fegt nur, wenn keiner hinsieht."),
 ("s","leine","Leine der Unendlichkeit","clothesline","xp",W,10,"Egal wie lang: Ein T-Shirt passt nie drauf."),
 ("s","topf","Topf der tausend Suppen","cooking-pot","xp",K,10,"Der Boden ist angebrannt. Das ist das Aroma."),
 ("s","haube","Haube des Küchengenerals","chef-toque","gold",K,4,"Verleiht Autorität. Aber kein Talent."),
 ("s","ring","Ring aus dem Abfluss","ring","gold",B,4,"Er war die ganze Zeit da unten."),
 ("s","hausschuhe","Schlappen der Stille","slippers","gold",O,4,"Lautlos am schlafenden Kind vorbei. Meistens."),
 ("s","schild","Schild gegen Widerrede","checked-shield","boss","*",5,"„Gleich“ prallt daran einfach ab."),
 ("s","hammer","Hammer der guten Idee","warhammer","boss","*",5,"Nicht jedes Problem ist ein Nagel. Dieses schon."),
 ("s","laterne","Laterne des Kellergangs","lantern","beute","*",8,"Leuchtet auch in die hintere Ecke. Leider."),
 ("s","brille","Brille des Durchblicks","spectacles","beute","*",8,"Lag die ganze Zeit auf deinem Kopf."),
 ("s","wecker","Wecker ohne Gnade","alarm-clock","xp",G,10,"Die Schlummertaste ist nur aufgemalt."),
 ("s","messer","Messer für alle Fälle","swiss-army-knife","xp",T,10,"Siebzehn Werkzeuge. Du nutzt den Flaschenöffner."),
 ("s","schluessel","Schlüssel zu Irgendwas","key","gold",G,4,"Er passt. Nur wo?"),
 ("s","tulpe","Krönchen aus Gänseblümchen","daisy","xp",T,10,"Verwelkt nie, solange du gießt.","fruehling"),
 ("s","schere","Schere des Heckenmeisters","gardening-shears","xp",D,10,"Kurz bleibt die Hecke. Ungefähr einen Nachmittag.","garten"),
 ("s","ahorn","Blatt des Herbstkönigs","maple-leaf","xp",D,10,"Eins von neun Millionen. Alle in eurer Einfahrt.","laub"),
 ("s","geschenk","Geschenk ohne Zettel","present","gold",O,4,"Von wem? Für wen? Schnell zumachen.","weihnacht"),
 # 6 legendäre, ausspielbar: alle 30 Tage
 ("l","krone","Krone des Hausfriedens","crown","tag_xp","*",2,"Einen Tag lang bekommen alle doppelte Punkte. Und keiner streitet."),
 ("l","goldwisch","Der Goldene Wischmopp","rainbow-star","tag_gold","*",2,"Einen Tag lang bekommen alle doppeltes Gold. Glänzt vor Stolz."),
 ("l","donnerfaust","Faust des Frühjahrsputzes","glowing-hands","bosshieb","*",60,"Zieht dem Boss auf einen Schlag 60 Lebenspunkte ab."),
 ("l","sanduhr","Sanduhr der Schwiegermutter","hourglass","kraefte","*",0,"Alle Kräfte sind sofort wieder bereit. Sie kommt um drei."),
 ("l","truhe","Truhe unterm Bett","locked-chest","karten","*",2,"Schenkt jedem Helden sofort eine Karte. Und eine Socke von 2011."),
 ("l","sofa","Sofa der Götter","sofa","frei","*",3,"Schiebt drei offene Quests auf morgen. Das Sofa hat entschieden."),
]
BOSSE = [
 dict(id="staubdrache", name="Der Staubdrache", icon="spiked-dragon-head", wo="Keller aufräumen", saison=None,
  intro="Er war mal ein kleines Flöckchen unter dem Regal. Dann sagte jemand: „Das machen wir nächstes Wochenende.“ Das war 14 Wochenenden her. Heute hat er Schuppen aus Flusen und atmet Luft, die schon einmal geatmet wurde.",
  worte=["Der Drache gähnt. Aus seinem Rachen fällt ein einzelner Skischuh.","Er hustet jetzt. Zum ersten Mal seit Jahren sieht man wieder den Kellerboden.","„Wir können doch über alles reden“, röchelt er und versteckt sich hinter einer Luftmatratze.","Nur noch ein Häufchen mit Augen. Es zittert, sobald du den Sauger ansiehst."],
  ende="Der Staubdrache zerfiel zu Staub. Also genau genommen zu dem, was er vorher war. Bitte noch einmal saugen.",
  schritte=["Kellerboden freiräumen","Alte Kartons plattmachen","Ein Regal ausmisten","Keller durchsaugen","Den Rest wegbringen"]),
 dict(id="kalkulus", name="Sir Kalkulus", icon="visored-helm", wo="Bad und Dusche entkalken", saison=None,
  intro="Ritter der weißen Kruste, Herr über Duschkopf und Armatur. Er behauptet, er gehöre zur Duschwand und stehe unter Denkmalschutz. Das zuständige Amt hat ihm dreimal geschrieben. Er konnte die Briefe nicht lesen, weil die Scheibe beschlagen war.",
  worte=["„Ein wenig Essig?“, lacht er. „Ich gurgle damit.“","Aus seiner Rüstung rieselt es. Der Duschkopf spritzt plötzlich wieder geradeaus.","Er bietet Ratenzahlung an. In Kalk.","„Das ist Patina!“, schreit er. Niemand glaubt ihm."],
  ende="Sir Kalkulus kündigte fristlos und zog beim Nachbarn ein. Der hat keinen Abzieher.",
  schritte=["Duschkopf entkalken","Duschwand putzen","Armaturen polieren","Fugen schrubben","Abfluss befreien"]),
 dict(id="sockenhydra", name="Die Sockenhydra", icon="hydra", wo="Der große Wäscheberg", saison=None,
  intro="Sie haust ganz hinten in der Trommel. Für jedes Paar, das ihr zusammenlegt, wachsen ihr zwei einzelne Socken nach. Forscher vermuten, dass alle fehlenden Socken der Welt in ihr wohnen. Sie nennt es Familie.",
  worte=["Ein Kopf fällt. Es war nur ein Kniestrumpf.","Sie zischt in acht Farben und zwei Größen.","„Wir trocknen aber nicht auf der Heizung!“, faucht der mittlere Kopf.","Übrig ist eine einzige graue Socke. Sie guckt sehr einsam."],
  ende="Die Hydra ist besiegt und liegt gefaltet im Schrank. Eine Socke fehlt. Natürlich fehlt eine.",
  schritte=["Alle Wäsche einsammeln","Einzelne Socken verkuppeln","Den Stuhl mit der Wäsche leeren","Einen Schrank ausmisten","Aussortiertes weggeben"]),
 dict(id="fettfleck", name="Baron von Fettfleck", icon="pizza-slice", wo="Küche gründlich", saison=None,
  intro="Er residiert auf der zweiten Schiene von unten und hält alte Käsereste für Stuck. Seine Familie wohnt seit der ersten Tiefkühlpizza hier. Wer den Ofen auf 200 Grad stellt, riecht seine Memoiren.",
  worte=["Der Baron lässt ausrichten, er sei nicht zu sprechen. Er sei am Kleben.","Unter der Kruste erscheint etwas. Ist das … Metall?","Er bietet euch einen Titel an: Graf von und zu Krümel.","„Dann eben in die Dunstabzugshaube!“, ruft er und rutscht ab."],
  ende="Der Baron wurde mit warmem Wasser und wenig Mitleid entfernt. Seine letzten Worte waren: „Umluft wäre besser gewesen.“",
  schritte=["Backblech einweichen und schrubben","Backofen innen putzen","Dunstabzugsfilter reinigen","Mikrowelle auswischen","Gewürze und Vorräte ausmisten"]),
 dict(id="muellionaer", name="Der Müllionär", icon="mimic-chest", wo="Garage aufräumen", saison=None,
  intro="Er wirft nie etwas weg, denn „das kann man noch mal brauchen“. Er besitzt elf Kabel für Geräte, die keiner mehr kennt, und drei Eimer Farbe in fast demselben Weiß. Sein Vermögen ist unermesslich und liegt euch im Weg.",
  worte=["Er zählt seine Schrauben. Es sind viele. Keine passt zusammen.","„Das ist noch gut!“, kreischt er und umarmt einen Gartenstuhl mit drei Beinen.","Er weint um ein Netzteil. Es war ein gutes Netzteil.","Jetzt sitzt er auf seinem letzten Karton. Darin: Kartons."],
  ende="Der Müllionär ist pleite und erleichtert. Beim Sieg ließ er einen Karton voller Kartons fallen.",
  schritte=["Weg zum Regal freiräumen","Kabel und Kleinkram sortieren","Alte Farben und Reste aussortieren","Werkzeug aufhängen","Eine Fuhre zum Wertstoffhof"]),
 dict(id="filterhexe", name="Die Filterhexe", icon="witch-face", wo="Technik und Filter pflegen", saison=None,
  intro="Sie atmet seit Monaten, was ihr ausatmet. Sie hat Fragen zum Knoblauch. Ihre Zaubertränke braut sie aus Flusen, Pollen und allem, was „noch bis nächsten Monat reicht“.",
  worte=["Sie murmelt einen Fluch. Es klingt wie „Wartungsintervall“.","Ein Schwall grauer Luft. Dann ein Schwall sauberer. Sie hasst das.","„Der ist doch erst zwei Jahre drin!“, keift sie.","Sie klammert sich an die letzte Fluse und zählt rückwärts."],
  ende="Die Filterhexe wurde an die frische Luft gesetzt. Sie verträgt sie nicht. Ihr atmet seitdem merklich edler.",
  schritte=["Lüftungsfilter reinigen","Flusensieb und Fach am Trockner säubern","Sieb der Spülmaschine reinigen","Sieb der Waschmaschine leeren","Rauchmelder prüfen"]),
 dict(id="laubhart", name="Lord Laubhart", icon="tree-face", wo="Laub und Garten winterfest", saison="laub",
  intro="Jedes Jahr besiegt, jedes Jahr wieder da. Er bringt immer Blätter mit, nie Kuchen. Sein treuester Verbündeter ist der Wind, und der arbeitet auch sonntags.",
  worte=["Ihr harkt. Er lacht. Hinter euch rieselt es.","Ein Haufen steht! Der Wind kommt zu Besuch.","Er wirft mit Kastanien. Das ist unter seiner Würde, und er weiß es.","Ein letztes Blatt hängt noch oben. Es winkt."],
  ende="Lord Laubhart wurde in Säcke gefüllt. Er schwor Rache. Er schwor das auch letztes Jahr.",
  schritte=["Laub auf dem Rasen harken","Einfahrt und Wege freifegen","Dachrinne oder Gullys freimachen","Gartenmöbel einräumen","Laubsäcke wegbringen"]),
 dict(id="nadelgeist", name="Der Nadelgeist", icon="pine-tree", wo="Weihnachten abbauen", saison="weihnacht",
  intro="Er duftet, er glitzert, er rieselt. Offiziell zieht er im Januar aus. Bis dahin steht er im Wohnzimmer, trägt Kugeln und tut so, als wäre er Deko.",
  worte=["Ihr nehmt die erste Kugel ab. Er seufzt. Es riecht nach Harz.","Die Lichterkette wehrt sich. Sie hat sich mit sich selbst verknotet.","Er rieselt aus Protest. In den Teppich. Mit Absicht.","Nur noch Stamm und schlechte Laune."],
  ende="Der Nadelgeist wurde vor die Tür gesetzt. Seine letzten Nadeln findet ihr im Juli. Barfuß.",
  schritte=["Kugeln und Schmuck einpacken","Lichterketten entwirren","Weihnachtsdeko verstauen","Baum rausbringen","Nadeln saugen"]),
 dict(id="pollenkoenigin", name="Die Pollenkönigin", icon="flower-emblem", wo="Frühjahrsputz", saison="fruehling",
  intro="Mit dem ersten warmen Tag kommt sie durchs gekippte Fenster und legt eine gelbe Schicht auf alles, was ihr liebt. Ihre Untertanen heißen Birke, Hasel und Hatschi.",
  worte=["Sie niest. Alles ist wieder gelb.","Durch eine saubere Scheibe fällt Licht. Sie blinzelt beleidigt.","„Das ist Natur!“, ruft sie vom Fensterbrett.","Ein letztes Wölkchen schwebt zur Tür. Gesundheit."],
  ende="Die Pollenkönigin wurde hinausgelüftet. Auf dem Auto hinterließ sie eine Unterschrift.",
  schritte=["Fenster im Erdgeschoss putzen","Fenster im Obergeschoss putzen","Fensterbänke auswischen","Gardinen oder Rollos säubern","Terrasse oder Balkon fegen"]),
 dict(id="giersch", name="Graf Giersch", icon="thorny-vine", wo="Garten auf Vordermann", saison="garten",
  intro="Er wuchs schon hier, als das Haus noch ein Bauantrag war. Wer ihn ausreißt, bekommt ihn doppelt zurück. Man kann ihn essen, sagt das Internet. Das Internet musste es ja auch nicht jäten.",
  worte=["Ein Stück Wurzel bleibt im Boden. Es kichert.","Er schickt Löwenzahn vor. Der arme Kerl.","„Ich war zuerst da!“, raschelt es aus dem Beet.","Nur ein Blättchen noch. Es sieht unschuldig aus. Fall nicht darauf rein."],
  ende="Graf Giersch ist bezwungen. Bis Donnerstag.",
  schritte=["Ein Beet jäten","Hecke oder Büsche schneiden","Rasenkanten stechen","Terrassenfugen säubern","Grünschnitt wegbringen"]),
 dict(id="schnarchula", name="Graf Schnarchula", icon="vampire-dracula", wo="Schlafzimmer auf Vordermann", saison=None,
  intro="Er schläft am Tag unter dem Bett und nachts darauf. Vor Knoblauch fürchtet er sich nicht, vor frischer Bettwäsche umso mehr. Sein Umhang ist ein Spannbettlaken, und er hat es noch nie ordentlich zusammengelegt.",
  worte=["Er schnarcht so laut, dass die Nachttischlampe flackert.","Ihr habt das Fenster geöffnet! Er zischt und zieht sich die Decke über den Kopf.","„Nur noch fünf Minuten“, murmelt er. Das sagt er seit 1897.","Unter dem Bett ist gesaugt. Er weiß nicht mehr, wohin mit seinen Pantoffeln."],
  ende="Graf Schnarchula zerfiel beim Duft frischer Bettwäsche zu Schäfchen. Zählt sie bitte nicht, sonst schlaft ihr ein.",
  schritte=["Betten frisch beziehen","Matratzen absaugen und wenden","Unter dem Bett saugen","Nachttische ausräumen und abwischen","Kleiderschrank aussortieren"]),
 dict(id="kuddelmuddel", name="Käpt’n Kuddelmuddel", icon="pirate-captain", wo="Kinderzimmer aufräumen", saison=None,
  intro="Der Schrecken der sieben Teppiche. Er hat seinen Schatz so gut versteckt, dass er im ganzen Zimmer verteilt liegt. Nachts legt er Bausteine aus und wartet auf nackte Füße.",
  worte=["„Alle Mann an die Bauklötze!“, brüllt er. Es kommt nur ein Plüschhase.","Ein Stück Fußboden taucht auf! Der Ausguck ruft: „Land in Sicht!“","Er wirft mit Puzzleteilen. Eines fehlt danach. Es fehlt immer eines.","Sein Schiff läuft auf Grund. Der Grund ist sauber, und das kennt er nicht."],
  ende="Käpt’n Kuddelmuddel strich die Flagge und räumte sie sogar weg. Er kommt wieder, sobald jemand die Kiste mit den Bausteinen umdreht. Also gleich.",
  schritte=["Alles Spielzeug einsammeln","Bausteine und Puzzles sortieren","Bücher ins Regal räumen","Kuscheltiere waschen","Zu kleine Sachen aussortieren"]),
 dict(id="schlierenstein", name="Fürst von Schlierenstein", icon="mirror-mirror", wo="Wintergarten auf Hochglanz", saison=None,
  intro="Er behauptet, die Scheiben seien nicht schmutzig, sondern handsigniert. Bei Sonnenschein sieht man das ganze Ausmaß seines Werks. Deshalb hasst er schönes Wetter und liebt Vorhänge.",
  worte=["Er haucht an die Scheibe und malt ein Herz hinein. Es ist ihm sehr wichtig.","Ein Sonnenstrahl kommt durch! Der Fürst hält sich ein Kissen vor die Augen.","„Das war ein Original!“, ruft er dem Fensterleder hinterher.","Er klammert sich an den letzten Streifen ganz oben links. Da kommt ja sonst nie einer dran."],
  ende="Der Fürst von Schlierenstein wurde in einem Zug abgezogen, von oben nach unten und ohne abzusetzen. Zwei Vögel sind seitdem höflich um das Haus herumgeflogen.",
  schritte=["Scheiben innen putzen","Scheiben außen putzen","Vorhänge ausschütteln oder waschen","Pflanzen pflegen und Verwelktes entfernen","Boden wischen und Spinnweben entfernen"]),
 dict(id="latschone", name="Don Latschone", icon="fedora", wo="Hausflur und Eingang", saison=None,
  intro="Der Pate der Schuhe. Wer durch die Tür will, muss an seiner Familie vorbei, und die ist groß und steht immer im Weg. Er macht euch ein Angebot, das ihr nicht abstellen könnt.",
  worte=["„Du kommst in mein Haus“, flüstert er, „und ziehst nicht einmal die Schuhe aus?“","Die ersten Gummistiefel sind übergelaufen. Sie haben gesungen.","Er lässt einen einzelnen Hausschuh auf eurem Kopfkissen zurück. Das ist eine Warnung.","Die Familie steht sauber im Regal. Der Don küsst dir gerührt den Schnürsenkel."],
  ende="Don Latschone hat das Geschäft aufgegeben und züchtet jetzt Filzpantoffeln auf dem Land. Das Land ist die Fußmatte.",
  schritte=["Schuhe sortieren und wegräumen","Garderobe ausmisten","Fußmatte ausklopfen","Haustür innen und außen abwischen","Flur saugen und wischen"]),
 dict(id="stapelius", name="Professor Stapelius", icon="spectacles", wo="Büro und Ankleidezimmer", saison=None,
  intro="Links stapelt er Papier, rechts Kleidung, die nicht schmutzig, aber auch nicht sauber ist. Er nennt beides ein System. Den Doktortitel hat er in angewandter Schwerkraft gemacht.",
  worte=["„Bitte nichts anfassen, das ist alles sortiert!“ Der Stapel schwankt.","Unter den Rechnungen kommt ein Schreibtisch zum Vorschein. Eiche, sagt der Professor überrascht.","Er verteidigt eine Jeans mit einem Vortrag. Er dauert vierzig Minuten und hat Folien.","Es bleibt ein letzter Zettel. Darauf steht: „Dringend! Gleich erledigen!“ Er ist von 2014."],
  ende="Professor Stapelius wurde gelocht, abgeheftet und unter S einsortiert. Er findet das System bestechend.",
  schritte=["Schreibtisch freiräumen","Papiere abheften oder wegwerfen","Kabel ordnen","Getragene Kleidung wegräumen","Kleidung aussortieren"]),
 dict(id="abflussnixe", name="Die Abflussnixe", icon="mermaid", wo="Das große Bad", saison=None,
  intro="Sie wohnt in der Badewanne und kämmt sich den ganzen Tag. Alles, was dabei ausfällt, vertraut sie dem Abfluss an. Der Abfluss hat inzwischen eine Frisur.",
  worte=["Sie singt so schön, dass ihr fast vergesst, warum ihr hier seid. Es ging um Haare.","Der Abfluss gurgelt! Zum ersten Mal seit Monaten klingt es nach Wasser.","Sie wirft mit Quietscheenten. Eine quietscht beleidigt.","Das Wasser läuft ab, und sie sitzt auf dem Trockenen. „Das ist jetzt unangenehm“, sagt sie."],
  ende="Die Abflussnixe verschwand mit einem letzten Gluckern. Aus dem Rohr hört man manchmal noch ein Lied. Es handelt von Pflegespülung.",
  schritte=["Badewanne schrubben","Abfluss von Haaren befreien","Waschbecken und Spiegel putzen","Toilette rundherum putzen","Badschrank ausmisten"]),
]
SAISON = [
 dict(id="fruehling", name="Frühjahrsputz", icon="flower-emblem", von="03-01", bis="04-30", text="Die Fenster zeigen jetzt, was der Winter mit ihnen gemacht hat."),
 dict(id="garten", name="Gartensaison", icon="sunflower", von="05-01", bis="08-31", text="Alles wächst. Vor allem das, was nicht soll."),
 dict(id="laub", name="Laubzeit", icon="maple-leaf", von="09-15", bis="11-30", text="Die Bäume lassen los. Ihr dürft auffangen."),
 dict(id="weihnacht", name="Weihnachtszeit", icon="pine-tree", von="12-01", bis="01-31", text="Es glitzert, es duftet und es nadelt."),
]
MISSIONEN = [
 dict(id="doppelschlag", name="Doppelschlag", icon="crossed-swords", text="Sucht zwei offene Quests aus. Erledigt heute jeder von euch eine davon, gibt es für alle 25 Punkte extra.", spruch="Einer saugt, einer wischt. Und keiner tritt rein."),
 dict(id="blitz", name="Blitzaktion", icon="stopwatch", text="20 Minuten auf Zeit, und ihr seht live, was der andere schafft. Jede Quest bringt am Ende allen 5 Punkte extra.", spruch="Auf die Lappen, fertig, los!"),
 dict(id="raubzug", name="Raubzug", icon="open-treasure-chest", text="Schafft zusammen 15 Quests bis Sonntagabend. Dann öffnet sich eine Truhe: 40 Gold und eine Karte für jeden.", spruch="Geplündert wird nur der Wäschekorb."),
 dict(id="kombo", name="Bosskampf", icon="spiked-dragon-head", text="Trefft ihr den Boss am selben Tag alle, gibt es einen Kombo-Treffer mit 15 Schaden. Das läuft von selbst mit, sobald ihr einen Boss herausgefordert habt.", spruch="Zu zweit putzt es sich gemeiner."),
 dict(id="rettung", name="Rettung", icon="life-buoy", text="Schaffst du eine Quest nicht, ruf über die Quest um Hilfe. Rettet dich jemand, bekommt der Retter alle Punkte und du die Hälfte dazu.", spruch="Ein Held bittet um Hilfe. Ein Trottel wartet bis Sonntag."),
]
BEGLEITER = [
 dict(id="wischbert", name="Wischbert", art="Waschbär", icon="raccoon-head", saetze=["Er hat schon mal vorgewaschen. Deinen Keks.","Wischbert wühlt im Biomüll. Er nennt es Inventur.","Er trägt jetzt eine Schürze. Niemand weiß, woher."]),
 dict(id="sockrates", name="Sockrates", art="Eule", icon="owl", saetze=["„Ich weiß, dass ich nichts weiß. Aber die Socke liegt hinterm Trockner.“","Er stellt nur Fragen. Zum Beispiel: Wer hat das hier stehen lassen?","„Ein ungeputztes Leben ist nicht lebenswert.“ Er putzt trotzdem nicht."]),
 dict(id="kruemel", name="Krümel", art="Minidrache", icon="wyvern", saetze=["Er frisst Krümel und hinterlässt Asche. Unterm Strich unentschieden.","Er wärmt deine Füße. Nicht absichtlich.","Er faucht den Staubsauger an. Der Staubsauger faucht zurück."]),
 dict(id="turbo", name="Turbo", art="Schnecke", icon="snail", saetze=["Turbo ist unterwegs. Seit Dienstag.","Er hinterlässt eine saubere Spur. Also eine Spur.","„Eile mit Weile“, sagt Turbo. Das dauert vier Minuten."]),
 dict(id="stachel", name="Frau Stachel", art="Igel", icon="hedgehog", saetze=["Sie sammelt Laub auf dem Rücken. Ungefragt.","Man kann sie nicht streicheln, aber respektieren.","Frau Stachel hält Winterschlaf. Nur ganz kurz. Bis März."]),
]
STUFEN_BEGLEITER = [(0,"Neugierig","1 Gold extra pro Quest"),(30,"Zutraulich","dazu findest du öfter Beute"),(100,"Unzertrennlich","dazu 5 % mehr Punkte")]
# id | Name | Bild | wofür | Zähler | Ziel
ABZEICHEN = [
 ("erste","Aller Anfang ist Schmutz","laurels","Erste Quest erledigt","quests",1),
 ("fuenfzig","Wiederholungstäter","medal","50 Quests erledigt","quests",50),
 ("zweihundert","Hausgeist mit Vertrag","star-medal","200 Quests erledigt","quests",200),
 ("tausend","Mythos der Fußleiste","trophy-cup","1000 Quests erledigt","quests",1000),
 ("herrsocken","Herr der Socken","socks","25 Quests im Bereich Wäsche","bereich:Wäsche",25),
 ("thron","Hüter des Throns","throne-king","25 Quests im Bereich Bad","bereich:Bad",25),
 ("kueche","Ritter der Krümel","fork-knife-spoon","40 Quests im Bereich Küche","bereich:Küche",40),
 ("tonne","Flüsterer der Tonnen","trash-can","20 Quests im Bereich Draußen","bereich:Draußen",20),
 ("woche","Sieben auf einen Streich","sun","7 Tage in Folge","serie",7),
 ("monat","Dreißig Tage Heldentum","calendar","30 Tage in Folge","serie",30),
 ("fruehauf","Vor dem ersten Hahn","sunrise","5 Quests vor 7 Uhr früh","frueh",5),
 ("nacht","Mitternachtsmopp","moon","5 Quests nach 22 Uhr","spaet",5),
 ("duo","Dreamteam","shaking-hands","20 Quests zusammen erledigt","zusammen",20),
 ("retter","Retter in der Not","life-buoy","5 Rettungen","rettung",5),
 ("kopfgeld","Kopfgeldjäger","two-coins","5 Kopfgelder eingesammelt","kopfgeld",5),
 ("boss1","Drachentöter","spiked-dragon-head","Ersten Boss besiegt","boss",1),
 ("boss5","Schrecken der Schrecken","crossed-swords","5 Bosse besiegt","boss",5),
 ("karten20","Sammler","card-pick","20 verschiedene Karten","karten",20),
 ("karten60","Das ganze Album","card-joker","Alle 60 Karten","karten",60),
 ("einkauf","Stammgast","shopping-bag","5 Einkäufe im Laden","einkauf",5),
]
# id | Name | Bild | Preis | Text | betrifft andere | Titel | gleich im Laden
LADEN = [
 ("ausschlafen","Ausschlafen","person-in-bed",120,"Gilt bis 10 Uhr. Kleinkinder erkennen diesen Gutschein leider nicht an.",1,0,1),
 ("film","Filmwahl ohne Widerrede","film-projector",60,"Seufzen der Gegenseite ist inklusive.",1,0,1),
 ("muellfrei","Müll-Freibrief","trash-can",80,"Einmal Tonne abgeben. Der andere darf nicht fragen, warum.",1,0,1),
 ("zocken","Eine Stunde Ruhe zum Zocken","gamepad",90,"Anklopfen zählt als Bossangriff.",1,0,1),
 ("lieferdienst","Lieferdienst statt Kochen","hot-meal",150,"Heute kocht der Held nur vor Freude.",1,0,1),
 ("titel_puempel","Titel: Hüter des Pümpels","plunger",30,"Völlig nutzlos. Wunderschön.",0,1,1),
 ("bad","Badewanne ohne Besuch","bathtub",70,"Eine Stunde. Die Tür bleibt zu. Auch bei „Mamaaa“ und „Papaaa“.",1,0,0),
 ("massage","Zehn Minuten Nackenmassage","glowing-hands",100,"Wer nach drei Minuten fragt, ob es reicht, fängt von vorn an.",1,0,0),
 ("letztes","Das letzte Stück","cake-slice",40,"Kuchen, Pizza, egal. Es gehört dir. Offiziell.",1,0,0),
 ("musik","Musik im Auto bestimmen","steering-wheel",35,"Auch die peinliche. Gerade die peinliche.",1,0,0),
 ("abend","Freier Abend","night-sky",250,"Raus mit Freunden, der andere hält die Burg.",1,0,0),
 ("ausflug","Ausflug nach Wahl","forest-camp",400,"Du bestimmst das Ziel. Genörgelt wird erst auf der Rückfahrt.",1,0,0),
 ("eis","Eis für alle","ice-cream-cone",50,"Auch im Winter. Vor allem im Winter.",1,0,0),
 ("fruehstueck","Frühstück ans Bett","coffee-cup",130,"Krümel im Bett gelten als Beute.",1,0,0),
 ("nichts","Ein Nachmittag Nichtstun","sofa",200,"Wer fragt, was du gerade machst, bekommt keine Antwort.",1,0,0),
 ("popcorn","Kinoabend zu Hause","popcorn",110,"Mit Popcorn. Und mit Handyverbot.",1,0,0),
 ("wuensch","Wunschessen","chef-toque",90,"Du sagst, was es gibt. „Ist mir egal“ ist nicht erlaubt.",1,0,0),
 ("spiel","Neues Spiel oder Buch","spell-book",500,"Echte Belohnung für echte Legenden.",1,0,0),
 ("recht","Einmal recht haben","diploma",75,"Gültig für genau eine Diskussion. Nicht rückwirkend.",1,0,0),
 ("schoko","Schokolade, nicht teilen","chocolate-bar",25,"Der andere hat nichts gesehen.",0,0,0),
 ("fernbedienung","Einen Abend die Fernbedienung","tv",45,"Macht verpflichtet. Zapp weise.",1,0,0),
 ("joker","Joker: eine Quest abgeben","card-joker",60,"Such dir eine aus. Der andere verneigt sich und macht.",1,0,0),
 ("titel_socke","Titel: Sockenflüsterer","socks",40,"Sie hören dich. Sie antworten nur nicht.",0,1,0),
 ("titel_sofa","Titel: Graf von und zu Sofa","sofa",60,"Mit Wappen. Das Wappen ist ein Kissen.",0,1,0),
 ("titel_krumm","Titel: Bezwinger des Spannbettlakens","bed",80,"Kaum jemand trägt ihn zu Recht. Du auch nicht.",0,1,0),
 ("titel_restw","Titel: Hoheit der Resteessen","pizza-slice",35,"Regiert drei Dosen und einen halben Auflauf.",0,1,0),
 ("applaus","Eine Minute Applaus","trumpet",20,"Stehend. Beide Hände. Mit Blickkontakt.",1,0,0),
 ("tanz","Der andere tanzt beim Wischen","musical-notes",55,"Musik suchst du aus. Filmen ist verboten. Meistens.",1,0,0),
]

# Boss: Land auf der Karte, Raum, Bereich der Quests, die nach der Befreiung 1 Gold extra bringen
LAND = dict(
 staubdrache=("Staubgruft", "Keller", "Organisation"), kalkulus=("Kalkküste", "Bad", "Bad"), sockenhydra=("Sockensumpf", "Waschküche", "Wäsche"),
 fettfleck=("Fettmark", "Küche", "Küche"), muellionaer=("Rumpelberge", "Garage", "Draußen"), filterhexe=("Hexenkuppe", "Dachboden", "Technik und Pflanzen"),
 laubhart=("Laubinsel", "Garten", "Draußen"), nadelgeist=("Nadelforst", "Wohnzimmer", "Wohnen"), pollenkoenigin=("Pollental", "Fenster", "Wohnen"), schnarchula=("Schnarchgau", "Schlafzimmer", "Schlafzimmer"),
 kuddelmuddel=("Kuddelbucht", "Kinderzimmer", "Kinderzimmer"), schlierenstein=("Schlieren|stein", "Wintergarten", "Wintergarten"),
 latschone=("Stolperpass", "Flur", "Flur"), stapelius=("Hohenstapel", "Büro", "Büro"), abflussnixe=("Wannensee", "Großes Bad", "Bad"),
 giersch=("Gierschwald", "Beete", "Draußen"), unordnung=("Schublade 3", "Ganz hinten", None))

# Räume, nach denen die App fragt. Alles andere hat jedes Haus. „wasch“ ändert nur den Namen auf der Karte.
ZIMMER = [("keller", "Keller", "stone-tower"), ("dach", "Dachboden", "witch-face"), ("garage", "Garage", "city-car"), ("wasch", "Waschküche", "clothesline"),
 ("kind", "Kinderzimmer", "sand-castle"), ("winter", "Wintergarten", "window"), ("garten", "Garten", "oak"),
 ("buero", "Büro oder Ankleide", "desk"), ("bad2", "Zweites Bad", "bathtub")]
BRAUCHT = dict(staubdrache="keller", filterhexe="dach", muellionaer="garage", kuddelmuddel="kind", schlierenstein="winter", laubhart="garten", giersch="garten", stapelius="buero", abflussnixe="bad2")

def main(icons=None):
    k = [dict(id=c[1], name=c[2], icon=c[3], rang={"g":"gewöhnlich","s":"selten","l":"legendär"}[c[0]], art=c[4], bereich=c[5], wert=c[6], text=c[7], saison=c[8] if len(c) > 8 else None) for c in KARTEN]
    z = lambda r: sum(c["rang"] == r for c in k)
    assert (z("gewöhnlich"), z("selten"), z("legendär")) == (36, 18, 6), (z("gewöhnlich"), z("selten"), z("legendär"))
    lex = dict(version=2, **feudel.teile(), **bau.teile(), klassen=KLASSEN, meister=[dict(klasse=a,id=b,name=c,icon=d,art=e,wirkung=f,text=g) for a,b,c,d,e,f,g in MEISTER], karten=k, bosse=[*BOSSE, feudel.ENDBOSS], saison=SAISON,
      missionen=MISSIONEN, begleiter=BEGLEITER, begleiter_stufen=[dict(ab=a,name=n,wirkung=w) for a,n,w in STUFEN_BEGLEITER],
      abzeichen=[dict(id=a,name=b,icon=c,text=d,zaehler=e,ziel=f) for a,b,c,d,e,f in ABZEICHEN],
      laden=[dict(id=a,name=b,icon=c,price=d,text=e,beide=bool(f),titel=bool(g),start=bool(h)) for a,b,c,d,e,f,g,h in LADEN])
    lex["zimmer"] = [dict(id=a, name=b, icon=c) for a, b, c in ZIMMER]
    for b in lex["bosse"]:
        b["bereich"] = LAND[b["id"]][2]
        b["zimmer"] = BRAUCHT.get(b["id"])
        assert all(k in lex["geschichten"] for k in (f"vor:{b['id']}", f"nach:{b['id']}", *(f"mitte:{b['id']}:{n}" for n in (1, 2, 3)))), b["id"]
    assert {b["id"] for b in lex["bauten"]} == {b["id"] for b in lex["bosse"] if not b.get("end")} and {a["id"] for a in lex["angriffe"]} == {"eigen", *(b["id"] for b in lex["bosse"])}
    for teil in ("bauten","angriffe","streiche","geheim","ereignisse","klassen","meister","karten","bosse","saison","missionen","begleiter","abzeichen","laden"):
        ids = [x["id"] for x in lex[teil]]; assert len(ids) == len(set(ids)), teil
    ziel = pathlib.Path(__file__).parent.parent / "custom_components/heldenhaus/lexikon.json"
    ziel.write_text(json.dumps(lex, ensure_ascii=False, indent=1))
    return {x["icon"] for teil in lex.values() if isinstance(teil, list) for x in teil if isinstance(x, dict) and "icon" in x} | {i for a in lex["angriffe"] for i in a["icons"]} | {feudel.ERZAEHLER["icon"], feudel.HAENDLER["icon"]}
