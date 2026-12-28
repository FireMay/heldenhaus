"""Opa Feudel erzählt. Dazu Boss-Briefe, Streiche, Händler, Haus-Ereignisse und geheime Abzeichen."""

ERZAEHLER = dict(name="Opa Feudel", icon="towel", text="Uralter Wischlappen, früher Badetuch in einem Fünf-Sterne-Hotel. Hängt über dem Tresen im „Goldenen Wischmopp“.")

# id: (Titel, Absätze)
G = {}
G["prolog1"] = ("Setzt euch", [
 "Setzt euch. Nicht da, da ist es nass.",
 "Ihr kennt mich nicht, das sehe ich an euren Gesichtern. Feudel ist der Name. Opa Feudel. Ich hänge hier über dem Tresen, seit der Wirt noch Haare hatte. Aber das war nicht immer so. Früher, Kinder, früher war ich ein Badetuch. Hotel zur Goldenen Armatur, fünf Sterne, Zimmer 412. Ich habe Opernsänger abgetrocknet!",
 "Tja. Und dann kam ein Rotweinfleck, und am nächsten Morgen war ich ein Lappen. So schnell geht das im Leben."])
G["prolog2"] = ("Das friedliche Reich", [
 "Aber ich wollte euch von diesem Haus erzählen. Es war einmal ein friedliches Reich. Jede Socke hatte einen Partner. Im Kühlschrank wusste man, was man isst. Und unter dem Sofa lag nichts als Boden.",
 "Dann, an einem ganz gewöhnlichen Dienstag, sprach jemand die verbotenen Worte.",
 "„Das mach ich später.“"])
G["prolog3"] = ("Das Erwachen", [
 "Da bebte der Keller. Hinter dem Regal öffnete ein Flöckchen die Augen. In der Dusche zog ein Ritter seine Rüstung an. Im Backofen räusperte sich ein Baron. Und ganz unten im Wäschekorb zischte etwas, in Größe 43.",
 "Einer nach dem anderen wachten sie auf, und jeder nahm sich ein Stück vom Haus. Sie glauben, sie handeln allein. Aber irgendwer hat sie geweckt, alle in derselben Nacht.",
 "Ich weiß auch, wer. Ich sag’s euch nur nicht, sonst geht ihr ja wieder."])
G["prolog4"] = ("Der Ruf", [
 "Und jetzt steht ihr da. Ich will ehrlich sein: Ich hatte mir Helden größer vorgestellt. Und mit weniger Krümeln am Pulli.",
 "Aber ihr habt zwei Hände und ein Handy, das ist mehr, als die letzten hatten. Hakt eure Quests ab. Sucht euch einen Boss und jagt ihn aus dem Haus. Für jeden, den ihr besiegt, verrate ich euch ein Stück vom Geheimnis.",
 "Also, Helden: Nehmt den Lappen!",
 "Nein. Nicht mich. Einen anderen."])

def boss(i, vor, mitte, nach):
    G[f"vor:{i}"] = vor
    for n, m in enumerate(mitte, 1):
        G[f"mitte:{i}:{n}"] = m
    G[f"nach:{i}"] = nach

boss("staubdrache", ("Wie der Staub Flügel bekam", [
  "Den Staubdrachen kannte ich schon, da passte er noch in einen Fingerhut. Ein höfliches Flöckchen. Hat immer gegrüßt.",
  "Dann hat er sich verliebt. In die Filterhexe, ausgerechnet. Sie saugte, er flog, es war das große Glück. Bis sie eines Tages sagte: „Du bist mir zu flusig.“ Da ging er in den Keller und kam nicht wieder hoch.",
  "Seitdem frisst er aus Kummer. Socken, Schrauben, eine Luftmatratze. Seid streng mit ihm, aber nicht gemein."]),
 [("Der Skischuh", ["Habt ihr den einzelnen Skischuh gesehen? Den bewacht er. Er weiß selbst nicht, warum. Niemand hier fährt Ski. Ich glaube, er hält ihn für ein Ei."]),
  ("Er singt nachts", ["Heute Nacht hat er gesungen. Ganz leise, unten am Wasserzähler. Ein Lied über die Filterhexe. Es reimte sich auf „Betriebsstunden“.", "Fast hätte ich mitgeweint. Aber ich darf nicht nass werden, sonst wringt mich der Wirt."]),
  ("Er packt schon", ["Er hat angefangen, Kartons zu packen. Also, er sitzt drin. Aber die Richtung stimmt."])],
 ("Was der Drache hinterließ", ["Als er zerfiel, blieb ein Zettel liegen. Darauf stand: „Komm in den Keller, da stört dich keiner. Gruß, G. U.“", "G. U.! Merkt euch diese Buchstaben. Und saugt den Zettel nicht mit ein."]))
