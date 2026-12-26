# QA-Log Einsatzgebäude

## Polizeiwache, 25.12.2026
Prüfbilder: `evidence/polizei_*.jpg`. Türtest: `tools/wachtest.gd -- polizei`, 25 von 25 Drehtüren von beiden Seiten bedienbar und begehbar, 2 von 2 Automatiken öffnen und schließen.

| Befund | Behebung | Nachgeprüft |
|---|---|---|
| Boden im Vernehmungsraum rosa, Küchenboden rot | heller Terrazzo, Laminat | ja |
| Fliesenfugen zu dick | Fugenbreite je Material | ja |
| Platzhalter statt Stadtname am Empfang | Namen eingesetzt | ja |
| Zaun flimmert in der Ferne | eigener Shader `stabmatte` | ja |
| Bus und Streifenwagen mitten im Hof | an das Gebäude gestellt | ja |

Offen: Der Monitor im Beobachtungsraum zeigt noch einen fremden Raum statt des Vernehmungsraums. Bildrate auf echter Grafikkarte nicht gemessen (hier nur Software-Darstellung).

## Oberflächen und Leben in allen drei Gebäuden, 26.12.2026
Anlass: Chris fand die Texturen ausbaufähig, die Räume zu schlicht und die Böden zu langweilig. Prüfbilder: `evidence/feuerwehr_*.jpg`, `polizei_neu_*.jpg`, `krankenhaus_*.jpg`.
Türtest: Polizei 25 und 2, Feuerwehr 15 und 2, Krankenhaus 19 und 4, keine Fehler. Zwei Türen waren je einmal nur in eine Richtung begehbar, vermutlich stand eine gehende Figur im Weg. Stadttest: alle drei ohne Löcher, ohne fremde Körper auf dem Grundstück, Haupteingang erreichbar.

| Befund | Behebung | Nachgeprüft |
|---|---|---|
| Bild mit Nachbarschaft und Personen wurde nie fertig | `subsurf_scatter` der Haut entfällt (Stand des Strandzweigs übernommen) | ja |
| Warnstreifen am Heck der Drehleiter verzerrt | Muster aus den Raumkoordinaten des Fahrzeugs | ja |
| Baum stand auf dem Weg zur Feuerwache | versetzt | ja |
| Plätze der Leitstelle blickten von der Bildschirmwand weg | Tische gedreht | siehe Schlussbilder |
| Leiter der Wache saß neben dem Stuhl, zwei Pfleger auf der falschen Tischseite | Sitzpunkte berichtigt | siehe Schlussbilder |
| Pflanzen in der Klinik standen neben ihren Kübeln, Beete mit verstreuten Stauden | aus den Sammelmodellen wird eine einzelne Pflanze gewählt | siehe Schlussbilder |
| Böden in OP, Schockraum und CT eintönig | gegliederte Flächen mit Fries | siehe Schlussbilder |

Offen: Bildrate und Grafikspeicher auf echter Karte nicht gemessen. Die ganze Stadt mit einem der Gebäude belegt in der Software-Darstellung 5,9 GB Grafikspeicher.
