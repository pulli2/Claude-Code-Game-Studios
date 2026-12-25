# Bahnhof Sunrock City Central

Quelltext des Bahnhofs der neuen Stadt (Godot 4.8). Die Ordner gehören an dieselbe Stelle im Stadt-Projekt.
Modelle, Bilder und Texturen liegen wegen ihrer Größe nicht im Repository, sondern im Paket `bahnhof.zip` in der Projektablage unter `stadt/bahnhof/`.
Die Modelle lassen sich mit den Skripten in `blender/` neu erzeugen.

- Bedienung, Züge, Lizenzen: `docs/bahnhof.md`
- Befunde, Tests, Last: `production/qa/qa-bahnhof.md`

## Kleine Bahnhöfe und Bahnlinie: angehalten am 25.12.2026, 14:53 UTC

Pausiert auf Wunsch von Chris (nur zwei Arbeiten gleichzeitig, Karte und Strand zuerst).

**Fertig geschrieben, gebaut, aber noch nie gerendert oder in Godot importiert:**
- `blender/haltbau.py` (Baukasten), `haltepunkt.py` (Strand, Stadt, Flughafen), `haltberg.py` (Bergstation), `haltstrecke.py` (Schwellen, Pfeiler, Portal, Zaun)
- Aufruf im Projektordner: `python3 blender/haltepunkt.py assets/haus [strand stadt flughafen berg strecke]`, ergibt `halt_<art>.glb/.json` (nicht im Repo, zusammen rund 37 MB)
- Materialien `halt_*` in `src/bahn_material.gd`

**Als Nächstes:**
1. Fünf Materialien fehlen in der Prüfung der Modelle: duft_blau, duft_gold, duft_gruen, duft_klar, duft_rosa (Flughafenkiosk)
2. `src/halt.gd`, `src/bahnlinie.gd` und `.json`, `src/linienzug.gd` (erbt von BahnZug), Anzeigen, Szene. `zug.gd`, `wagen.gd`, `bahn_spieler.gd` nicht ändern
3. Prüfbilder je Station, Befunde in `production/qa/qa-bahnhof.md`, Nachbessern, Tests, Lizenzen in `docs/bahnhof.md`

**Lage:** Karte 2 in `/mnt/project-files/stadt/karte/lage.json`, von Chris noch nicht bestätigt.
**Vorschlag aus "Schneeberge mit Lift bauen" für die Bergstation (ersetzt die Kartenlage):** Fläche 118 x 42 m, Mitte x 2698, z -745, Boden y 61,3, Schiene 61,4, Gleis entlang z, Ausgang nach +x (Umlenkscheibe Lift x 2812, z -745). Trasse 3,6 %: gerade nach -z bis z -1075, Kehre R 150 um (2548, -1075), bei x 2398 nach +z bis Tunnelmund z -495, y etwa 11, dann unterirdisch Richtung Hauptbahnhof. Planum 7 m breit, 0,5 m unter Schiene, formt der andere Thread; Schotter, Gleis und Portal baut dieser hier. Punkte: `assets/berge/berge.json` unter "bahn", Zweig `claude/project-thread-voscb8`. Offen: das Modell legt den Boden 0,86 m unter den Bahnsteig, also 0,10 m unter die Schiene, und passt damit zu diesen Höhen; das Planum ist aber nur 7 m breit und reicht für zwei Gleise mit 4,5 m Abstand nicht.
**Karte 3 (von Chris noch nicht bestätigt):** Stationen unverändert. Bergbahn neu als Schleife: Hauptbahnhof, Westtunnel, Bergstation, (2470, 450), (2080, 1080), Osttunnel, Hauptbahnhof (x, z). Flughafenlinien als Pendelzüge. A 8 kreuzt bei x 1560, Bahn dort im Tunnel. Stützpunkte: `/mnt/project-files/stadt/karte/lage.md`, Abschnitt "Bahn". Beim Weitermachen mit der Trasse aus dem Schneeberge-Thread abgleichen; die Bergstation ist bisher als Endbahnhof mit Haus am Gleisende gebaut und muss für die Schleife ein Durchgangsbahnhof werden.
**Karte 4 ersetzt Karte 3 (ebenfalls unbestätigt):** Stützpunkt (2470, 450) liegt jetzt bei (2480, 100). Neuer Straßentunnel bei z 683 von x 2280 bis 1625, führt unter Bergbahn und Flughafen Berg durch. Sonst unverändert.
