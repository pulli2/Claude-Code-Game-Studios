# Bäume und Sträucher

Eigene Modelle, erzeugt mit `tools/pflanzen.py` (numpy, scipy, Pillow). In der Stadt eingebaut (Straße, Hof, Wohnviertel, Schulviertel, Zentrum); Einsatz Falke verwendet weiter die alten Bäume.

| Modell | Höhe | Dreiecke nah / mittel / fern |
|---|---|---|
| ahorn_strasse_a | 9.9 m | 179.548 / 23.604 / 6.894 |
| ahorn_strasse_b | 8.8 m | 166.040 / 21.830 / 6.444 |
| buche_park_a | 11.7 m | 463.916 / 46.434 / 13.908 |
| buchskugel | 0.8 m | 46.824 / 46.824 / 14.204 |
| hartriegel | 2.0 m | 45.240 / 5.824 / 1.764 |
| hasel | 2.9 m | 66.712 / 9.282 / 2.802 |
| hecke | 1.3 m | 47.890 / 5.050 / 1.522 |
| hecke_frei | 1.4 m | 118.722 / 12.506 / 3.758 |
| linde_strasse_a | 9.5 m | 213.892 / 25.656 / 7.602 |
| linde_strasse_b | 8.9 m | 195.496 / 23.442 / 7.020 |
| lorbeer | 1.8 m | 45.504 / 5.716 / 1.812 |
Umschaltung: Bäume bei 24 und 85 m, Sträucher bei 11 und 38 m, Hecken bei 6 und 38 m (`src/pflanzen.gd`). Den Schatten naher Pflanzen wirft das mittlere Netz. Buchskugel: mittlere Stufe nutzt das ferne Netz.

## Vegetation nach Gegend
Modelle für den Übergang von der Küste ins Hinterland, noch nicht in der Stadt gesetzt. Aufruf wie bei den Bäumen: `StadtPflanzen.neu("kokospalme_a")`, Fußpunkt im Ursprung.

| Modell | Höhe | Dreiecke nah / mittel / fern |
|---|---|---|
| **Strand und Dünen** | | |
| kokospalme_a | 12,0 m | 79.640 / 13.576 / 982 |
| kokospalme_b | 10,1 m | 72.804 / 12.696 / 942 |
| kokospalme_c | 14,4 m | 85.112 / 14.016 / 1.002 |
| strandhafer_a | 1,0 m | 5.460 / 1.014 / 236 |
| strandhafer_b | 0,9 m | 3.120 / 560 / 132 |
| strandhafer_c | 1,2 m | 10.240 / 1.886 / 444 |
| agave_blau | 1,0 m | 18.000 / 4.200 / 1.216 |
| agave_bunt | 0,6 m | 14.616 / 3.528 / 1.024 |
| fels_kueste | 1,3 m | 25.999 / 4.999 / 899 |
| fels_block_a | 1,2 m | 14.000 / 2.600 / 500 |
| fels_findling_a | 0,9 m | 14.000 / 2.600 / 500 |
| **Straßen zur Küste, Promenade** | | |
| faecherpalme_a | 16,3 m | 72.232 / 10.688 / 1.994 |
| faecherpalme_b | 12,3 m | 56.948 / 8.780 / 1.634 |
| dattelpalme | 9,5 m | 204.836 / 34.936 / 1.554 |
| zwergpalme | 1,7 m | 10.176 / 2.468 / 594 |
| **Wohnviertel und Gärten** | | |
| apfelbaum | 4,4 m | 187.800 / 25.768 / 6.570 |
| kirschbaum | 5,5 m | 246.808 / 43.742 / 9.774 |
| orangenbaum | 3,8 m | 169.456 / 20.988 / 5.310 |
| **Landstraße** | | |
| pinie_a | 10,8 m | 255.628 / 25.152 / 7.446 |
| pinie_b | 8,6 m | 192.656 / 19.032 / 5.712 |
| fels_block_b | 1,1 m | 14.000 / 2.600 / 498 |
| fels_findling_b | 1,0 m | 14.000 / 2.599 / 500 |
| fels_findling_c | 0,6 m | 10.000 / 2.000 / 400 |
| **Wald im Hinterland** | | |
| fichte_a | 15,2 m | 519.342 / 59.422 / 12.430 |
| fichte_b | 11,5 m | 288.526 / 33.460 / 7.324 |
| fichte_jung | 4,6 m | 178.152 / 19.164 / 3.446 |
| kiefer_a | 14,3 m | 234.308 / 24.046 / 7.164 |
| kiefer_b | 11,4 m | 224.264 / 22.990 / 6.906 |
| fels_moos_a | 0,9 m | 11.000 / 2.400 / 448 |
| fels_moos_b | 0,8 m | 10.996 / 2.400 / 450 |
| fels_moos_c | 1,3 m | 10.589 / 2.399 / 449 |
| fels_moos_d | 0,8 m | 16.000 / 2.600 / 450 |
| fels_wand | 3,0 m | 25.999 / 5.000 / 898 |

