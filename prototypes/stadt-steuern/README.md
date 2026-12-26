# Stadt: Fahrzeuge selbst steuern oder mitfahren (in Arbeit)

Dieser Zweig führt Zentrum, Berge, Stützpunkt, Bahn und beide Flughäfen zusammen. `tools/zusammenbauen.sh <projektordner>` legt den Code
aller Teile über einen Ordner mit den Assets; `stadt-steuern` kommt zuletzt und gilt vor gleichnamigen Dateien der anderen Ordner.
`src/flughud.gd` und `src/bahn_hud.gd` werden nicht mehr gebraucht, `fahr_hud.gd` ersetzt beide.

Geprüft ohne Bild: Platzrunden, Flugverkehr zwischen beiden Flughäfen, Übernahme im Flug, Bahnhofstests. Noch nicht geprüft: Autos, Schneefahrzeuge, Militärfahrzeuge, Bilder.

## Was da ist
- `fahr_spieler.gd`, `fahr_hud.gd`: Einsteigen (E), selbst steuern oder fahren lassen (T), Platz wechseln (1 bis 9), Kamera (C), Hilfe (H).
  Klassenkette: `StadtPlayer` ← `FahrSpieler` ← `FlugSpieler` ← `BahnSpieler`.
- `flugzeug.gd`, `autopilot.gd`, `linienpilot.gd`, `rollspur.gd`, `flugverkehr.gd`: Flugzeuge rollen, starten, fliegen, landen und parken allein.
  `flugverkehr.gd` ist noch in keiner Szene eingebunden.
- `zug.gd`, `bahn_spieler.gd`: Züge allein, mitfahren oder während der Fahrt übernehmen.
- `fahr_auto.gd`: jedes Auto der Straßen fahren; mit T reiht es sich wieder in den Verkehr ein.
- `strassen_auto.gd`, `strassen_verkehr.gd`: kleine Ergänzungen dafür (Gruppe, `nimm`, `reihe_ein`, Anhalten).
- `fahr_koerper.gd`, `schnee_fahrzeug.gd`: Fahrphysik für Autos, Schneemobile und Pistenraupen.
- `entwurf/`: überholte Zwischenstände, werden nicht benutzt.

## Schnittstelle für Fahrzeuge (Gruppe `fahrzeuge`)
- Felder: `titel`, `laenge`, `hoehe`, `plaetze` (je `name`, `art` fahrer/mitfahrer/schuetze, `pos`, `dreh`, `ausstieg`; wahlweise `blick`, `knoten`, `fest`, `neigung`), wahlweise `kamera`
- `selbst_steuern(an) -> String` (leer = geklappt, sonst der Grund), `darf_aussteigen() -> String`
- `eingabe(e, dt)`: `gas`, `lenken` (+ rechts), `bremse`, `stick`, `pedal`, `schub`, `turm`, `feuer`, `ziel`
- `hilfe()`, `werte()`, `taste(k) -> bool`; wahlweise `eingestiegen`, `ausgestiegen`, `ausstieg(i)`, `steuerplatz()`, `begruessung()`, `warnung()`, `boden()`

## Nächste Schritte
1. Klassenliste neu einlesen, starten, Fehler beheben; `flugtest.gd`, `flughafentest.gd`, `bahntest.gd` laufen lassen.
2. `Flugverkehr` in den Flughafen einbinden, Rundflug und Übernahme mitten im Flug testen.
3. Autos in `strassen.tscn` testen, Augenhöhen je Modell per Bild prüfen.
4. Bilder prüfen, kurzes Video für Chris, dann die anderen Threads informieren.