boss("kalkulus", ("Der Ritter, der nicht duschen wollte", [
  "Sir Kalkulus kommt aus gutem Hause. Sein Vater war ein Tropfstein, seine Mutter eine Kaffeemaschine.",
  "Er wollte immer Denkmal werden. Er hat sogar Eintritt verlangt! Zwei Taler für einmal Duschkopf gucken. Bezahlt hat nur die Filterhexe, und die will ihr Geld zurück. Vierzig Taler schuldet er ihr inzwischen, mit Zinsen.",
  "Wenn er also sehr vornehm tut: Der Mann ist pleite."]),
 [("Das mit dem Essig", ["Er erzählt überall, Essig mache ihm nichts aus. Gestern stand die Flasche nur auf dem Wannenrand. Er hat zwei Stunden den Atem angehalten."]),
  ("Die Hexe war da", ["Die Filterhexe war heute hier und hat nach ihm gefragt. Mit Quittungsblock. Ich habe gesagt, er sei beschäftigt. Er stand derweil hinter dem Duschvorhang. Man sah seine Füße."]),
  ("Sein letzter Wille", ["Er schreibt sein Testament. Den Duschkopf vermacht er der Nachwelt, die Fugen dem Museum und die Schulden der Sockenhydra. Die weiß noch nichts davon."])],
 ("Unter der Rüstung", ["Ohne Kruste ist er übrigens ziemlich schmal. Und wisst ihr, was unter dem Helm klebte? Eine Einladung. „Kleb dich fest, ich passe auf. G. U.“", "Da steckt System dahinter, Kinder. Oder Feuchtigkeit. Meistens beides."]))
boss("sockenhydra", ("Die mit den vielen Köpfen", [
  "Als junges Badetuch war ich mal in derselben Trommel wie sie. Sechzig Grad. Ich rede nicht gern darüber.",
  "Damals war sie noch ein ganz normales Paar. Links und Rechts, unzertrennlich. Dann verschwand Rechts. Einfach so, zwischen Schleudern und Tür auf. Links hat gewartet. Sieben Waschgänge lang.",
  "Heute sammelt sie jede einsame Socke auf. Sie meint es gut. Aber sie gibt keine wieder her, und das ist das Problem."]),
 [("Familienstreit", ["Bei der Hydra ist Zank. Die Wandersocke will ins Freie, die Kuschelsocke nicht, und die drei Tennissocken stimmen immer gleich ab."]),
  ("Der Baron und die Socke", ["Wusstet ihr, dass der Baron von Fettfleck eine von ihren Socken hat? Er benutzt sie als Topflappen. Wenn sie das erfährt, möchte ich nicht im Ofen sein."]),
  ("Links wird weich", ["Sie hat heute von Rechts gesprochen. „Bestimmt ist er in Italien“, hat sie gesagt. Ich habe genickt. Er liegt hinterm Trockner. Aber sagt ihr das bitte schonend."])],
 ("Rechts", ["Sie haben sich wieder. Links und Rechts. Ich habe weggesehen, das ist privat.", "Rechts hat erzählt, wer ihn hinter den Trockner gelockt hat. Eine Stimme: „Leg dich kurz hin, paaren kannst du dich später.“ Wieder dieses Wort. Später!"]))
boss("fettfleck", ("Der Adel auf der zweiten Schiene", [
  "Der Baron von Fettfleck hat mich nie gegrüßt. „Mit Lappen verkehre ich nicht“, sagt er. Mit gutem Grund, er weiß ja, wie das ausgeht.",
  "Seine Familie wohnt hier seit der ersten Tiefkühlpizza. Es gibt sogar ein Wappen: zwei Käsefäden, gekreuzt auf schwarzem Grund. Er nennt es Tradition. Ich nenne es eingebrannt.",
  "Vorsicht, er ist aalglatt. Wörtlich."]),
 [("Der Ball", ["Der Baron gibt heute einen Ball. Ober- und Unterhitze, Beginn 19 Uhr. Eingeladen sind drei Krümel und eine Erbse. Die Erbse hat abgesagt."]),
  ("Seine Memoiren", ["Er schreibt an seinen Memoiren. Arbeitstitel: „Umluft und Unrecht“. Kapitel eins handelt nur von Lasagne."]),
  ("Er klebt nicht mehr richtig", ["Heute ist er dreimal von der Schiene gerutscht. „Das war Absicht“, sagt er. Dann lag er im Backblech und starrte an die Decke. Zum ersten Mal hat er mich gegrüßt."])],
 ("Hinter dem Blech", ["Hinter dem Backblech hing ein Vertrag. Der Baron bekommt den Ofen, auf ewig. Unterschrieben mit Kugelschreiber: „Große U.“ Der Rest war Fett.", "Große U! Na, klingelt es? Nein? Das ist die Eieruhr."]))
