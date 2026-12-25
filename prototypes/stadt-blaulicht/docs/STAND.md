# Stand: Polizei, Feuerwehr, Krankenhaus (pausiert am 25.12.2026)

Noch nichts ist gebaut oder als Bild geprüft. Der Code hier ist ein Zwischenstand.

## Vorhanden
- `blender/blaukern.py`, `blender/blauraeume.py`: Baukasten (Fassaden, Türen, Möbel, Treppenhaus, WC). Lässt sich laden, aber noch kein Export geprüft.
- `blender/polizei.py`: Polizeiwache mit Innenräumen und Hof, vollständig geschrieben. Erster Lauf brach ab, weil `fontTools` fehlt (`pip install fonttools`).
- `blender/schriften/`: Barlow (Google Fonts, SIL OFL 1.1, `OFL.txt`), übrige Schriften aus der Stadt.
- `tools/ueberlagern.sh`: legt Stadt, Bahnhof und dieses Projekt als Verweise in ein Godot-Projekt zusammen (Pfade oben anpassen).

## Offen
1. `python polizei.py <ordner>` zum Laufen bringen, exportieren.
2. Godot: Lader nach Vorbild `stadt-bahnhof/src/bahnhof_bau.gd`, Materialtabelle für die neuen Namen, Automatiktüren, eigene Szene je Gebäude.
3. Bilder für Monitore, Tafeln, Plakate und Karten erzeugen (`mon_*`, `tafel_*`, `plakat_*`, `foto_wache_*`, `karte_stadt`, `urkunde`).
4. Fahrzeuge `blaufahrzeuge.py`: Streifenwagen (Octavia), Rettungswagen (Sprinter), eigene Löschfahrzeuge.
5. `feuerwehr.py`: Halle mit 5 Toren, dreigeschossiger Kopfbau, Schlauchturm 24 m, Grundstück 72 x 50 m.
6. `krankenhaus.py`: Erdgeschoss und 5 Obergeschosse, Notaufnahme, Rettungszufahrt, Garten, Hubschrauberplatz, Grundstück 152 x 110 m.
7. Screenshot-Prüfung, `docs/assets.md`, Befunde in `production/qa/qa-log.md`.

Ursprung jeder Szene ist die Grundstücksmitte, Front nach -y. Plätze: `lage.md` der Stadtkarte (Vorschlag, nicht bestätigt).
Der Import aller 4K-Texturen in Godot dauert ohne Grafikkarte über eine Stunde (abgebrochen bei 32 Prozent).
