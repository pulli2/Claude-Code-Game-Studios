# Stand: Polizei, Feuerwehr, Krankenhaus

| Gebäude | Modell | Bilder geprüft | Türen und Laufwege getestet | In der Stadt |
|---|---|---|---|---|
| Polizei | fertig, belebt | ja | ja (25 Drehtüren, 2 Automatiken) | ja, 505 / 353 |
| Feuerwehr | fertig, belebt | ja | ja (15 Drehtüren, 2 Automatiken) | ja, 265 / -309 |
| Krankenhaus | fertig, belebt | ja | ja (19 Drehtüren, 4 Automatiken) | ja, 705 / -219 |

In die Stadt stellt sie `src/wachen_stadt.gd` (`StadtWachen.ORTE`: Lage und Drehung). `zentrum.gd` lädt die Datei, wenn sie im Projekt liegt.

Ursprung jeder Szene ist die Grundstücksmitte, Front im Bauplan nach -y, in Godot nach +z. Plätze: `lage.md` der Stadtkarte (Karte 4).

## Dateien außerhalb von Git
`stadt/blaulicht/blaulicht_modelle.zip` im Projektordner: Gebäude, Fahrzeuge, Personen in Dienstkleidung, Bilder, Schriften, eigene Texturen. Nach `assets/` des zusammengelegten Godot-Projekts entpacken. `menschen/menschen.json` enthält auch die Einträge der Badegäste; wer weitere Personen hat, führt die Einträge zusammen statt zu überschreiben.

## Werkzeuge
- `tools/ueberlagern.sh`: legt Stadt, Bahnhof und dieses Projekt als Verweise in ein Godot-Projekt zusammen.
- `blender/<bau>.py <zielordner>`: erzeugt GLB und JSON.
- `tools/wachbild.gd`: Prüfbilder. `tools/wachtest.gd`: Figur öffnet jede Tür und geht hindurch.

- `tools/stadtbild.gd`: Prüfbilder am Platz in der Stadt, braucht viel Speicher (unter Software-Darstellung über 16 GB). `tools/stadttest.gd`: Boden, freies Feld und Weg durch den Haupteingang.
- `tools/uniformen.py`: Personen in Dienstkleidung. `tools/leutebild.gd`: zeigt sie nebeneinander.

## Nur Dekoration
Computer, Lichtschalter, Spinde, Wasserhähne. Fahrzeuge haben Kollision, sind aber nicht fahrbar. Sitzplätze stehen in den Daten, Hinsetzen ist hier nicht angeschlossen.

## Änderung in fremdem Ordner
`stadt-bahnhof`: `Bahnhof.zeit` heißt jetzt `tageszeit`, weil `StadtZentrum` schon `zeit` hat. Beim Zusammenführen beachten.