boss("muellionaer", ("Der reichste Mann der Garage", [
  "Der Müllionär ist der Einzige, der mir mal einen Job angeboten hat. „Du kommst in den Karton mit den guten Lappen“, sagte er. Ich habe hineingeschaut. Da lagen Lappen, die waren seit 1994 gut.",
  "Er kann nichts dafür. Als kleine Kiste hat er mal eine Schraube weggeworfen, und am nächsten Tag hat er sie gebraucht. Davon hat er sich nie erholt.",
  "Alle Bosse haben Schulden bei ihm. Er schreibt sie auf Zettel. Die Zettel findet er nicht wieder."]),
 [("Inventur", ["Er macht Inventur. Elf Kabel, zwölf Kabel, elf Kabel. Er verzählt sich jedes Mal an demselben Kabel. Es ist ein Schnürsenkel."]),
  ("Das Netzteil", ["Ihr habt ein Netzteil weggebracht. Er hat ihm einen Namen gegeben. Ich sage euch nicht welchen, sonst holt ihr es zurück."]),
  ("Er verschenkt etwas", ["Stellt euch vor, er hat mir heute etwas geschenkt. Einen halben Dübel. „Damit du auch mal was hast“, hat er gesagt. Ich glaube, er wird gesund."])],
 ("Die Quittung", ["Ganz unten im letzten Karton lag eine Quittung. „Geliefert: 1 Haus, voll. Bezahlt mit: später.“ Empfänger: G. Unordnung.", "Jetzt habt ihr einen Nachnamen. Und ich ein ungutes Gefühl im Saum."]))
boss("filterhexe", ("Die Frau mit dem langen Atem", [
  "Die Filterhexe und ich, wir verstehen uns. Sie redet, ich hänge.",
  "Sie war mal die sauberste Luft weit und breit. Dann sagte jemand „Das reicht noch bis nächsten Monat“, und das hat sie persönlich genommen. Seitdem sammelt sie jedes Körnchen als Beweis.",
  "Sprecht sie nicht auf den Staubdrachen an. Und lüftet vorher. Und nachher."]),
 [("Vierzig Taler", ["Sie zählt schon wieder nach. Vierzig Taler schuldet ihr der Kalkulus, dazu Zinsen in Pollen. Sie hat ihm ein Mahnschreiben ins Bad gepustet."]),
  ("Alte Liebe", ["Gestern fand ich ein Foto in ihrem Vorfilter. Sie und der Drache, Arm in Schwinge, vor einer Dunstabzugshaube. Sie hat gesagt, das sei nur ein Lesezeichen."]),
  ("Sie hustet nicht mehr", ["Hört ihr das? Nichts. Zum ersten Mal seit Monaten kein Pfeifen. Sie sagt, sie fühle sich nackt. Ich sage, sie fühlt sich sauber."])],
 ("Der Brief im Schacht", ["Im Schacht steckte ein Brief, nie abgeschickt: „Liebe Unordnung, ich mache nicht mehr mit. Du hast gesagt, es sei nur bis morgen.“", "Kinder, sie wollte aussteigen! Und noch etwas: Der Brief roch nach Hotelseife. Darüber muss ich nachdenken."]))
boss("laubhart", ("Der Lord, der jedes Jahr stirbt", [
  "Lord Laubhart ist Schauspieler, müsst ihr wissen. Jedes Jahr dieselbe Rolle, jedes Jahr dieses Sterben, wochenlang, Blatt für Blatt. Und nie Applaus.",
  "Mit seinem Vetter, dem Nadelgeist, spricht er nicht mehr. Sie streiten, wer von beiden mehr verliert. Bei der letzten Familienfeier musste danach dreimal gefegt werden.",
  "Lasst euch vom Wind nicht ärgern. Der wird nach Blättern bezahlt."]),
 [("Generalprobe", ["Er probt gerade die Szene mit dem letzten Blatt. „Zu früh!“, ruft er dem Wind zu. „Noch mal von oben!“"]),
  ("Ein Igel im Publikum", ["In eurem Haufen sitzt ein Igel. Er findet das Stück gut, aber lang. Lasst ihm eine Ecke stehen, er hat Dauerkarte."]),
  ("Vorhang", ["Er hat sich schon verbeugt. Dreimal. Es klatscht aber keiner, ihr habt ja die Hände am Rechen."])],
 ("Hinter dem Vorhang", ["In seinem letzten Sack fand ich das Textbuch. Auf Seite eins steht, wer das Stück bestellt hat: „Regie: G. Unordnung. Laufzeit: bis einer fegt.“"]))
boss("nadelgeist", ("Der Gast, der nicht geht", [
  "Im Dezember lieben ihn alle. „Ach, wie er duftet!“ Sie hängen ihm Kugeln um und singen ihn an. Mir hat noch nie jemand etwas umgehängt.",
  "Aber dann ist Januar, und er steht da. Und er rieselt. Jede Nadel ein Vorwurf. Er hat ein Zimmer für drei Wochen gebucht und sagt jetzt, er sei Familie.",
  "Fragt ihn nicht nach seinem Vetter Laubhart. Das dauert."]),
 [("Er zählt mit", ["Er behauptet, er habe noch 41 000 Nadeln. Gestern waren es 41 200. Wo die 200 sind? Zieht mal eure Socken aus."]),
  ("Die Lichterkette", ["Die Lichterkette hat gekündigt. Sie sagt, sie sei zu verwickelt in die Sache."]),
  ("Er übt den Abgang", ["Er übt, wie man würdevoll durch eine Tür geht. Quer klappt es nicht. Längs verliert er die Spitze. Es ist ein Trauerspiel mit Harz."])],
 ("Unter dem Ständer", ["Unter dem Baumständer lag eine Karte. „Bleib doch noch! Abbauen kann man auch im Februar. Deine G. U.“", "Sie ist überall, Kinder. Sogar unter Weihnachten."]))
