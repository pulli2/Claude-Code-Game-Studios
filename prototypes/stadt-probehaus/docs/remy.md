# Remy steuern

`StadtPlayer` (`src/player.gd`) bleibt die Spielfigur mit Kollision und Eingabe. Neu hängen daran:

| Datei | Aufgabe |
|---|---|
| `src/remy_figur.gd` | sichtbarer Körper: Richtung, Bewegungsbaum, Schrittfrequenz, Hinsetzen |
| `src/remy_haltung.gd` | nach der Bewegung: Füße auf Stufen, Hände greifen, Bücken, Kopf schaut mit |
| `src/kamera_hinten.gd` | führt `eye` hinter die Schulter, Wände schieben sie heran |

**Nötige Dateien, nicht im Git:** `assets/menschen/remy/Remy.fbx`, `assets/menschen/remy/bewegungen.res` (Paket Musterecke) und `assets/menschen/remy_frei.res`
(`stadt/remy/` in der Projektablage). Fehlen sie, bleibt es bei der Ich-Sicht.

**Werkzeuge** (`godot -s …`) starten in der Ich-Sicht wie früher, `ich_sicht(false)` schaltet um.

## Schnittstelle
- `ich_sicht(an)`, `sichtbar(an)`, `blick() -> {von, richtung}`, `augenhoehe` (statt `eye.position.y`), `strahl_maske`
- `figur.setze(augen, fahrer)` je Bild im Fahrzeug, `figur.steh_auf()` danach, `figur.greife(punkt)`, `figur.nur_schatten(an)`
- `rotation.y` und `eye.rotation.x` sind die Blickrichtung der Kamera, `figur.blick_yaw` ist die des Körpers.

## Tempo
Gehen 2,0 m/s, rennen 4,6, nach 1,4 s mit Umschalt Sprint 6,4; mit Gegenstand oder über die Schulter 1,4. Werte oben in `player.gd`.

## Bewegungen
Gangarten sind alle 1 s lang und beginnen in der Mitte des linken Standbeins, `weg` in den Metadaten ist der Meter-Wert je Doppelschritt.
Neu bauen: Dateien von Mesh2Motion laden, mit `tools/mesh2motion_entpacken.mjs` entpacken, dann `godot --headless -s tools/remy_bewegungen.gd -- <ordner>`.
Eigene Haltungen stehen dort als Gliederrichtungen (`RUTSCHE`, `SCHAUKEL_VOR`, `SCHAUKEL_RUECK`).

## Prüfen
`godot --headless --fixed-fps 60 -s tools/remytest.gd`, mit Bildern: ohne `--headless` und `-- <ordner>`.

| Werkzeug | Prüft |
|---|---|
| `tools/remytest.gd` | jede Bewegung einzeln in der Übungshalle |
| `tools/remy_rundgang.gd` | alle Etagen des Probehauses: Weg, Bedienen, Kamera; mit Ordner Bilder an den Stationen |
| `tools/remy_spielplatz.gd` | Klettern, Rutsche und Spielgeräte im Schulviertel, Bilder schräg von der Seite |
| `tools/remy_film.gd` | Film über echte Tastendrücke: Gehweg, Sprung, Cafétür |
