# Stand: Polizei, Feuerwehr, Krankenhaus

| Gebäude | Modell | Bilder geprüft | Türen und Laufwege getestet | In der Stadt |
|---|---|---|---|---|
| Polizei | fertig | ja | ja (25 Drehtüren, 2 Automatiken) | nein |
| Feuerwehr | exportiert | nein | nein | nein |
| Krankenhaus | offen | nein | nein | nein |

Ursprung jeder Szene ist die Grundstücksmitte, Front im Bauplan nach -y, in Godot nach +z. Plätze: `lage.md` der Stadtkarte (Karte 4).

## Werkzeuge
- `tools/ueberlagern.sh`: legt Stadt, Bahnhof und dieses Projekt als Verweise in ein Godot-Projekt zusammen.
- `blender/<bau>.py <zielordner>`: erzeugt GLB und JSON.
- `tools/wachbild.gd`: Prüfbilder. `tools/wachtest.gd`: Figur öffnet jede Tür und geht hindurch.

## Nur Dekoration
Computer, Lichtschalter, Spinde, Wasserhähne. Fahrzeuge haben Kollision, sind aber nicht fahrbar. Sitzplätze stehen in den Daten, Hinsetzen ist hier nicht angeschlossen.

## Änderung in fremdem Ordner
`stadt-bahnhof`: `Bahnhof.zeit` heißt jetzt `tageszeit`, weil `StadtZentrum` schon `zeit` hat. Beim Zusammenführen beachten.
