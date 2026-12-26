# Werkzeuge: Terrain3D, Effekseer, Mesh2Motion, Material Maker (25.12.2026)

| Werkzeug | Version | Lizenz | Art | Mit Godot 4.8 |
|---|---|---|---|---|
| [Terrain3D](https://github.com/TokisanGames/Terrain3D) | 1.1.0 | MIT | Erweiterung, `addons/terrain_3d` | getestet unter Linux; Windows-Dateien liegen bei, dort noch nicht gestartet |
| [Effekseer](https://github.com/effekseer/EffekseerForGodot4) | 1.80.5.1 | MIT | Erweiterung, `addons/effekseer` | wie oben |
| [Mesh2Motion](https://github.com/Mesh2Motion/mesh2motion-app) | Stand 342da14 | Programm MIT, Figuren und Bewegungen CC0 (einzelne Modellvarianten CC-BY) | Webseite neben dem Spiel | Bewegungen übertragen, siehe unten |
| [Material Maker](https://github.com/RodZill4/material-maker) | 1.8 | MIT | Programm neben dem Spiel | exportiert Godot-Material |

**Erweiterungen holen:** `tools/erweiterungen_holen.sh`, danach in Godot importieren. `addons/` liegt nicht im Git. Ohne den Ordner meldet Godot fehlende Erweiterungen, und `src/bergland.gd` lässt sich nicht laden.

## Terrain3D: Bergland
`Bergland.neu()` liefert die Berge als Gelände in Weltkoordinaten der Szene `zentrum`. Zum Begehen `src/bergland.tscn` mit F6 starten, F1 springt zwischen vier Messpunkten, die Bildrate steht oben links. In `zentrum.tscn` ist es noch nicht eingebaut.

Neu erzeugen: `tools/berge_gelaende.py <roh>`, `tools/terrain3d_daten.py <roh> <texturen> <boden> <aus> [strassen_hoehen.npz]` (die letzte Datei rechnet Einschnitte und Dämme der Straßen ein, senkt das Gelände unter der Fahrbahn um 1 m, öffnet den Tunnelmund und hält den Streifen frei von Bäumen), die PNG aus `<aus>` nach `assets/berge/terrain3d`, importieren, `tools/terrain3d_backen.gd -- <aus>`. Prüfen: `tools/terrain3d_probe.gd` (Bilder, Zeichenlast), `tools/terrain3d_gehtest.gd` (Begehbarkeit).

- 66 Gebiete zu 1024 m im 2-m-Raster, x 2048 bis 8192, z -6144 bis 5120. Vor x 2170 ist das Gelände ausgespart, dort liegt die Stadt.
- Der Knoten darf nicht gedreht oder verschoben werden, Terrain3D beachtet das nicht. Darum rechnet `terrain3d_daten.py` die Lage ein (Welt x = 2790 - z, z = -745 + x). Ändert sich die Lage, neu backen.
- Höhen mit `Bergland.hoehe()` abfragen. `data.get_height()` rundet auf den nächsten Rasterpunkt und liegt am Hang bis 0,9 m daneben.
- `region_size` wirkt erst, wenn der Knoten im Baum ist (`change_region_size`).
- `detiling` ergibt im 2-m-Raster sichtbare Karos, deshalb aus.
- Eigener Shader `src/shaders/bergland.gdshader`: Das Original liest außerhalb der Gebiete neben die Felder, der Software-Treiber der Prüfumgebung stürzt dabei ab.
- 57.631 Bäume über den Instancer: drei Netzstufen bis 85 m, danach eine Fläche bis 2600 m. Schnee auf den Zweigen richtet sich nach der Höhe des Baums.
- Zeichenlast mit den Prüfbildern: 2.250 bis 5.500 Aufrufe, 0,6 bis 7,9 Mio. Dreiecke, rund 980 MB Grafikspeicher. **Bildrate auf echter Grafikkarte noch nicht gemessen.**
- Fehlt noch: Gras und Kleinteile auf den Wiesen. Pistenrillen, feste Baumstämme (`src/baumkoerper.gd`) und der Anschluss an die Stadt (`src/stadt_berge.gd`) sind da.

## Effekseer
Effekte (`.efkefc`) kommen aus dem kostenlosen Editor von Effekseer und laufen im Knoten `EffekseerEmitter3D`. Getestet mit fünf Beispielen, davon Feuer, Eis und Blitz im Bild geprüft. Die Beispiele sehen nach Fantasy aus und sind nicht übernommen.

## Mesh2Motion
250 Bewegungen für Menschen, dazu Tiere. Vorteil gegenüber Mixamo ist die Lizenz: CC0, die Dateien dürfen ins Repo.
`tools/mesh2motion_entpacken.mjs` entpackt die Dateien (Godot liest ihr Format nicht), `tools/bewegung_umsetzen.gd` überträgt sie auf unser Skelett. Ergebnis: `assets/menschen/mesh2motion.res` mit 28 Bewegungen (gehen, joggen, sitzen, fahren, schwimmen, werfen, klettern, reden und mehr), berechnet für `sm_blau`; für andere Körper am besten je Figur neu rechnen. Finger und Zehen werden nicht übertragen.

## Material Maker
Export ohne Bedienung: `material_maker.x86_64 --export-material --target "Godot/Godot 4 Standard" -o <ordner> --size 2048 <datei.ptex>`. Danach beendet es sich nicht von selbst. Die mitgelieferten Beispiele wirken gemalt und reichen für uns nicht; für echte Oberflächen bleiben Fotoscans erste Wahl.

### Probe mit Fassaden
Bild: `production/qa/evidence/material_maker_fassaden.jpg`. Links jeweils die jetzige Textur der Stadt mit ihrem Shader (`ziegel_rot`, `putz`), rechts eine eigene aus Material Maker, 2K, 2 m Kachel, gleiches Licht, aus 1,1 m und 7 m.
- **Ziegel:** Aus der Nähe wirkt der Fotoscan echter. Beim gebauten Ziegel sind alle Steine gleich lang und die Kanten gewellt, aus 7 m ist das Muster unruhiger. Er lief mit einfachem Godot-Material, der Scan mit `mauer.gdshader`.
- **Putz:** Gleicher Shader auf beiden Seiten. Der gebaute Putz ist gröber und fleckig, der Scan ruhiger und glaubwürdiger.
- **Schluss:** Die Fotoscans bleiben. Material Maker lohnt sich eher als Ergänzung, etwa für Schmutz- und Rissmasken oder Muster ohne passenden Scan. Das ist noch nicht erprobt.

Graphen: `quellen/material_maker/*.ptex`, erzeugt von `tools/material_maker_fassaden.py`. Kein Haus benutzt sie.