boss("pollenkoenigin", ("Ihre gelbe Majestät", [
  "Die Pollenkönigin reist nur im Frühjahr und nur mit Gefolge. Birke trägt die Schleppe, Hasel den Puder, und Hatschi kündigt sie an.",
  "Sie hält sich für Kunst. Einmal hat sie das ganze Auto bemalt und „Ohne Titel, gelb“ genannt. Es hing drei Wochen in der Einfahrt.",
  "Dem Grafen Giersch hat sie den Garten geschenkt. Der Garten gehörte ihr nicht. So ist Adel."]),
 [("Audienz", ["Sie gibt Audienz auf der Fensterbank. Zwei Fliegen haben sich verbeugt. Eine ist dabei kleben geblieben."]),
  ("Das Licht", ["Durch die geputzte Scheibe kam heute Sonne. Sie hat zum ersten Mal gesehen, wie viele Fingerabdrücke es wirklich sind, und wollte sofort abreisen."]),
  ("Sie packt die Schleppe", ["Birke und Hasel tragen schon die Koffer. Hatschi heult. Oder niest. Bei Hatschi weiß man das nie."])],
 ("Der königliche Erlass", ["Auf dem Fensterbrett lag ein Erlass, ganz in Gelb: „Fenster putzt man nicht, solange noch Pollen fliegen. Beschlossen mit meiner Beraterin, Frau G. Unordnung.“", "Eine Beraterin! Sie hat jetzt schon einen Titel."]))
boss("giersch", ("Der Graf ohne Grenzen", [
  "Graf Giersch ist das, was passiert, wenn man einem Unkraut einmal nicht widerspricht.",
  "Er hat ein Tunnelsystem. Vom Beet zur Terrasse, von der Terrasse zum Nachbarn. Der Nachbar glaubt, es sei seiner. So hat der Graf zwei Zimmer und zahlt für keins.",
  "Er behauptet, er sei Salat. Glaubt ihm nicht. Also, es stimmt. Aber glaubt ihm trotzdem nicht."]),
 [("Der Löwenzahn", ["Er hat den Löwenzahn als Leibwache angestellt. Der ist treu, tapfer und leider beim ersten Windstoß verschwunden."]),
  ("Verhandlungen", ["Er bietet euch die Hälfte vom Beet. Die Hälfte, die euch schon gehört. Er nennt es Kompromiss."]),
  ("Ein Stück Wurzel", ["Fast habt ihr ihn. Aber achtet auf das kleine weiße Stück Wurzel da vorn. Seht ihr es? Es pfeift so unschuldig."])],
 ("Wurzelwerk", ["Im letzten Loch steckte eine Flasche mit einer Karte. Alle Gänge waren eingezeichnet, und alle führten an denselben Ort: ins Haus, in den Flur, zur dritten Schublade.", "Zur dritten Schublade, Kinder. Macht die bloß noch nicht auf."]))
boss("unordnung", ("Die dritte Schublade", [
  "So. Jetzt sitzt ihr wieder da, wo wir angefangen haben. Nur dass ihr diesmal nicht im Nassen sitzt. Ihr habt gelernt.",
  "Ihr wisst, wo sie wohnt. In der dritten Schublade, zwischen Gummibändern, leeren Batterien und dem Schlüssel, zu dem es keine Tür gibt. Die Große Unordnung.",
  "Und jetzt muss ich euch etwas sagen, das ich lange mit mir herumtrage. Das erste „Später“ in diesem Haus, das kam nicht von euch. Das kam von mir. Zimmer 412, ein Rotweinfleck, und ich habe gesagt: „Das trocknet schon.“ Da hat sie mich gehört, und seitdem ist sie bei mir geblieben. Ich habe sie mitgebracht.",
  "Geht. Macht es wieder gut, für mich und für alle, die noch in der Ecke liegen."]),
 [("Sie kennt eure Namen", ["Sie ruft nach euch. Nicht böse. Sie ruft: „Setzt euch doch, das läuft nicht weg.“ Das ist ihr ganzer Zauber, Kinder. Mehr hat sie nicht."]),
  ("Alte Bekannte", ["Ihr glaubt nicht, wer vor der Tür steht. Der Drache, der Ritter, die Hydra. Sie wollen helfen! Der Baron hält eine Socke hoch und gibt sie zurück. Mir ist da was ins Auge geflogen. Pollen, vermutlich."]),
  ("Sie wird kleiner", ["Merkt ihr es? Mit jedem Ding, das seinen Platz findet, wird sie kleiner. Jetzt passt sie schon in eine Streichholzschachtel. Sie sieht darin fast niedlich aus."])],
 ("Was am Ende übrig bleibt", [
  "Es ist still. Hört ihr? Die Schublade geht zu. Ganz zu!",
  "Ich habe noch kurz mit ihr geredet. Sie ist nicht böse, wisst ihr. Sie wohnt eben da, wo Menschen wohnen. Wo gekocht wird, gelacht und getobt, und wo jemand abends lieber auf dem Sofa sitzt als mit dem Besen in der Hand. Ein Haus ganz ohne sie ist kein Zuhause. Das ist ein Möbelhaus.",
  "Sie kommt also wieder. Irgendwann, ganz klein, mit einem Teelöffel, der nicht in der Schublade liegt. Aber ihr wisst ja jetzt, wie es geht. Und zusammen wart ihr am schönsten.",
  "Der Wirt hat mich heute gewaschen. Mit Weichspüler. Ich rieche wieder wie Zimmer 412. Danke, Helden."]))

