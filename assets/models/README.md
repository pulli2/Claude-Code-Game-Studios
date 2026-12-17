# Modell-Fächer: echte Modelle statt Platzhalter

Legt man ein 3D-Modell (GLB, glTF, FBX oder .blend) in eines dieser Fächer, ersetzt es im Level
automatisch den Platzhalter aus Grundformen. Das Modell wird auf die Größe des Platzhalters
skaliert, auf den Boden gestellt und mittig ausgerichtet. Kollision, Deckung und Wegfindung
bleiben dabei gleich. Mehrere Dateien in einem Fach werden abwechselnd verteilt.

| Fach (Ordner) | Ersetzt | Passende Einträge aus der Asset-Liste |
|---|---|---|
| `cars/sedan/` | Autos (4,4 m) | Abandoned Generic Sedan 2, Generic passenger car pack, Crown Victoria Taxi |
| `cars/van/` | Lieferwagen am Start (5 m) | – |
| `cars/wreck/` | Brennendes Autowrack | Burned-out Cars, Free Burned Police Cars |
| `props/barrel/` | Fässer | – |
| `props/crate/` | Holzkisten | – |
| `props/sandbags/` | Sandsackwälle | – |
| `props/dumpster/` | Müllcontainer | Game Ready Dumpster, dumpster (YJ_) |
| `nature/tree_green/` | Belaubte Straßenbäume, haben Vorrang vor `nature/tree/` (Blätter als Ausschnitt-Karten) | Trees (low-Poly, 4k Tris / Tree) |
| `nature/tree/` | Straßenbäume (nach Höhe 7,5 m, Krone höchstens 6,5 m breit) | 4 Linden Trees Pack |
| `props/balcony/` | Balkone (Platte 2,8 m, Kollision bleibt) | Balcony 3D Model Free |
| `props/lamp/` | Straßenlaternen (nach Höhe 4,6 m eingepasst) | Poly Haven street_lamp_01 |
| `props/barrier/` | Betonsperre am Start | Jersey Barrier, Poly Haven concrete_road_barrier |
| `props/trash/` | Müllsäcke neben den Containern (nur Optik) | Trash bags |
| `props/bin/`, `utility_box/`, `hydrant/` | Streudeko mit Kollision an Wand/Bordstein (neu, ohne Platzhalter) | Street Asset Pack, Poly Haven utility_box_01 |
| `props/cardboard/`, `cardboard_pile/`, `tyre/`, `small_crate/` | Kleinkram an den Hauswänden (nur Optik) | Poly Haven cardboard_box_01, old_tyre, wooden_crate_01; Street Asset Pack |
| `props/rubble/`, `props/tires/` | Schutt- und Reifenhaufen (mit Kollision) | Rubble Pile Photoscan, Pile of Old Tires |
| `props/sign/` | Verkehrsschilder (nach Höhe 2,9 m) | Street Asset Pack |
| `props/cone/` | Leitkegel vor der Startsperre | Traffic Cones |
| `props/aircon/`, `gutter_pipe/`, `gutter_top/` | Klimageräte und Fallrohre an den Fassaden | Poly Haven exterior_aircon_unit, modular_metal_gutter |
| `props/shutter_window/`, `shutter_door/` | Rollläden vor Garagen und Ladentüren | Poly Haven rollershutter_window_01, rollershutter_door |
| `props/shop_sign/` | Ausleger-Ladenschilder | SIGNBOARD SHOP LOCAL |
| `props/manhole/` | Kanaldeckel auf der Fahrbahn | Poly Haven water_manhole_cover |
| `props/metal_barrier/`, `red_barrier/`, `oil_barrel/` | Absperrgitter, Wasser-Absperrung, Warnbaken (mit Kollision) | Street Asset Pack |
| `props/trashbag/`, `bollard/` | Müllsack-Haufen am Bordstein, Poller | Street Asset Pack |
| `props/litter/`, `props/shards/` | Flaschen, Becher, Glasscherben (MultiMesh, nur Optik) | Street Asset Pack |
| `weapons/pistol/`, `mg/`, `shotgun/`, `rocket/` | Waffe in der Hand (Lauf nach −z, Maße in Metern) | Beretta Px4, AKM, Remington 870, RPG7 |

Die Streudeko wird von `src/level/street_dressing.gd` verteilt (fester Zufall, Abstand zu Gegnern,
Gegenständen, Autos und zum Ausgang). Ist ein Fach leer, fehlt das Teil einfach.

Tipp: Bei Sketchfab das Format **glTF/GLB** wählen. Ordner anlegen, Datei hineinlegen, Godot neu
fokussieren (es importiert automatisch), Spiel starten.

Die Dateien selbst werden nicht ins Repo hochgeladen (`.gitignore`). Bei CC-BY-Modellen den
Urheber in den Credits nennen.

## Aufbereitete Fassung

Die Modelle aus der Asset-Liste liegen fertig aufbereitet im Ordner `fertig-fuer-godot` (Zusammenfassung,
Ausrichtung, Boden/Mitte, Texturen auf 1K/2K). Den Inhalt von `fertig-fuer-godot/assets/` über den
`assets/`-Ordner des Projekts kopieren. Urheber stehen in `CREDITS.md`.
