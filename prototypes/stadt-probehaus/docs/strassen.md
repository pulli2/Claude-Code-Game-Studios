# Straßennetz nach Karte 4

Szene `src/strassen.tscn` (öffnen, F6). Das Netz ist geschlossen: Man kommt von jeder Stelle immer wieder zurück. Koordinaten in dieser Anleitung sind Weltmeter der Karte (`stadt/karte/lage.md`), der Ursprung der Szene liegt bei Welt (820, 2030).

| Straße | Querschnitt | Verlauf |
|---|---|---|
| Autobahn A 8, 4,9 km | 3 Fahrstreifen je Richtung, Standstreifen, Betonwand in der Mitte | Flughafen Strand, über den Fluss, Flughafen Berg. Sechs Ausfahrten, 1 und 6 sind Kreisverkehre |
| Ringstraße, 12 km | je Richtung 1 Fahrstreifen | Westküste, Skigebiet, durch die Berge, Dorf, Steinbruch, Raststätte, Oststadt. Abfahrten A bis F in die Stadt, höchstens 28 m hoch |
| Küstenstraße Ost, Uferstraße | wie Ring | vom Flughafen Strand am Meer entlang zum Ring |
| Tunnelstraße | wie Ring, im Tunnel Notgehwege | Dorf bis Hauptbahnhof, 648 m Tunnel, lichte Höhe 4,95 m |
| Stadtstraße, Querstraße, Talstraße, Verbinder, Weststraße, Straßen nach Weststadt, Wohnviertel und Skigebiet | je Richtung 1 Fahrstreifen, in der Stadt Parkstreifen und Gehwege | Querverbindungen zwischen Autobahn und Ring |
| Einbahnstraße | 1 Fahrstreifen, einseitig Parkstreifen | im Viertel an Ausfahrt 2 |

Bauwerke: 11 Balkenbrücken und 2 Rampenbrücken, 2 Unterführungen, eine Steinbogenbrücke und ein Tunnel.

Punktgenauer Verlauf und alle Texte der Wegweiser: `tools/strassenverlauf.json`. Dort lassen sich Straßen verschieben und Ziele umbenennen.

## Dateien
| Datei | Inhalt |
|---|---|
| `tools/strassenbau.py` | Baukasten: `Achse` (Geraden, Bögen, Höhen mit Ausrundung), `Strasse`, `Gruppe` (verschmilzt Straßen zu einer Fläche), `Gelaende`, `linie` (Markierung) |
| `tools/strassenbruecken.py` | Balken-, Stahl- und Steinbrücke, Unterführung, Trogwände, Leitplanken, Lärmschutz, Schilder, Verkehrszeichenbrücke |
| `tools/strassenrueck.py` | Rückseiten der Häuser, Zwischenwände hinter Schaufenstern, Eckhäuser |
| `tools/strassennetz.py` | das Netz selbst: Verlauf, Querschnitte, Bauwerke, Häuser, Gärten, Bäume, Verkehrswege |
| `tools/strassenverlauf.json` | Verlauf aller Straßen in Weltmetern, Texte der Wegweiser |
| `tools/landhoehen.npz`, `landhoehen.py` | Höhen von Küste, Bergen und Hügeln als Grundlage, und wie sie entstanden sind |
| `tools/strassen_hoehen.npz` | Ergebnis für das Terrain3D-Gelände der Berge: Höhe, Gewicht und Fahrbahnmaske, Raster 2 m |
| `tools/strassenschilder.py` | Schilderbilder |
| `tools/fernbaumbild.gd`, `tools/fernbaumrand.py` | Bilder der fernen Bäume aus den echten Baummodellen |
| `src/strassen.gd`, `strassen_material.gd` | Szene aufbauen, Materialien, Kollision, Gras |
| `src/strassen_auto.gd`, `strassen_verkehr.gd` | Autos nah und fern, Verkehr mit Abstand, Vorfahrt und Bremsen vor dem Spieler |
| `src/strassen_wald.gd` | echte Bäume bis 90 m, dahinter Bilder |

