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
