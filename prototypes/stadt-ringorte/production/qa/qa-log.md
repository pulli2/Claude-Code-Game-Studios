# Prüfprotokoll: Orte an der Ringstraße

Kameras: `tools/orteschau.gd`, Namen wie in der Spalte „Bild“. GL = schnelle Prüfung der Geometrie, VK = volle Grafik.

| Datum | Ort | Befund | Behebung | Nachgeprüft |
|---|---|---|---|---|
| 26.12.2026 | alle | Boden in OpenGL weiß, zu viele Texturen im Shader | Sparfassung ohne Reliefkarten für OpenGL | GL |
| 26.12.2026 | Raststätte | Regal `steel_frame_shelves_01` 21 m hoch | auf 1/10 verkleinert | GL |
| 26.12.2026 | Raststätte | Topfpflanze 6,9 m breit | `potted_plant_01` | GL |
| 26.12.2026 | Raststätte | Transporter ragt über den Radstopper | kürzere Autos in dieser Reihe | Grundriss |
| 26.12.2026 | alle | `street_lamp_02` ist nur ein Laternenkopf | `street_lamp_01` | GL |
| 26.12.2026 | Dorf | Platz zu leer | Markt mit vier Ständen, Lichterketten, Schirme, Fahrräder, Kübel | GL |
| 26.12.2026 | Dorf | Blumen auf den Gräbern zu groß | kleine Kübel | GL |
| 26.12.2026 | Dorf | Rückwand im Gasthof ganz mit Kacheln belegt, Seite vertauscht | Putz, Holztäfelung, Bilder, weitere Lampe | VK |
| 26.12.2026 | Dorf, Laden | Gäste in Winterkleidung | Stadtmenschen | Plan |
| 26.12.2026 | Bauernhof | Werkzeug steckt in der Werkbank, Ballen ragen durchs Scheunendach | angehoben, Stapel begrenzt | GL |
| 26.12.2026 | Bauernhof | Getreide im Anhänger ohne Material | Material `getreide` | VK |
| 26.12.2026 | Steinbruch | Boden zu hell und leer | dunkler, Halden, Maschinen, Spuren | GL |
| 26.12.2026 | Aussichtspunkt | Büsche auf dem Parkplatz | Streuung meidet befestigten Boden | GL |
| 26.12.2026 | Aussichtspunkt | Fahrtest meldet ein Loch bei (1699, 1327) in Szenenmaßen | siehe unten | offen |
| 26.12.2026 | Steinbruch | Obstlaster parkt an der Waage | Kippsattel mit Schotter | VK |
| 26.12.2026 | alle | Laternen brennen am Tag, abends zu dunkel | an `StadtTageszeit` gehängt, Leuchtmittel, Licht unter den Lichterketten | VK, 19:18 Uhr |
| 26.12.2026 | alle | Navigation (`navitest.gd -- strassen`) | keine Fehler | ja |
| 26.12.2026 | alle | Bildrate | hier nur Softwaregrafik, auf echter Grafikkarte messen | offen |
