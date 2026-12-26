# Flughafen

Start: `src/flughafen.tscn` in Godot 4.8 öffnen und F6 drücken. Es werden keine vorhandenen Dateien verändert.

Der zweite Flughafen am Strand ist `src/flughafen_strand.tscn`, Bedienung und Technik sind dieselben.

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

## Flughafen Strand in der Karte
- Lage: Eingang bei Welt (x 60, z 2030), Drehung +90 Grad, Startbahn 1600 m bei x -310. Alle Maße in `src/flughafen_welt.gd`.
- Einbau in die Szene mit Straßennetz und Bergen (`src/umland.tscn`): die Dateien aus `src/` und die Assets kopieren und `welt/strassennetz.patch` anwenden (`git apply`, Stand 190fefb). Er ändert nur `strassen.gd` (drei Zeilen) und `umland.gd` (Aufstellen, Spielfigur kann fliegen, F1 springt auch zum Flughafen).
- `flughafen_welt.gd` ebnet das Gelände, räumt Bäume und Halme, senkt das Ende der Zufahrt um 16 cm auf die Vorfahrt und hält beide Bahnenden für Start und Landung flach. Die Landzunge bei z 960 ist dort 26 bis 35 statt 88 m hoch.
- `flughafen_kueste.gd` baut Sandstrand, Brandung und Dünen neben der Bahn nach der Wasserlinie aus `kueste.gd`.
- Das Stadtzentrum (`src/zentrum.tscn`) ist noch nicht angeschlossen. Dort muss `StadtKueste.huegel()` und `land()` das Ergebnis durch `StadtFlughafenWelt.hoehe(x, -y, h)` schicken.
- Schnittstelle für den Flugverkehr: `stand_anzahl()`, `stand_art(i)`, `stand_welt(i)`, `rollweg_welt(i)`, `abrollweg_welt(i)`, `bahn_welt()`, `abfertigen(p)`, `startklar(p)`, `angekommen(p)`. Stände 0 bis 3 haben eigene Flugzeuge, 4 (mittel) und 5 (regio) sind frei für Gäste.
- Prüfen: `tools/flughafenwelttest.gd` (Wege), `tools/flughafenwelt.gd` (Bilder).

## Herkunft und Lizenzen
| Datei | Quelle | Lizenz |
|---|---|---|
| assets/haus/flug_*.glb, flugteile.glb, flugzeuge.json | eigene Arbeit, blender/flug*.py | eigene Arbeit |
| assets/haus/terminal, vorfeld, fahrzeuge | eigene Arbeit, blender/flughafen.py und flugvorfeld.py | eigene Arbeit |
| assets/haus/terminal_strand, vorfeld_strand | eigene Arbeit, blender/flughafen_strand.py und flugvorfeld_strand.py | eigene Arbeit |
| assets/schrift/Pacifico.ttf | https://fonts.google.com/specimen/Pacifico | SIL OFL 1.1 |
| Menschen (assets/menschen, src/passanten.gd) | aus dem Stadt-Projekt, nicht Teil dieses Ordners | siehe docs/assets.md dort |
| assets/textures/flug_haut, flug_terrazzo | eigene Arbeit, tools/flughaut.py und terrazzo.py | eigene Arbeit |
| Klänge | zur Laufzeit erzeugt, src/flugklang.gd | eigene Arbeit |
| Möbel, Pflanzen, Autos, übrige Texturen | aus dem Stadt-Projekt | siehe docs/assets.md |

Die Fluglinien Lumière, Corail, Alizé und Bourgogne sind erfunden.
