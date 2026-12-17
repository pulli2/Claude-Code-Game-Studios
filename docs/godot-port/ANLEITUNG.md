# Einsatz Falke in Godot – Level 1 „Die Straße“

Dies ist der erste Schritt des Ports von **Einsatz Falke 3D (HTML, V13)** nach **Godot 4.8**.
Umgesetzt ist nur das erste Level der Kampagne 1, „Die Straße“. Alle anderen Level folgen später.

## 1. Starten

1. **Godot 4.8** (Standard-Version, nicht .NET) von <https://godotengine.org/download> laden und entpacken.
2. Dieses Repo klonen oder als ZIP laden.
3. Godot starten → **Importieren** → die Datei `project.godot` im Repo-Ordner wählen.
4. Beim ersten Öffnen importiert Godot alles (einige Sekunden, mit Mixamo-Figuren länger).
5. **F5** startet das Spiel.

**Mixamo-Soldaten einbauen:** siehe [`assets/characters/mixamo/README.md`](../../assets/characters/mixamo/README.md).
Ohne sie laufen Platzhalter-Soldaten aus Grundformen.

## 2. Steuerung

| Taste | Aktion |
|---|---|
| W A S D | laufen |
| Maus | zielen |
| Linksklick | schießen |
| Rechtsklick | genau zielen (Kimme, weniger Streuung) |
| Shift | sprinten |
| Leertaste | springen |
| Strg oder C | ducken |
| Q / E | nach links / rechts lehnen (um Ecken schauen) |
| R | nachladen |
| 1–4 oder Mausrad | Waffe wechseln |
| Esc oder P | Pause |

## 3. Was aus dem HTML-Spiel übernommen wurde

| Bereich | Übernommen | Datei |
|---|---|---|
| Waffenwerte | Schaden, Feuerrate, Streuung, Rückstoß aller 4 Grundwaffen | `assets/data/weapons/*.tres` |
| Gegnerwerte | Späher und Schwerer Schütze (Leben, Tempo, Treffsicherheit, Salven, Abstand) | `assets/data/enemies/*.tres` |
| Schwierigkeit | Leicht / Normal / Schwer mit allen Faktoren und Texten | `assets/data/difficulty/*.tres` |
| Regeln | Kopftreffer ×2,3, Schadensabfall, Gegner-Trefferformel, Explosion (3,8 m), Rüstung | `src/combat/combat_math.gd` |
| Level | Straße mit Kurve, alle Häuserzeilen (gleiche Breiten/Stockwerke/Fassaden), Balkone, 11 Autos, Fässer, Kisten, Sandsäcke, Bäume, Laternen, Pfützen, brennendes Wrack | `assets/data/levels/k1_l1_strasse.json` |
| Gegner | alle 19 Gegner mit Ruhe-Verhalten (rauchen, reden, Streife, umschauen) + Balkonschützen | dieselbe Datei |
| Gegenstände | MG, Schrotflinte, Munition, Medipacks an denselben Stellen | dieselbe Datei |
| Ablauf | Aufgabe, Checkpoint „Kurve“, Ziel Hauseingang, Texte | dieselbe Datei |

**Neu im Port:** Raketenwerfer als Fund in der Kurve (im Original gab es ihn nur im Deathmatch),
Magazine und Nachladen für alle Waffen, Lehnen, Ragdoll beim Tod.

## 4. Gegner-KI

Jeder Gegner hat eine Zustandsmaschine (`src/ai/enemy_brain.gd`):

```
Ahnungslos ──(sieht dich lange genug / hört Schuss / wird getroffen / Kamerad ruft)──► Kampf
   │                                                                                   │ ▲
   └─(sieht dich kurz, sieht Leiche)──► Verdacht ──(Verdacht voll)──────────────────────┘ │
Kampf ──(getroffen oder Nachladen)──► Deckung ──(nach 1,4–3 s)──────────────────────────┤
Kampf ──(Trupp-Befehl)──► Flanke (läuft seitlich um dich herum) ────────────────────────┤
Kampf ──(6 s ohne Sicht)──► Suche (um deine letzte Position) ──(14 s)──► Verdacht       │
```

- **Sehen:** Blickkegel ±60°, bis 40 m (abgelenkt 30 m), rundum bis 7 m. Verdacht steigt je
  näher, desto schneller.
- **Hören:** Schüsse bis 22 m (Raketen 30–40 m). Alarmrufe wecken Kameraden im Umkreis.
- **Laufen:** über ein Navigationsnetz (`NavigationAgent3D`), Autos und Kisten werden umgangen.
- **Deckung:** sucht einen nahen Punkt, von dem aus du ihn nicht siehst, hockt und lädt nach.
- **Flankieren:** sehen dich mehrere, schickt die KI einen auf eine Seitenposition.

## 5. Echte Assets (Stand: Level 1)

Die Dateien aus der Asset-Liste sind aufbereitet und liegen auf deinem PC unter
`C:\GoDot Projekte\00 Grafiken\fertig-fuer-godot\assets\`. Diesen `assets`-Ordner über den
`assets`-Ordner des Godot-Projekts kopieren (vorhandene Ordner zusammenführen), Godot öffnen, warten bis
der Import durch ist, F5. Fehlt eine Datei, nimmt das Spiel automatisch wieder den Platzhalter.

| Bereich | Jetzt | Noch offen |
|---|---|---|
| Autos, Wracks, Lieferwagen | 11 Modelle (Sketchfab, Poly Haven) | – |
| Fässer, Kisten, Sandsäcke, Laternen, Sperre, Müllsäcke | Modelle | Müllcontainer (Modell fehlt, jetzt Rostblech-Textur) |
| Fassaden, Asphalt, Gehweg, Beton, Metall | Fototexturen (Poly Haven), Fenster aufgemalt | echte Gebäudemodelle mit Balkonen |
| Himmel | HDRI Potsdamer Platz | – |
| Waffe in der Hand | Beretta Px4, AKM, Remington 870, RPG7 | Hände/Arme und Nachladeanimation |
| Bäume | Platzhalter | Baummodell (z. B. Poly Haven) |
| Klänge (aus Code erzeugt) | – | Aufnahmen (Sonniss GDC Bundle) |

Wie die Fächer funktionieren: [`assets/models/README.md`](../../assets/models/README.md),
[`assets/textures/README.md`](../../assets/textures/README.md). Urheber: [`CREDITS.md`](../../CREDITS.md).

Godot selbst kann realistisch: Licht mit Schatten, Umgebungsverdeckung (SSAO), Spiegelungen (SSR),
Bloom, Nebel und AgX-Farbumsetzung sind eingeschaltet. Den Look bestimmen am Ende die Modelle und Texturen.

## 6. Für Entwickler

- Code: `src/` · Daten: `assets/data/` · Tests: `tests/unit/` (gdUnit4, 59 Tests)
- Tests laufen lassen: in Godot unten „GdUnit“ → „Run all“, oder auf der Kommandozeile:
  `godot --headless -s -d --remote-debug tcp://127.0.0.1:0 res://addons/gdUnit4/bin/GdUnitCmdTool.gd -a res://tests --ignoreHeadlessMode`
- Schnelltest ohne Menü: `godot --path . -- --autostart` (optional `--difficulty=0|1|2`)
- Screenshots als Nachweis: `production/qa/evidence/strasse-*.png`
