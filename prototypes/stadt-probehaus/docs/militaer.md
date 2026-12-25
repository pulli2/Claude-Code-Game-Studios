# Militärstützpunkt: Zwischenstand (25.12.2026, angehalten)

**Achtung: Der Godot-Code ist noch nie gelaufen**, auch das Aussehen des Panzers ist noch nicht geprüft. Der erste
Godot-Import der Texturen brach nach 8 Minuten ohne Ergebnis ab (Zeitgrenze), Ursache noch offen.

| Datei | Stand |
|---|---|
| `blender/militaer/mil_kit.py` | Baukasten: gefaste Platten, Räder, Ketten, Kleinteile, gebackene Verschattung, glTF. Läuft. |
| `blender/militaer/kampfpanzer.py` | Kampfpanzer, eigener Entwurf. Erzeugt glb, json und AO-Karte in rund 40 s: `python3 blender/militaer/kampfpanzer.py assets/militaer` (braucht `bpy`) |
| `src/shaders/militaer.gdshader`, `src/militaer/mil_material.gd` | Tarnlack, Abrieb, Staub. Ungetestet. |
| `src/militaer/mil_laufwerk.gd` | Räder und einzeln laufende Kettenglieder. Ungetestet. |
| `src/militaer/mil_fahrzeug.gd`, `mil_fahrer.gd` | Fahrphysik, Luken, Licht, Alleinfahrt auf einer Strecke. Ungetestet. |
| `src/militaer/mil_waffe.gd`, `mil_geschoss.gd`, `mil_effekt.gd` | Turm, Schuss; die Effekte sind noch leer. Ungetestet. |
| `tools/milschau.gd` | Prüfbilder eines Fahrzeugs. Ungetestet. |

Offen: Schützenpanzer, kleiner Panzer, Lkw, Radpanzer, Geländewagen, Stützpunkt (320 x 480 m, Tor zur Stadt, eigene Szene),
Klänge, Soldaten, Prüfung. Texturen kommen aus den Stadt-Zips und von Poly Haven (CC0, 2K) und liegen nicht im Repo.

## Schnittstelle (mit dem Thread „Flugzeuge und Züge steuerbar machen“ abgestimmt)
Spielerseite: `FahrSpieler` in `src/fahr_spieler.gd`, Zweig `claude/project-thread-16skiq`, Ordner `prototypes/stadt-steuern`.
Jedes Fahrzeug ist ein Node3D in der Gruppe `fahrzeuge` mit Kollision auf Ebene 1 oder 2 und:
`titel`, `laenge`, `hoehe`, `plaetze` (name, art fahrer/mitfahrer/schuetze, pos, dreh, ausstieg, freiwillig blick und knoten),
`selbst_steuern(an) -> String`, `eingabe(e, dt)` (gas, lenken + = rechts, bremse, turm, feuer), `darf_aussteigen() -> String`,
`hilfe()`, `werte()`, `taste(k) -> bool`, freiwillig `eingestiegen` und `ausgestiegen`.
Vom Spieler belegt: E, T, 1 bis 9, C, H.

Lage: `stadt/karte/lage.md` im Projektordner (Vorschlag, noch nicht bestätigt).