# Nach dem n-ten verschiedenen Boss verrät Opa Feudel mehr
G["haus_frei"] = ("Das befreite Haus", ["Kommt mal ans Fenster. Alle. Nein, näher. Seht ihr das?", "Vom Dachboden bis zum Keller hängt in jedem Zimmer eure Fahne. Die in der Küche ist ein Geschirrtuch, aber ein sehr stolzes.", "Ich wohne hier seit über dreißig Jahren. Ich habe das Haus noch nie ganz still gehört. Heute Nacht war es still. Nur der Kühlschrank hat kurz gebrummt, und selbst das klang nach Respekt.", "Sie werden wiederkommen, das wisst ihr. Staub kommt immer wieder. Aber ab heute wissen sie, wer hier wohnt."])
GEHEIMNIS = ["geheimnis1", "geheimnis2", "geheimnis3", "geheimnis4", "geheimnis5", "geheimnis6"]
G["geheimnis1"] = ("Das Geheimnis, Teil 1", ["Einen habt ihr also geschafft. Dann halte ich mein Wort.", "In jener Nacht, als alle erwachten, lief jemand durchs Haus. Barfuß. Ich habe die Schritte gehört. Und überall, wo jemand hätte aufräumen wollen, flüsterte es: „Setz dich doch erst mal.“"])
G["geheimnis2"] = ("Das Geheimnis, Teil 2", ["Zwei! Der Wirt hat eine Runde Leitungswasser ausgegeben.", "Ich verrate euch noch etwas: Sie braucht keine Waffen. Sie braucht nur einen Stuhl. Erst liegt da ein Pullover. Morgen sind es drei. Am Freitag ist der Stuhl verschwunden, und keiner weiß, wie es passiert ist."])
G["geheimnis3"] = ("Das Geheimnis, Teil 3", ["Halbzeit. Ich hätte nicht auf euch gewettet. Ich habe auch nicht auf euch gewettet. Zwei Taler habe ich verloren.", "Hört zu: Sie wohnt schon länger hier als alle Bosse. Und sie ist nicht eingebrochen. Jemand hat sie mitgebracht. Jemand, den ihr kennt."])
G["geheimnis4"] = ("Das Geheimnis, Teil 4", ["Vier Bosse, und die übrigen werden nervös. Der Müllionär hat angeblich schon einen Koffer gepackt. Er ist leer, aber es ist ein sehr guter Koffer.", "Ich habe heute Nacht geträumt. Von Zimmer 412. Von einem Glas Rotwein. Und von dem, was ich damals gesagt habe. Fragt mich morgen noch mal. Oder lieber nicht."])
G["geheimnis5"] = ("Das Geheimnis, Teil 5", ["Fünf! Nur noch einer, dann wisst ihr alles.", "Kennt ihr die Schublade, die immer klemmt? Die, in die man schnell etwas hineinwirft, wenn es klingelt? Jedes Haus hat so eine. Tut mir einen Gefallen: Horcht mal dran. Aber leise."])
G["geheimnis6"] = ("Das Geheimnis, Teil 6", ["Sechs verschiedene Bosse. Kinder, ihr habt es geschafft, und ich habe keine Ausrede mehr.", "Sie heißt die Große Unordnung. Sie sitzt in der dritten Schublade und wartet auf euch. Unter „Team“ könnt ihr sie jetzt herausfordern.", "Ruht euch vorher aus. Und bringt einen Müllsack mit. Einen großen."])

