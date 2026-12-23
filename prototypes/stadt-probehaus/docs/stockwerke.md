# Obergeschosse der Straßenhäuser: Bauanleitung

Jede Etage ist eine Python-Funktion in `blender/stock_*.py` (`PLAN = {("haus", k): funktion}`), k = Index in `F` (2 = 2. OG, Kino ab 1).
Muster: `buch2` in `blender/stock_a.py`. Bausteine: `blender/stockwerke.py` (Räume, Wände, Türen), `blender/stockmoebel.py` (Bad, Küche, Regale …),
dazu `laeden.py`, `moebel.py`, `schule.py`, `kita.py`. Im Spiel lädt `src/stockwerke.gd` die Etagen und macht sie bedienbar.

## Koordinaten
u = Meter ab der Brandwand Richtung Treppenhaus, y = Meter ab der Straßenfront (T = 0,42 … Y1 = 11,58). Gilt für jedes Haus, egal wo die Treppe liegt.
Wohnfläche: u 0 … U, y T … Y1. Kammer vor dem Treppenhaus: u K0 … K1, y T … 5,86. Das Podest mit der Wohnungstür liegt bei u > U, y ≈ 6,6.
`E.breit`: hinten gibt es zwei Hoffenster, das große im Teil u < E.hof, das kleine (Bad) im Teil u > E.hof + 0,14. Trennwand dort: `E.wand("u", E.hof - .02, …)`.
Das Kino (`E.kino`) hat keine Kammer und kein Treppenhaus; Zugang über die Wendeltreppe `st.WENDEL`.
Wände sind 14 cm dick und beginnen bei der angegebenen Koordinate. Zwischenwände dürfen nicht auf ein Fenster treffen.

## Bausteine
- `E.huelle(kammer=E.tuer(4.4, "+", "+", "glas"))`: Wand zum Treppenhaus mit Wohnungstür. Immer aufrufen (außer Kino).
- `E.wand("y"|"u", bei, von, bis, E.tuer(...), …)`, `E.tuer(pos, nach, band, art, mat, w, hh)`; Tür schwenkt 88° in Richtung `nach`, der Schwenkbereich bleibt frei.
- `R = E.raum(name, u0, y0, u1, y1, wand, boden, kachel=("fliesen", 1.45), stuck=.1, paneel=.95, vorhang="schal"|"gardine"|"rollo"|None, stoff=…, gardine=True)`.
  Heizkörper, Fensterbänke, Vorhänge, Tageslicht und Lichtschalter entstehen von selbst. Räume sollen lückenlos aneinanderstoßen (Wanddicke 0,14).
- `R.an("S"|"N"|"B"|"F", pos)`: Ort an einer Wand (S Straße, N Hof, B Brandwand, F Flurseite). `R.frei(u, y, blick)`: mitten im Raum.
  In einem Ort: x nach rechts, wenn man davorsteht; y in die Wand (Möbel also bei y < 0); Front zeigt nach −y.
- `o.p("modell", x, y, z, grad, scale=…, mass=…, solid=False, mode="wall", first=True, only=[…], an=…)`: Modell aus assets/models.
  `mass` macht es greifbar. Tiefe/2 als −y einsetzen, damit es an der Wand steht. `mode="wall"`: z = Mitte.
- `an="licht"` (lz = Höhe der Birne, energie, reichweite, hell=True: brennt von Anfang an), `an="klang:<datei>"` (dauer=True für Dauerklang), `an="drehen"`.
  Klänge in assets/klang: klick wasser dusche spuelung holz radio klavier ticken gong tippen motor.
- `o.fix(mesh, x, y, z, rot, solid)`, `name = o.move(mesh, x, y, z, ("dreh"|"zug"|"kipp"|"pendel", wert))`, `o.geraet(art, name, x, y, z, …)`, `lose(o, mesh, …, masse=…)`.
  Eigene Teile: `piece("eindeutiger_name", lambda: MeshBuilder…, fase)`. Gleicher Name = gleiches Mesh, also Maße in den Namen schreiben. Objektnamen mit „rampe_“ am Anfang werden zur unsichtbaren Lauffläche.
- `R.lampe(modell, u, y, energie, reichweite, tief)`, `R.teppich(u0, y0, u1, y1, stoff)` (auf Teppich stehende Möbel mit z = 0,012), `R.bild(seite, pos, z, "gemaelde_1…6"|"foto_0…3", b, h)`.
- Materialien: Namen in `src/materials.gd`, z. B. tapete_damast_{rot,gruen,gold,blau}, tapete_ranken(_rosa), tapete_deco_{petrol,schwarz}, tapete_streifen_{blau,creme,salbei}, k_*, wand_*.

## Prüfen
1. `python stockwerke.py ../assets/haus/stock <haus>` baut alle Etagen des Hauses (Sekunden).
2. `godot --headless -s tools/etagentest.gd -- <haus>`: Erreichbarkeit, Überschneidungen, Türen, lose Dinge. Ziel: 0 Meldungen.
3. `tools/bild.sh <ordner> <haus> <breite> <modi> "name k u,y,z u,y,z [fov] [ev]" "name k plan"`: Bilder. Modi: `grob` (schnell, ohne Schatten),
   `auf` (Türen offen), `an` (alles eingeschaltet), `gi` (wie im Spiel). `bild.sh <ordner> aus` beendet den Dienst.
