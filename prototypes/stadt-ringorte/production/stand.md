# Orte an der Ringstraße: Stand 26.12.2026

To-do-Liste Sunrock City Punkt 19, Zweig `claude/project-thread-3yl2ds`.

## Gebaut
- Straßennetz mit Skidorfstraße und fünf Zufahrten, Berggelände angepasst (`stadt-probehaus/src/umland_naht.res`).
- Dorf mit Marktplatz, Gasthof, Bäckerei mit Laden und Kirche (innen begehbar), Raststätte mit Tankstelle, Waschstraße und Lkw-Plätzen, Bauernhof mit Kuhstall, Scheune und Feldern, Steinbruch, Aussichtspunkt mit Turm und Kiosk, Parkplatz am Skidorf.
- Modelle: `blender/*.py`. Lagepläne und Bodenkarten: `tools/orte_plan.py`. Aufbau im Spiel: `src/orte/`.
- Anfahrpunkte: `RingOrte.ZIELE` (Weltmeter x, z).
- Laternen: gibt es in der Szene eine `StadtTageszeit` unter `zeit`, gehen sie in der Dämmerung an, sonst bleiben sie aus.

## Geprüft
- `tools/strassentest.gd`: alle Rundkurse befahrbar. Eine Messung meldet ein Loch am Wendekreis des Aussichtspunkts (Szene 1699, 1327), das Netz ist dort geschlossen. Zwei Autos berühren sich auf der Zufahrt zum Aussichtspunkt.
- `tools/navitest.gd -- strassen`: alle Orte von überall erreichbar.
- Bilder und Befunde: `production/qa/qa-log.md`.

## Offen
- Bildrate auf echter Grafikkarte, hier gibt es nur Softwaregrafik.
- Ganze Karte in einem Stück ansehen; die Prüfszene lässt Stadt und Flughäfen weg, weil der Speicher hier nicht reicht.
- `FahrNavi.ORTE` auf `RingOrte.ZIELE` umstellen und den Skidorf-Parkplatz ergänzen (Fahrzeug-Thread).

## Aufbauen
1. Assets aus den Zips, zuletzt `ringorte_assets.zip` aus `stadt/ringorte/`, dann `stadt-steuern/tools/zusammenbauen.sh <ordner>` und Godot-Import. Die `.import`-Dateien der Bodenkarten im Zip mitnehmen: sie müssen verlustfrei und ohne `fix_alpha_border` importiert werden.
2. Bilder: `godot -s tools/orteschau.gd -- <ordner> <ort> 1120 name:x:h:z:zielx:zielh:zielz:blickfeld`, Tageszeit mit `ZEIT=20.6`, ganze Karte mit `GANZ=1` (über 15 GB Speicher).
3. In den Zips fehlen `fluganzeige.gd` (steckt in flughafen.zip) sowie `vorfeld_strand` und `terminal_strand` (Skripte aus stadt-flughafen/blender).