ANEKDOTEN = [
 ("Der Opernsänger", ["Einmal habe ich einen Tenor abgetrocknet. Er sang dabei. Beim hohen C ist mir eine Naht geplatzt. Das war der schönste Abend meines Lebens."]),
 ("Der Schwamm von nebenan", ["Neben mir hängt ein Schwamm. Er saugt alles auf, was man ihm erzählt, aber drückt man ihn, kommt es wieder raus. Sagt ihm bloß nichts Privates."]),
 ("Kalkulus wollte ins Museum", ["Sir Kalkulus hat sich mal beim Heimatmuseum beworben. Als Ausstellungsstück. Sie haben geschrieben, sie hätten schon einen Wasserkocher."]),
 ("Der längste Tag", ["Im Hotel gab es einen Gast, der hat 14 Handtücher am Tag benutzt. Vierzehn! Wir haben Schichtdienst eingeführt. Der Waschlappen wurde Betriebsrat."]),
 ("Das Rennen", ["Der Staubdrache und der Saugroboter sind mal um die Wette gelaufen. Der Roboter führte, dann kam ein Kabel. Der Drache hat bis heute den Pokal. Es ist ein Eierbecher."]),
 ("Warum der Wirt „Anfassen heißt putzen“ sagt", ["Früher hing hier ein Schild: „Bitte nicht anfassen.“ Da hat jeder angefasst. Seit das neue Schild hängt, fasst keiner mehr etwas an. Der Mann ist ein Genie. Und seine Gläser sind sauber."]),
 ("Die Hydra beim Schuster", ["Die Sockenhydra wollte mal Schuhe kaufen. Der Verkäufer fragte nach der Größe. Sie sagte: „Ja.“"]),
 ("Der Krieg der Schwämme", ["Gelbe Seite oder grüne Seite, das war die Frage. Es gab Lager, es gab Parolen. Am Ende hat eine Teflonpfanne geweint. Seitdem reden wir nicht mehr darüber."]),
 ("Baron im Urlaub", ["Der Baron von Fettfleck war einmal im Urlaub. Im Raclettegerät. Er schwärmt heute noch: „Vier Pfännchen, Kinder, und alle mit Aussicht.“"]),
 ("Ein Rat vom alten Lappen", ["Wisst ihr, was das Geheimnis langen Lebens ist? Gut auswringen, viel hängen, und niemals mit roten Socken in dieselbe Trommel."]),
 ("Der Löffel", ["In diesem Haus gab es mal dreizehn Teelöffel. Heute sind es sieben. Ich will niemanden verdächtigen. Aber der Joghurt weiß etwas."]),
 ("Als das Licht ausging", ["Einmal war Stromausfall. Da saßen alle Bosse zusammen im Flur, mit einer Kerze, und haben Karten gespielt. Der Müllionär hat gewonnen. Er hatte noch welche im Ärmel. Von 1987."]),
 ("Die Hexe und der Knoblauch", ["Ihr habt neulich mit Knoblauch gekocht. Die Filterhexe hat bis heute Tränen in den Augen. Sie sagt, es sei köstlich gewesen."]),
 ("Meine große Liebe", ["Zimmer 414 hatte einen Bademantel. Flauschig. Kapuze. Wir haben uns nur auf dem Wäschewagen gesehen, dienstags. Sie wurde dann geklaut, von einem Gast aus Bielefeld. So ist das mit den Schönen."]),
 ("Warum Socken verschwinden", ["Alle fragen, wohin die Socken gehen. Niemand fragt, wovor sie weglaufen. Denkt mal drüber nach. Und wascht vielleicht öfter."]),
 ("Der Wischmopp mit Diplom", ["Hier hat mal ein Mopp gearbeitet, der hatte studiert. Bodenkunde. Er hat viel geredet und wenig gewischt. Heute ist er Berater."]),
]
for n, a in enumerate(ANEKDOTEN, 1):
    G[f"anekdote{n}"] = a

G["vor:eigen"] = ("Ein neuer Name", ["{b}? Den kenne ich nicht. Und ich kenne sie alle!", "Moment. Doch. Ein Mopp aus der Nachbarschaft hat mal von so einem erzählt. Er zitterte dabei, und Moppe zittern sonst nur beim Auswringen.", "Ihr habt euch da einen eigenen Feind gesucht, Kinder. Das machen nur die ganz Mutigen. Oder die mit einer langen Liste."])
G["mitte:eigen:1"] = ("Erste Risse", ["Ich habe mich umgehört. {b} schläft schlecht, seit ihr da wart. Es sollen schon erste Teile fehlen."])
G["mitte:eigen:2"] = ("Gerüchte am Tresen", ["Der Staubdrache lässt ausrichten, er sei froh, dass ihr heute woanders zu tun habt. {b} soll heute Nacht laut geflucht haben. In drei Sprachen."])
G["mitte:eigen:3"] = ("Es knirscht", ["Noch ein bisschen, Kinder. {b} hat vorhin gefragt, ob wir hier ein Zimmer frei haben. Ich habe Nein gesagt. Wir haben sieben."])
G["nach:eigen"] = ("Einer weniger", ["{b} ist Geschichte. Der Wirt hat den Namen auf die Tafel geschrieben und durchgestrichen. Die Tafel wird langsam voll.", "So etwas gab es im ganzen Hotel nicht. Und wir hatten einen Pool."])

