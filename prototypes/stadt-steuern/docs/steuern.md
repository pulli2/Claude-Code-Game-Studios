# Fahrzeuge selbst steuern oder mitfahren (Stand 26.12.2026)

Jedes Fahrzeug fährt von allein. Die Figur steigt mit E ein und entscheidet mit T jederzeit, ob sie steuert oder mitfährt, auch mitten in der Fahrt oder im Flug.

## Bedienung
| Taste | Wirkung |
|---|---|
| E | einsteigen, aussteigen. Wer mitfährt, lässt damit erst anhalten |
| T | selbst steuern oder mitfahren; stehend im Zug: ans Steuer |
| C | Von hinten (Standard in allen Fahrzeugen) oder innen; außen dreht die Maus die Kamera, das Mausrad ändert den Abstand. Beim Fahren schwenkt sie von selbst zurück. |
| 1 bis 9 | Platz wechseln (Fahrer, Kommandant, Richtschütze, Rückbank) |
| M | Karte der Straßen: Klick auf einen Ort oder eine Straße setzt das Ziel, Rechtsklick löscht es |
| L, F | im Auto: Licht, Hupe |
| H | Tastenhilfe, blendet sich nach 9 s aus |
| WASD, Leertaste | fahren und bremsen; Flugzeug: Höhen- und Querruder, Umschalt und Strg Schub, Q und R Seitenruder |

## Klassen
`StadtPlayer` (Laufen, Remy) ← `FahrSpieler` (Einsteigen, Kamera, Anzeige) ← `FlugSpieler` ← `BahnSpieler`. In der Stadt immer `BahnSpieler` verwenden.

| Fahrzeug | Klasse | fährt allein mit |
|---|---|---|
| Flugzeuge | `Flugzeug` | `Linienpilot`, Freigaben von `Flugverkehr` (Landungen vor Starts, höchstens drei Maschinen zugleich unterwegs) |
| Züge | `BahnZug`, `LinienZug` | Fahrplan und Blocksicherung der `Bahnlinie`; nach dem Abgeben wieder nach Plan |
| Militärfahrzeuge | `MilFahrzeug` | `MilFahrer` auf der Runde aus `MilRoute`, nur im Stützpunkt |
| Schneemobil, Pistenraupe | `SchneeFahrzeug` | Piste hinauf und hinunter |
| Autos | `FahrAuto` | Verkehr der Straßen (`reihe_ein`) |

## Autos, Karte und Ziel
- Jedes `StadtStrassenAuto` lässt sich nehmen, geparkt oder aus dem fahrenden Verkehr. `FahrAuto.aus(auto)` macht daraus ein Fahrzeug; wer es stehen lässt, findet es dort wieder. Geparkte Autos geben beim Ausparken nach.
- `FahrNavi` baut aus den Fahrwegen des Verkehrs einen Graphen (rund 5700 Punkte, 0,2 s beim ersten Gebrauch). Selbstfahrer sehen die Route auf der kleinen Karte (`FahrKarte`) und dürfen wenden. Auf Mitfahrt wechselt der Wagen an gemeinsamen Stücken den Fahrweg (`wechsle`), biegt an Einmündungen ab (`biege`) und hält am Ziel.
- Neue Orte für die Karte: `FahrNavi.ORTE`. Angezeigt werden nur Orte, an denen in der geladenen Szene eine Straße liegt.
- Der Verkehr bremst vor allem in `fussgaenger` und vor dem Fahrzeug der Figur (`_sammle`), auch vor Panzern und Jeeps.

`Wegsuche` findet den Weg vom Stellplatz zur Strecke um Häuser, Bäume und geparkte Fahrzeuge.

## Schnittstelle (Gruppe `fahrzeuge`), geprüft mit `FahrSpieler.pruefe(f)`
- Felder: `titel`, `laenge`, `hoehe`, `plaetze`, wahlweise `kamera` (Abstand außen)
- Platz: `name`, `art` (fahrer, mitfahrer, schuetze), `pos` (Augpunkt), `dreh`, `ausstieg`; wahlweise `blick`, `knoten` (bewegtes Teil), `fest`, `neigung`, `lukenblick` (Kopf im Freien), `verborgen` (Figur nicht zeigen)
- `selbst_steuern(an) -> String` (leer = geklappt, sonst der Grund), `darf_aussteigen() -> String`
- `eingabe(e, dt)`: `gas`, `lenken` (+ rechts), `bremse`, `stick`, `pedal`, `schub`, `turm`, `feuer`, `ziel`
- `hilfe()`, `werte()`, `taste(k) -> bool`; wahlweise `eingestiegen`, `ausgestiegen`, `ausstieg(i)`, `steuerplatz()`, `begruessung()`, `warnung()`, `boden()`
- Fährt das Fahrzeug allein und soll halten: in `darf_aussteigen()` anhalten, einen Text liefern und im Stand `spieler.aussteigen()` rufen

Nach dem Aussteigen wird die Figur erst drei Physikschritte später fest. Sonst stößt ihr Sprung nach draußen das Fahrzeug von innen weg.

## Zusammenbauen und prüfen
    tools/zusammenbauen.sh <projektordner>            # Code aller Stadtteile über die Assets legen
    python3 -I tools/menschen_vereinen.py <projektordner> <pakete.zip …>   # sonst fehlen Passanten
    python3 -I tools/masten_versetzen.py <assets/haus> <assets/haus>       # Vorfeldmasten aus dem Rollweg
    godot --headless --import .
    godot --headless --fixed-fps 60 -s tools/militaerfahrt.gd [-- <Name>]
    godot --headless --fixed-fps 60 -s tools/schneefahrt.gd [-- <Name>]
    godot --headless --fixed-fps 60 -s tools/linientest.gd -- hand         # Züge der Stadt, auch bedienen und mitfahren
    godot --headless --fixed-fps 60 -s tools/flugverkehrtest.gd -- umland 40
    godot --headless --fixed-fps 60 -s tools/rollwegtest.gd [-- strand]
    godot --headless --fixed-fps 60 -s tools/autofahrt.gd -- strassen      # Autos nehmen, fahren, abstellen
    godot --headless --fixed-fps 60 -s tools/navitest.gd -- strassen [von nach …]
    godot --fixed-fps 60 -s tools/steuerschau.gd -- <ausgabe> <strassen|militaer|bergland|bahn_welt|umland>
