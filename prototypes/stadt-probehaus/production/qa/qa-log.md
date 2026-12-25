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
| 34 | Schmuck aller Fassaden warf auch weit weg und aus Innenräumen Schatten | nur noch im Umkreis von 16 m; Räume gegenüber werden nur im sichtbaren Ausschnitt gezeichnet: Buchladen 27 auf 17 Mio. gezeichnete Dreiecke (alle Durchläufe) |
| 35 | Blumenladen mit winzigen Pflanzen und leeren Töpfen | eigene Größe je Pflanzenart, Wandborde |
| 36 | Weiße Blendflecke mit schwarzem Kern in der Schulhalle und auf Fensterscheiben (gleiches Bild wie 14) | eingegrenzt auf die Spiegelsonden der Räume: ohne sie ist der Fleck weg. Im Schulviertel entfernt, Spiegelungen kommen aus GI und SSR. Zusätzlich begrenzt: Sonnenscheibe im Himmelsbild (`tools/himmel_kappen.py`), Leuchten aus der globalen Beleuchtung genommen, Lichtpunkt unter dem Lampenschirm |
| 37 | Fliesensockel lief in Schule und Kinderbad quer durch Türöffnungen | Öffnungen ausgespart |
| 38 | Turnhallenboden und Gruppenraum zu dunkel, Linoleum braun, Klassenlampen wie in einer Fabrik | heller Sportboden, Linoleum in Grau und Blau, Opalglaskugeln am Messingrohr |
| 39 | Kindergarten wirkte leer | Wimpelketten, Regenbogen, Sonne und Fische als bemalte Holzfiguren an den Wänden |
| 40 | Leiter im Rutschenturm stand auf der falschen Seite der Luke, Figur blieb an der Kante hängen | Leiter versetzt; beim Klettern wird die Kante vor der Figur gesucht |
| 41 | Röhren- und Wellenrutsche starteten nicht, weil die Brüstungsstange im Weg war | Hinsetzen beginnt schon vor der Stange |
| 42 | Federtiere schaukelten sich bis 86 Grad auf | Schwung begrenzt: Federtier 16, Schaukel 48 Grad |
| 43 | Rutschenturm: nur 1,2 m Kopfhöhe zwischen den Plattformen, Figur kam von der Kletterwand nicht hinein | obere Plattform von 2,90 auf 3,62 m gehoben; ganzer Weg Wand, Plattform, Leiter, Röhrenrutsche im Test durchlaufen |
| 44 | Anzeigetafel und Kletterwand vor Hallenfenstern, Turnbank steckte in der Außenwand | Tafel über den Korb gesetzt, Fenster entfernt, Bank versetzt |
| 45 | Hallenlampen hingen ohne Verbindung unter der Dachschräge | Stangen bis zur Decke |
| 46 | Fußbälle lagen platt am Boden (Modell enthält auch einen luftleeren Ball) | überall der aufgepumpte Ball |
| 47 | Baum stand mitten auf dem Weg des Spielplatzes, Spaten stand frei im Sand | Weg gekürzt, Spaten entfernt |
| 48 | Schulgelände stand am Rand wie ein Podest über dem Nachbarhof | Höfe auf Gehweghöhe gebracht |
| 49 | Kindergarten wirkte billig (Hinweis Chris): leer, blauer Einheitsboden, kahle Wände, flaches Licht | Eichenparkett, Holzpaneele, Balkendecke, bewegliche Vorhänge, Lampions, Spielbereiche; Tageslicht als Flächenleuchte je Fenster, Lampen gedimmt |
| 50 | Grelle Grundfarben passten nicht zum Bistro-Viertel | gedämpfte Farbreihe (Salbei, Senf, Ziegel, Taubenblau) |
| 51 | Einzelprüfung der Modelle: Kopf des Schaukelpferds flach, Rutsche geknickt, Sitzsack kantig, Puppenhaus klobig, Stuhllehne durchstoßen, Holzauto eckig | neu modelliert und erneut geprüft |
| 52 | Teppiche zeigten Karomuster der Textur, Gruppe Fische mit dunklem Boden und leerer Mitte | einfarbige Wolle, Parkett, Aquarium und Kaufladen |
| 53 | Bad, Küche, Halle, Klassenzimmer, Lehrerzimmer und Bibliothek ebenfalls kahl | Paneele, Vorhänge, Bilder, Regale, Handtuchleiste, WC-Türen |
| 54 | Bauklötze kippten vor dem Regal um, Teddys fielen von den Betten | versetzt beziehungsweise fest |
| 55 | Oberer Schulflur leer, Linoleum dort und in Naturkunde grell türkis | Parkett, Balkendecke, Vorhänge, Sitzecke, Regalwand, Teppiche; Spieltest und Raumprüfung danach fehlerfrei |
| 56 | Fassade Salon Colette: glatter Putz, scharfe Kanten, Schlusssteine und Felder nur Klötze, Konsole des Erkers eine Pyramide | Putzhaut mit echten Ausbrüchen bis auf den Ziegel, Risse, Alterungsmaske, abgestoßene Kanten, Stuckornamente, Akanthuskonsole |
| 57 | Fenster im obersten Erkergeschoss fehlte, Wandausschnitt ragte in die Haube; Platten im Erker flackerten | Erkerhöhe und Ausschnitt aufeinander abgestimmt, Platten eingerückt |
| 58 | Sockel flackerte am Türgewände, kein Regenfallrohr am Haus | Sockel gekürzt, Rohr mit Rinnenkasten |
| 59 | Über dem Gurtgesims blieb ein 2 cm hoher Fliesenstreifen sichtbar | Zinkabdeckung mit Gefälle |
| 60 | Übrige 12 Häuser: glatte Wände, gleichförmige Ziegel, Schlusssteine als Klötze | Putzhaut mit Ausbrüchen auf allen Putzbauten (Fachwerk je Geschoss), Ziegel und Quader mit Alterung je Stein, Stuck, Zinkabdeckungen, Fallrohre |
| 61 | Stuckatlas war mit 2048 Bildpunkten für alle Häuser zu klein | 4096 |
| 62 | Teile der Balkonplatte am Weinhaus ohne Material | neue Fasenflächen übernehmen das Material des Nachbarn |
| 63 | Schadstelle am Kino lag hinter dem Leuchtschild, Quader am Weinhaus blasig verwittert, weiße Häuser zu grau | gesperrt, Bruchform und Ton angepasst |
| 64 | Tafeln der Ladenschilder von Buchladen, Weinhaus und Brasserie von vorn unsichtbar (umgedrehte Normalen) | Rahmen von der Tafel getrennt |
| 65 | Bäume wirkten komisch (Hinweis Chris): 4.700 Dreiecke, riesige hängende Blätter; Hecken als dunkle Blöcke mit losen Büscheln | eigene Bäume, Sträucher und Hecken mit Blattfotos (`tools/pflanzen.py`, `src/pflanzen.gd`), drei Detailstufen; Prüfbilder `b_*.jpg` ohne indirektes Licht (Rechner ohne Grafikkarte); an festen Kamerapunkten geprüft, Spieltest, Bedienung und Raumprüfung danach fehlerfrei |
| 66 | Weißer Glanz auf Blattspitzen im Gegenlicht | Blattoberfläche rauer |
| 67 | Spielplatz an der Hecke: 18,8 Mio. Dreiecke je Bild | Schatten nah aus dem mittleren Netz, Hecken schalten ab 6 m um |
| 68 | Lücke in der Hecke genau am Umschaltpunkt der Detailstufen | alle Stufen einer Pflanze mit gleicher Hüllbox |
| 69 | `hof_rueck`: weiße Flecken an der Haustür | nur im Prüfbild nach dem Größenwechsel (SSR/SSIL), bei fortlaufendem Bild (`FR=12`) nicht vorhanden; solche Prüfbilder mit `FR` rechnen |
| 70 | Obergeschosse: Ölgemälde unscharf und oft doppelt | 14 neue Gemälde mit 1800 Bildpunkten (`tools/gemaelde.py`), je Etage andere |
| 71 | Obergeschoss im Kino: 31 Mio. Schatten-Dreiecke je Bild, Lampen verdrängten sich im Schattenspeicher | oben eigene Aufteilung des Speichers, Zierteile ohne Schatten: 13 Mio., ruhende Lampen 0 |
| 72 | Möbel der Obergeschosse wurden von der Straße aus mitgezeichnet (7.300 Aufrufe) | erscheinen erst auf Augenhöhe der Etage |
| 73 | Ausgeschaltete Kinoleinwand war schwarz und spiegelte | helle Leinwand, Bild nur im Betrieb |
| 74 | Heller runder Fleck neben dem Vorhang im Kinosalon | Fensterlicht sitzt jetzt vor dem Vorhang |
| 75 | Schiffsmodelle kippten aus dem Regal, Dusche beim Friseur stand im Schlafzimmer, Mäntel wie Säcke | Standfuß und tiefer Schwerpunkt, Seite je Haus gespiegelt, neue Mäntel mit Kragen und Knöpfen |
| 76 | `pruefung.gd` meldete zwei Etagen fälschlich als unerreichbar (Rundung der Höhe) | Suche mit Spielraum, 248 Räume erreichbar |
| 77 | Wolkenkratzer aus der Nähe: Fenster schwarze oder dunkelblaue Platten ohne Räume dahinter | 16 eingerichtete Zimmer (`blender/fensterraeume.py`), Blick hinein über `raum.gdshader`, Vorhänge, Jalousien, Licht einzelner Zimmer |
| 78 | Fassaden der Türme flach: Wohnturm ohne Fugen und Balkonmöbel, Sockel aus glattem Beton, Glasturm ohne Schwerter | Tafelfugen, Fensterbänke, Balkone mit Möbeln und Blumenkästen, Quadersockel, Sonnenfächer in Bronze, Glasschwerter |
| 79 | Texturen der Häuser nur 2K, Ziegel und Dachpfannen teils im falschen Maßstab | 18 eigene Sätze in 4K (`tools/texturen4k.py`), Steine und Pfannen in echter Größe |
| 80 | Dachflächen: Ziegelreihen entlang der Schräge um bis zu 41 % gestreckt | Abwicklung entlang der Dachschräge (`blender/kit.py`) |
| 81 | Klinkerhaus: weißer flackernder Streifen an allen Hausecken | Stirnseiten der Wände tragen das Material der Außenwand |
| 82 | Lamellen aller Klappläden von vorn unsichtbar (umgedrehte Normalen), auch an der Straße | Lamellen als Körper |
| 83 | Gebrauchsspuren im Kindergarten zuerst viel zu stark, Türen und Tische sahen verfallen aus | Lack platzt nur noch an Kanten, Flächen haben Kratzer und Griffspuren |
| 84 | Brandwände groß und glatt, Höfe im Zentrum leere Wiesen | Putzreste, Kaminspuren, drei verblasste Reklamen, Hofmauern, Pflaster, Bäume, Schuppen |
| 85 | Lauftest: vier dünne Gegenstände (Dreikant, drei Materialmuster) fielen durch Tisch und Boden, auch schon im alten Stand | durchgehende Kollisionsprüfung für lose Teile (`src/stockwerke.gd`), danach 0 von 1.200 |
| 86 | Steinkarten der eigenen Ziegel lagen unkomprimiert mit 2K im Speicher | 1K, sichtbar gleich |
| 87 | Bänke auf dem Platz: Verbinder und lose Teile des Baukastens schwebten (`modular_street_seating`) | nur die Teile der Lehnenbank werden gesetzt |
| 88 | Luftansicht (Hinweis Chris): ferne Häuser einfarbige Klötze in gleichen Reihen | Fernmodelle mit gebackener Fassade, Relief und Glas von 19 echten Häusern, 4 Dachformen, Gauben, Schornsteine, drei Höhen, wechselnde Anstriche, geschlossene Blöcke, Bäume (`src/fernhaus.gd`, `src/fernbaum.gd`) |
| 89 | Ferne Hochhäuser mit weißen Dächern und weißem Band: Dach und ein Geschoss fehlten in der Kopie | Bauteile ergänzt |
| 90 | Von oben kaum Schatten, weil sie nach 90 m endeten | Schattenweite wächst mit der Höhe der Kamera (`src/zentrum.gd`) |
| 91 | Kanten in der Ferne unruhig | zusätzlich SMAA |
| 92 | Häuser direkt am Platz waren hinten offen, von oben sichtbar | Hofseiten ergänzt (`StadtFernhaus.rueckwand`), auch an der Schule |
| 93 | Fassadenmuster wirkten gezeichnet und wiederholten sich | 14 Fotoscans (CC0) in 4K, je Haus anderer Ausschnitt, zweite Probe gedreht, feine Schicht für die Nähe (`tools/scans.py`) |
| 94 | Abgeplatzter Putz an allen Brandwänden gleich stark | 40 % frisch verputzt, 32 % blanker Ziegel, sonst Putzreste; ferne Häuser genauso |
| 95 | Fensterglas milchig oder unsichtbar | eigene Spiegelung von Himmel und Häuserzeile nach Blickwinkel (`spiegelung.gdshaderinc`) |
| 96 | Türme: Erdgeschoss leer und schlicht | Ladenfronten, Lobbys, Vordächer, Schilder, Lampen, Klingeltafel |
| 97 | Dächer leer | Lüfter, Kanäle, Luken, Antennen, Geländer, Schneefang, Rinnen, auch in der Ferne |
| 98 | Wohnhaus: Pfosten zu dünn, Sockel fehlte | 16-cm-Pfosten mit Stahlschuh, Kopfbänder, Putzsockel |
| 99 | Schule und Kindergarten flach | Gewände, Sohlbänke, Lisenen, Säulenportal, Sparrenköpfe, Ortgang, Namensschild an der Vorhalle |
| 100 | Fenster schwarz nach Umbau des Shaders (doppelter Name) | behoben |
| 101 | Leuchtschrift am weißen Turm nicht lesbar | dunkle Buchstaben, Leuchtkraft gesenkt |
| 102 | Rundstützen im Glasturm sahen antik aus | glatte Betonstützen mit Edelstahlfuß |
| 103 | `main` brauchte beim Prüfen mehr als 16 GB | Rauheitskarten der Scans auf 2K, Texturen jetzt 3,3 GB |
| 104 | 33 neue Modelle für Strand bis Wald einzeln und in fünf Schaubildern geprüft | Befunde und Behebung in `docs/pflanzen.md`, Bilder `evidence/zone_*.jpg` |
| 105 | Pinien: ein Ast als gerader Kegel quer in der Krone, versetzte Aststümpfe. Ursache: der Stamm wurde nach Höhe neu geteilt, der Leittrieb läuft oben aber waagerecht. Auch Apfel, Orange und die Stadtbäume linde_strasse_a, ahorn_strasse_b, buche_park_a betroffen | Nur noch der Stammfuß wird neu geteilt, sieben Modelle neu erzeugt. Alle sieben einzeln und vier Gegenden neu gerendert: behoben |
| 106 | Chris: Wege, Gras und Strand ohne Details. Weg einfarbig, Gras nur Bild, Wasser flach, Uferlinie gerade | Pflaster mit Rinne und Randsteinen, Gras aus Halmen, Brandung mit Schaum und nassem Sand, geschwungenes Ufer; Vergleich in `evidence/zone_*_vergleich.jpg` |
| 107 | Obst- und Nadelbäume mit Blättern wie Ahorn oder Eiche | Zweige neu aufgebaut, Nadeln einzeln gezeichnet |
| 108 | Schwarzer Punkt auf dem Meer nahe dem Horizont | Rückseiten der Wellen werden nicht mehr gezeichnet, fünf Kontrollbilder ohne Punkt |
| 109 | Waldboden orange, Moosfelsen gelb | Farbsättigung gesenkt |

