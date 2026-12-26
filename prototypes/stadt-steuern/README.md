# Stadt: Fahrzeuge selbst steuern oder mitfahren (in Arbeit)

Dieser Zweig führt Zentrum, Berge, Stützpunkt, Bahn und beide Flughäfen zusammen. `tools/zusammenbauen.sh <projektordner>` legt den Code
aller Teile über einen Ordner mit den Assets; `stadt-steuern` kommt zuletzt und gilt vor gleichnamigen Dateien der anderen Ordner.
`src/flughud.gd` und `src/bahn_hud.gd` werden nicht mehr gebraucht, `fahr_hud.gd` ersetzt beide.

Bedienung, Klassen, Schnittstelle und Prüfwerkzeuge: [docs/steuern.md](docs/steuern.md). Befunde: [production/qa/qa-log.md](production/qa/qa-log.md).
Noch nicht geprüft: Autos (To-do Punkt 17).

## Was da ist
- `fahr_spieler.gd`, `fahr_hud.gd`: Einsteigen (E), selbst steuern oder fahren lassen (T), Platz wechseln (1 bis 9), Kamera (C), Hilfe (H).
  Klassenkette: `StadtPlayer` ← `FahrSpieler` ← `FlugSpieler` ← `BahnSpieler`.
- `flugzeug.gd`, `autopilot.gd`, `linienpilot.gd`, `rollspur.gd`, `flugverkehr.gd`: Flugzeuge rollen, starten, fliegen, landen und parken allein.
  In `umland.tscn` pendeln sie zwischen Berg und Strand.
- `zug.gd`, `bahn_spieler.gd`: Züge allein, mitfahren oder während der Fahrt übernehmen.
- `fahr_auto.gd`: jedes Auto der Straßen fahren; mit T reiht es sich wieder in den Verkehr ein.
- `strassen_auto.gd`, `strassen_verkehr.gd`: kleine Ergänzungen dafür (Gruppe, `nimm`, `reihe_ein`, Anhalten).
- `wegsuche.gd`: Weg vom Stellplatz zur Strecke, auch für `militaer/mil_route.gd`.
- `fahr_koerper.gd`, `schnee_fahrzeug.gd`: Fahrphysik für Autos, Schneemobile und Pistenraupen.
- `entwurf/`: überholte Zwischenstände, werden nicht benutzt.
