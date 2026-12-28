"""Opa Feudel erzählt. Dazu Boss-Briefe, Streiche, Händler, Haus-Ereignisse und geheime Abzeichen."""

ERZAEHLER = dict(name="Opa Feudel", icon="towel", text="Ein uralter Wischlappen, der früher Badetuch in einem Fünf-Sterne-Hotel war. Heute hängt er über dem Tresen im „Goldenen Wischmopp“ und weiß alles besser.")

from bau import LOEFFEL

# id: (Titel, Absätze)
G = {}
G["prolog1"] = ("Setzt euch", [
 "Setzt euch, Kinder. Aber bitte nicht auf die Bank am Fenster, die habe ich gerade erst gewischt. Also, ich wurde gewischt. Es ist kompliziert, wenn man ein Lappen ist.",
 "Mein Name ist Opa Feudel, und ich hänge hier über dem Tresen, seit der Wirt noch Haare hatte. Das war aber nicht immer so. Früher war ich ein Badetuch im Hotel zur Goldenen Armatur, fünf Sterne, Zimmer 412. Ich habe Opernsänger abgetrocknet! Einer von ihnen hat sich sogar bei mir bedankt. Er dachte allerdings, ich sei seine Frau.",
 "Dann kam der Abend mit dem Rotweinfleck. Abends war ich noch ein Badetuch, und am nächsten Morgen lag ich zerschnitten im Putzeimer. Im Hotel nannten sie das eine berufliche Neuorientierung."])
G["prolog2"] = ("Das friedliche Reich", [
 "Aber ich wollte euch ja von diesem Haus erzählen. Es war einmal ein friedliches Reich. Jede Socke lebte in einer festen Beziehung. Die Tupperdosen hatten alle noch ihren passenden Deckel. Und wenn man unter das Sofa schaute, sah man dort den Fußboden. Ihr lacht, aber den gab es wirklich!",
 "Dann kam ein ganz gewöhnlicher Dienstag. Jemand stand vor einem vollen Wäschekorb, seufzte tief und sprach die vier verbotenen Worte.",
 "„Das mach ich später.“"])
G["prolog3"] = ("Das Erwachen", [
 "Da bebte der Keller. Hinter dem Regal schlug ein Staubflöckchen die Augen auf und bekam Hunger. In der Dusche zog ein Ritter seine Rüstung an. Im Backofen räusperte sich ein Baron, und ganz unten im Wäschekorb zischte etwas in Größe 43.",
 "In dieser Nacht wachte ein Boss nach dem anderen auf, und jeder nahm sich ein Stück vom Haus. Sie glauben alle, es sei ihre eigene Idee gewesen. Dabei hat sie jemand geweckt, und zwar alle in derselben Nacht.",
 "Ich weiß auch, wer es war. Ich verrate es euch bloß noch nicht. Ein alter Lappen hat nicht viel im Leben, aber er weiß, wie man seine Zuhörer bei der Stange hält. Ich hänge schließlich selbst an einer."])
G["prolog4"] = ("Der Ruf", [
 "Und jetzt sitzt ihr also hier. Ich will ehrlich sein: In der Prophezeiung wart ihr größer. Von Krümeln auf dem Pulli stand da auch nichts.",
 "Aber ihr habt zwei gesunde Hände und ein Handy, und das ist mehr, als die letzten Helden zu bieten hatten. Die hatten nur gute Vorsätze. Erledigt also eure Quests, sucht euch einen Boss aus und jagt ihn aus dem Haus. Für jeden neuen Boss, den ihr besiegt, erzähle ich euch ein Stück vom Geheimnis.",
 "Also los, Helden! Greift zum Lappen!",
 "Nein, doch nicht zu mir! Zu einem anderen!"])

def boss(i, vor, mitte, nach):
    G[f"vor:{i}"] = vor
    for n, m in enumerate(mitte, 1):
        G[f"mitte:{i}:{n}"] = m
    G[f"nach:{i}"] = nach

boss("staubdrache", ("Wie der Staub Flügel bekam", [
  "Den Staubdrachen kenne ich noch aus der Zeit, als er in einen Fingerhut passte. Er war ein ausgesprochen höfliches Flöckchen und hat immer gegrüßt, sogar den Staubsauger. Das war mutig von ihm, aber nicht klug.",
  "Dann hat er sich verliebt, und zwar ausgerechnet in die Filterhexe. Er flog auf sie, und sie zog ihn magisch an. Das lag allerdings an ihrem Gebläse. Eines Tages sagte sie zu ihm: „Es liegt nicht an dir. Es liegt überall.“ Da kroch er in den Keller und kam nie wieder hoch.",
  "Seitdem frisst er aus Kummer: Socken, Schrauben und neulich eine ganze Luftmatratze. Danach hatte er drei Tage lang Schluckauf und schwebte. Seid also streng mit ihm, aber seid nicht gemein."]),
 [("Der Skischuh", ["Habt ihr den einzelnen Skischuh im Keller gesehen? Der Drache bewacht ihn Tag und Nacht und brütet darauf. Er hält ihn nämlich für ein Ei. Bitte sagt ihm nichts. Er hat schon einen Namen ausgesucht."]),
  ("Er singt nachts", ["Heute Nacht hat der Drache unten am Wasserzähler gesungen. Es war ein Liebeslied für die Filterhexe. Leider reimt sich auf „Feinstaubfilterklasse“ nicht besonders viel, und so hat er zwei Stunden lang nach einer zweiten Zeile gesucht.", "Mir sind trotzdem fast die Tränen gekommen. Aber wenn ich nass werde, wringt mich der Wirt aus, und dann ist es mit der Romantik vorbei."]),
  ("Er packt schon", ["Der Drache packt seine Sachen in Kartons! Na ja, im Moment sitzt er noch selbst in einem davon und ruft: „Hier ist besetzt!“ Aber ich finde, das ist ein Anfang."])],
 ("Was der Drache hinterließ", ["Als der Drache zu Staub zerfiel, blieb ein Zettel liegen. Darauf stand: „Zieh doch in den Keller, da stört dich keiner. Gruß, G. U.“", "G. U.! Merkt euch diese Buchstaben, Kinder. Und passt bitte auf, dass ihr den Zettel nicht einsaugt. Wir haben schon einmal ein wichtiges Beweisstück im Staubsaugerbeutel gesucht. Es war kein schöner Abend."]))
