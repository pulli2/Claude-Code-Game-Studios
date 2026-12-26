# Orte an der Ringstraße: Stand 26.12.2026, pausiert

To-do-Liste Sunrock City Punkt 19. Zweig `claude/project-thread-3yl2ds`.

## Fertig
- Straßennetz mit Skidorfstraße und fünf Zufahrten berechnet, Berggelände angepasst (`stadt-probehaus/src/umland_naht.res`).
- Modelle als Blender-Skripte: `blender/dorf.py`, `maschinen.py`, `rast.py`, `hof.py`, `aussicht.py`, `felder_oben.py`.
- Lagepläne und Bodenkarten: `tools/orte_plan.py`, Aufbau im Spiel: `src/orte/`.
- Erster Start mit OpenGL: Parkplatz am Skidorf steht, die Straße führt hinauf, Autos und Menschen sind da.

## Noch nicht geprüft
- Bilder von Dorf, Raststätte, Bauernhof, Steinbruch und Aussichtspunkt; im Spiel noch nie angesehen.
- Fahrtest (`tools/strassentest.gd`, `tools/navitest.gd -- strassen`), Kollisionen, Bildrate.

## Weiter
1. Ordner bauen: Assets aus den Zips, dazu `ringorte_assets.zip` aus dem Projektordner `stadt/ringorte/`, dann `stadt-steuern/tools/zusammenbauen.sh <ordner>`, Godot-Import.
2. Bilder: `godot -s tools/orteschau.gd -- <ordner> <ort> 1120 name:x:h:z:zielx:zielh:zielz:blickfeld`. Prüfszene `tools/orteszene.gd` braucht rund 8,5 GB; die ganze Karte (`GANZ=1`) sprengte 15 GB. Vulkan nur mit `VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json`.
3. Import der `<ort>_a.png` und `_b.png` auf verlustfrei stellen und `fix_alpha_border` abschalten.
4. Im ersten Skidorf-Bild war der Rand vor dem Parkplatz (z -812) grün statt verschneit, mit Vulkan nachsehen.
5. Fehler beheben, qa-log.md, Lizenzen in docs/assets.md, Karte und To-do-Liste nachziehen, dem Fahrzeug-Thread `RingOrte.ZIELE` geben.
6. In den Zips fehlen `fluganzeige.gd` (steckt in flughafen.zip) sowie `vorfeld_strand` und `terminal_strand` (mit den Skripten aus stadt-flughafen/blender erzeugen).
