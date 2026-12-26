# Prüfbericht Bahnhof

Stand 24.12.2026, Godot 4.8, Software-Vulkan (kein Grafikchip vorhanden). Bildrate auf echter Hardware ist daher nicht gemessen.

## Befunde und Behebung
| Nr. | Befund | Behebung |
|---|---|---|
| 1 | Figur blieb an Treppen, Rolltreppen und Zugtüren hängen | Kollisionskörper gekürzt, Figur steigt Stufen hinauf, Rampe an Niederflurtüren |
| 2 | Figur fiel in Kurven aus dem Zug | Zuordnung zum Wagen im gesamten Tunnel |
| 3 | Seitenhof war eine Sackgasse | Tor in der Backsteinmauer zum Bahnsteig 1 mit Schildern |
| 4 | 14.700 Zeichenaufrufe auf dem Vorplatz | Ferne Wagen, Sitze, Schienen und Drähte zusammengefasst |
| 5 | Häuser mit kahlen Ziegelgiebeln | Eckhäuser mit echten Fassaden |
| 6 | Pflaster zu orange, Wiese gelb, Schotter zu glatt | Farben angepasst, grober Bruchstein aus Poly Haven |
| 7 | Uhrzeit und Zugnummer am Bahnsteigschild übereinander, Meldung über dem Fahrweg | Aufteilung geändert, Meldung und Weg wechseln sich ab |
| 8 | Zaun stand im Seitenhof und wirkte weiß | versetzt, aus der Ferne durchsichtiger |
| 9 | Führerstand des Éclair leer, kleines Fenster | größere Scheiben, Dachkonsole, Sonnenblenden, Seitenkonsolen, Griffe |
| 10 | Tacho im Führerstand lief nach | Anzeigen im Führerstand werden fortlaufend erneuert |
| 11 | Hefte, Bücher und Modellbahnkartons ohne Motiv, Flaschen weiß | eigene Bildtafeln: 24 Hefte, 16 Bücher, 12 Kartons, 8 Etiketten, neue Flaschen |
| 12 | Kahle Wände in Brasserie, Bäckerei, Blumenladen, Modellbahnladen und Wartesaal | Vertäfelung, Spiegel, Bilder, Vorhänge, Tafeln, Wandbretter, Leuchten |
| 13 | Pflanzen wuchsen aus dem Betonboden des Blumenladens | Pflanzentisch mit Töpfen |
| 14 | Topfpflanzen und Waren verschwanden vor der Figur | Stapel in 11-m-Felder geteilt, Ausblendung wirkt örtlich |
| 15 | Böden überdeckten sich und flimmerten (Reisezentrum, Galerie, Turmdach) | Flächen getrennt, Suche mit `tools/flimmer.py` |
| 16 | Vertäfelung und Abfallbehälter versperrten die Tür zum Wartesaal | versetzt, Test geht jetzt hinein |
| 17 | Wandregal der Brasserie steckte in der Wand | vorgezogen |
| 18 | Test „Einsteigen“ hing von der Uhrzeit des Rechners ab (Éclair fuhr vorher ab) | Züge halten für den Test, zwei Läufe hintereinander gut |
| 19 | Schriftzug am Haupteingang lag hinter dem Vordach, Name im Streckennetz über einer Linie | Buchstaben stehen auf dem Vordach, Beschriftung versetzt |
| 20 | Stadtname an mehreren Stellen fest eingetragen | alle Stellen lesen `src/stadt.json` |

## Tests (headless, `tools/bahntest.gd`)
| Abschnitt | Ergebnis |
|---|---|
| wege | 15 von 15 |
| bedienen | 15 von 15 |
| zug (ein- und aussteigen, fünf Reisezüge) | 15 von 15 |
| fahren (mitfahren, alle sieben Züge selbst fahren) | 20 von 20 |
| umlauf (15 Minuten Fahrplan) | 5 von 5 |
| sitze (Bahnhof und alle Züge) | 8 von 8 |