boss("kalkulus", ("Der Ritter, der nicht duschen wollte", [
  "Sir Kalkulus stammt aus gutem Hause. Sein Vater war ein Tropfstein, und seine Mutter war eine Kaffeemaschine. Die Ehe galt als verkrustet.",
  "Er selbst wollte immer ein Denkmal werden und hat für die Besichtigung sogar Eintritt verlangt: zwei Taler für einen Blick auf den Duschkopf. Gekommen ist nur die Filterhexe, und die hat ihm bei der Gelegenheit gleich noch vierzig Taler geliehen. Die hat sie bis heute nicht wiedergesehen.",
  "Wenn er also sehr vornehm tut, dann denkt daran: Der Mann ist nicht reich, er ist nur überzogen."]),
 [("Das mit dem Essig", ["Kalkulus erzählt überall herum, dass ihm Essig nichts ausmacht. Gestern stand eine Flasche auf dem Wannenrand, und er hat zwei Stunden lang die Luft angehalten. Es war übrigens Shampoo."]),
  ("Die Hexe war da", ["Heute war die Filterhexe hier und wollte ihre vierzig Taler zurück. Ich habe ihr gesagt, der Ritter sei verreist. Er stand derweil hinter dem Duschvorhang und rief: „Genau!“"]),
  ("Sein letzter Wille", ["Sir Kalkulus schreibt gerade sein Testament. Den Duschkopf vermacht er der Nachwelt, die Fugen bekommt das Museum, und seine Schulden erbt die Sockenhydra. Sie freut sich schon, denn er hat ihr nur gesagt, dass sie etwas erbt."])],
 ("Unter der Rüstung", ["Ohne seine Kruste ist der Ritter übrigens ein ganz schmaler Kerl. Und wisst ihr, was innen in seinem Helm klebte? Ein Brief! „Setz dich ruhig fest, mein Lieber. Es wird schon keiner kommen. Gruß, G. U.“", "Da steckt ein System dahinter, Kinder. Oder Feuchtigkeit. In diesem Badezimmer ist es meistens beides."]))
boss("sockenhydra", ("Die mit den vielen Köpfen", [
  "Als junges Badetuch steckte ich einmal mit der Sockenhydra in derselben Trommel, bei sechzig Grad und 1400 Umdrehungen. Man lernt sich dabei sehr schnell kennen, und hinterher weiß keiner mehr, wo oben ist.",
  "Damals war sie noch ein ganz normales Sockenpaar. Die beiden hießen Links und Rechts und waren unzertrennlich. Dann verschwand Rechts eines Tages irgendwo zwischen dem Schleudergang und dem Wäschekorb. Links hat sieben Waschgänge lang auf ihn gewartet. Beim achten wurde sie rosa. Das war der Kummer. Und ein roter Pullover.",
  "Heute nimmt sie jede einsame Socke bei sich auf. Sie meint es wirklich gut, aber sie rückt keine wieder heraus. So wird aus einem großen Herzen ein großer Wäscheberg."]),
 [("Familienstreit", ["Bei der Hydra hängt der Haussegen schief. Die Wandersocke will an die frische Luft, die Kuschelsocke will auf keinen Fall vor die Tür, und die drei Tennissocken stimmen bei jeder Wahl gleich ab. Nun fordert die Strumpfhose zwei Stimmen, und rein rechtlich hat sie recht."]),
  ("Der Baron und die Socke", ["Unter uns: Der Baron von Fettfleck besitzt eine Socke der Hydra und benutzt sie als Topflappen. Wenn die Hydra das erfährt, möchte ich nicht im Ofen sein. Der Baron eigentlich auch nicht, aber er wohnt nun einmal dort."]),
  ("Links wird weich", ["Heute hat sie zum ersten Mal wieder von Rechts gesprochen. „Bestimmt lebt er in Italien“, hat sie gesagt, „der Stiefel hat ihn immer schon gereizt.“ Ich habe nur genickt. In Wahrheit liegt er hinter dem Trockner. Bringt es ihr bitte schonend bei."])],
 ("Rechts", ["Links und Rechts haben sich wieder! Ich habe diskret weggesehen, als sie sich ineinander gerollt haben.", "Danach hat Rechts erzählt, wer ihn damals hinter den Trockner gelockt hat. Es war eine freundliche Stimme, und sie sagte: „Leg dich doch kurz hin. Zusammenfinden könnt ihr euch auch später.“ Da war es wieder, dieses Wort. Später!"]))
boss("fettfleck", ("Der Adel auf der zweiten Schiene", [
  "Der Baron von Fettfleck hat mich noch nie gegrüßt. „Mit Lappen verkehre ich nicht“, sagt er immer. Das ist kein Hochmut, das ist Selbstschutz.",
  "Seine Familie bewohnt den Ofen seit der ersten Tiefkühlpizza. Sie führt sogar ein eigenes Wappen: zwei gekreuzte Käsefäden auf schwarzem Grund. Er behauptet, der Grund sei schwarz lackiert. Ich habe daran gerochen, er ist es nicht.",
  "Nehmt euch in Acht, wenn er euch Honig ums Maul schmiert. Es ist kein Honig."]),
 [("Der Ball", ["Heute Abend gibt der Baron einen großen Ball bei Ober- und Unterhitze. Eingeladen sind drei Krümel und eine Erbse. Die Erbse hat abgesagt, weil sie beim letzten Mal sitzen geblieben ist. Zwei Wochen lang."]),
  ("Seine Memoiren", ["Der Baron schreibt an seinen Memoiren. Der Arbeitstitel lautet „Umluft und Unrecht“, und das erste Kapitel handelt ausschließlich von Lasagne. Sein Verleger meint, der Stoff sei zu dick aufgetragen. Der Baron hat das als Lob verstanden."]),
  ("Er haftet nicht mehr", ["Heute ist der Baron dreimal von der Schiene gerutscht und hat jedes Mal behauptet, es sei Absicht gewesen. Beim dritten Mal blieb er im Backblech liegen, sah mich lange an und sagte: „Guten Tag.“ Kinder, der Mann ist am Ende."])],
 ("Hinter dem Blech", ["Hinter dem Backblech klebte ein Vertrag. Darin bekommt der Baron den Ofen auf ewig überschrieben, und unterzeichnet hat ihn eine gewisse „Große U.“. Den Rest konnte ich nicht lesen. Das Kleingedruckte war durchsichtig vor Fett.", "Eine Große U.! Na, klingelt es bei euch? Nein, halt, das ist nur die Eieruhr."]))
