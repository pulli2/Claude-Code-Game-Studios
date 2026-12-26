# Banken, Supermärkte, Tankstellen, Ladepark: Zwischenstand

Pausiert am 25.12.2026 auf Wunsch von Chris (nur zwei Arbeiten gleichzeitig).
Es gibt noch **kein Gebäude und keine Godot-Szene**, nur die Vorarbeit für Waren und Schilder.

## Vorhanden
- `blender/lebensmittel.py`: rendert 34 freigestellte Lebensmittelbilder (16 aus Poly-Haven-Scans, CC0, 18 selbst gebaut).
- `tools/etiketten.py`: zeichnet `ware.jpg` (Verpackungen) und `schild.jpg` (Schilder, Bildschirme, Plakate), je 4096 x 4096, und schreibt `blender/etiketten.json`.
- Bilder dazu im Projektordner: `stadt/gewerbe/zwischenstand/` (`ware.jpg`, `schild.jpg`, `frei.zip`).
- Schriften: 12 @fontsource-Pakete von npm (OFL), nicht im Repo.

## Offene Fehler in den Bildern
- ware: Markenname kaum lesbar bei `b_erbsen`, `b_beeren`, `b_gummi`; Marke und Sorte überlappen bei `kuchen`, `p_kaese`, `p_lachs`; Sorte bei `torte` unlesbar; `kaugummi` abgeschnitten; Bild verdeckt Text bei `b_gummi`, `b_chips_z`, `f_apfel` und Joghurts; Mehl zeigt ein Brötchen.
- schild: Zahl liegt auf der Beschriftung bei `preismast`, `lade_preis`, `lade_schirm`, `luft`, `kaffee_tafel`, `zapf_schirm`, `kasse_schirm`, `p_waesche`; Preiskreis verdeckt Text bei `sp_*`; `sm_vorrat`, `sm_haus` abgeschnitten; Wörter überlappen bei `volta_wort`, `shop_wort`; Koralle im `korall_logo` seitlich beschnitten.

## Plan (jede Anlage eine eigene, verschiebbare Szene)
- Gemeinsam: `src/gewerbe_bau.gd` (erbt StadtOrt, Lampen über globale Position), `src/gewerbe_material.gd`, Vorführszene `src/gewerbe_ort.gd`, Waren als MultiMesh je Gang.
- Tankstelle KORALL (Koralle #ff5a43, Petrol #0f2f38): ca. 44 x 40 m, Dach 24 x 14 m, 4 Zapfinseln, Laden 18 x 9 m, Preismast, Luft, Waschanlage, 2 Ladesäulen.
- Ladepark STROMTAL (#5dffa8): 6 Schnelllader mit Solardach und Trafo.
- Supermarkt Verano (#1f5c3d): 36 x 26 m, 6 m hoch, Obst, Backstube, Theke, Regale, Kühlwand, Kassen, Parkplatz, Lager.
- Bank MERIDIAN (#13253f, #c8a45c): ca. 20 x 18 m, Säulenvorbau, Schalterhalle, Automaten, Büro, Tresorraum mit beweglicher Tür.
- Reihenfolge: Bildfehler, Tankstelle, Ladepark, Supermarkt, Bank; je Schritt Screenshot-QA, `qa-log.md`, `docs/assets.md`. Lagevorschlag für die Karte fehlt noch.