`tools/pruefung.gd`: `main`, `vorort`, `zentrum` und `schule` ohne unerreichbare Räume. `tools/walk_test.gd`: 56 Bedienungen, 0 Fehler, nichts durchgefallen. `tools/spieltest.gd`: 7 Kletterwege, 3 Rutschen, 8 Fahrgeräte, 18 Lichtschalter und der Korbzähler ohne Fehler.

Nach dem Umbau auf Fotoscans (24.12.2026) erneut: `pruefung.gd` für alle vier Orte 0 unerreichbare Räume, `spieltest.gd` FEHLER 0, `walk_test.gd` 0 durchgefallen, keine Fehler in der Konsole. Bilder: `evidence/scan_*.jpg`.

Offen: Bildrate auf echter Grafikkarte ist noch nicht gemessen, die Prüfbilder entstehen mit einem Software-Treiber.

## Bergland mit Terrain3D (25.12.2026)
Prüfbilder: `evidence/terrain3d_*.jpg`, Kamerapunkte in `tools/terrain3d_probe.gd`.

| Nr. | Befund | Behebung |
|---|---|---|
| B1 | Absturz beim ersten Bild im Software-Treiber | Shader las neben die Felder, Zugriffe begrenzt |
| B2 | Karomuster auf Schnee und Fels in der Ferne | `detiling` je Rasterfeld abgeschaltet |
| B3 | Punktraster aus Schnee und Fels an fernen Hängen | 8-m-Raster geglättet, feines Rauschen verringert |
| B4 | Wiese oliv, Waldboden orange | Farbsättigung gesenkt |
| B5 | Gehtest meldet bis 0,87 m Abstand zum Boden | Messfehler: Höhe wurde gerundet abgefragt; jetzt höchstens 0,03 m auf vier Strecken |

