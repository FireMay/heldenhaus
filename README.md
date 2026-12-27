![Heldenhaus: Der Haushalt als Rollenspiel für Home Assistant](https://raw.githubusercontent.com/FireMay/heldenhaus/main/bilder/titel.jpg)

# Heldenhaus

Der Haushalt als Rollenspiel. Aus „Spülmaschine einräumen“ wird eine Quest, aus eurer Familie ein Team, und irgendwo unter dem Sofa schnarcht der Staubdrache.

Gespielt wird in einer Android-App, jeder auf seinem eigenen Handy. Euer Home Assistant bewahrt den gemeinsamen Spielstand auf und zeigt ihn auf Wunsch im Dashboard. Einen fremden Server oder ein zusätzliches Konto braucht ihr nicht.

> **In short:** Heldenhaus turns household chores into a co-op role-playing game. Home Assistant stores the shared progress, you play in an Android app. The app is currently available in German only.

## So sieht es aus

| Quests | Zusammen gemacht | Pool |
|:---:|:---:|:---:|
| <img src="https://raw.githubusercontent.com/FireMay/heldenhaus/main/bilder/quests.jpg" width="250" alt="Liste der offenen Quests mit Punkten und Sprüchen"> | <img src="https://raw.githubusercontent.com/FireMay/heldenhaus/main/bilder/zusammen.jpg" width="250" alt="Berta bestätigt, dass sie mit Anton gesaugt hat"> | <img src="https://raw.githubusercontent.com/FireMay/heldenhaus/main/bilder/pool.jpg" width="250" alt="Alle Aufgaben mit ihrem Rhythmus"> |
| **Neue Aufgabe** | **Held** | **Chronik** |
| <img src="https://raw.githubusercontent.com/FireMay/heldenhaus/main/bilder/aufgabe.jpg" width="250" alt="Eine eigene Aufgabe anlegen"> | <img src="https://raw.githubusercontent.com/FireMay/heldenhaus/main/bilder/held.jpg" width="250" alt="Held mit Stufe, Gold und Serie"> | <img src="https://raw.githubusercontent.com/FireMay/heldenhaus/main/bilder/chronik.jpg" width="250" alt="Nacherzählung der erledigten Aufgaben"> |

## Was schon geht

- **Quests:** erledigen, Punkte und Gold sammeln, aufsteigen. Wer eine lange liegen gebliebene Aufgabe erledigt, bekommt mehr Punkte.
- **Startpaket:** 40 fertige Aufgaben mit Sprüchen. Was es bei euch nicht gibt, tippt ihr weg.
- **Pool:** Erledigte Aufgaben kommen von selbst wieder, im festen Rhythmus, ab dem letzten Erledigen, zufällig oder nur bei Bedarf. Eigene Aufgaben könnt ihr mit eigenen Sprüchen anlegen.
- **Teamarbeit:** „Zusammen gemacht“ teilt die Punkte, sobald der andere zustimmt.
- **Schonzeit:** Pause bei Krankheit oder Urlaub, für einen oder für alle. Die Serie bleibt stehen, und danach wartet kein Berg.
- **Chronik:** Was ihr geschafft habt, leicht übertrieben nacherzählt. Vertippt? Eine halbe Stunde lang lässt es sich zurücknehmen.
- **Ohne Netz:** Abhaken geht auch im Keller. Die App trägt es nach, sobald sie wieder Verbindung hat.
- **Neu anfangen:** Punkte oder alles zurücksetzen. Den alten Stand könnt ihr eine Woche lang zurückholen.

Bis zu sechs Helden können mitspielen.

## Was noch kommt

Heldenhaus ist noch jung. Geplant sind Heldenklassen, ein Laden für das Gold, Beutekarten zum Sammeln, Bosse mit eigener Geschichte, Missionen fürs Team, Jahreszeiten und NFC-Aufkleber zum Abhaken.

## Das braucht ihr

- Home Assistant ab Version 2026.2 mit dem Marketplace (früher HACS)
- eine https-Adresse, unter der die Handys euer Home Assistant erreichen
- pro Person ein Handy ab Android 8 und einen eigenen Benutzer in Home Assistant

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

Für eigene Karten gibt es `sensor.heldenhaus_offene_quests` und für jeden Helden einen Sensor mit Stufe, Punkten, Gold und Serie.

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

## Eure Daten

Der Spielstand liegt nur in eurem Home Assistant. Die App spricht ausschließlich mit der Adresse, die ihr eingebt, und speichert die Anmeldung verschlüsselt auf dem Handy. Euer Passwort speichert sie nicht.

## Fehler oder Ideen?

Schreibt sie gern unter [Issues](https://github.com/FireMay/heldenhaus/issues). Hilfreich sind die Version der App (unten im Reiter **Held**) und die von Home Assistant.

## Rechtliches

Der Code steht unter der [MIT-Lizenz](LICENSE). Für Symbole und Schriften gelten eigene Lizenzen:

Symbole: [game-icons.net](https://game-icons.net), CC BY 3.0. Schriften: Cinzel und Spectral, SIL Open Font License.

Heldenhaus ist ein privates Projekt und gehört nicht zu Home Assistant.

Von Nils Oldenburg · Nordlogic
