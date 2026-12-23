# Stadt: Straße, Wohnviertel und Zentrum

Eigenes Godot-4.8-Projekt, unabhängig von "Einsatz Falke". Ordner in Godot öffnen, Import abwarten, F5.

**Steuerung:** WASD gehen, Umschalt laufen, Leertaste springen, Maus umsehen, **E** bedienen (Tür, Fenster, Schublade, Deckel, Pumpe, Schalter, Schirm, Markise, Schaukel, Feuer), linke Maustaste Gegenstand halten und werfen, Esc Maus frei.

| Pfad | Inhalt |
|---|---|
| `blender/kit.py` | Baukasten: Fenster, Türen, Gesimse, Balkone, Geländer, Treppen, Möbelmodule, Sanitär |
| `blender/house.py` | setzt Probehaus und Nachbarhäuser zusammen, exportiert nach `assets/haus/` (`python house.py ../assets/haus`, braucht das Paket `bpy`) |
| `blender/hof.py` | Außenanlage: Mauern, Zaun und Tor, Laube, Schuppen, Pumpe, Schaukel, Müllhaus, Beete, Schirm |
| `blender/strasse.py` | die 13 Häuser der Straße, jedes mit eigener Bauform; dazu die Fernfassaden `fern.glb` |
| `blender/laeden.py` | Läden, Lager und Wohnungen dieser Häuser mit Möbellisten (`strasse.json`) |
| `blender/wohnhaus.py` | zwei Einfamilienhäuser: Klinkerhaus mit Schaukel, Flachdachhaus mit Pool und Dachterrasse |
| `blender/hochhaus.py` | Wohnturm (51 m), Kontorhaus (75 m), Wolkenkratzer im Stil des Art déco (231 m) und aus Glas (274 m) |
| `src/haeuser.gd` | stellt Häuser auf, richtet sie ein, entfernte Straßenstücke und Skyline |
| `src/ort.gd`, `src/vorort.gd`, `src/zentrum.gd` | Wohnviertel und Zentrum (eigene Szenen `src/vorort.tscn`, `src/zentrum.tscn`) |
| `src/aufzug.gd` | Aufzüge: Ruftaste, Tafel in der Kabine, Fahrt |
| `tools/pruefung.gd` | prüft je Ort, ob jeder Raum zu Fuß erreichbar ist und nichts umfällt: `-- main`, `-- vorort` oder `-- zentrum` |
| `tools/fassaden.gd` | malt die Vorderseiten der fernen Baukörper |
| `src/hof.gd` | Hof einrichten: Möbel, Pflanzen, Rasen, Efeu, Licht, Wasser, Feuer |
| `src/materials.gd` | PBR-Material zu jedem Materialnamen |
| `src/street.gd` | Straße, Einrichtung, Licht, bewegliche Teile, Abendstimmung (`evening()`) |
| `src/tour.gd`, `tools/walk_test.gd` | Rundgang mit echter Spielerkollision als Test |
| `tools/shots.gd`, `tools/film.gd` | Prüfbilder und Film |

Begehbar: das Probehaus mit Café, vier Wohngeschossen, Hof und Garten; 13 Häuser der Straße mit Laden oder Werkstatt, Lager und einer Wohnung; zwei Einfamilienhäuser; in den vier Türmen Halle, Aufzug und einzelne Geschosse.
Szenen einzeln öffnen und mit F6 starten: `src/main.tscn` (Straße), `src/vorort.tscn` (Wohnviertel), `src/zentrum.tscn` (Zentrum).

Bewegliche Teile erkennt Godot am Objektnamen aus Blender: `dreh_p88_…` (Hochachse, Grad), `kipp_m105_…` (Querachse), `zug_p34_…` (cm nach vorn), `pendel_…` (Schaukel), `schirm_…` (Stoff falten).
