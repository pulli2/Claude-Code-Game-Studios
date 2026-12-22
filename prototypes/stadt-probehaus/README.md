# Stadt: Probehaus

Eigenes Godot-4.8-Projekt, unabhängig von "Einsatz Falke". Ordner in Godot öffnen, Import abwarten, F5.

Im Git liegt nur der Code. Modelle und Texturen stecken in den drei Zip-Dateien `probehaus_teil1..3.zip` in den Projektdateien.

**Steuerung:** WASD gehen, Umschalt laufen, Leertaste springen, Maus umsehen, **E** bedienen (Tür, Fenster, Schublade, Deckel, Pumpe, Schalter, Schirm, Markise, Schaukel, Feuer), linke Maustaste Gegenstand halten und werfen, Esc Maus frei.

| Pfad | Inhalt |
|---|---|
| `blender/kit.py` | Baukasten: Fenster, Türen, Gesimse, Balkone, Geländer, Treppen, Möbelmodule, Sanitär |
| `blender/house.py` | setzt Probehaus und Nachbarhäuser zusammen, exportiert nach `assets/haus/` (`python house.py ../assets/haus`, braucht das Paket `bpy`) |
| `blender/hof.py` | Außenanlage: Mauern, Zaun und Tor, Laube, Schuppen, Pumpe, Schaukel, Müllhaus, Beete, Schirm |
| `src/hof.gd` | Hof einrichten: Möbel, Pflanzen, Rasen, Efeu, Licht, Wasser, Feuer |
| `src/materials.gd` | PBR-Material zu jedem Materialnamen |
| `src/street.gd` | Straße, Einrichtung, Licht, bewegliche Teile, Abendstimmung (`evening()`) |
| `src/tour.gd`, `tools/walk_test.gd` | Rundgang mit echter Spielerkollision als Test |
| `tools/shots.gd`, `tools/film.gd` | Prüfbilder und Film |

Begehbar: Café, Lager, Hausflur, Treppenhaus bis 3. OG, im 1. OG Flur, Salon, Küche, Schlafzimmer, Bad, Arbeitszimmer, Balkone, dazu Hof, Garten und Geräteschuppen.
Noch nicht eingerichtet: Wohnungen im 2. und 3. OG (Türen fest geschlossen), Nachbarhäuser.

Bewegliche Teile erkennt Godot am Objektnamen aus Blender: `dreh_p88_…` (Hochachse, Grad), `kipp_m105_…` (Querachse), `zug_p34_…` (cm nach vorn), `pendel_…` (Schaukel), `schirm_…` (Stoff falten).
