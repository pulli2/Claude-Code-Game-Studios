# QA Militärstützpunkt (26.12.2026)

Feste Kameras: `tools/milstuetzschau.gd`, in der Karte `tools/strassenbild.gd` (mil_luft, mil_abzweig, mil_zufahrt). Bilder: `evidence/militaer/`.

| Befund | Behebung |
|---|---|
| Gras und Gelände ragten durch den Hallenboden | Gelände unter Gebäuden abgesenkt, keine Halme |
| Fahrzeuge und Uniformen im Schatten fast schwarz | Tarnfarben heller, vom Boden zurückgeworfenes Licht im Himmel (`boden_licht`) |
| Schotter rostrot, Rasen gelb und von oben gekachelt | Töne korrigiert, Muster nach fern ausgeblendet |
| Reifenspuren sahen wie Zebrastreifen aus | Streifen entfernt, weiche Spuren |
| Zweiter grüner Anstrich unter der Zimmerdecke | Höhe des Anstrichs je Geschoss korrigiert |
| Geländewagen steckte im Zelt, Schützenpanzer in einer Sperre | versetzt, Prüflauf meldet so etwas jetzt |
| Kettenfahrzeuge sanken beim Losfahren 6 cm ein | Kettendicke in der Federung berücksichtigt |

`tools/militaertest.gd`: 12 Prüfungen, 0 Fehler (Boden, Abstände, Soldaten, Fußweg durch Tor und Halle, Übungsrunde, sechs Fahrzeugarten).
Nicht geprüft: Bildrate auf echter Grafikkarte, Selbstfahren durch die Spielfigur, Verkehrstest des Straßennetzes nach dem Einsetzen.
