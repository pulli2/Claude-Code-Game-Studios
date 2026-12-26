# Übrige Innenstadt im Stil der Musterecke

Stand 26.12.2026: gebaut. Prüfkameras `v_*` in `tools/musterecke.gd`; `BEREICH=x,y,halbmesser` baut nur einen Ausschnitt und spart Speicher.

| Datei | Aufgabe |
|---|---|
| `src/viertel.gd` | Straßen, Markierung, Bordsteine, Gehwegbeläge, Ampeln, Bauminseln, Laternen, Cafés, Parkautos, Rundkurse |
| `src/viertel_plaetze.gd` | Marktplatz (-32, -113), Stadtpark (185, 39), kleine Parks, Vorplätze der Türme, Fußgängerzone hinter der Plaza |
| `src/stadtleben.gd` | 34 Fußgänger, 22 Gäste und 26 Lampen wandern mit der Kamera; nachts weniger Menschen; Uhr der Ampeln |
| `src/strassen_verkehr.gd` | geschlossene Rundkurse, Halt bei Rot |
| `tools/vierteltest.gd` | Hindernisse auf Gehwegen und Fahrspuren, Rotlicht, Zusammenstöße |

Assets: `/mnt/project-files/stadt/innenstadt/innenstadt_assets.zip` über `assets/` entpacken.

Die Querstraße x = 385 ist 20 m breit (Fassaden 26 m) und hat einen Mittelstreifen für die Hochbahn. An den Feldern in `BAHNHALTE` bleibt er frei für die Stationen.

# Plan vom 25.12.2026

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