## Last
| Ort | sichtbar | Schatten |
|---|---|---|
| Vorplatz | 3.144 Aufrufe, 4,9 Mio. Dreiecke | 1.104 Aufrufe, 3,1 Mio. |
| Halle | 2.826 Aufrufe, 3,2 Mio. Dreiecke | 1.184 Aufrufe, 3,7 Mio. |

Texturen 2,9 GB, Puffer 0,7 GB.

## Offen
- Bildrate auf Chris' Rechner messen. Texturen belegen etwa 2,9 GB Grafikspeicher, Karten mit 4 GB oder mehr sind ratsam.
- Der Bahnhof ist eine eigene Szene. Der Anschluss an das Straßennetz der Stadt kommt erst, wenn dessen Lage feststeht.

# Kleine Bahnhöfe und Linien (26.12.)

| Nr. | Befund | Behoben |
|---|---|---|
| 21 | Bergstation wirkte leer, Boden eintönig | Kamin mit Feuer, Webteppiche, Fischgrätparkett, Souvenirregale, Pistenplan, Lichterketten |
| 22 | Gelber Fleck auf dem Schneedach: die Spiegelsonde der Halle strahlte hindurch | Schnee liegt auf eigener Ebene und wird von der Sonde ausgenommen |
| 23 | Hochbahn: Halter der Stromschiene auf der falschen Seite, Schwellen fast im Schotter versunken | Halter gedreht, Schotter 3 cm tiefer |
| 24 | Terrazzo wurde nach wenigen Metern einfarbig | Körnung blendet später aus |
| 25 | Hauptbahnhof: Spalt zwischen Gleisfeld und Gelände, Zaun quer durch das Gleisfeld | Betonmauer ringsum, Schotter bis zum Rand, Zaun erst hinter dem Gleisfeld |
| 26 | Betonbild auf Mauern und Pfeilerbalken in die Länge gezogen | Quader mit Bild in echter Größe |
| 27 | Züge am Endbahnhof gaben die Strecke nie frei, zwei Linien standen | Zug wendet sofort bei der Ankunft und sichert den Rückweg |
| 28 | Dasselbe Modell mehrmals aufgestellt: Warnungen „Material fehlt“ | Materialien behalten ihren Namen |
| 29 | Strandstationen lagen hinter einer geschlossenen Häuserzeile | offener Platz mit Wellenmosaik, Palmen, Bänken und Laternen bis zur Uferstraße |
| 30 | Wiese neben dem Gleisfeld am Hauptbahnhof leer | Baumgruppen und Sträucher |
| 31 | Gleise an den Flughafenstationen endeten offen in der Luft | Prellböcke und Abschlussmauer |
| 32 | An Endstationen lagen Hin- und Rückgleis doppelt übereinander | wird nur einmal gebaut |
| 33 | Schnee und Gras füllten die Tunnelöffnungen am Berg | Loch im Gelände, Betondecke dahinter, Erde darüber |
| 34 | Kein Weg zwischen Flughafenstation und Terminal | gepflasterter Weg mit Laternen, Bänken und Bäumen |

## Tests (headless, `tools/linientest.gd`)
| Abschnitt | Ergebnis |
|---|---|
| umlauf (10 Züge, 40 Minuten) | 13 von 13, engster Abstand zweier Züge 4,3 m (Nachbargleis), Halt auf 6 cm genau |
| bedienen (Treppen, Aufzüge, Automaten, Sitze an 11 Stationen) | 54 von 54 |
| mitfahren (4 Fahrten samt Tunnel der Bergbahn) | 12 von 12 |
| hand (Führerstand, Zwangsbremsung, zurück an den Fahrplan) | 4 von 4 |
| bahntest zug nach dem Umbau der Grundklasse | 15 von 15 |
| in der ganzen Stadt: bedienen, mitfahren (`welt`) | 54 von 54, 12 von 12 |
