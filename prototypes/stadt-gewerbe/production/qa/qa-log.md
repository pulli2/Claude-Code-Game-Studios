# QA-Log Bank, Supermarkt, Tankstelle, Ladepark

## 26.12.2026
Prüfbilder: `evidence/`. Türtest `tools/wachtest.gd`: alle vier Häuser ohne Fehler. Stadttest `tools/stadttest.gd`: von der Straße bis ins Haus begehbar, keine Löcher, keine fremden Körper.

| Befund | Behebung | Nachgeprüft |
|---|---|---|
| Bilder wechseln zwischen zu hell und zu dunkel | feste Bildzeit und schnellere Belichtung in den Prüfwerkzeugen (`--fixed-fps 10`) | ja |
| Bank: Durchgänge zwischen den Schaltern nicht bedienbar | Türen auf 1,10 m erhöht | ja, 11 Türen ohne Fehler |
| Bank: hintere Räume zu leer | Wandsockel, Pinnwände, Wagen, Bildschirme | ja |
| Supermarkt: Obststände zeigten zur Wand | gedreht | ja |
| Supermarkt: Ingwer viel zu groß, Tiefkühlware zu tief in der Truhe | Größe je Frucht, Ware angehoben | ja |
| Supermarkt: Theke zu dunkel | mehr Lampen | ja |
| Supermarkt: Autos vor dem Eingang | Zebrastreifen frei gehalten | ja |
| Ladepark: Boden der Lounge flimmerte | doppelte Bodenfläche entfernt | ja |
| Ladepark: Holzdach zu dunkel | helleres Leimholz | ja |
| Bank: zwei Nieten des Tresorrahmens ragten durch die Rampe | unten weggelassen | ja |
| Ferne Häuser ohne Textur, Meldung „All images must share the same format“ | uneinheitliche Importeinstellung der lokalen Kopie (`compress/high_quality` in `textures/fernhaus`), alle gleich gesetzt | ja, Stadtlauf ohne Meldung |
