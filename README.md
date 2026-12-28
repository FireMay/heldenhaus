![Heldenhaus: Der Haushalt als Rollenspiel für Home Assistant](https://raw.githubusercontent.com/FireMay/heldenhaus/main/bilder/titel.jpg)

# Heldenhaus

Der Haushalt als Rollenspiel. Aus „Spülmaschine einräumen“ wird eine Quest, aus eurer Familie ein Team, und irgendwo unter dem Sofa schnarcht der Staubdrache.

Gespielt wird in einer Android-App, jeder auf seinem eigenen Handy. Euer Home Assistant bewahrt den gemeinsamen Spielstand auf und zeigt ihn auf Wunsch im Dashboard. Einen fremden Server oder ein zusätzliches Konto braucht ihr nicht.

> **In short:** Heldenhaus turns household chores into a co-op role-playing game. Home Assistant stores the shared progress, you play in an Android app. The app is currently available in German only.

## So sieht es aus

| Quests | Boss | Beute |
|:---:|:---:|:---:|
| <img src="https://raw.githubusercontent.com/FireMay/heldenhaus/main/bilder/quests.jpg" width="250" alt="Offene Quests mit Punkten und Sprüchen, oben der Boss"> | <img src="https://raw.githubusercontent.com/FireMay/heldenhaus/main/bilder/boss.jpg" width="250" alt="Der Staubdrache mit Lebenspunkten und offenen Teilen"> | <img src="https://raw.githubusercontent.com/FireMay/heldenhaus/main/bilder/beute.jpg" width="250" alt="Eine gefundene Beutekarte"> |
| **Laden** | **Held** | **Chronik** |
| <img src="https://raw.githubusercontent.com/FireMay/heldenhaus/main/bilder/laden.jpg" width="250" alt="Belohnungen gegen Gold"> | <img src="https://raw.githubusercontent.com/FireMay/heldenhaus/main/bilder/held.jpg" width="250" alt="Held mit Stufe, Klasse und Kraft"> | <img src="https://raw.githubusercontent.com/FireMay/heldenhaus/main/bilder/chronik.jpg" width="250" alt="Ein Kapitel der Heldensage"> |
| **Opa Feudel erzählt** | **Eigene Bosse** | **Der Händler** |
| <img src="https://raw.githubusercontent.com/FireMay/heldenhaus/main/bilder/feudel.jpg" width="250" alt="Die Einführung, erzählt von Opa Feudel"> | <img src="https://raw.githubusercontent.com/FireMay/heldenhaus/main/bilder/eigenerboss.jpg" width="250" alt="Ein selbst gebauter Boss für die Renovierung"> | <img src="https://raw.githubusercontent.com/FireMay/heldenhaus/main/bilder/haendler.jpg" width="250" alt="Krämer Knisterbart mit seinen Waren"> |

<details><summary>Das Sammelalbum</summary>

<img src="https://raw.githubusercontent.com/FireMay/heldenhaus/main/bilder/album.jpg" width="250" alt="Album mit legendären und seltenen Karten">

</details>

## Was drinsteckt

**Aufgaben**

- **Startpaket:** 40 fertige Aufgaben mit Sprüchen. Was es bei euch nicht gibt, tippt ihr weg.
- **Pool:** Erledigte Aufgaben kommen von selbst wieder, im festen Rhythmus, ab dem letzten Erledigen, zufällig oder nur bei Bedarf. Eigene Aufgaben könnt ihr mit eigenen Sprüchen anlegen.
- **Quests vom Haus:** Automationen holen Aufgaben hervor, wenn zum Beispiel der Trockner fertig ist.
- **NFC-Aufkleber, freiwillig:** Aufkleber an den Mülleimer kleben, entsperrtes Handy dranhalten, Quest erledigt.
- **Ohne Netz:** Abhaken geht auch im Keller. Die App trägt es nach, sobald sie wieder Verbindung hat.

**Helden**

- **Fünf Klassen** mit Fachgebiet und eigener Kraft, ab Stufe 10 zehn Meisterklassen.
- **Beute:** 60 Karten zum Sammeln, Anlegen, Ausspielen und Tauschen. Einige gibt es nur in ihrer Jahreszeit.
- **Laden:** Gold gegen Ausschlafen, Filmwahl oder einen herrlich nutzlosen Titel. Was andere betrifft, müssen alle freigeben.
- **Begleiter und 20 Abzeichen.**

**Team**

- **Sechzehn Bosse** mit eigener Geschichte. Jeder steht für eine große Aufgabe in fünf Teilen, zwei kommen nur im Frühling und im Sommer, zwei nur im Herbst und zu Weihnachten.
- **Missionen:** Doppelschlag, 20 Minuten Blitzaktion und der Raubzug über die ganze Woche.
- **Zusammen gemacht** teilt die Punkte, sobald der andere zustimmt.
- **Kopfgeld und Rettung:** Gold auf ungeliebte Aufgaben setzen oder um Hilfe rufen.
- **Heldensage:** Jeden Montag schreibt sich ein neues Kapitel aus dem, was ihr wirklich geschafft habt.

**Geschichte**

- **Opa Feudel**, ein uralter Wischlappen mit bewegter Vergangenheit, führt durch das Abenteuer. Er erzählt vor, während und nach jedem Kampf und weiß mehr, als er zugibt.
- **Ein Geheimnis** lüftet sich Stück für Stück mit jedem neuen besiegten Boss.
- **Eigene Bosse:** Macht aus einem echten Großprojekt einen Gegner mit Namen, Bild und Geschichte.
- **Boss-Briefe:** Wer zu lange ignoriert wird, schreibt. Beleidigt.
- **Jahrbuch** mit Helden, Siegen und allen Geschichten, zum Drucken oder als PDF.

**Unsinn**

- **Streichkarten:** harmlos und freiwillig. Wer mitmacht, bekommt Gold.
- **Krämer Knisterbart** steht an manchen Wochenenden mit seltener Ware vor der Tür.
- **Gemeinsame Schatztruhe** für größere Wünsche.
- **Geheime Abzeichen**, über die hier nichts verraten wird.

**Fair bleibt es auch**

- **Keine Strafen, keine Rangliste.** Eine faule Woche kostet nichts.
- **Schonzeit** bei Krankheit oder Urlaub. Die Serie bleibt stehen, und danach wartet kein Berg.
- **Vertippt?** Eine halbe Stunde lang lässt sich eine Quest meist zurücknehmen.
- **Neu anfangen:** Punkte oder alles zurücksetzen. Den alten Stand könnt ihr eine Woche lang zurückholen.

Bis zu sechs Helden können mitspielen, allein geht es auch.

## Das braucht ihr

- Home Assistant ab Version 2026.2 mit dem Marketplace (früher HACS)
- eine https-Adresse, unter der die Handys euer Home Assistant erreichen
- pro Person ein Handy ab Android 8 und einen eigenen Benutzer in Home Assistant

## Euer Haus als Landkarte

<img src="https://raw.githubusercontent.com/FireMay/heldenhaus/main/bilder/karte.jpg" width="250" alt="Landkarte des Hauses mit besetzten und befreiten Ländern">

Jeder Raum ist ein Land, und in jedem sitzt ein Boss. Besiegt ihr ihn, wird das Land frei, und Quests von dort bringen mehr Gold. Eigene Bosse tauchen als Inseln im Meer auf.

- **Eure Räume:** Beim Einrichten fragt die App, ob ihr Keller, Dachboden, Garage, Waschküche, Kinderzimmer, Wintergarten, Garten, Büro oder ein zweites Bad habt. Karte, Bosse und Aufgaben richten sich danach.
- **Team-Quests:** Für alles, was man besser zu zweit macht. Jeder bekommt die vollen Punkte.
- **Bauplätze:** Auf befreiten Ländern baut ihr aus einer gemeinsamen Kasse in drei Stufen, vom Wirtshaus bis zur Sternwarte. Jedes Bauwerk bringt etwas anderes.
- **Verirrte Teelöffel:** Dreizehn sind verschwunden. Alle paar Tage taucht einer auf der Karte auf.
- **Gelangweilte Bosse:** Lasst ihr einen zu lange warten, macht er eure Quests schmutzig. Mit dem Finger wischen hilft.
- **Widget:** Offene Quests und Boss direkt auf dem Startbildschirm.

## Wie es gespielt wird

Alles wird im **[Handbuch](HANDBUCH.md)** erklärt: Quests, Klassen, Beute, Bosse, Laden und was zu tun ist, wenn etwas hakt. Dasselbe Handbuch steckt in der App hinter dem Fragezeichen.

## Installieren

### 1. Home Assistant vorbereiten

1. Im Marketplace oben rechts im Menü die benutzerdefinierten Repositories öffnen.
2. `https://github.com/FireMay/heldenhaus` eintragen, als Typ **Integration** wählen und hinzufügen.
3. **Heldenhaus** suchen, herunterladen und Home Assistant neu starten.
4. Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** nach **Heldenhaus** suchen und bestätigen.

### 2. App aufs Handy

<!-- APP -->
Eine fertige App zum Herunterladen gibt es hier noch nicht. Wer sich auskennt, kann sie selbst bauen: das Projekt in Android Studio öffnen und auf dem Handy starten. Nötig sind Java 17 und das Android SDK 36.
<!-- /APP -->

### 3. Losspielen

1. In der App die https-Adresse eures Home Assistant eingeben und mit dem **eigenen** Benutzer anmelden. Er bestimmt, welcher Held zu diesem Handy gehört.
2. Name und Helm aussuchen.
3. Der Erste wählt die Aufgaben aus dem Startpaket. Alle anderen steigen einfach ein.

## Im Dashboard anzeigen

![Dashboard-Karte mit offenen Quests, Helden und zuletzt besiegten Aufgaben](https://raw.githubusercontent.com/FireMay/heldenhaus/main/bilder/dashboard.jpg)

Die Karte ist freiwillig und nur zum Anschauen.

1. [`karte/zuhause-heldenhaus.js`](karte/zuhause-heldenhaus.js) in den Ordner `config/www` von Home Assistant kopieren.
2. Unter **Einstellungen → Dashboards**, Menü oben rechts, **Ressourcen**, die Adresse `/local/zuhause-heldenhaus.js` als **JavaScript-Modul** hinzufügen.
3. Im Dashboard eine manuelle Karte anlegen:

```yaml
type: custom:zuhause-heldenhaus
```

**Die Landkarte** bringt die Integration schon mit. Als Ressource die Adresse `/heldenhaus_karte/heldenhaus-landkarte.js` eintragen (JavaScript-Modul), dann diese Karte anlegen:

```yaml
type: custom:heldenhaus-landkarte
```

![Die Landkarte im Dashboard](https://raw.githubusercontent.com/FireMay/heldenhaus/main/bilder/landkarte-dashboard.jpg)

Für eigene Karten gibt es `sensor.heldenhaus_offene_quests`, `sensor.heldenhaus_boss`, `sensor.heldenhaus_befreite_lander` und für jeden Helden einen Sensor mit Stufe, Klasse, Punkten, Gold und Serie. Alle Aufgabennamen stehen als Attribut am ersten Sensor.

## Das Haus vergibt Quests

Automationen können eine Aufgabe sofort hervorholen, zum Beispiel wenn der Trockner fertig ist. Der Name muss genau so lauten wie im Pool. `binary_sensor.trockner` ersetzt ihr durch euren eigenen Sensor:

```yaml
alias: Trockner ist fertig
triggers:
  - trigger: state
    entity_id: binary_sensor.trockner
    from: "on"
    to: "off"
actions:
  - action: heldenhaus.quest_oeffnen
    data:
      name: Trockner leeren
```

## Das Haus spielt mit

Mit der Aktion `heldenhaus.ereignis` meldet ihr, was draußen los ist. Die Helden bekommen dann für ein paar Stunden einen passenden Bonus:

- `sonne`: mehr Gold für Wäsche, zum Beispiel wenn die Solaranlage viel liefert
- `gewitter`: mehr Schaden am Boss
- `regen`: mehr Punkte im Bereich Wohnen
- `frost`: mehr Punkte im Bereich Küche
- `vollmond`: öfter Beute

`sensor.solar_leistung` ersetzt ihr durch euren eigenen Sensor:

```yaml
alias: Sonnensegen
triggers:
  - trigger: numeric_state
    entity_id: sensor.solar_leistung
    above: 300
    for: "00:15:00"
actions:
  - action: heldenhaus.ereignis
    data:
      art: sonne
      stunden: 3
```

## Eure Daten

Der Spielstand liegt nur in eurem Home Assistant. Die App spricht ausschließlich mit der Adresse, die ihr eingebt, und speichert die Anmeldung verschlüsselt auf dem Handy. Euer Passwort speichert sie nicht.

## Fehler oder Ideen?

Schreibt sie gern unter [Issues](https://github.com/FireMay/heldenhaus/issues). Hilfreich sind die Version der App (unten im Reiter **Held**) und die von Home Assistant.

## Rechtliches

Der Code steht unter der [MIT-Lizenz](LICENSE). Für Symbole und Schriften gelten eigene Lizenzen:

Symbole: [game-icons.net](https://game-icons.net), CC BY 3.0. Schriften: Cinzel und Spectral, SIL Open Font License.

Heldenhaus ist ein privates Projekt und gehört nicht zu Home Assistant.

Von Nils Oldenburg · Nordlogic
