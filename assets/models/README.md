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
| `props/dumpster/` | Müllcontainer | – |
| `nature/tree/` | Straßenbäume | – (noch offen, z. B. Poly Haven „tree_small“) |
| `props/lamp/` | Straßenlaternen (nach Höhe 4,6 m eingepasst) | Poly Haven street_lamp_01 |
| `props/barrier/` | Betonsperre am Start | Jersey Barrier, Poly Haven concrete_road_barrier |
| `props/trash/` | Müllsäcke neben den Containern (nur Optik) | Trash bags |
| `weapons/pistol/`, `mg/`, `shotgun/`, `rocket/` | Waffe in der Hand (Lauf nach −z, Maße in Metern) | Beretta Px4, AKM, Remington 870, RPG7 |

Tipp: Bei Sketchfab das Format **glTF/GLB** wählen. Ordner anlegen, Datei hineinlegen, Godot neu
fokussieren (es importiert automatisch), Spiel starten.

Die Dateien selbst werden nicht ins Repo hochgeladen (`.gitignore`). Bei CC-BY-Modellen den
Urheber in den Credits nennen.

## Aufbereitete Fassung

Die Modelle aus der Asset-Liste liegen fertig aufbereitet im Ordner `fertig-fuer-godot` (Zusammenfassung,
Ausrichtung, Boden/Mitte, Texturen auf 1K/2K). Den Inhalt von `fertig-fuer-godot/assets/` über den
`assets/`-Ordner des Projekts kopieren. Urheber stehen in `CREDITS.md`.
