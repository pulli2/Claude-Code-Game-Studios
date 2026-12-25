# Plan: übrige Innenstadt im Stil der Musterecke

Stand 25.12.2026: pausiert. Fertig ist nur die Bestandsaufnahme, am Aufbau wurde noch nichts geändert.
Prüfkameras: `plan`, `luft`, `nordstrasse`, `ecke_no`, `ostgasse`, `suedstrasse`, `suedwest`, `allee_weit` in `tools/musterecke.gd`.

## Befunde
- Außerhalb von Platz und Allee: grobe Asphaltfläche ohne Markierung, Gehweg ohne Bordstein, keine Autos, Lampen, Möbel, Menschen.
- Die Spalten x = -40/40 überschneiden sich ab den Reihen y 69 und -113 mit den Spalten 105/-105 (69 bis 76 m); Häuser stehen dort ineinander.
- Fernbäume (6 Dreiecke) stehen teils direkt am Gehweg und sehen aus der Nähe falsch aus.
- Felder der fernen Türme sind leere beige Platten.
- Gehwege und Häuser der Fernblöcke haben keine Kollision.

## Vorgehen
1. Spalten -40/40 außerhalb des Platzes schmaler, echte Fassaden (`near`) bis 170 m statt 130 m.
2. Neue Datei `src/viertel.gd`: Fahrbahn, Markierung, Bordsteine, Granitgehweg, Lampen, Parkautos als Stapel je Sektor für alle vollen Blöcke bis rund 600 m um (330, 0); echte Bäume nah, Fernbäume erst ab rund 130 m; Kollision je Block.
3. Nachtlicht: rund 28 Lichtquellen wandern zu den nächsten Laternen, statt je Laterne eine.
4. Verkehr auf x = -64,5 und 64,5 sowie y = 99 und -83 mit Ampeln an den Kreuzungen; Passanten auf den Gehwegen.
5. Stadtpark an der Allee, Marktplatz, gestaltete Vorplätze um die fernen Türme.
6. Prüfbilder bei Tag und Nacht, Passantentest, `pruefung.gd -- zentrum`.

## Absprachen
- Der Stadtrand ab rund 600 m, Strandzeile und Baufelder für Bahnhof, Polizei, Feuerwehr, Krankenhaus gehören zu „Strand und Pflanzen in die Stadt bauen“ (`src/stadtrand.gd`).
- Straßenmitten bei x = -145 und x = 385 bleiben für die Hochbahn frei.
