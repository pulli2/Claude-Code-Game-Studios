# Flughafen

Start: `src/flughafen.tscn` in Godot 4.8 öffnen und F6 drücken. Es werden keine vorhandenen Dateien verändert.

## Bedienung
| | |
|---|---|
| Gehen | WASD, Umschalt laufen, E bedienen, linke Maustaste nehmen und werfen |
| Einsteigen | Tür mit E öffnen, Sitz ansehen, E. Der linke Pilotensitz übernimmt das Steuer |
| Fliegen | Umschalt/Strg Schub, W/S Nase, A/D Rollen, Q/R Seitenruder, F/V Klappen, G Fahrwerk, Leertaste Bremse, X Umkehrschub |
| Hilfen | T Autopilot, N zur Startbahn oder zurück zum Stand, P zurückschieben, I Triebwerke, L Lichter, C Außenansicht, H Hilfe |
| Vorfeld | Schlepper, Tankwagen, Gepäckwagen, Förderband und Feuerwehr mit E besetzen, WASD fahren |

## In anderen Szenen
`Flugzeug` (src/flugzeug.gd) und `FlugSpieler` (src/flugspieler.gd) brauchen den Flughafen nicht. Ein Flugzeug an beliebiger Stelle
in die Szene setzen, `FlugSpieler` statt der Grundfigur verwenden, dann lässt es sich wie jedes freie Flugzeug betreten und fliegen.

## Herkunft und Lizenzen
| Datei | Quelle | Lizenz |
|---|---|---|
| assets/haus/flug_*.glb, flugteile.glb, flugzeuge.json | eigene Arbeit, blender/flug*.py | eigene Arbeit |
| assets/haus/terminal, vorfeld, fahrzeuge | eigene Arbeit, blender/flughafen.py und flugvorfeld.py | eigene Arbeit |
| assets/textures/flug_haut, flug_terrazzo | eigene Arbeit, tools/flughaut.py und terrazzo.py | eigene Arbeit |
| Klänge | zur Laufzeit erzeugt, src/flugklang.gd | eigene Arbeit |
| Möbel, Pflanzen, Autos, übrige Texturen | aus dem Stadt-Projekt | siehe docs/assets.md |

Die Fluglinien Lumière, Corail, Alizé und Bourgogne sind erfunden.