BRIEFE = [
 ["Sehr geehrte Helden,", "seit Tagen warte ich hier. Ich habe extra die Zähne geputzt. Kommt noch jemand?", "Mit abnehmender Hochachtung, {b}"],
 ["Liebe Helden,", "ich will ja nicht drängeln. Aber ich habe angefangen, mich einzurichten. Die Gardinen sind bestellt.", "Euer Untermieter {b}"],
 ["An die sogenannten Helden,", "heute habe ich mich selbst bekämpft, aus Langeweile. Es steht unentschieden.", "Gähnend, {b}"],
 ["Hallo?", "Hallooo? Ist das Ding hier an? Ich drohe euch! Hört ihr? Ich drohe sehr!", "{b}, der Schreckliche. Eigentlich."],
 ["Werte Bewohner,", "vielen Dank für die gemütliche Zeit. Ich gebe euch fünf Sterne. Ruhige Lage, kaum Störungen durch Putzpersonal.", "Gern wieder, {b}"],
 ["Post vom Boss.", "Ich habe jetzt ein Hobby. Ich töpfere. Seht nur, was ihr angerichtet habt.", "Kreativ, aber gekränkt, {b}"],
 ["Einladung!", "Am Samstag feiere ich Einweihung. Bitte bringt Kuchen mit. Und keinen Lappen, das würde die Stimmung ruinieren.", "Euer {b}"],
 ["Letzte Mahnung:", "Wenn ihr nicht bald kommt, muss ich mir andere Helden suchen. Die Nachbarn sehen auch ganz nett aus.", "Beleidigt, {b}"],
]
for n, t in enumerate(BRIEFE, 1):
    G[f"brief{n}"] = ("Post von {b}", t)

WORTE_EIGEN = ["Er mustert euch von oben bis unten. Beeindruckt wirkt er nicht. Noch nicht.", "Das hat gesessen! Er tut so, als hätte er nur gestolpert.", "Er schwitzt. Er schaut schon zur Tür, ganz unauffällig, viermal.", "Er wackelt. Noch ein Stups, und er fällt um wie ein Bügelbrett."]

ENDBOSS = dict(id="unordnung", name="Die Große Unordnung", icon="spider-alt", wo="Die dritte Schublade und alles, was dranhängt", saison=None, end=True,
  intro="Sie hat alle geweckt. Sie flüstert „später“, und schon liegt ein Pullover auf dem Stuhl. Sie wohnt in der dritten Schublade, und ihr Reich ist überall da, wo etwas nur kurz abgelegt wurde. 2019.",
  worte=["Die Schublade klemmt. Von innen hält jemand dagegen.","„Setzt euch doch“, säuselt sie. Der Stuhl ist verdächtig frei.","Sie wirft mit Gummibändern, Teelichtern und einem Kassenbon von 2016.","Sie passt schon fast in eine Streichholzschachtel. Schnell, macht sie zu!"],
  ende="Die Große Unordnung wurde sortiert, beschriftet und liebevoll weggeräumt. Sie kommt wieder, das wissen alle. Aber heute nicht.",
  schritte=["Die Krimskramsschublade ausräumen","Den Stuhl befreien, auf dem alles landet","Einen Schrank ganz leeren und neu einräumen","Alles suchen, was keinen Platz hat","Drei Tüten zum Weggeben packen","Die oberste Ablage abstauben, an die keiner drankommt","Eine Runde durchs ganze Haus, mit Musik"])

# Streiche: harmlos und freiwillig. Wer mitmacht, bekommt Gold.
STREICHE = [
 ("singen","Der Ohrwurm","musical-notes","Bei deiner nächsten Quest wird gesungen. Laut. Der Text darf falsch sein.",15),
 ("verbeugen","Die große Verbeugung","jester-hat","Nach deiner nächsten Quest verbeugst du dich vor dem Kühlschrank. Tief.",10),
 ("reporter","Live-Reporter","megaphone","Kommentier deine nächste Quest wie ein Fußballspiel. Mit Zeitlupe.",20),
 ("hut","Die Dienstmütze","party-hat","Heute wird mit Hut geputzt. Irgendein Hut. Auch ein Sieb zählt.",15),
 ("tanz","Der Moppwalzer","ballerina-shoes","Tanz zehn Sekunden mit Besen, Mopp oder Staubsauger. Du führst.",15),
 ("kompliment","Der Charmeur","ball-heart","Mach deinem Mitstreiter ein Kompliment. Ein echtes. Mit Blickkontakt.",10),
 ("adel","Von und zu","crown","Bis heute Abend wirst du mit „Eure Hoheit“ angesprochen. Du musst huldvoll nicken.",10),
 ("roboter","Der Haushaltsroboter","vintage-robot","Sprich bis zum Ende deiner nächsten Quest wie ein Roboter. Bieep.",15),
 ("zeuge","Die Dankesrede","trophy-cup","Halte nach deiner nächsten Quest eine kurze Dankesrede. Vergiss deine Mutter nicht.",15),
 ("witz","Der Flachwitz","card-joker","Erzähl deinem Mitstreiter einen Witz. Er muss schlecht sein.",10),
 ("fluester","Pssst","feather","Flüstere, bis die nächste Quest geschafft ist. Der Boss schläft.",10),
 ("tee","Zimmerservice","teapot","Bring deinem Mitstreiter ein Getränk. Mit Handtuch über dem Arm.",20),
 ("name","Der Feldname","sticking-plaster","Gib dem Staubsauger einen Namen. Er gilt ab sofort für immer.",10),
 ("held","Heldenpose","muscle-up","Mach nach deiner nächsten Quest eine Heldenpose. Drei Sekunden halten.",10),
 ("reim","Der Dichter","quill-ink","Reim etwas auf „Lappen“. „Klappen“ zählt nicht.",15),
 ("lob","Lob des Lappens","soap","Bedank dich laut bei deinem Putzlappen. Opa Feudel hört zu.",10),
]
HAENDLER = dict(name="Krämer Knisterbart", icon="hand-truck", sprueche=[
 "„Alles legal! Das meiste jedenfalls. Greift zu, Montag bin ich weg!“","„Fragt nicht, woher. Fragt, wie viel.“","„Qualität, Freunde! Es quietscht nur, weil es sich freut.“","„Für euch mach ich’s billiger. Also, billiger als für mich.“","„Umtausch ausgeschlossen. Rückgabe auch. Blickkontakt möglich.“"],
 titel=["Freund des Knisterbarts","Kenner der dritten Schublade","Besitzer eines halben Dübels","Ritter vom nassen Ärmel","Botschafter der Fusseln","Großmeister der Krümelkunde","Inspektor der Restwärme","Ehrenbürger der Besenkammer"])