boss("muellionaer", ("Der reichste Mann der Garage", [
  "Der Müllionär ist der Einzige, der mir je eine feste Stelle angeboten hat. „Du kommst in den Karton mit den guten Lappen“, hat er gesagt. Ich habe hineingesehen. Der jüngste Lappen darin wartete seit 1994 auf seinen ersten Einsatz.",
  "Man darf ihm nicht böse sein. Als er noch eine kleine Kiste war, hat er einmal eine Schraube weggeworfen, und schon am nächsten Tag hätte er sie gebraucht. Davon hat er sich nie erholt. Heute besitzt er viertausend Schrauben, und die richtige ist wieder nicht dabei.",
  "Alle anderen Bosse haben übrigens Schulden bei ihm. Er hat jeden einzelnen Taler auf einem Zettel notiert. Deshalb ist er auch völlig entspannt: Den Zettel hat er bestimmt noch irgendwo."]),
 [("Inventur", ["Der Müllionär macht Inventur und zählt seine Kabel. Erst sind es elf, dann zwölf und dann wieder elf. Er stolpert jedes Mal über dasselbe Kabel. Es ist ein Schnürsenkel, und er steckt noch in seinem Schuh."]),
  ("Das Netzteil", ["Ihr habt ein altes Netzteil weggebracht, und nun trägt er Trauer. Er hatte ihm einen Namen gegeben, es hieß Günther. Niemand weiß, zu welchem Gerät Günther gehörte. Nicht einmal Günther wusste es."]),
  ("Er verschenkt etwas", ["Stellt euch vor, der Müllionär hat mir heute etwas geschenkt! Es war ein halber Dübel. „Die andere Hälfte behalte ich“, hat er gesagt, „dann haben wir beide etwas davon.“ Ich glaube, er ist auf dem Weg der Besserung."])],
 ("Die Quittung", ["Ganz unten im allerletzten Karton lag eine Quittung: „Geliefert wurde ein Haus, randvoll. Bezahlt wird später.“ Der Empfänger war ein gewisser G. Unordnung. Oder eine gewisse.", "Jetzt habt ihr also einen Nachnamen. Und ich habe ein ungutes Gefühl im Saum."]))
boss("filterhexe", ("Die Frau mit dem langen Atem", [
  "Die Filterhexe und ich verstehen uns gut. Sie redet ohne Pause, und ich hänge einfach da. Viele Ehen haben mit weniger angefangen.",
  "Früher machte sie die sauberste Luft weit und breit. Dann sagte jemand: „Der Filter hält bestimmt noch bis nächsten Monat.“ Das hat sie sehr persönlich genommen, und zwar jeden Monat aufs Neue. Seitdem hebt sie jedes Staubkorn als Beweismittel auf.",
  "Sprecht sie bitte nicht auf den Staubdrachen an, die beiden waren einmal ein Paar. Und wenn sie euch einen Tee anbietet, dann lehnt freundlich ab. Es ist kein Tee. Es sind Flusen."]),
 [("Vierzig Taler", ["Die Hexe rechnet schon wieder. Vierzig Taler schuldet ihr der Kalkulus, dazu kommen die Zinsen. Heute hat sie ihm eine Mahnung durch die Lüftung ins Bad gepustet. Er hat sie zurückgehustet."]),
  ("Alte Liebe", ["Gestern fand ich in ihrem Vorfilter ein Foto. Darauf stehen sie und der Staubdrache eng umschlungen vor einer Dunstabzugshaube im Sonnenuntergang. Sie behauptet, es sei nur ein Lesezeichen. Kinder, die Frau besitzt überhaupt kein Buch."]),
  ("Sie pfeift nicht mehr", ["Hört ihr das? Genau, man hört nichts! Zum ersten Mal seit Monaten pfeift sie nicht mehr aus dem letzten Loch. Sie sagt, sie fühle sich ganz nackt. Ich habe ihr erklärt, dass man dieses Gefühl „sauber“ nennt."])],
 ("Der Brief im Schacht", ["Im Lüftungsschacht steckte ein Brief, den sie nie abgeschickt hat: „Liebe Unordnung, ich mache da nicht mehr mit. Du hast mir versprochen, dass es nur bis morgen ist.“", "Kinder, sie wollte aussteigen! Und noch etwas ist seltsam. Der Brief riecht nach Hotelseife, und diesen Duft kenne ich. Darüber muss ich nachdenken. Bitte stört mich dabei nicht, ich bin aus dünnem Stoff."]))
boss("laubhart", ("Der Lord, der jedes Jahr stirbt", [
  "Ihr müsst wissen, dass Lord Laubhart eigentlich Schauspieler ist. Er spielt jedes Jahr dieselbe Rolle und stirbt darin acht Wochen lang, Blatt für Blatt. Die Kritiker schrieben: „Ein Stück, bei dem man alles fallen lässt.“",
  "Mit seinem Vetter, dem Nadelgeist, spricht er kein Wort mehr. Die beiden streiten sich darüber, wer von ihnen schöner die Haltung verliert. Nach der letzten Familienfeier musste dreimal gefegt werden.",
  "Lasst euch bitte nicht vom Wind ärgern. Der arbeitet für den Lord und wird pro Blatt bezahlt."]),
 [("Die Generalprobe", ["Er probt gerade die Szene, in der das letzte Blatt fällt. „Das war viel zu früh!“, brüllt er den Wind an. „Wir machen das noch einmal, und zwar von ganz oben!“ Falls ihr euch also wundert, warum es schon wieder so aussieht: Das ist die Wiederholung."]),
  ("Ein Igel im Publikum", ["In eurem Laubhaufen sitzt ein Igel. Er findet das Stück gut, aber etwas lang, und deshalb wird er den zweiten Teil bis März verschlafen. Lasst ihm bitte eine Ecke stehen. Er hat eine Dauerkarte."]),
  ("Vorhang", ["Der Lord hat sich schon dreimal verbeugt, aber es klatscht einfach niemand. Ihr könnt ja nicht, ihr habt die Hände am Rechen. Ich habe es versucht. Von einem Lappen klingt Applaus leider wie ein nasser Fisch."])],
 ("Hinter dem Vorhang", ["Im letzten Laubsack fand ich sein Textbuch. Auf der ersten Seite steht, wer dieses Stück bestellt hat: „Regie führt G. Unordnung. Die Vorstellung endet, sobald jemand fegt.“", "Sie hat wirklich überall ihre Finger im Spiel. Und danach wäscht sie sich nicht einmal die Hände."]))
boss("nadelgeist", ("Der Gast, der nicht geht", [
  "Im Dezember lieben ihn alle. „Ach, wie er duftet!“, rufen sie, hängen ihm Kugeln um und singen ihn an. Ich hänge hier seit dreißig Jahren und dufte auch. Mich hat noch nie jemand angesungen.",
  "Aber dann kommt der Januar, und er steht immer noch da und rieselt vorwurfsvoll. Er hatte das Zimmer für drei Wochen gebucht. Jetzt behauptet er, er sei hier verwurzelt. Dabei hat man ihn unten abgesägt.",
  "Fragt ihn bitte nicht nach seinem Vetter Laubhart. Die Antwort dauert zwei Stunden, und hinterher müsst ihr saugen."]),
 [("Er zählt mit", ["Der Nadelgeist behauptet, er habe noch genau 41 000 Nadeln. Gestern waren es aber noch 41 200. Ihr fragt euch, wo die anderen zweihundert geblieben sind? Dann zieht doch einmal eure Socken aus."]),
  ("Die Lichterkette", ["Die Lichterkette hat heute gekündigt. Sie sagt, sie sei zu tief in die Sache verwickelt. Der Engel von der Spitze hat ebenfalls genug. Er sitzt seit vier Wochen auf einem Zweig und möchte darüber nicht sprechen."]),
  ("Er übt den Abgang", ["Er übt, wie man würdevoll durch eine Tür geht. Quer passt er nicht hindurch, und längs verliert er die Spitze. Beim Hereinkommen ging es noch. Aber damals war er eingewickelt und hatte bessere Laune."])],
 ("Unter dem Ständer", ["Unter dem Baumständer lag eine Weihnachtskarte: „Bleib doch noch ein bisschen! Abbauen kann man dich auch im Februar. Deine G. U.“", "Sie ist überall, Kinder. Sie hat sich sogar unter Weihnachten gelegt."]))
