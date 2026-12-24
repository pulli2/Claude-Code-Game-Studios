# Straßennetz: Autobahn, Landstraße, Stadtstraßen, Brücken, Unterführung

Szene `src/strassen.tscn` (öffnen, F6). Das Netz ist eine eigene Szene; Wohnviertel, Zentrum, Schulviertel und Flughafen sind noch nicht angeschlossen.

| Straße | Querschnitt | Verlauf (x Osten, y Norden, Meter) |
|---|---|---|
| Autobahn A 8 | 3 Fahrstreifen je Richtung, Randstreifen, Betonwand in der Mitte | West nach Ost bei y = 0, rund 3,6 km, 4 Rampen |
| Landstraße | je Richtung 1 Fahrstreifen | Süd nach Nord bei x = -180 |
| Stadtstraße | je Richtung 1 Fahrstreifen, Parkstreifen, Gehwege | x = 400, unter der Autobahn hindurch |
| Querstraße | wie Stadtstraße | y = 250, über die Steinbrücke |
| Einbahnstraße | 1 Fahrstreifen, einseitig Parkstreifen | (400, 360) nach (220, 250) |

Brücken: Landstraße über die Autobahn (Betonbalken), Autobahn über den Fluss (Stahlträger), Steinbogenbrücke in der Stadt.
Unterführung: Stadtstraße unter der Autobahn, lichte Höhe rund 5 m, beschildert mit 4,5 m.

## Dateien
| Datei | Inhalt |
|---|---|
| `tools/strassenbau.py` | Baukasten: `Achse` (Geraden, Bögen, Höhen mit Ausrundung), `Strasse`, `Gruppe` (verschmilzt Straßen zu einer Fläche), `Gelaende`, `linie` (Markierung) |
| `tools/strassenbruecken.py` | Balken-, Stahl- und Steinbrücke, Unterführung, Trogwände, Leitplanken, Lärmschutz, Schilder, Verkehrszeichenbrücke |
| `tools/strassenrueck.py` | Rückseiten der Häuser, Zwischenwände hinter Schaufenstern, Eckhäuser |
| `tools/strassennetz.py` | das Netz selbst: Verlauf, Querschnitte, Bauwerke, Häuser, Gärten, Bäume, Verkehrswege |
| `tools/strassenschilder.py` | Schilderbilder |
| `tools/fernbaumbild.gd`, `tools/fernbaumrand.py` | Bilder der fernen Bäume aus den echten Baummodellen |
| `src/strassen.gd`, `strassen_material.gd` | Szene aufbauen, Materialien, Kollision, Gras |
| `src/strassen_auto.gd`, `strassen_verkehr.gd` | Autos nah und fern, Verkehr mit Abstand, Vorfahrt und Bremsen vor dem Spieler |
| `src/strassen_wald.gd` | echte Bäume bis 90 m, dahinter Bilder |

## Neu erzeugen
    cd tools && python3 strassennetz.py ../assets/haus     # numpy, scipy, shapely, bpy; etwa 75 Sekunden
    godot --headless --import

Schilder: `cd tools && python3 strassenschilder.py ../assets`. Danach Test und Prüfbilder:

    godot --headless --fixed-fps 60 -s tools/strassentest.gd              # 6 Laufwege, 2 Minuten Verkehr
    godot -s tools/strassenbild.gd -- <zielordner> kreuzung,nase 1600     # feste Kameras, Namen stehen im Skript

## Stadtname
Der vorläufige Name Sunrock City steht nur in `src/stadt.json`. Nach einer Änderung `strassenschilder.py ../assets` im Ordner `tools` und den Godot-Import ausführen; lange Namen werden auf den Schildern kleiner gesetzt. In GDScript: `JSON.parse_string(FileAccess.get_file_as_string("res://src/stadt.json")).name`. Beim Export muss `*.json` in den Exportfiltern stehen.

## Einen Ort anschließen
1. In `strassennetz.py` eine `Achse` bis zum Ort verlängern oder neu anlegen und mit `setze_hoehen` auf dessen Höhe führen.
2. Eine `Strasse` mit Querschnitt daraus bilden und in `GB` (Ebene der Landstraßen) oder `GA` (Ebene der Autobahn) aufnehmen. Einmündungen und runde Ecken entstehen von selbst.
3. Gehwege in `gw`, Markierungen und Verkehrswege ergänzen, neu erzeugen, testen.

**Straße über Gleise:** `balkenbruecke(net, m, achse, s0, s1, a, b, pfeiler, grund, ...)`; `s0` und `s1` sind die Stationen der Widerlager, `a` und `b` die Fahrbahnränder, `pfeiler` die Stationen der Stützen. Die Höhe setzt die Achse.
**Straße unter Gleisen:** `rahmendecke` für die Platte, `trogwand` für die Rampen.

## Maße für den Anschluss des Bahnhofs
Angaben aus der Bahnhofsarbeit (Zweig `claude/project-thread-pt2ktg`, `prototypes/stadt-bahnhof`), in Bahnhofskoordinaten (x Osten, y Norden, z hoch):
- Bahnhofstraße: Fahrbahn y -60 bis -46, Mittellinie y -54,5, Oberfläche z -0,15, gerade von x -330 bis 330. Bei x 0 geht eine 18 m breite Allee nach Süden ab.
- Brücke über die Gleise am besten bei x 170 oder x -170: Gleise y 26 bis 82, Schienenoberkante z -0,76, Unterkante Brücke ab z 6,8, Stützen nur bei y 38 bis 43 oder y 55 bis 60.

## Offen
- Die Bildrate auf einer echten Grafikkarte ist nicht gemessen. Gezeichnet werden je Blick 1,7 bis 11,4 Millionen Dreiecke.
- Die Nachbarorte auf den Schildern (Waldsee, Seehafen, Bergdorf, Lindau, Neustadt) und die Autobahnnummer A 8 sind erfunden. Sie stehen in `strassenschilder.py`.
- Die Häuser im Straßennetz haben Fassaden, Schaufenster und Rückseiten, sind aber nicht begehbar.