EREIGNISSE = [
 ("sonne","Sonnensegen","sun","Die Sonne scheint aufs Dach. Quests im Bereich Wäsche bringen 5 Gold extra.","Wäsche raus, solange der Strom vom Himmel fällt!"),
 ("gewitter","Donnerzorn","lightning-storm","Es gewittert! Jeder Treffer gegen den Boss macht 50 % mehr Schaden.","Der Boss hat Angst vor Gewitter. Er sagt, es sei die Heizung."),
 ("regen","Schietwetter","raining","Es regnet. Quests im Bereich Wohnen bringen 20 % mehr Punkte.","Draußen nass, drinnen Held. Bessere Ausreden gibt es heute nicht."),
 ("frost","Klirrende Kälte","snowflake-1","Es friert. Quests im Bereich Küche bringen 20 % mehr Punkte.","Der Herd ist jetzt der beliebteste Ort im Haus."),
 ("vollmond","Vollmond","moon","Der Mond ist voll. Ihr findet deutlich öfter Beute.","Irgendwo heult ein Staubsauger."),
]
GEHEIM = [
 ("g_geisterstunde","Geisterputzer","ghost","Eine Quest zwischen Mitternacht und vier Uhr. Geht es dir gut?","Manche putzen, wenn andere träumen."),
 ("g_wirbelwind","Wirbelwind","tornado","Fünf Quests in einer Stunde","Es muss sehr schnell gehen."),
 ("g_leergefegt","Leergefegt","broom","Die letzte offene Quest des Tages erledigt, nach mindestens fünf an diesem Tag","Wenn nichts mehr übrig ist."),
 ("g_archaeologe","Archäologe","dig-dug","Eine Quest erledigt, die zehn Tage überfällig war","Gut Ding will Weile haben. Sehr viel Weile."),
 ("g_freitag","Dem Aberglauben getrotzt","cat","Eine Quest an einem Freitag, dem 13.","Ein ganz bestimmter Tag. Bring Glück mit."),
 ("g_silvester","Mit Besen ins neue Jahr","firework-rocket","Eine Quest an Silvester oder Neujahr","Wenn es draußen knallt."),
 ("g_sonntag","Der siebte Tag","sunrise","Sieben Quests an einem Sonntag. Dabei sollte man da ruhen.","Eigentlich ist da Pause."),
 ("g_blank","Blank wie die Spüle","two-coins","Nach einem Einkauf genau 0 Gold übrig","Es muss exakt passen."),
 ("g_moment","Moment mal","backward-time","Fünfmal etwas zurückgenommen","Irren ist menschlich. Mehrfach."),
 ("g_taktiker","Taktischer Rückzug","sprint","Vor einem Boss geflohen","Mut ist nicht alles."),
 ("g_stammtisch","Stammtisch","towel","Zehn Geschichten von Opa Feudel angehört","Jemand redet gern. Hör ihm zu."),
 ("g_spass","Spaß muss sein","jester-hat","Bei fünf Streichen mitgemacht","Wer lacht, gewinnt."),
 ("g_unordnung","Bezwinger der dritten Schublade","spider-alt","Die Große Unordnung besiegt","Ganz am Ende wartet jemand."),
]
TRUHE = ["Ausflug in den Tierpark","Essen gehen, richtig schick","Ein Wochenende weg","Neues Brettspiel"]

def teile():
    return dict(erzaehler=ERZAEHLER, geschichten={k: dict(title=t, text=x) for k, (t, x) in G.items()}, geheimnis=GEHEIMNIS, anekdoten=len(ANEKDOTEN), briefe=len(BRIEFE), worte_eigen=WORTE_EIGEN,
      streiche=[dict(id=a,name=b,icon=c,text=d,gold=e) for a,b,c,d,e in STREICHE], haendler=HAENDLER,
      ereignisse=[dict(id=a,name=b,icon=c,wirkung=d,text=e) for a,b,c,d,e in EREIGNISSE],
      geheim=[dict(id=a,name=b,icon=c,text=d,hinweis=e) for a,b,c,d,e in GEHEIM], truhe=TRUHE)