boss("pollenkoenigin", ("Ihre gelbe Majestät", [
  "Die Pollenkönigin reist nur im Frühling und nur mit Gefolge. Die Birke trägt ihr die Schleppe, die Hasel trägt den Puder, und der Herold heißt Hatschi. Er kündigt sie seit Jahren an und ist noch nie über die erste Silbe ihres Namens hinausgekommen.",
  "Sie hält sich für eine Künstlerin. Einmal hat sie ein ganzes Auto gelb angemalt und das Werk „Ohne Titel“ genannt. Es stand drei Wochen lang in der Einfahrt, dann hat es ein Banause gewaschen.",
  "Dem Grafen Giersch hat sie großzügig euren Garten geschenkt. Dass er ihr gar nicht gehört, hielt sie für eine Formalität."]),
 [("Audienz", ["Heute gibt sie auf der Fensterbank Audienz. Zwei Fliegen haben sich tief vor ihr verbeugt. Eine davon verbeugt sich immer noch, denn sie ist festgeklebt."]),
  ("Das Licht", ["Durch die frisch geputzte Scheibe schien heute die Sonne herein. Da hat die Königin zum ersten Mal gesehen, was sonst noch alles auf dem Glas war. „Hier wohnen ja Leute!“, hat sie gerufen und nach ihrer Kutsche verlangt."]),
  ("Sie packt die Schleppe", ["Die Birke und die Hasel tragen schon die Koffer hinaus. Der Herold weint bitterlich zum Abschied. Vielleicht hat er aber auch nur Heuschnupfen. In seinem Beruf wäre das tragisch."])],
 ("Der königliche Erlass", ["Auf dem Fensterbrett lag ein Erlass in feinstem Gelb: „Solange noch Pollen fliegen, werden keine Fenster geputzt. So beschlossen mit meiner Beraterin, Frau G. Unordnung.“", "Jetzt ist sie also schon Beraterin! Sie taucht nirgends auf, hinterlässt überall ein Durcheinander, und am Ende räumen es andere weg. Eigentlich hätten wir gleich darauf kommen müssen."]))
boss("giersch", ("Der Graf ohne Grenzen", [
  "Graf Giersch ist das, was dabei herauskommt, wenn man einem Unkraut ein einziges Mal nicht widerspricht.",
  "Er hat ein Tunnelsystem gegraben, das vom Beet zur Terrasse und von dort bis zum Nachbarn führt. Der Nachbar glaubt, der Giersch komme von euch, und ihr glaubt, er komme vom Nachbarn. So hat der Graf zwei Grundstücke und zahlt für keines davon Steuern.",
  "Außerdem behauptet er, man könne ihn als Salat essen. Das stimmt sogar. Aber man kann auch seinen Gürtel essen, wenn man genug Essig nimmt, und trotzdem pflanzt ihn keiner ins Beet."]),
 [("Der Löwenzahn", ["Der Graf hat den Löwenzahn als Leibwächter eingestellt. Er ist treu und tapfer und hat eine beeindruckende Frisur. Leider kam heute ein Windstoß, und jetzt ist er nur noch treu und tapfer."]),
  ("Verhandlungen", ["Der Graf bietet euch Frieden an und dazu die Hälfte des Beetes. Es ist die Hälfte, die euch sowieso schon gehört. Die andere gehört euch übrigens auch. Er nennt das einen Kompromiss."]),
  ("Ein Stück Wurzel", ["Ihr habt ihn fast! Aber achtet auf das kleine weiße Stück Wurzel dort vorn. Seht ihr, wie unschuldig es pfeift? Kein ehrliches Gemüse pfeift."])],
 ("Wurzelwerk", ["Im letzten Loch steckte eine Flasche mit einer Karte. Alle seine Gänge sind darauf eingezeichnet, und alle führen an denselben Ort: durch die Haustür, über den Flur und geradewegs in die dritte Schublade.", "In die dritte Schublade, Kinder! Lasst die bloß noch zu. Wobei, das ist leicht gesagt. Zu bekommt man sie ja schon lange nicht mehr."]))
boss("schnarchula", ("Der Graf, der nie ausgeschlafen ist", [
  "Graf Schnarchula stammt aus einem sehr alten Geschlecht. Es ist so alt, weil dort seit vierhundert Jahren niemand rechtzeitig aufgestanden ist.",
  "Er beißt übrigens nicht. Er hat es einmal versucht und ist dabei eingenickt. Sein Opfer hat ihn dann zugedeckt und ist leise gegangen.",
  "Trotzdem ist er gefährlich, denn er steckt an. Wer sich nur kurz zu ihm aufs Bett setzt, wacht drei Stunden später mit einem Kissenabdruck im Gesicht auf. Macht also das Fenster auf, und setzt euch nicht!"]),
 [("Der Sarg", ["Ich habe ihn gefragt, warum er keinen Sarg hat wie jeder anständige Vampir. Er sagt, er habe einen probegelegen, aber die Matratze sei zu hart gewesen. Er ist Seitenschläfer."]),
  ("Verwandtenbesuch", ["Heute waren die Hausstaubmilben da, das ist die Familie mütterlicherseits. Es kamen zwei Millionen. Für Kaffee und Kuchen hat trotzdem ein einziger Krümel gereicht."]),
  ("Er ist wach", ["Ihr habt es geschafft: Er ist wach! Jetzt sitzt er auf der Bettkante, starrt die Wand an und sagt kein Wort. Lasst ihm einen Moment. Montags geht es uns allen so."])],
 ("Unter dem Kopfkissen", ["Unter seinem Kopfkissen lag ein Gutschein: „Einmal ausschlafen, gültig für immer. Aufräumen könnt ihr auch morgen. Eure G. U.“", "Das ist ihr gemeinster Trick, Kinder. Gegen Schmutz hilft Seife, aber gegen ein warmes Bett hilft gar nichts."]))
