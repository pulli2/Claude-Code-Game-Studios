# Stand Punkt 16 und 17 (26.12.2026)
Zweig `claude/project-thread-16skiq`. Bedienung und Aufbau: `steuern.md`, Befunde: `production/qa/qa-log.md`.

Fertig und getestet: Autos (autofahrt, navitest), Karte mit Ziel, Militär, Schnee, Bahnhof (bahntest 78 von 78).

Offen:
1. `flugverkehrtest.gd -- umland 45` mit dem behobenen Stau in der Warteschleife laufen lassen (rund 30 Minuten). Bisher nicht bestätigt.
2. Kurzes Video: `FILM=<Sekunden> SCHNELL=1 BEL=0.8 … steuerschau.gd -- <ausgabe> strassen auto`, danach mit ffmpeg zusammensetzen (15 Bilder je Sekunde).
3. Prüfbilder Flughafen: `flughafen kabine berg_vorfeld flug`; je Bild ein eigener Lauf, sonst reicht der Speicher nicht.
4. Hauswände ohne Fenster im Bild `strassen auto_steht` ansehen. Handhaltung nach der letzten Feineinstellung noch einmal ansehen.
5. Pull Request öffnen, Punkt 16 und 17 in der To-do-Liste abhaken. Danach Orte aus Punkt 19 in `FahrNavi.ORTE` eintragen.
