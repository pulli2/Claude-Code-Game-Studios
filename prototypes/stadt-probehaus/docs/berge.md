# Berge und Schneegebiet (Zwischenstand 25.12.2026, pausiert)

**Raum der Szene:** eigene Koordinaten in m, -z bergauf, Ursprung am Dorfplatz neben der Talstation des Lifts. In `src/zentrum.tscn` gilt Welt x = 2790 - z, Welt z = -745 + x (Drehung -90 Grad um die Hochachse, Verschiebung (2790, -0.1, -745)). Chris hat die Lage noch nicht bestätigt.

| Teil | Stand |
|---|---|
| `tools/berge_gelaende.py <ordner> [bilder]` | fertig: Bergkette 12 x 8 km (8 m Raster), Skigebiet 2 x 2 km (2 m), drei Pisten, Bauflächen, Bahntrasse, Waldmaske, 31.000 + 30.000 Baumplätze; braucht numpy, scipy, numba, opencv, rund 40 s |
| `assets/berge/berge.json` | Lift, Pisten, Bahntrasse, Schneegrenze, Raster |
| `tools/berge_backen.gd` | geschrieben, noch nicht gelaufen: Rohdaten zu Godot-Ressourcen |
| `src/shaders/berg.gdshader` | geschrieben, noch nicht übersetzt oder angesehen: Fels, Wald, Schnee, gewalzte Pisten |
| `src/berge.gd`, Lift, Schneemobil, Pistenraupe, Hütte, Skiverleih, verschneite Tannen | noch nicht begonnen |

Schnee: einzelne Flecken ab 42 m, geschlossen ab 76 m. Dorf 62 m, Bergstation des Lifts 308 m, höchste Gipfel rund 1590 m.

**Absprachen:** Alles Gelände ab Welt x 2170 kommt von hier, südlich davon liegt flaches Land aus `claude/project-thread-m8bejb` auf y -0,10. Die Bergstation der Bahn, Gleis und Tunnelportal baut der Bahnhof-Thread; Bahnhofsfläche 118 x 42 m, Mitte Welt (2698, -745), y 61,3. Autobahn A 8: flaches Tal bis Welt x 2850 bei z 2430.

**Noch einzuplanen laut Karte 4** (`stadt/karte/lage.md`, von Chris noch nicht bestätigt, vor dem Weitermachen neu lesen), Weltkoordinaten (x, z):
- Serpentinenstraße vom Bergflughafen an der Bergstation vorbei, ab (2400, -560) Passstraße nach Osten
- Bergbahn von der Bergstation über (2560, -713) und (2480, 100) zurück, ersetzt die Kehre im jetzigen Gelände
- Aussichtspunkt (2455, 690), Dorf ab (2170, 1560), Steinbruch (1850, 2800)
- bewaldete Hügel als Kartenabschluss: im Osten ab z 2690 (Kartenrand z 3170), im Westen ab z -2360

**Texturen, alle Poly Haven, CC0, 2K:** `snow_01`, `snow_02`, `rock_face_04` (je diff und nor) sowie Himmel `kloofendal_43d_clear_puresky` (4K), nach `assets/berge/`. Sie liegen nicht im Git.