boss("kuddelmuddel", ("Der Schrecken der sieben Teppiche", [
  "Käpt’n Kuddelmuddel ist über alle sieben Meere gesegelt. Es waren Badewannen, aber die Wellen waren echt.",
  "Eigentlich ist er ein guter Kerl. Er spielt mit allem, er spielt mit jedem, und er räumt aus Prinzip nichts weg, weil das Spiel ja noch nicht zu Ende ist. Es läuft seit 2019.",
  "Nehmt euch nachts vor den Bausteinen in Acht. Ich habe erwachsene Männer im Dunkeln Lieder singen hören, die sie vorher gar nicht kannten."]),
 [("Die Schatzkarte", ["Der Käpt’n hat eine Schatzkarte gemalt, mit einem großen Kreuz darauf. Er hat sie auf die Tapete gemalt. Der Schatz ist vermutlich der Radiergummi."]),
  ("Meuterei", ["An Bord gibt es eine Meuterei! Die Kuscheltiere verlangen ein Bad und feste Schlafplätze. Der Teddy führt die Verhandlungen. Er hat nur noch ein Auge, aber einen sehr festen Blick."]),
  ("Land in Sicht", ["Man sieht den Teppich! Der Käpt’n ist ganz aufgeregt. Er hatte vergessen, dass eine Straße mit Zebrastreifen darauf ist, und hat sofort ein Auto geholt. Bleibt bitte stark."])],
 ("Die Flaschenpost", ["In einer Trinkflasche unter dem Bett steckte eine Nachricht. Sie war klebrig, aber lesbar: „Lass ruhig alles liegen, Käpt’n. Wer spielt, der muss nicht aufräumen. Deine Tante G. U.“", "Sie gibt sich jetzt schon als Tante aus! Und noch etwas, Kinder: Falls ihr hinten in der Flasche etwas Lebendiges seht, dann war das einmal Milch."]))
boss("schlierenstein", ("Der Künstler am Glas", [
  "Der Fürst von Schlierenstein hält sich für den größten Glasmaler unserer Zeit. Er arbeitet ausschließlich mit den Fingern, und vorher isst er immer ein Butterbrot.",
  "Seine Karriere begann mit einer einzigen Nase an einer einzigen Scheibe. Heute umfasst sein Werk jede Wand des Wintergartens, und zwar beidseitig. Die Vögel haben die Außenseite beigesteuert. Er nennt es eine Gemeinschaftsausstellung.",
  "Mit der Pollenkönigin hat er sich übrigens überworfen. Sie hat eines seiner Bilder gelb übermalt. Er spricht seitdem von Vandalismus, und sie spricht von einer Verbesserung."]),
 [("Die Vernissage", ["Heute hat der Fürst zur Ausstellung geladen. Es kamen eine Spinne und zwei tote Fliegen. Die Fliegen waren schon da. Die Spinne fand es sehr ansprechend, vor allem die Fliegen."]),
  ("Das Selbstbildnis", ["Er hat ein Selbstbildnis gemalt, indem er mit dem Gesicht gegen die Scheibe gelaufen ist. Er behauptet, es sei Absicht gewesen. Das Glas war an dieser Stelle frisch geputzt, und er hat es schlicht nicht gesehen."]),
  ("Durchblick", ["Man kann wieder hinausschauen! Der Fürst steht davor und ist ganz still geworden. „Da ist ja ein Garten“, hat er gesagt. Ich glaube, er hat ihn all die Jahre für ein Gemälde gehalten."])],
 ("Die Widmung", ["Ganz oben links, wo nie jemand hinkommt, stand eine Widmung im Staub: „Für meinen liebsten Künstler. Lass niemanden mit einem Lappen an dein Werk. In Verehrung, G. U.“", "Niemanden mit einem Lappen! Kinder, ich nehme so etwas normalerweise nicht persönlich. Aber heute mache ich eine Ausnahme."]))
boss("latschone", ("Der Pate der Fußmatte", [
  "Don Latschone hat ganz klein angefangen, in Größe 18. Heute kontrolliert er den gesamten Hausflur. Ohne seine Zustimmung kommt hier keiner rein, und mit seiner Zustimmung fällt man wenigstens weich.",
  "Seine Familie hält zusammen wie Klettverschluss. Da sind die Gummistiefel, die nie etwas durchsickern lassen, und die Turnschuhe, die schon von Weitem riechen, wenn etwas faul ist. Meistens sind sie es selbst.",
  "Bringt ihm Respekt entgegen. Und bringt einen Schuhlöffel mit. Man weiß nie, wie eng es wird."]),
 [("Das Angebot", ["Der Don hat mir ein Angebot gemacht. Ich soll seine Lackschuhe polieren, und dafür passiert meiner Wäscheklammer nichts. Kinder, ich hänge an dieser Klammer. Wörtlich."]),
  ("Der Verräter", ["Jemand aus der Familie hat geredet! Es war ein Halbschuh. Mit seiner Zunge konnte er noch nie umgehen. Jetzt steht er ganz hinten im Regal, neben den Schlittschuhen, und dort ist es sehr still."]),
  ("Letzter Wille", ["Der Don verteilt sein Erbe. Die Einlegesohlen bekommt die Hydra, den Schuhspanner bekommt der Baron, und mir vermacht er seine Schnürsenkel. Ich bin gerührt. Ich habe zwar keine Füße, aber die Geste sitzt."])],
 ("Unter der Einlegesohle", ["In seinem linken Schuh steckte ein Zettel unter der Einlegesohle. Ich habe ihn mit ausgestrecktem Zipfel gelesen: „Stell alles einfach vor die Tür, mein Lieber, da steht es gut. Hochachtungsvoll, G. U.“", "Jetzt wisst ihr, warum man bei euch immer erst klettern muss, bevor man klingeln kann."]))
boss("stapelius", ("Der Gelehrte zwischen den Stapeln", [
  "Professor Stapelius ist ein hochgebildeter Mann. Er hat jedes Buch in diesem Haus gelesen, zumindest den Rücken. Die Stapel darüber hat er nämlich nie abgetragen.",
  "Berühmt wurde er mit dem Gesetz vom Kleiderstuhl: Ein Pullover, der einmal auf dem Stuhl liegt, bleibt dort, bis er von einem anderen Pullover bedeckt wird. Dafür hätte er beinahe einen Preis bekommen. Die Urkunde liegt irgendwo links unten.",
  "Lasst euch bloß nicht in ein Gespräch verwickeln. Er fängt immer mit „Nur ganz kurz“ an, und danach ist Mittwoch."]),
 [("Die Theorie", ["Der Professor behauptet, Ordnung sei nur ein Sonderfall der Unordnung. Ich habe eine halbe Stunde darüber nachgedacht und dann entschieden, dass er einfach keinen Locher hat."]),
  ("Die Ausgrabung", ["In der dritten Schicht hat er seine eigene Brille wiedergefunden. In der vierten fand er die Ersatzbrille und in der fünften ein Butterbrot. Er hat alle drei datiert. Das Butterbrot war am ältesten."]),
  ("Prüfungsangst", ["Er ist nervös, denn ihr nähert euch dem letzten Stapel. „Da ist nichts“, sagt er, „nur die Steuer.“ Von welchem Jahr, wollte ich wissen. Da hat er angefangen zu weinen, und zwar chronologisch."])],
 ("Die Fußnote", ["Ganz unten auf dem Schreibtisch lag seine Doktorarbeit: „Über das spätere Aufräumen unter besonderer Berücksichtigung des Übermorgens“. In der letzten Fußnote bedankt er sich bei seiner Doktormutter. Sie heißt Prof. Dr. G. Unordnung.", "Sie unterrichtet also auch noch! Und so wie es hier aussieht, sind ihre Vorlesungen sehr gut besucht."]))