`fels_wand` ist ein einseitiger Scan und gehört in einen Hang. Erzeugt mit `tools/pflanzen.py` (Obst- und Nadelbäume), `tools/pflanzen_strand.py` (Palmen, Gras, Agaven) und `tools/felsen.py` (Felsen, braucht `bpy`). Pflanzen über 3,2 m schalten bei 24 und 85 m um, Felsen bei 18 und 60 m, der Rest bei 11 und 38 m. Schaubilder: `production/qa/evidence/zone_*.jpg`.

## Boden, Gras, Wege und Strand
| Baustein | Aufruf |
|---|---|
| Gras aus Halmen, drei Stufen bis 75 m, Arten `rasen`, `wiese`, `trocken`, `wald` | `StadtWiese.neu(flaeche, hoehe, dichte, "rasen")` |
| Boden aus zwei Belägen ohne sichtbare Wiederholung | `StadtGelaende.boden(...)` |
| Gehweg mit Dachgefälle, Kopfsteinrinne und einzelnen Randsteinen | `StadtGelaende.weg(breite, laenge)` |
| Strand mit Windrippeln, Spülsaum, nassem Sand, Brandung und Schaum | `StadtGelaende.strand(flaeche, schritt, hoehe, ufer)` |
| Farne, Löwenzahn, Scharbockskraut, Ampfer | `StadtPflanzen.neu("farn_a")`, `loewenzahn_a`, `scharbockskraut_a`, `ampfer` |
| Totholz, Rinde, Kiesel, Muschel, Stumpf, Laterne | `klein_ast_a`, `klein_rinde_a`, `klein_kiesel_a`, `klein_muschel`, `fels_stumpf`, `fels_laterne` |

`hoehe(x, z)`, `dichte(x, z)` und `ufer(x)` sind Callables, so passt alles auf jedes Gelände. Beispiele für alle fünf Gegenden: `tools/gegenden.gd`. Diese Bausteine haben noch keine Kollision und stehen noch nicht in der Stadt.

## Quellen, alle CC0
- Blattfotos ambientCG: LeafSet002 (Buchs), 004 (Linde), 009 (Hasel), 010 (Ahorn), 014 (Hainbuche), 018 (Hartriegel), 022 (Lorbeer), 024 (Buche)
- Rinden Poly Haven, 2K PBR: bark_brown_01, bark_brown_02, sakura_bark, pine_bark, japanese_cedar_bark, palm_tree_bark (Narbe entfernt, gespiegelt)
- Nadeltriebe: Nadel für Nadel selbst gezeichnet (`needle_atlas` in `tools/pflanzen.py`)
- Farne, Kräuter, Äste, Rinde, Kiesel, Muschel, Baumstumpf, Laterne: Poly-Haven-Scans, siehe `docs/assets.md`
- Felsen: Poly-Haven-Scans, siehe `docs/assets.md`
- Palmblätter, Halme, Agaven und Früchte: eigene, gerechnete Texturen

Die Artnamen beschreiben das Aussehen; ambientCG nennt die Pflanzenart nicht.

## Befunde der Prüfung
| Befund | Behebung |
|---|---|
| Helle Ränder um die Blätter | Randfarbe aus dem Blattinneren gezogen |
| Punktmuster durch Selbstschatten | Schatten 5,5 cm hinter das Blatt gerückt |
| Lindenkrone dreieckig und licht | Kronenform runder, mehr Zweige |
| Buche blass, Stamm violett | Blatt- und Rindenfarbe angepasst, dichter |
| Buchskugel: Triebe standen ab, dunkler Kern sichtbar | neu aufgebaut, rund 11.600 Triebe |
| Fächerpalme: gleiche Narbe alle 60 cm am Stamm | Rinde ohne Narbe |
| Fächerpalme: Rock aus toten Blättern orange und glatt | Farbe gedämpft, Blätter unregelmäßig |
| Fichten und Kiefern von weitem wie Laubbäume | gefiederte Zweigbilder mit Lücken |
| Palmen in der Ferne zu dicht und zu hell | Wedel schmaler, dunkler |
| Kirschbaum mit runden Lindenblättern, Kirschen unsichtbar | schmalere Blätter, mehr Früchte |
| Felsen schwebten am Rand | tiefer im Boden |
| Obstbaumzweige lasen sich wie ein einziges gelapptes Blatt | Blätter stehen rund um den Zweig, stärkere Tonunterschiede |
| Nadelbäume wirkten wie Ahorn oder Eiche | einzelne Nadeln, schmale Triebe, `nadeln.gdshader` hält sie in der Ferne fransig |
| Ahorn in der Stadt gelbgrün, Blätter zu groß | Farbe und Durchlicht gesenkt, Blätter kleiner |

## Neu erzeugen
`python tools/pflanzen.py <quellen> assets/pflanzen`; der Quellordner enthält je LeafSet einen Ordner `leaf2k/<Nummer>` mit den 2K-Bildern und `bark/` mit den Rinden. Rinden für die Bäume zusätzlich nach `assets/pflanzen` kopieren. Palmen: `python tools/pflanzen_strand.py <quellen> assets/pflanzen`. Felsen: `python tools/felsen.py <gltf-ordner> assets/pflanzen`.
