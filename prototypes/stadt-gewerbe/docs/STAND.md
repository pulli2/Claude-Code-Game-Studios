# Bank, Supermarkt, Tankstelle und Ladepark

Vier begehbare Gebäude mit Grundstück (je 72 x 50 m) für Sunrock City. Sie bauen auf dem Baukasten in `../stadt-blaulicht` auf.

| Bau | Marke | Inhalt |
|---|---|---|
| `bank` | MERIDIAN Bankhaus | Foyer mit vier Geldautomaten, Schalterhalle mit Kassettendecke, Tresor mit runder Tür, Beratung, Direktion, Wartebereich, Geldbearbeitung, Küche, WC |
| `supermarkt` | Verano | Windfang mit Pfandautomat, Obst und Gemüse, Backstube, Käse- und Wursttheke, fünf Doppelgänge, Kühlwand, Tiefkühltruhen, vier Kassen, drei SB-Kassen, Lager, Rampe, Pausenraum, Büro, Parkplatz mit zwei Ladeplätzen |
| `tankstelle` | KORALL | Tankdach mit vier Inseln, Shop mit Café, Waschstraße, Sauger, Luft und Wasser, zwei Schnelllader |
| `ladepark` | STROMTAL | zehn Schnelllader unter einem Holzdach mit Solarmodulen, vier Normalladepunkte, Radstation, Lounge, Batteriespeicher, Park |

## Dateien
- `blender/gewerbekern.py` gemeinsame Teile, `waren.py` Packungen, Obst, Regale und Kühlmöbel, `lader.py` Ladesäulen, dazu ein Skript je Bau.
- `src/gewerbe_material.gd` Materialien (liest `WacheMaterial` von selbst mit), `src/<bau>.tscn` Einzelszene.
- `tools/bau.sh <bau>` baut und importiert, `tools/bilder.sh` macht Prüfbilder, `tools/etiketten.py` zeichnet die Bildtafeln `assets/bilder/gewerbe/ware.jpg` und `schild.jpg`.
- Obst: Poly-Haven-Scans aus `assets/models`, beim Bauen verkleinert (`STADT_MODELLE` setzt den Ordner).

## In der Karte
Eingetragen in `../stadt-blaulicht/src/wachen_stadt.gd` (`StadtWachen.ORTE`) und `../stadt-probehaus/src/stadtrand.gd` (`PLAETZE`).

**Raststätte an Abfahrt D (1150, 2690):** Dieselbe Tankstelle ein zweites Mal aufstellen, sobald die Straße dort in diesem Zweig liegt:
`"raststaette": [1150.0, 2690.0, <Drehung>, Vector2(1, 1), "tankstelle"]`. Die Front mit Ein- und Ausfahrt (x -26 und x 26 im Bauplan) zeigt bei 0 Grad nach +z.

## Offen
- Benutzen (Geld abheben, einkaufen, tanken, laden) kommt später, die Türen gehen schon.
- Bildrate auf einer echten Grafikkarte ist nicht gemessen, hier läuft nur die Software-Darstellung.