boss("abflussnixe", ("Das Lied aus dem Rohr", [
  "Früher sang die Nixe am großen Fluss und hat ganze Schiffe auf die Felsen gelockt. Dann wurde der Fluss begradigt, und sie zog in die Badewanne. Man muss mit der Zeit gehen, und hier gibt es warmes Wasser.",
  "Sie hat das schönste Haar, das ich je gesehen habe. Ich habe es allerdings überall gesehen: am Beckenrand, an der Seife und einmal, Kinder, auf einem Käsebrot.",
  "Wenn ihr sie singen hört, dann haltet euch die Ohren zu. Wer ihr lauscht, bleibt zwei Stunden in der Wanne liegen und kommt als Rosine wieder heraus."]),
 [("Der Verehrer", ["Sir Kalkulus wollte bei ihr einziehen. Er hat ihr eine Kette geschenkt, und daran hing der Stöpsel. Sie hat höflich abgelehnt. Er sei ihr zu verkrustet, hat sie gesagt, und außerdem dusche er."]),
  ("Die Gesangsstunde", ["Sie gibt jetzt Gesangsstunden für die Quietscheenten. Es sind sieben Enten, und sie treffen zusammen einen Ton. Es ist immer derselbe. Aber sie treffen ihn mit Überzeugung."]),
  ("Es gluckert", ["Hört ihr das? Der Abfluss gluckert vor Glück! Er hat sich bei mir bedankt und gefragt, wie die Welt oben inzwischen aussieht. Ich habe gesagt: sauberer. Er wollte es nicht glauben."])],
 ("Was im Rohr steckte", ["Tief unten im Rohr steckte eine Haarbürste, und daran war ein Kärtchen gebunden: „Ein Haar mehr oder weniger, wer merkt das schon? Deine Freundin G. U.“", "Neunhundert Haare später hat es dann doch jemand gemerkt. So arbeitet sie immer, Kinder. Sie fängt mit einem einzigen an."]))
boss("unordnung", ("Die dritte Schublade", [
  "So, Kinder. Jetzt sitzt ihr wieder genau dort, wo wir angefangen haben. Nur habt ihr dieses Mal vorher gewischt. Ich bin sehr stolz auf euch.",
  "Ihr wisst inzwischen, wo sie wohnt. Sie sitzt in der dritten Schublade zwischen den Gummibändern, den leeren Batterien und dem Schlüssel, zu dem es keine Tür gibt. Man nennt sie die Große Unordnung.",
  "Und nun muss ich euch etwas gestehen, das ich schon sehr lange mit mir herumtrage. Das allererste „Später“ in diesem Haus stammt nicht von euch. Es stammt von mir. Damals, in Zimmer 412, fiel ein Tropfen Rotwein auf mich, und ich sagte: „Das kann man auch später auswaschen.“ Da hat sie mich gehört. Seitdem ist sie bei mir geblieben, und ich habe sie hierhergebracht.",
  "Geht jetzt und macht es wieder gut. Tut es für mich und für alle, die irgendwo in einer Ecke liegen und warten."]),
 [("Sie kennt eure Namen", ["Hört ihr, wie sie nach euch ruft? Sie klingt gar nicht böse. „Setzt euch doch“, sagt sie, „das läuft euch nicht weg.“ Das ist ihr ganzer Zauber, Kinder. Mehr hat sie nicht. Aber ich gebe zu, der Sessel sieht wirklich bequem aus."]),
  ("Alte Bekannte", ["Ihr glaubt nicht, wer gerade vor der Tür steht! Der Drache, der Ritter und die Hydra wollen euch helfen. Der Baron hat der Hydra sogar ihre Socke zurückgegeben. Sie ist ein wenig knusprig, aber die Geste zählt.", "Entschuldigt, mir ist da etwas ins Auge geflogen. Das müssen Pollen sein. Die Königin steht nämlich auch draußen."]),
  ("Sie wird kleiner", ["Merkt ihr es auch? Mit jedem Ding, das seinen Platz findet, wird sie ein Stück kleiner. Inzwischen passt sie schon in eine Streichholzschachtel. Sie sieht darin fast niedlich aus, wenn man nicht weiß, was sie mit den Teelöffeln gemacht hat."])],
 ("Was am Ende übrig bleibt", [
  "Hört ihr, wie still es ist? Die Schublade ist zu. Sie ist wirklich ganz zu! Ich hänge hier seit dreißig Jahren und wusste nicht, dass sie das kann.",
  "Ich habe vorhin noch kurz mit ihr gesprochen. Sie ist gar nicht böse, wisst ihr. Sie wohnt einfach überall dort, wo Menschen leben. Sie wohnt da, wo gekocht, gelacht und getobt wird und wo abends jemand lieber auf dem Sofa sitzt, als den Besen zu holen. Ein Haus ganz ohne sie ist kein Zuhause. Es ist ein Möbelhaus.",
  "Deshalb wird sie eines Tages wiederkommen. Sie wird ganz klein anfangen, mit einem Teelöffel, der nicht in der Schublade liegt. Aber ihr wisst ja jetzt, wie es geht. Und am stärksten wart ihr immer dann, wenn ihr es zusammen gemacht habt.",
  "Der Wirt hat mich heute gewaschen, und zwar mit Weichspüler. Der Rotweinfleck ist nach all den Jahren endlich herausgegangen. Ich rieche wieder wie Zimmer 412. Danke, Helden."]))

G["haus_frei"] = ("Das befreite Haus", [
 "Kommt einmal alle ans Fenster! Ihr müsst schon näher kommen, sonst seht ihr es nicht. Und fasst bitte nicht an die Scheibe, die ist frisch geputzt.",
 "Vom Dachboden bis zum Keller weht in jedem Zimmer eure Fahne. Die in der Küche ist genau genommen ein Geschirrtuch, aber es hat sich freiwillig gemeldet, und ich habe selten einen Stoff so stolz flattern sehen.",
 "Ich wohne seit über dreißig Jahren hier, und heute Nacht war es zum ersten Mal ganz still im Haus. Nur der Kühlschrank hat kurz gebrummt und sich sofort entschuldigt.",
 "Natürlich kommen die Bosse eines Tages wieder. Staub hat noch nie eine Einladung gebraucht. Aber ab heute wissen sie, wer hier wohnt."])