Offen: Wiese am Bergfuß ohne Gras, Bildrate auf echter Grafikkarte nicht gemessen, unter Windows nicht gestartet.

## Material Maker gegen Fassadenscans (25.12.2026)
Prüfbild: `evidence/material_maker_fassaden.jpg`. Drei Fassungen gebaut (erst zu dunkel und verzogen, dann zu grob, dann angeglichen). Die Scans bleiben überzeugender, an den Häusern wurde nichts geändert. Nebenbefund: Der jetzige rote Ziegel wiederholt sich auf großen Flächen sichtbar, dieselben dunklen Steine kehren alle 2 m wieder. Behoben, siehe nächster Abschnitt zum Ziegel.

## Straßen im Bergland (25.12.2026)
Prüfbild: `evidence/bergland_strassen.jpg`. Straße und Wasser sind darin einfache Platzhalter aus dem 2-m-Raster (daher die gezackten Ränder), nicht das Netz aus `strassen.glb`. Höhen aus `tools/strassen_hoehen.npz` (Branch claude/project-thread-k2prei, b8f9bfe).

| Nr. | Befund | Behebung |
|---|---|---|
| S1 | Löcher unter der Fahrbahn rissen in der Ferne neben der Straße auf | keine Löcher mehr, Gelände dort 1 m tiefer |
| S2 | Maske `fahrbahn` reicht über den Tunnel hinweg, die Wiese darüber wäre offen gewesen | westlich des Tunnelmunds unberührt, nur die Stirnwand (4 Punkte) ist offen |
| S3 | Waldboden ohne Bäume auf den Böschungen | Straßenstreifen ist Wiese |
| S4 | Senkrechte Felswand bei x 2396 bis 2420, z -494 | kein Fehler: Tunnelmund der Bergbahn aus `tools/berge_gelaende.py`, das Bauwerk fehlt noch |

Gehtest: 6 von 6 Strecken in Ordnung, höchstens 0,13 m Abstand (Böschung). Offen: gemeinsames Bild mit dem echten Straßennetz.

## Roter Ziegel ohne sichtbare Wiederholung (25.12.2026)
Prüfbilder: `evidence/ziegel_vorher_nachher_fern.jpg` (Wand 40 x 14 m aus 11 m), `ziegel_vorher_nachher_nah.jpg` (aus 2,2 m), dazu schräg und aus 26 m geprüft.

| Nr. | Befund | Behebung |
|---|---|---|
| Z1 | Dunkle Steine im 2-m-Raster | `mauer.gdshader` tauscht die Farbtöne der Steine je Kachel, Grundlage `ton.png` aus `tools/mauertoene.py` |
| Z2 | Ein verbrannter Stein leuchtete nach dem Tausch orange und blieb erkennbar | auffällige Steine bekommen eine schlichte Fläche, nur jeder achte bleibt |

Fugen und Risse wiederholen sich weiterhin, das fällt nicht mehr auf. Wirkt auch bei gelbem, buntem und dunklem Ziegel sowie Quadern. Geprüft an Probewänden, nicht an den Häusern der ganzen Stadt.
