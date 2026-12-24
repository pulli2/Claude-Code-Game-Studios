# Bahnhof Sunrock City Central

Start: `src/bahnhof.tscn` in Godot 4.8 öffnen und F6 drücken. Es werden keine vorhandenen Dateien verändert.
Beim ersten Öffnen importiert Godot die neuen Dateien, das dauert einige Minuten.

## Was es gibt
- Vorplatz mit Brunnen, Kiosk, Raucherbereich, Fahrrädern, Taxistand, Bushaltestelle, Parkplätzen, Straße mit Verkehr und Stadthäusern
- Empfangsgebäude mit Halle, Fahrkartenschaltern, Automaten, Fallblattanzeige, Wartesaal, Läden, Café, Schließfächern, Toiletten und Galerie
- Gleishalle mit fünf Bahnsteiggleisen, Rolltreppen, Treppen, drei Aufzügen, Bänken, Wartehäuschen und Raucherbereichen
- Güterbereich mit Containerkran, Laderampe, Stellwerk, Lokschuppen und Rangiergleisen
- Strecke mit Weichen, Oberleitung, Signalen, Schranke und Tunneln. Die Züge kommen nach Fahrplan und fahren wieder ab

## Züge
| Zug | Gleis | Besonderes |
|---|---|---|
| Regionalzug, dreiteilig und zweiteilig | 1 und 4 | niederflurig, Rampe an der Tür |
| Éclair, Hochgeschwindigkeitszug | 2 | mit Barwagen |
| Schnellzug mit Elektrolok | 3 | vier Reisewagen |
| Dampfsonderzug | 5 | Dampflok mit Tender, Salonwagen, Speisewagen |
| Güterzug mit Diesellok | 6 | Container, Kesselwagen, Schüttgut, Holz, Schiebewand |
| Rangierzug | 7 | fährt nur, wenn du ihn fährst |

## Bedienung
| | |
|---|---|
| Gehen | WASD, Umschalt laufen, Maus umsehen |
| Bedienen | E: Türen, Tore, Automaten, Aufzüge, Schalter, Wasserhähne, Stellhebel, Kran |
| Hinsetzen | Sitz oder Bank ansehen, E. Noch einmal E zum Aufstehen |
| Mitfahren | Einsteigen und warten. Im fahrenden Zug kannst du umherlaufen |
| Selbst fahren | Im Führerstand auf den Fahrersitz, E. W mehr Kraft, S bremsen, Leertaste Schnellbremsung |
| Im Führerstand | O Türen, R Richtung, F Pfeife oder Horn, L Licht, C Außenansicht, T Fahrplan fährt weiter, H Hilfe |

## Stadtname
Der Name steht nur in `src/stadt.json`. Schilder, Fassade, Anzeigen und Meldungen lesen ihn beim Start. Lange Namen werden verkleinert, bis sie auf das Schild passen.

## Prüfen
`godot --headless --fixed-fps 60 -s tools/bahntest.gd -- <abschnitt>` mit wege, bedienen, zug, fahren, umlauf oder sitze.
Prüfbilder: `tools/bahnbild.gd` (feste Punkte) und `tools/zugfahrt.gd` (aus den Zügen). Last: `tools/bahnlast.gd`.
Überdeckte Bodenflächen: `python tools/flimmer.py assets/haus/bahnhof_haus.glb`.
Ergebnisse: `production/qa/qa-bahnhof.md`.

## Herkunft und Lizenzen
| Datei | Quelle | Lizenz |
|---|---|---|
| assets/haus/bahnhof_*.glb und .json | eigene Arbeit, blender/bahn*.py, gleishalle.py, gueterhof.py, vorplatz.py | eigene Arbeit |
| assets/haus/zug_*.glb und .json | eigene Arbeit, blender/zuege*.py und zugteile.py | eigene Arbeit |
| assets/bilder/reise_*.jpg | eigene Arbeit, blender/reiseplakate.py | eigene Arbeit |
| assets/bilder/bahn_*.jpg (Hefte, Bücher, Kartons, Etiketten) | eigene Arbeit, blender/titelbilder.py, Fotos sind Aufnahmen aus dem Spiel; Buchmotive aus assets/bilder der Stadt | eigene Arbeit, Vorlagen siehe docs/assets.md |
| assets/textures/bahn_terrazzo | eigene Arbeit, per Skript erzeugt | eigene Arbeit |
| assets/textures/gravel_stones (2K) | https://polyhaven.com/a/gravel_stones | CC0 |
| assets/textures/gray_rocks (2K) | https://polyhaven.com/a/gray_rocks | CC0 |
| assets/textures/metal_plate (2K) | https://polyhaven.com/a/metal_plate | CC0 |
| assets/textures/pine_bark (2K) | https://polyhaven.com/a/pine_bark | CC0 |
| assets/textures/precast_stone_paving (2K) | https://polyhaven.com/a/precast_stone_paving | CC0 |
| assets/textures/rust_coarse_01 (2K) | https://polyhaven.com/a/rust_coarse_01 | CC0 |
| assets/textures/rusty_metal_04 (2K) | https://polyhaven.com/a/rusty_metal_04 | CC0 |
| Shader bahn* und zuglack | src/shaders | eigene Arbeit |
| Klänge | zur Laufzeit erzeugt, src/bahn_klang.gd | eigene Arbeit |
| Bäume und Sträucher | aus dem Stadt-Projekt | siehe docs/pflanzen.md |
| assets/schrift/Cinzel.ttf | https://fonts.google.com/specimen/Cinzel | SIL OFL 1.1 |
| Schriften, Möbel, Autos, Hausfassaden, übrige Texturen | aus dem Stadt-Projekt | siehe docs/assets.md |

Bahngesellschaft, Zugnamen und die Stadt sind erfunden.
