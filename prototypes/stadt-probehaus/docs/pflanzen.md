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

## Quellen, alle CC0
- Blattfotos ambientCG: LeafSet002 (Buchs), 004 (Linde), 009 (Hasel), 010 (Ahorn), 014 (Hainbuche), 018 (Hartriegel), 022 (Lorbeer), 024 (Buche)
- Rinden Poly Haven, 2K PBR: bark_brown_01, bark_brown_02, sakura_bark

Die Artnamen beschreiben das Aussehen; ambientCG nennt die Pflanzenart nicht.

## Befunde der Prüfung
| Befund | Behebung |
|---|---|
| Helle Ränder um die Blätter | Randfarbe aus dem Blattinneren gezogen |
| Punktmuster durch Selbstschatten | Schatten 5,5 cm hinter das Blatt gerückt |
| Lindenkrone dreieckig und licht | Kronenform runder, mehr Zweige |
| Buche blass, Stamm violett | Blatt- und Rindenfarbe angepasst, dichter |
| Buchskugel: Triebe standen ab, dunkler Kern sichtbar | neu aufgebaut, rund 11.600 Triebe |
| Ahorn in der Stadt gelbgrün, Blätter zu groß | Farbe und Durchlicht gesenkt, Blätter kleiner |

## Neu erzeugen
`python tools/pflanzen.py <quellen> assets/pflanzen`; der Quellordner enthält je LeafSet einen Ordner `leaf2k/<Nummer>` mit den 2K-Bildern.
