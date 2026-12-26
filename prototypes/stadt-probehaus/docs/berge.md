# Berge und Skigebiet

**Starten:** `src/bergland.tscn` (nur Berge und Skigebiet), `src/umland.tscn` (Straßennetz und Berge zusammen), `src/zentrum.tscn` (ganze Stadt). F6 startet die geöffnete Szene, F1 springt in den ersten beiden zwischen Messpunkten. Voraussetzungen: `tools/erweiterungen_holen.sh`, `werkzeuge.zip` und `skigebiet.zip` (siehe unten).

**Bedienen:** Am Einstieg der Talstation den Sessel ansehen und E drücken, oben setzt der Lift die Figur von selbst ab. Auf der Strecke lässt sich nicht aussteigen.

| Teil | Datei |
|---|---|
| Anhängen an einen Ort der Stadt | `src/stadt_berge.gd`: `StadtBerge.an(ort, spieler)` |
| Aufstellung, Fahrzeuge, Schneekanonen, Feuer | `src/ski/skigebiet.gd`, Plan `src/ski/plan.json` aus `tools/ski_plan.py` |
| Sessellift mit Fahrplan und Mitfahren | `src/ski/ski_lift.gd`, `src/ski/ski_lift_sitz.gd`, `ausstieg()` in `src/player.gd` |
| Skifahrer und Gäste | `src/ski/ski_leute.gd`, Personen aus `tools/wintergaeste.py` |
| Häuser mit Einrichtung | `src/ski/ski_haus.gd`, Modelle `blender/ski/haeuser.py` |
| Oberflächen | `src/ski/ski_stoff.gd`, Bilder aus `tools/ski_bilder.py` |
| Pistenrillen, Schwungspuren, Trittschnee | `src/shaders/bergland.gdshader`, Karte `assets/ski/piste.res` aus `tools/ski_plan.py` und `tools/ski_backen.gd` |
| Feste Baumstämme um die Figur | `src/baumkoerper.gd` |
| Naht zum Straßennetz (Gelände unter der Straße, Boden, Wald, Farbton) | `src/umland.gd`, `src/umland_naht.gd`, Punkte `src/umland_naht.res` aus `tools/umland_backen.gd` |

**Neu erzeugen, in dieser Reihenfolge:**
1. `godot -s tools/ski_hoehen.gd` schreibt die Geländehöhen, daraus `python3 -I tools/ski_plan.py <hoehen.raw> .` und `godot --headless -s tools/ski_backen.gd`
2. `python3 -I tools/ski_bilder.py <polyhaven> <hoehen.raw> .`, Riffelblech mit `blender/militaer/blech.py assets/ski/tex/blech`
3. `python3 blender/ski/<lift|fahrzeuge|haeuser|klein>.py assets/ski/<name>.glb`, `python3 blender/ski/leute.py assets/ski/ausruestung.glb`
4. `python3 tools/wintergaeste.py <ara3d-data/assets> assets/menschen assets/ski`
5. Nach Änderungen an Straßennetz oder Gelände: `godot --headless -s tools/umland_backen.gd`

**Prüfen:** `tools/ski_probe.gd` (Bilder), `tools/ski_probe_lauf.gd` (Mitfahrt, Fahrer, Bäume; ohne Bild), `tools/umland_probe.gd` (Übergang zur Stadt), `tools/skischau.gd`, `tools/skihausschau.gd`, `tools/gastschau.gd` (einzelne Modelle).

**Lift:** 726 m lang, 246 m Höhenunterschied, 11 Stützen, Vierersessel mit Bügel, 4,5 m/s auf der Strecke und 1 m/s in den Stationen, alle 6 s ein Sessel. Seil mindestens 7,4 m über dem Schnee, Mitfahrt rund 170 s.

**Noch offen:** Pistenraupe und Schneemobile fährt die Figur noch nicht selbst, das kommt mit dem Punkt „alle Fahrzeuge fahren“. Die schwarze Piste beginnt oberhalb des Lifts und ist zu Fuß erreichbar. Bildrate auf echter Grafikkarte noch nicht gemessen.

## Lage und Gelände

**Raum der Szene:** eigene Koordinaten in m, -z bergauf, Ursprung am Dorfplatz neben der Talstation des Lifts. In `src/zentrum.tscn` gilt Welt x = 2790 - z, Welt z = -745 + x (Drehung -90 Grad um die Hochachse, Verschiebung (2790, -0.1, -745)). Chris hat die Lage noch nicht bestätigt.

| Teil | Stand |
|---|---|
| `tools/berge_gelaende.py <ordner> [bilder]` | fertig: Bergkette 12 x 8 km (8 m Raster), Skigebiet 2 x 2 km (2 m), drei Pisten, Bauflächen, Bahntrasse, Waldmaske, 31.000 + 30.000 Baumplätze; braucht numpy, scipy, numba, opencv, rund 40 s |
| `assets/berge/berge.json` | Lift, Pisten, Bahntrasse, Schneegrenze, Raster |
| `tools/berge_backen.gd` | geschrieben, noch nicht gelaufen: Rohdaten zu Godot-Ressourcen |
| `src/shaders/berg.gdshader` | geschrieben, noch nicht übersetzt oder angesehen: Fels, Wald, Schnee, gewalzte Pisten |

Schnee: einzelne Flecken ab 42 m, geschlossen ab 76 m. Dorf 62 m, Bergstation des Lifts 308 m, höchste Gipfel rund 1590 m.

**Absprachen:** Alles Gelände ab Welt x 2170 kommt von hier, südlich davon liegt flaches Land aus `claude/project-thread-m8bejb` auf y -0,10. Die Bergstation der Bahn, Gleis und Tunnelportal baut der Bahnhof-Thread; Bahnhofsfläche 118 x 42 m, Mitte Welt (2698, -745), y 61,3. Autobahn A 8: flaches Tal bis Welt x 2850 bei z 2430.

**Noch einzuplanen laut Karte 4** (`stadt/karte/lage.md`, von Chris noch nicht bestätigt, vor dem Weitermachen neu lesen), Weltkoordinaten (x, z):
- Serpentinenstraße vom Bergflughafen an der Bergstation vorbei, ab (2400, -560) Passstraße nach Osten
- Bergbahn von der Bergstation über (2560, -713) und (2480, 100) zurück, ersetzt die Kehre im jetzigen Gelände
- Aussichtspunkt (2455, 690), Dorf ab (2170, 1560), Steinbruch (1850, 2800)
- bewaldete Hügel als Kartenabschluss: im Osten ab z 2690 (Kartenrand z 3170), im Westen ab z -2360

**Texturen, alle Poly Haven, CC0, 2K:** `snow_01`, `snow_02`, `rock_face_04` (je diff und nor) sowie Himmel `kloofendal_43d_clear_puresky` (4K), nach `assets/berge/`. Sie liegen nicht im Git.
