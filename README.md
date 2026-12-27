# Heldenhaus

Der Haushalt als Rollenspiel: Quests abhaken, Punkte sammeln, aufsteigen. Gespielt wird als Team in der Android-App, Home Assistant hält den gemeinsamen Spielstand und zeigt ihn an.

## Einrichten

1. Im Marketplace von Home Assistant (früher HACS) dieses Repository als Integration hinzufügen und installieren, dann Home Assistant neu starten.
2. Unter „Geräte & Dienste“ die Integration **Heldenhaus** hinzufügen.
3. `Heldenhaus.apk` auf jedem Handy installieren, die https-Adresse von Home Assistant eingeben und mit dem eigenen Zugang anmelden. Der Zugang bestimmt den Helden.

## Für Automationen

Die Aktion `heldenhaus.quest_oeffnen` holt eine Aufgabe sofort hervor:

```yaml
action: heldenhaus.quest_oeffnen
data:
  name: Trockner leeren
```

## Rechtliches

Symbole: [game-icons.net](https://game-icons.net), CC BY 3.0. Schriften: Cinzel und Spectral, SIL Open Font License.
Von Nils Oldenburg · Nordlogic