# Nach dem n-ten verschiedenen Boss verrät Opa Feudel mehr
G.update(LOEFFEL)
GEHEIMNIS = ["geheimnis1", "geheimnis2", "geheimnis3", "geheimnis4", "geheimnis5", "geheimnis6"]
G["geheimnis1"] = ("Das Geheimnis, Teil 1", ["Den ersten Boss habt ihr also geschafft. Ich halte mein Wort, auch wenn ich ehrlich gesagt nicht damit gerechnet hatte, dass ich es muss.", "In der Nacht, in der alle Bosse erwachten, lief jemand barfuß durch das Haus. Ich habe die Schritte genau gehört. Und immer, wenn einer von euch gerade aufräumen wollte, flüsterte eine Stimme: „Setz dich doch erst einmal hin.“ Ihr habt euch dann auch hingesetzt. Jedes Mal."])
G["geheimnis2"] = ("Das Geheimnis, Teil 2", ["Das war der zweite Boss! Zur Feier des Tages hat der Wirt eine Runde Leitungswasser ausgegeben. Man merkt, dass er es ernst meint.", "Dafür verrate ich euch noch etwas: Die Person, die ihr sucht, braucht keine Waffen. Ihr genügt ein Stuhl. Am Montag hängt dort ein einzelner Pullover, und am Mittwoch sind es schon drei. Am Freitag ist der Stuhl verschwunden, und alle fragen sich, seit wann ihr so einen großen Teddybären habt."])
G["geheimnis3"] = ("Das Geheimnis, Teil 3", ["Damit ist die Hälfte geschafft! Ich muss euch etwas beichten: Ich hatte zwei Taler gegen euch gesetzt. Der Schwamm hat gewonnen und saugt sich seitdem voll vor Stolz.", "Nun hört gut zu. Sie wohnt schon viel länger hier als alle Bosse zusammen, und sie ist auch nicht eingebrochen. Jemand hat sie mitgebracht. Es war jemand, den ihr kennt."])
G["geheimnis4"] = ("Das Geheimnis, Teil 4", ["Vier Bosse sind besiegt, und die übrigen werden langsam nervös. Der Müllionär hat angeblich schon einen Koffer gepackt. Als er fertig war, waren darin vier weitere Koffer.", "Ich habe heute Nacht schlecht geträumt. Ich war wieder in Zimmer 412, und jemand hielt ein Glas Rotwein über mich. Und dann fiel mir ein, was ich damals gesagt habe. Fragt mich morgen noch einmal danach. Oder besser übermorgen. Oder, ach, ihr wisst schon. Später."])
G["geheimnis5"] = ("Das Geheimnis, Teil 5", ["Das war Nummer fünf! Wenn ihr noch einen schafft, erzähle ich euch alles.", "Kennt ihr die Schublade, die immer klemmt? Ich meine die, in die man schnell alles hineinwirft, wenn es an der Tür klingelt. Jedes Haus hat so eine. Tut mir bitte den Gefallen und legt einmal das Ohr daran. Und wenn sie „Herein!“ sagt, dann geht nicht hinein."])
G["geheimnis6"] = ("Das Geheimnis, Teil 6", ["Ihr habt sechs verschiedene Bosse besiegt, und mir gehen die Ausreden aus. Ich hatte noch eine mit einem Zahnarzttermin, aber die glaubt mir als Lappen keiner.", "Sie heißt die Große Unordnung. Sie sitzt in der dritten Schublade und wartet auf euch. Unter „Team“ könnt ihr sie jetzt herausfordern.", "Ruht euch vorher gut aus, und bringt einen Müllsack mit. Nehmt am besten einen großen. Nehmt am besten die ganze Rolle."])

ANEKDOTEN = [
 ("Der Opernsänger", ["Im Hotel habe ich einmal einen berühmten Tenor abgetrocknet, und er hat dabei gesungen. Beim hohen C ist mir vor Rührung eine Naht geplatzt. Ihm auch, aber er hat es erst auf der Bühne gemerkt."]),
 ("Der Schwamm von nebenan", ["Neben mir hängt ein Schwamm. Er ist ein wunderbarer Zuhörer und saugt alles auf, was man ihm erzählt. Sobald ihn aber jemand drückt, kommt alles wieder heraus. Seitdem weiß das ganze Wirtshaus, dass ich zur Hälfte aus Polyester bin."]),
 ("Kalkulus wollte ins Museum", ["Sir Kalkulus hat sich einmal beim Heimatmuseum als Ausstellungsstück beworben. Man hat ihm sehr freundlich abgesagt. Man habe bereits einen Wasserkocher, und der könne wenigstens etwas."]),
 ("Der längste Tag", ["Im Hotel gab es einen Gast, der vierzehn Handtücher am Tag verbraucht hat. Wir mussten einen Schichtdienst einführen und haben den Waschlappen zum Betriebsrat gewählt. Er war der Einzige von uns, der sich vor keinem Gesicht gefürchtet hat."]),
 ("Das Rennen", ["Der Staubdrache und der Saugroboter sind einmal um die Wette gelaufen. Der Roboter lag weit vorn, dann traf er auf ein Ladekabel und hat es aufgegessen. Der Drache besitzt bis heute den Siegerpokal. Es ist ein Eierbecher, aber das sagt ihm keiner."]),
 ("Warum der Wirt „Anfassen heißt putzen“ sagt", ["Früher stand hier auf dem Schild „Bitte nicht anfassen“, und natürlich hat jeder alles angefasst. Seit dort „Anfassen heißt putzen“ steht, laufen die Gäste mit den Händen in den Hosentaschen herum. Sie trinken jetzt mit Strohhalm."]),
 ("Die Hydra beim Schuster", ["Die Sockenhydra wollte einmal Schuhe kaufen. Der Verkäufer fragte sie nach ihrer Größe, und sie antwortete: „Ja.“ Er hat an diesem Tag den Umsatz seines Lebens gemacht und danach sofort den Beruf gewechselt."]),
 ("Der Krieg der Schwämme", ["Eines Tages stritten sich die Schwämme darüber, welche Seite die bessere ist, die gelbe oder die grüne. Es gab Lager, es gab Parolen, und am Ende weinte eine Teflonpfanne. Erst nach Wochen fiel ihnen auf, dass jeder von ihnen beide Seiten hat."]),
 ("Der Baron im Urlaub", ["Der Baron von Fettfleck war einmal im Urlaub, und zwar im Raclettegerät. Er schwärmt noch heute davon. „Acht Pfännchen, alle mit Blick auf den Käse!“, sagt er dann. Nur die Nachbarn seien schrecklich gewesen. Es waren Silberzwiebeln."]),
 ("Ein Rat vom alten Lappen", ["Wollt ihr wissen, wie man so alt wird wie ich? Lasst euch regelmäßig auswringen, hängt so viel herum, wie ihr könnt, und steigt niemals mit einer roten Socke in dieselbe Trommel. Ich habe den Rat einmal nicht befolgt und war drei Monate lang ein rosa Lappen."]),
 ("Der Löffel", ["In diesem Haus gab es einmal dreizehn Teelöffel, und heute sind es noch sieben. Ich möchte niemanden verdächtigen. Aber gestern hat der Mülleimer beim Zuklappen geklimpert und dann sehr schnell das Thema gewechselt."]),
 ("Als das Licht ausging", ["Als einmal der Strom ausfiel, saßen alle Bosse mit einer Kerze im Flur und spielten Karten. Der Müllionär hat jede Runde gewonnen, denn er hatte noch Karten im Ärmel. Sie waren von 1987 und gehörten zu einem anderen Spiel."]),
 ("Die Hexe und der Knoblauch", ["Es gab hier einmal einen Abend mit sehr viel Knoblauch. Die Filterhexe hat danach drei Tage lang geweint. Ich wollte sie trösten, aber sie sagte nur, es sei köstlich gewesen, und fragte, ob noch Reste da sind."]),
 ("Meine große Liebe", ["In Zimmer 414 hing eine wunderschöne Frotteedame mit Kapuze. Wir sahen uns immer nur dienstags auf dem Wäschewagen. Eines Tages hat sie ein Gast aus Bielefeld in seinen Koffer gesteckt. Seitdem behaupte ich, dass es Bielefeld gibt. Irgendwo muss sie ja sein."]),
 ("Warum Socken verschwinden", ["Alle fragen sich, wohin die Socken gehen. Niemand fragt sich, wovor sie weglaufen. Riecht einmal in Ruhe an eurem Turnschuh, und dann reden wir weiter."]),
 ("Der Wischmopp mit Diplom", ["Hier hat einmal ein Mopp gearbeitet, der Bodenkunde studiert hatte. Er hat sehr klug über Schmutz gesprochen, aber angefasst hat er ihn nie. Heute ist er Unternehmensberater und verdient das Dreifache."]),
]
for n, a in enumerate(ANEKDOTEN, 1):
    G[f"anekdote{n}"] = a

