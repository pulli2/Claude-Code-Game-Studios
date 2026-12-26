# Militärstützpunkt (Stand 26.12.2026)

Gelände 320 x 480 m an der Weststraße, Weltlage (410, 0, -1770), Tor zur Straße. Eigene Szene zum Ausprobieren: `src/militaer.tscn` (F6).
In der Karte steht er in `src/strassen.tscn`; dort hält `MilStuetzpunkt.freihalten` Bäume, Büsche und Leitpfosten und `halme_frei` die Wiese von der Fläche fern.

## In eine andere Szene einsetzen
    var s := MilStuetzpunkt.new()
    s.position = MilStuetzpunkt.ORT   # Weltmeter der Karte, in einer Teilszene deren Ursprung abziehen
    add_child(s)
    s.bauen(zeit)                      # StadtTageszeit oder nichts; ohne Uhr bleiben die Außenlampen aus

## Dateien
| Datei | Inhalt |
|---|---|
| `tools/militaer_plan.py` | **Lageplan, die eine Quelle**: Straßen, Bodenkarten, Höhen, Gebäude, Fahrzeuge, Ausrüstung, Zaun, Lampen, Soldaten und ihre Wege. Schreibt `src/militaer/plan.json` und `assets/militaer/boden_*` |
| `src/militaer/stuetzpunkt.gd` | stellt alles auf, Kollision, Sichtweiten, Licht |
| `src/militaer/mil_boden.gd`, `shaders/militaer_boden`, `_gras`, `_strich` | Gelände mit Beton, Asphalt, Schotter, Matsch, Gras, Markierungen und Halmen |
| `src/militaer/mil_soldaten.gd`, `shaders/uniform` | Personen der Stadt im Feldanzug mit Helm, Mütze, Weste, Gewehr. `subsurf_scatter` ist aus, es füllt sonst den Grafikspeicher |
| `src/militaer/mil_fahrzeug.gd`, `mil_laufwerk`, `mil_fahrer`, `mil_waffe` | Fahrzeuge mit Fahrphysik, Alleinfahrt, Turm |
| `blender/militaer/*.py` | alle Modelle, zum Beispiel `python3 blender/militaer/haeuser.py assets/militaer stab`; mit `schnell` ohne gebackene Schatten |
| `blender/militaer/abnutzung.py`, `blech.py` | eigene Texturen für Gebrauchsspuren und Blech |

## Neu erzeugen und prüfen
    python3 tools/militaer_plan.py assets/militaer src/militaer
    godot --headless --import
    godot --headless --fixed-fps 60 -s tools/militaertest.gd      # 12 Prüfungen, rund 15 s
    godot -s tools/milstuetzschau.gd -- <ausgabe> 15.5 alle       # feste Kameras, zweite Angabe ist die Uhrzeit

Texturen und Modelle liegen nicht im Repo, sondern in `stadt/militaer/militaer_assets.zip` im Projektordner. Zusätzlich nötig: Pflanzen, Menschen und Texturen der Stadt.

## Schnittstelle zum Fahren (mit dem Thread „Flugzeuge und Züge steuerbar machen“ abgestimmt)
Spielerseite: `FahrSpieler`, Zweig `claude/project-thread-16skiq`. Jedes Fahrzeug ist in der Gruppe `fahrzeuge` und hat:
`titel`, `laenge`, `hoehe`, `plaetze` (name, art fahrer/mitfahrer/schuetze, pos, dreh, ausstieg, freiwillig blick und knoten),
`selbst_steuern(an) -> String`, `eingabe(e, dt)` (gas, lenken + = rechts, bremse, turm, feuer), `darf_aussteigen() -> String`,
`hilfe()`, `werte()`, `taste(k) -> bool`, freiwillig `eingestiegen` und `ausgestiegen`. Vom Spieler belegt: E, T, 1 bis 9, C, H.

## Offen
- Schusseffekte und Klänge. Einsteigen, Selbstfahren und Mitfahren gehen (`stadt-steuern/docs/steuern.md`).
- Die Bildrate auf einer echten Grafikkarte ist nicht gemessen; je Blick 0,7 bis 2,8 Millionen Dreiecke und 350 bis 2500 Zeichenaufrufe.
- Türen der Gebäude sind fest geöffnet oder geschlossen.