## Neu erzeugen
    cd tools && python3 strassennetz.py ../assets/haus     # numpy, scipy, shapely, bpy; etwa 10 Minuten
    godot --headless --import

Schilder: `cd tools && python3 strassenschilder.py ../assets`. Danach Test und Prüfbilder:

    godot --headless --fixed-fps 60 -s tools/strassentest.gd              # 7 Laufwege, alle Fahrspuren, 4 Minuten Verkehr
    godot -s tools/strassenbild.gd -- <zielordner> kreuzung,nase 1600     # feste Kameras, Namen stehen im Skript

## Stadtname
Der vorläufige Name Sunrock City steht nur in `src/stadt.json`. Nach einer Änderung `strassenschilder.py ../assets` im Ordner `tools` und den Godot-Import ausführen; lange Namen werden auf den Schildern kleiner gesetzt. In GDScript: `JSON.parse_string(FileAccess.get_file_as_string("res://src/stadt.json")).name`. Beim Export muss `*.json` in den Exportfiltern stehen.

## Verkehr
17 Rundkurse mit rund 250 Autos, Abschnitt „Verkehr“ in `strassennetz.py`. Ein Rundkurs ist eine Liste aus Fahrspuren, Kreisverkehren und Wartepunkten; wer wem Vorfahrt gewährt, rechnet das Skript aus. Autos, die weiter als 450 m weg sind, rechnen nur jeden vierten Schritt.

## Einen Ort anschließen
1. In `strassenverlauf.json` eine Achse verlängern oder neu anlegen, in `strassennetz.py` mit `achse` laden und mit `setze_hoehen` auf die Höhe des Orts führen.
2. Eine `Strasse` mit Querschnitt daraus bilden und in `GB` (übrige Straßen) oder `GA` (Autobahn) aufnehmen. Einmündungen und runde Ecken entstehen von selbst.
3. In `EM` die Einmündung eintragen, Gehwege in `gw`, Markierungen mit `land` ergänzen, neu erzeugen, testen.

Offene Enden, an denen die Stadt anschließt: Ring (625, 1080), Tunnelstraße (925, 699), Weststraße (785, -1080), dazu die Zufahrten der Flughäfen (84, 2030) und (1612, -1500).

**Straße über Gleise:** `balkenbruecke(net, m, achse, s0, s1, a, b, pfeiler, grund, ...)`; `s0` und `s1` sind die Stationen der Widerlager, `a` und `b` die Fahrbahnränder, `pfeiler` die Stationen der Stützen. Die Höhe setzt die Achse.
**Straße unter Gleisen:** `rahmendecke` für die Platte, `trogwand` für die Rampen.

## Maße für den Anschluss des Bahnhofs
Angaben aus der Bahnhofsarbeit (Zweig `claude/project-thread-pt2ktg`, `prototypes/stadt-bahnhof`), in Bahnhofskoordinaten (x Osten, y Norden, z hoch):
- Bahnhofstraße: Fahrbahn y -60 bis -46, Mittellinie y -54,5, Oberfläche z -0,15, gerade von x -330 bis 330. Bei x 0 geht eine 18 m breite Allee nach Süden ab.
- Brücke über die Gleise am besten bei x 170 oder x -170: Gleise y 26 bis 82, Schienenoberkante z -0,76, Unterkante Brücke ab z 6,8, Stützen nur bei y 38 bis 43 oder y 55 bis 60.

## Offen
- Die Bildrate auf einer echten Grafikkarte ist nicht gemessen. Gezeichnet werden je Blick 0,7 bis 4 Millionen Dreiecke.
- Dorf, Steinbruch, Raststätte und Neubaugebiet stehen auf den Wegweisern, sind aber noch nicht gebaut.
- Die Häuser im Straßennetz haben Fassaden, Schaufenster und Rückseiten, sind aber nicht begehbar.