# {b} ist der Name eines selbst gebauten Bosses. Weil das Geschlecht unbekannt ist, steht er nie mit „er“ oder „sie“ im Satz.
G["vor:eigen"] = ("Ein neuer Name", ["{b}? Den Namen höre ich zum ersten Mal, und ich kenne hier jeden Fleck persönlich!", "Oder wartet, ein Mopp aus der Nachbarschaft hat davon einmal erzählt. Er hat dabei am ganzen Stiel gezittert. Ich dachte damals, er sei nur frisch ausgewrungen.", "Da habt ihr euch also einen eigenen Feind gesucht, Kinder. So etwas tun nur die ganz Mutigen. Oder die Leute, die eine sehr lange Liste am Kühlschrank hängen haben."])
G["mitte:eigen:1"] = ("Erste Risse", ["Ich habe mich ein wenig umgehört. {b} schläft schlecht, seit ihr da wart. Das weiß ich vom Kopfkissen, und Kopfkissen lügen nicht. Sie liegen nur herum."])
G["mitte:eigen:2"] = ("Gerüchte am Tresen", ["Der Staubdrache lässt schön grüßen. Er ist froh, dass ihr gerade anderswo beschäftigt seid. {b} soll letzte Nacht in drei Sprachen geflucht haben. Eine davon kannte nicht einmal das Wörterbuch."])
G["mitte:eigen:3"] = ("Es knirscht", ["Jetzt fehlt nur noch ein kleines Stück! {b} hat vorhin beim Wirt gefragt, ob hier noch ein Zimmer frei ist. Der Wirt hat Nein gesagt. Wir haben sieben freie Zimmer, aber er hat auch seinen Stolz."])
G["nach:eigen"] = ("Einer weniger", ["{b} ist Geschichte! Der Wirt hat den Namen an die Tafel geschrieben und feierlich durchgestrichen. Danach hat er die Tafel gewischt. Er ist in letzter Zeit richtig ehrgeizig geworden.", "So etwas haben wir nicht einmal im Hotel erlebt, Kinder. Und dort hat einmal jemand ein Pony mit aufs Zimmer genommen."])

BRIEFE = [
 ["Sehr geehrte Helden,", "seit Tagen warte ich hier auf euch. Ich habe mir extra die Zähne geputzt und meinen bösesten Blick geübt. Kommt denn heute noch jemand?", "Mit abnehmender Hochachtung, {b}"],
 ["Liebe Helden,", "ich möchte ja nicht drängeln. Aber ich habe jetzt angefangen, mich häuslich einzurichten. Die Gardinen sind bestellt, und nächste Woche kommt der Mann fürs Internet.", "Es grüßt euer Untermieter {b}"],
 ["An die sogenannten Helden,", "aus lauter Langeweile habe ich heute gegen mich selbst gekämpft. Es steht unentschieden. Morgen gibt es ein Rückspiel, und ich habe schon jetzt Angst vor mir.", "Gähnend, {b}"],
 ["Hallo?", "Ist dieses Ding hier an? Ich drohe euch! Hört ihr mich? Ich drohe euch wirklich ganz furchtbar! Falls ihr gerade beschäftigt seid, kann ich auch um halb fünf noch einmal drohen.", "Gezeichnet: {b}, Schrecken der Nacht (Termine nach Absprache)"],
 ["Werte Gastgeber,", "vielen Dank für den angenehmen Aufenthalt. Ich vergebe fünf von fünf Sternen: ruhige Lage, gewachsene Atmosphäre und keinerlei Störung durch Putzpersonal.", "Ich komme gern wieder, denn ich war nie weg. {b}"],
 ["Liebe Helden,", "weil ihr nicht kommt, habe ich jetzt ein Hobby. Ich töpfere. Das hier sollte eigentlich ein Totenkopf werden, aber alle sagen, es sei eine sehr schöne Obstschale.", "Kreativ, aber gekränkt, {b}"],
 ["Einladung!", "Am Samstag feiere ich meine Einweihung. Bringt bitte Kuchen mit, aber auf keinen Fall einen Lappen. Beim letzten Mal hat das die Stimmung ruiniert und danach mich.", "Herzlich, {b}"],
 ["Letzte Mahnung!", "Wenn ihr nicht bald kommt, muss ich mir andere Helden suchen. Die Nachbarn machen einen sehr netten Eindruck, und sie haben sogar einen Dampfreiniger. Das erwähne ich nur ganz nebenbei.", "Beleidigt, {b}"],
]
for n, t in enumerate(BRIEFE, 1):
    G[f"brief{n}"] = ("Post von {b}", t)

WORTE_EIGEN = ["Euer Gegner mustert euch von oben bis unten. Beeindruckt wirkt er noch nicht.", "Das hat gesessen! Er tut so, als wäre er nur gestolpert.", "Er schwitzt und schaut ganz unauffällig zur Tür. Schon zum vierten Mal.", "Er wackelt! Noch ein Stups, und er klappt zusammen wie ein Bügelbrett."]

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
