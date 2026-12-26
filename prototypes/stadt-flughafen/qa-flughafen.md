# QA Flughafen

Prüfbilder: `tools/flughafenbild.gd` (gut 60 Ansichten), Wege: `tools/flughafentest.gd`, Flüge: `tools/flugtest.gd`.

| Befund | Behebung | Nachgeprüft |
|---|---|---|
| L-600: zwei Toiletten standen in den Gängen | außen neben die Gänge gesetzt | Weg bis zum Sitz und ins Cockpit |
| Spalt zwischen Fluggastbrücke und Flugzeug, Figur fiel durch | Trittfläche im Faltenbalg | Gate 1 und 2 |
| Tür der R-50 niedriger als die Figur | Figur zieht den Kopf ein | Einstieg über die eigene Treppe |
| Cockpitschwelle 28 cm zu hoch | höhere Stufe für die Figur | alle Cockpits |
| Tore der Feuerwache standen über dem Dach | Teleskoptore hinter dem Sturz | Bild wache |
| Pflanzen ohne Topf, einige außerhalb der Wand | eine Pflanze je Rundtopf | Bilder halle, auskunft |
| Regale im Hangar zehnfach zu groß | richtiger Maßstab | Bild hangar |
| Waren ragten aus dem Regal | Reihe endet vor der Wange | Bild presse |
| Boden rötlich, Wiese braun, Beton fleckig | Materialien abgestimmt | Bilder halle, luft, vorfeld |
| Halle im Spiel zu dunkel, danach überstrahlt | Lichtrechnung ohne SDFGI, Belichtung angepasst | Bilder mit Belichtungsautomatik |
| Hohe Last durch Einzelteile | Autos, Bäume, Türme zusammengefasst: Vorfeldansicht 6000 auf 2700 Zeichenaufrufe | flughafenlast.gd |

Wege: gross, mittel, regio, klein, ankunft, tower, fahren, knoepfe (157 Bedienelemente), flug: alles in Ordnung.
Flüge: vier Flugzeuge mit Autopilot und mit Handsteuerung: alles in Ordnung.
Offen: Bildrate auf einer echten Grafikkarte, hier stand keine zur Verfügung.

## Flughafen Strand

| Befund | Behebung | Nachgeprüft |
|---|---|---|
| Untere Stufen der Fluggasttreppe versperrt | Fahrgestell der Treppe gekürzt, auch am Flughafen Berg | Wege mittel, beide Flughäfen |
| Wandbilder der Feuerwache steckten in der Wand | nach außen gesetzt | Bild wache |
| Feuerwache und Autovermietung zu leer | Sperrfläche mit Schrift, Wandbilder an den Seiten | Bilder wache, vermietung |
| Personen standen in den Kontrollspuren | versetzt | Weg mittel |
| Automat mit E nicht erreichbar | Griff vergrößert | Weg mittel |
| Rund 100 Palmen als Einzelteile mit je vier Stufen | Palmen abseits der Wege als Stapel | flughafenlast.gd |
| Karte: Straße endete 16 cm über der Vorfahrt | Ende der Straße als flache Rampe | Weg zufahrt |
| Karte: am Meer nur Wiese bis ins Wasser | Sandstrand mit Brandung und Dünen | Bilder strand, abflug |
| Karte: Sand, Beton und Halle überstrahlt | Belichtung rund um den Flughafen angepasst | sechs Endbilder |
| Karte: Kante am Horizont über dem Meer | Wasserfläche bis 46 km | Bild meer |
| Karte: C-200 prallte nach dem Start gegen die Landzunge | Hügel in der Startrichtung abgeflacht | Flüge C-200, R-50, B-9 mit Landung |

In der Karte, verschoben und gedreht: zufahrt, mittel, regio, klein, ankunft bis zur Bahnstation, hof, tower, knoepfe (131), fahren, stand ohne Fehler.
Offen: Bildrate auf einer echten Grafikkarte. Außenansichten zeichnen 4 bis 9 Millionen Dreiecke mit 1400 bis 5800 Aufrufen.
Geprüft wurde die Karte ohne die Häuserzeilen und den Militärstützpunkt des Straßennetzes und ohne Schneeberge (Speicher der Prüfmaschine).
