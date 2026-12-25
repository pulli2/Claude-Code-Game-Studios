# QA-Log Straßennetz

Feste Kameras: `tools/strassenbild.gd`. Bilder: `production/qa/evidence/strassen_*.jpg`.

| Nr. | Befund | Behebung |
|---|---|---|
| 1 | Bild zu dunkel, Rasen zu gelb, Asphalt braun | Belichtung und Farbtöne angepasst |
| 2 | Straßenlaternen schwebten (Modell ist eine Wandleuchte) | Standlaterne `street_lamp_01` |
| 3 | Häuser hinten offen, Gras in den Räumen | Rückseiten, Gärten, Mauern, Fußböden |
| 4 | Leere Giebel an Straßenecken, Nachbarwand im Schaufenster sichtbar | Eckhäuser mit abgeschrägter Ecke, Zwischenwände |
| 5 | Fahrbahnrand stand in der Unterführung als Wand hoch | Ränder feiner unterteilt |
| 6 | Autos fuhren rückwärts, Räder der Vorderachse eingeschlagen, Transporter ineinander geparkt | gedreht, Räder ersetzt, Abstandsregel |
| 7 | Leitpfosten auf der Fahrbahn, Schilder flackerten, Pfeile überdeckten sich | gefiltert, Vorderseite bereinigt, Pfeile kleiner |
| 8 | Ferne Bäume schwarz | Shader rechnet im Blickraum, Schatten auf den Bildern aus |
| 9 | Bordstein spiegelte blau | Spiegelsonde und Glanz gesenkt |
| 10 | Autos überschnitten sich am Startpunkt | warten, bis der Platz frei ist |
| 11 | Vier Eckhäuser fast schwarz, Wände von innen gezeichnet | gespiegelte Bauteile mit richtigem Umlaufsinn |
| 12 | Steinbrücke: Schlitze neben den Pfeilern | Wandstreifen ergänzt |
| 13 | Fuß einer Schilderbrücke stand auf der Stadtstraße | 60 m versetzt |
| 14 | Rückleuchten des BMW strahlten bei Tag weiß | Leuchten des Modells abgeschaltet |
| 15 | Straßenabläufe standen auf den Rampen schräg heraus | mit der Fahrbahn geneigt |

`tools/strassentest.gd` nach allen Korrekturen: 6 Laufwege ohne Hänger oder Durchfallen, 168 Autos zwei Minuten lang ohne Überschneidung, keines bleibt stehen, 0,8 ms Verkehrsrechnung je Schritt, 0 Fehler.

Offen: Bildrate auf echter Grafikkarte. Während des Tests erschien einmal die Warnung "Jolt Physics job system exceeded the maximum number of jobs"; Godot wartet dann kurz, die Laufwege blieben fehlerfrei.

## Netz nach Karte 4 (25.12.2026)

| Nr. | Befund | Behebung |
|---|---|---|
| 16 | Autos lagen an Brücken auf der falschen Fahrbahn (unter oder über der eigenen) | es gilt die Fläche, deren Höhe zur Straßenachse passt |
| 17 | Leitpfosten stand in der Trogwand der Unterführung und auf der Bahntrasse unter der Rampe | Bereiche ausgenommen |
| 18 | Tunnelwände wirkten wie blankes Blech | Fliesen bis 3 m Höhe, darüber Beton |
| 19 | 15 cm Stufe am Übergang der Küstenstraße | Höhe am Anschluss auf die andere Straße gezogen |
| 20 | Vorwegweiser der Ausfahrten 2 und 3 Richtung Strand hatten keinen Platz | Tafel „500 m“ statt „1000 m“ |
| 21 | Autos stießen in Kreisverkehr und Kreuzung zusammen, danach Dauerstau an der Stadtkreuzung | Zeitlücke je Kreuzung berechnet, Wagen hinter der Haltlinie gelten als unterwegs, weniger Verkehr auf der Stadtstraße |
| 22 | Flusstal schnitt in den Bergen mit senkrechten Wänden ein | flache Talhänge, Tal auch in `strassen_hoehen.npz` |
| 23 | Offene Landschaft überstrahlte, sobald sich die Belichtung eingependelt hatte | Untergrenze der gemessenen Helligkeit auf 130 angehoben, Prüfbilder warten die Belichtung jetzt ab |

`tools/strassentest.gd`: 7 Laufwege in Ordnung; alle Fahrspuren (114 km, 58.000 Strahlen) ohne Loch, Stufe oder Hindernis; 254 Autos vier Minuten ohne Überschneidung, längste Wartezeit 61 s; 2 ms Verkehrsrechnung je Schritt, wenn alle Autos genau gerechnet werden; 0 Fehler.

Offen: Bildrate auf echter Grafikkarte.
