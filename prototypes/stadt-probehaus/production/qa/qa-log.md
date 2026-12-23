# QA-Log Probehaus

| Nr. | Befund | Behebung |
|---|---|---|
| 1 | Schwarze Pixel an Gardinen (Potenz einer negativen Zahl im Shader) | Wert begrenzt |
| 2 | Sonne am Himmel stand nicht dort, wo das Licht herkommt | Himmel passend gedreht |
| 3 | Deckenleiste des Hausflurs lief quer durchs Treppenhaus | Leiste endet am Flur |
| 4 | Treppenholz zu rot | Eichenfurnier dunkel getönt |
| 5 | Bücherregale und Bilderrahmen leer | gefüllt |
| 6 | Außenwände in den Räumen andersfarbig als Innenwände | Raumfarben auf allen Wänden |
| 7 | Bögen und Käfigschatten an der Decke | Würfelschatten, Lampenkörper werfen keinen Schatten |
| 8 | Zweiter Treppenlauf endete 12 cm unter dem Podest, Figur blieb hängen | Rampe verschoben |
| 9 | Geländer versperrte den Ausgang auf das oberste Podest | entfernt |
| 10 | Schlafzimmertür blockierte offen den Weg in der Küche | schlägt jetzt ins Schlafzimmer auf |
| 11 | Küchenstühle kippten um (Kollision mit der Tischdecke) | Tische mit genauer Kollisionsform |
| 12 | Pflanze im Café kippte um und versperrte den Weg zum Lager | fest aufgestellt |
| 13 | Alle Lampen im Haus wurden immer berechnet | nur Lampen des eigenen Geschosses, ferne ohne Schatten |
| 14 | Café in manchen Bildern ganz weiß und schwarz, auch durchs Schaufenster | Auslöser ist die Spiegelsonde des Cafés (eingegrenzt durch Aus- und Einschalten); entfernt, Spiegelungen kommen dort aus GI und SSR. Welches Material den ungültigen Wert liefert, ist offen |
| 15 | Griffe von Markise und Feuerstelle lagen am Weltursprung | Körper ohne Physik-Synchronisierung aufbauen |
| 16 | Kantholz im Hof zu orange | Ton entsättigt |
| 17 | Efeu als dünne schwarze Ranken | kleinere, hellere Blätter, dichterer Wuchs |
| 18 | Axt stand auf dem Stiel, Besen stand frei | Axt steckt im Hackklotz, Besen lehnt an der Mauer |
| 19 | Hochbeet mit dürren Stängeln | Kräuter und Blumen, dichter gepflanzt |
| 20 | Straßenbild zeichnete den ganzen Hof mit (15 Mio. Dreiecke) | Straßenraum und Hof blenden sich gegenseitig aus, Nachbarfenster ohne Fasen |
| 21 | Schublade der Werkbank nicht erreichbar | Blickpunkt im Rundgang korrigiert |
| 22 | Lampenschatten wurden in jedem Durchlauf neu berechnet, auch ohne Änderung | `shadow_enabled` wird nur noch bei einem Wechsel gesetzt |
| 23 | Pflanzkübel an der Hauswand war leer (im Rundgang-Video noch zu sehen) | Erde und Farne eingesetzt, Prüfbild gut, Rundgangtest danach 0 Fehler |

Rundgangtest: `godot --headless --fixed-fps 60 -s tools/walk_test.gd`

## Straße, Wohnviertel und Zentrum (23.12.2026)

| Nr. | Befund | Lösung |
|---|---|---|
| 24 | Ladenschilder von Erker verdeckt oder hinter Rahmen | Schilder versetzt, Weinladen mit eigener Tafel |
| 25 | Lücke am linken Ende der fernen Südseite | Fernhäuser werden vom Rand des spielbaren Teils nach außen gesetzt |
| 26 | Rotlicht der Dunkelkammer schien durch die Wand ins Schlafzimmer | beide Lampen mit Schatten |
| 27 | Straßenbäume: Wurzelanlauf hing wie ein Lampenschirm über einem dünnen Stamm | eigener Hochstamm aus `blender/linde.py` |
| 28 | Zentrum stand auf einer leeren grauen Ebene | Straßenraster mit rund 1.700 Baufeldern, Parks und weiteren Türmen |
| 29 | Weißer Lichtball mit schwarzem Kern auf fernen Fensterscheiben | Glas etwas rauer, Sonnenglanz läuft nicht mehr über |
| 30 | Hecken mit 315 Mio. Dreiecken | leichteres Strauchmodell, weniger Büschel, je 20-m-Feld ein Stapel: rund 10 Mio. vor Detailstufen |
| 31 | Buchladen mit 16,6 Mio. Dreiecken in voller Feinheit | Bücher je 2-m-Feld gestapelt, Detailstufen wirken je Regal |
| 32 | Schrank versperrte im Uhrenladen den Weg zum Lager | schmalerer Schrank, versetzt |
| 33 | Hocker fiel vom Balkon des Wohnturms, Pflanze kippte | neu aufgestellt |

`tools/pruefung.gd`: `main`, `vorort` und `zentrum` ohne unerreichbare Räume. `tools/walk_test.gd`: 56 Bedienungen, 0 Fehler, nichts durchgefallen.
| 34 | Schmuck aller Fassaden warf auch weit weg und aus Innenräumen Schatten | nur noch im Umkreis von 16 m; Räume gegenüber werden nur im sichtbaren Ausschnitt gezeichnet: Buchladen 27 auf 17 Mio. gezeichnete Dreiecke (alle Durchläufe) |
| 35 | Blumenladen mit winzigen Pflanzen und leeren Töpfen | eigene Größe je Pflanzenart, Wandborde |

Offen: Bildrate auf echter Grafikkarte ist noch nicht gemessen, die Prüfbilder entstehen mit einem Software-Treiber.
