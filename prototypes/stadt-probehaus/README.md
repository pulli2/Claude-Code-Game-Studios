# Stadt: Straße, Wohnviertel, Zentrum und Schulviertel

Eigenes Godot-4.8-Projekt, unabhängig von "Einsatz Falke". Ordner in Godot öffnen, Import abwarten, F5.

**Steuerung:** Remy ist von hinten zu sehen, wie in GTA. WASD gehen (Remy dreht sich in die Laufrichtung), Umschalt rennen, gehalten Sprint, Leertaste springen, Maus dreht die Kamera, Mausrad Abstand, rechte Maustaste über die Schulter schauen, **V** Ich-Sicht, **E** bedienen (Tür, Fenster, Schublade, Deckel, Pumpe, Schalter, Schirm, Markise, Schaukel, Feuer), linke Maustaste Gegenstand halten und werfen, Esc Maus frei.

**Klettern:** gegen Leiter, Netz, Kletterwand, Tau oder Sprossenwand laufen. W hinauf, S hinab, A/D seitlich, Leertaste loslassen. **Rutschen:** oben auf die Rutsche zugehen. **Schaukel, Karussell, Wippe, Federtier:** mit E aufsitzen, mit W Schwung geben, mit E absteigen.

| Pfad | Inhalt |
|---|---|
| `blender/kit.py` | Baukasten: Fenster, Türen, Gesimse, Balkone, Geländer, Treppen, Möbelmodule, Sanitär |
| `blender/house.py` | setzt Probehaus und Nachbarhäuser zusammen, exportiert nach `assets/haus/` (`python house.py ../assets/haus`, braucht das Paket `bpy`) |
| `blender/hof.py` | Außenanlage: Mauern, Zaun und Tor, Laube, Schuppen, Pumpe, Schaukel, Müllhaus, Beete, Schirm |
| `blender/strasse.py` | die 13 Häuser der Straße, jedes mit eigener Bauform; dazu die Fernfassaden `fern.glb` |
| `blender/putz.py`, `blender/abnutzung.py`, `blender/stuck.py` | gealterte Fassaden: Putzausbrüche und Risse mit Maske je Haus, abgenutzte Kanten, Stuckornamente (Schalter `alt` und `schmuck` je Haus in `strasse.py`) |
| `tools/mauerkarten.py` | zerlegt Ziegel- und Quadertexturen in einzelne Steine für `src/shaders/mauer.gdshader` |
| `tools/scans.py` | macht aus CC0-Fotoscans kachelbare 4K-Sätze `assets/textures/scan_*` (Fassaden, Dächer, Putz, Stein) |
| `blender/detail.py` | Dachtechnik, Geländer, Lampen, Klingeltafeln, Ladenfronten und Glasdächer für alle Häuser |
| `src/shaders/spiegelung.gdshaderinc`, `scheibe.gdshader`, `laufspur.gdshader` | klare Spiegelung für Fensterglas; Wasserspuren unter Fensterbänken |
| `blender/laeden.py` | Läden, Lager und Wohnungen dieser Häuser mit Möbellisten (`strasse.json`) |
| `blender/wohnhaus.py` | zwei Einfamilienhäuser: Klinkerhaus mit Schaukel, Flachdachhaus mit Pool und Dachterrasse |
| `blender/hochhaus.py` | Wohnturm (51 m), Kontorhaus (75 m), Wolkenkratzer im Stil des Art déco (231 m) und aus Glas (274 m) |
| `blender/schule.py` | Schule mit Turnhalle und Schulhof, Kindergarten, Spielplatz; Kletterflächen und Rutschbahnen in `schule.json` |
| `blender/kita.py` | Innenausbau (Paneele, Leisten, Balken, Vorhänge), Kindermöbel, Spielzeug, Aquarium, Eisenbahntisch |
| `blender/muster.py`, `tools/musterung.gd` | Prüfwerkzeug: einzelne Modelle in Nahaufnahme rendern |
| `src/schule.gd` | Schulviertel (`src/schule.tscn`): Aufbau, Lichtschalter, Wasserhähne, Tafeln, Schulglocke, Korbzähler |
| `src/spielgeraet.gd` | Schaukeln, Federtiere, Wippe, Karussell: Bewegung und Mitfahren |
| `tools/spieltest.gd` | klettert, rutscht und fährt auf jedem Gerät, schaltet jeden Lichtschalter |
| `tools/spielfilm.gd` | Klettern, Rutschen, Schaukeln und Korbwurf aus Sicht der Figur als Einzelbilder |
| `tools/himmel_kappen.py` | begrenzt die Sonnenscheibe im Himmelsbild |
| `tools/bilder_kita.py` | Straßenteppich und Bilderbücher |
| `tools/bilder_schule.py`, `tools/klang.py` | Landkarte, Globus, Tafelbilder, Kinderbilder; Klang der Schulglocke |
| `blender/strandbar.py`, `blender/strandmoebel.py`, `tools/strandleute.py` | Strandbar, Rettungsturm, Liegen, Schirme und Badegäste; aufgestellt von `src/kueste.gd` und `src/strandleute.gd`, Stadtrand in `src/stadtrand.gd` |
| `tools/pflanzen_strand.py`, `tools/felsen.py` | Palmen, Dünengras, Agaven und Felsen für Strand bis Wald, Liste in `docs/pflanzen.md` |
| `tools/pflanzen.py`, `src/pflanzen.gd` | Bäume, Sträucher, Hecken: Netze und Texturen erzeugen (numpy, scipy, Pillow), laden, Detailstufen |
| `src/haeuser.gd` | stellt Häuser auf, richtet sie ein, entfernte Straßenstücke und Skyline |
| `tools/texturen4k.py` | eigene 4K-Texturen: Ziegel, Quader, Putz, Beton, Dächer, Holz, Böden, Gebrauchsspuren |
| `blender/fensterraeume.py`, `src/shaders/raum.gdshader` | Zimmer hinter den Fenstern der Hochhäuser |
| `src/shaders/gebraucht.gdshader` | abgegriffene Kanten, Kratzer und Lackschäden an Möbeln und Spielgeräten |
| `tools/turm.gd` | schnelle Prüfbilder einzelner Häuser ohne den Rest der Stadt |
| `src/ort.gd`, `src/vorort.gd`, `src/zentrum.gd` | Wohnviertel und Zentrum (eigene Szenen `src/vorort.tscn`, `src/zentrum.tscn`) |
| `src/bergland.gd`, `src/bergland.tscn` | Berge als Terrain3D-Gelände, zum Begehen mit F6 starten; vorher `tools/erweiterungen_holen.sh` (`docs/werkzeuge.md`) |
| `src/platz.gd`, `src/passanten.gd` | Musterecke im Zentrum: Platz, Allee mit Verkehr, Café, Laternen, Menschen |
| `src/tageszeit.gd`, `src/shaders/himmel.gdshader` | Uhr, Sonne, Mond, Himmel und Lampen; im Zentrum Taste T = Uhr anhalten, Bild auf/ab = halbe Stunde vor/zurück |
| `tools/menschen.py`, `tools/plakate.py` | bauen die zwölf Personen mit ihren Bewegungen und die Plakate |
| `tools/mixamo_lesen.gd` | liest Mixamo-FBX in JSON; danach `tools/menschen.py ... alle <json-Ordner>` überträgt die Aufnahmen auf die Personen |
| `tools/gang.py` | gerader Gang aus einer Mixamo-Aufnahme: Beine übernommen, Arme frei schwingend, Füße rutschfrei aufgesetzt |
| `src/remy_figur.gd`, `src/remy_haltung.gd`, `src/kamera_hinten.gd` | Remy als Spielfigur: Bewegungsbaum, Füße auf Stufen, Hände am Gegenstand, Kamera von hinten (Anleitung `docs/remy.md`) |
| `tools/remy_bewegungen.gd`, `tools/remytest.gd` | überträgt freie Bewegungen auf Remy und baut eigene; prüft Laufen, Kamera, Treppe, Tür, Kiste, Klettern, Schaukel und Rutsche in einer Übungshalle |
| `tools/remy_rundgang.gd`, `tools/remy_spielplatz.gd`, `tools/remy_film.gd` | Remy im echten Haus, an den Spielgeräten und als Film (`docs/remy.md`) |
| `src/remy.gd`, `tools/remy.py`, `tools/remy_bauen.gd` | Hauptfigur Remy: `remy.py <json-Ordner> <remy.json>` rechnet die Bewegungen, `remy_bauen.gd -- <remy.json>` speichert sie für Godot |
| `tools/musterecke.gd` | Prüfbilder der Musterecke aus festen Kameras: `-- <ordner> platz:21,cafe:18.6 [breite]` |
| `tools/passantentest.gd` | prüft ohne Bild, ob Passanten durch Dinge, Autos oder ineinander laufen: `-- [minuten]` |
| `tools/spaziergang.gd` | Film hinter der Schulter durch die Musterecke, fortsetzbar: `godot --fixed-fps 24 -s tools/spaziergang.gd -- <ordner> <breite> <von-bis>`, Breite 0 schreibt nur den Zeitplan |
| `tools/turmfilm.gd` | Film vom Platz durch die Halle der Tour Étoile auf die Dachterrasse; Aufruf wie `spaziergang.gd`. Bild 0 weglassen, dort steht die Kamera noch falsch. Fünftes Argument `seite` zeigt den Gang bei Tag von der Seite, das sechste sind die Bilder je Sekunde |
| `tools/ton.py` | macht aus dem Zeitplan die Tonspur des Films: `python3 tools/ton.py zeitplan.json ton.wav` |
| `src/aufzug.gd` | Aufzüge: Ruftaste, Tafel in der Kabine, Fahrt |
| `tools/pruefung.gd` | prüft je Ort, ob jeder Raum zu Fuß erreichbar ist und nichts umfällt: `-- main`, `-- vorort`, `-- zentrum` oder `-- schule` |
| `tools/fernbacken.gd`, `tools/fernfassaden.py`, `tools/baumbacken.gd` | backen Fassaden und Bäume der Fernansicht, `tools/fernschau.gd` zeigt sie |
| `src/fernhaus.gd`, `src/fernbaum.gd` | leichte Häuser und Bäume der Stadt in der Ferne |
| `src/hof.gd` | Hof einrichten: Möbel, Pflanzen, Rasen, Efeu, Licht, Wasser, Feuer |
| `src/materials.gd` | PBR-Material zu jedem Materialnamen |
| `src/street.gd` | Straße, Einrichtung, Licht, bewegliche Teile, Abendstimmung (`evening()`) |
| `src/tour.gd`, `tools/walk_test.gd` | Rundgang mit echter Spielerkollision als Test |
| `tools/bildrate.tscn` | misst die Bildrate an fünf Punkten, mit und ohne Pflanzen: öffnen, F6, etwa drei Minuten warten |
| `tools/shots.gd`, `tools/film.gd` | Prüfbilder und Film |
| `blender/stockwerke.py`, `blender/stock_a.py` bis `stock_e.py`, `blender/stockmoebel.py` | Obergeschosse der Straßenhäuser ab dem 2. OG: 27 Etagen mit Räumen, Möbeln und Bedienbarem (Anleitung `docs/stockwerke.md`) |
| `src/stockwerke.gd` | lädt diese Etagen beim Näherkommen: Kollision, Licht, Schalter, Wasser, Fernseher, Klänge |
| `tools/bild.sh`, `tools/etagentest.gd`, `tools/wendeltest.gd`, `tools/last_oben.gd` | Bilder einzelner Etagen, Prüfung von Laufwegen und losen Teilen, Wendeltreppe, Zeichenlast |
| `tools/strassen*.py`, `src/strassen*.gd` | Straßennetz mit Autobahn, Landstraße, Stadtstraßen, Brücken, Unterführung und Verkehr (Anleitung `docs/strassen.md`) |
| `tools/strassentest.gd`, `tools/strassenbild.gd` | Laufwege und Verkehr prüfen, Prüfbilder aus festen Kameras |
| `tools/gemaelde.py`, `tools/tapeten.py`, `tools/klaenge.py` | Ölgemälde, Tapeten und Geräusche der Obergeschosse |

Begehbar: Grundschule mit zwei Geschossen und Turnhalle, Kindergarten, Spielplatz; das Probehaus mit Café, vier Wohngeschossen, Hof und Garten; 13 Häuser der Straße mit Laden oder Werkstatt, Lager und einer Wohnung; zwei Einfamilienhäuser; in den vier Türmen Halle, Aufzug und einzelne Geschosse.
Szenen einzeln öffnen und mit F6 starten: `src/main.tscn` (Straße), `src/vorort.tscn` (Wohnviertel), `src/zentrum.tscn` (Zentrum), `src/schule.tscn` (Schulviertel), `src/strassen.tscn` (Straßennetz).

Bewegliche Teile erkennt Godot am Objektnamen aus Blender: `dreh_p88_…` (Hochachse, Grad), `kipp_m105_…` (Querachse), `zug_p34_…` (cm nach vorn), `pendel_…` (Schaukel), `schirm_…` (Stoff falten), `feder_…`, `wippe_…`, `kreisel_…` (Spielgeräte; mit `_sitz` im Namen zum Aufsitzen).
