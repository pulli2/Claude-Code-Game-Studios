# Mixamo-Soldaten (nur lokal)

Hier liegen Chris' Mixamo-Dateien. **Sie werden nicht ins Repo hochgeladen** (siehe `.gitignore`):
Mixamo erlaubt die Nutzung im Spiel, aber nicht die Weitergabe der Rohdateien.

## So kommen sie ins Spiel

1. Alle FBX-Dateien aus `C:\GoDot Projekte\00 Grafiken` in **diesen Ordner** kopieren.
2. Godot öffnen. Godot importiert die Dateien beim ersten Start (das dauert bei den großen Figuren etwas).
3. Spiel starten (F5). Die Gegner benutzen jetzt die Mixamo-Soldaten statt der Platzhalter.

Welche Dateien benutzt werden, steht in `assets/data/characters/mixamo_soldiers.tres`:

| Rolle | Datei |
|---|---|
| Figuren (zufällig je Gegner) | `Ch05_nonPBR.fbx`, `Ch15_nonPBR.fbx`, `Ch45_nonPBR.fbx`, `Ch49_nonPBR.fbx` |
| Stehen, zielen | `Rifle Idle.fbx` |
| Gehen / Laufen | `Rifle Walk.fbx` / `Rifle Run.fbx` |
| Seitwärts | `Strafe Left.fbx`, `Strafe Right.fbx` |
| Rückwärts | `Walk Backward.fbx` |
| Schießen | `Firing Rifle.fbx` |
| Nachladen | `Reloading.fbx` |
| Getroffen | `Hit Reaction.fbx` |
| Hocken (in Deckung) | `Idle Crouching.fbx` |

Fehlt eine Datei, wird die Bewegung einfach ausgelassen; fehlen alle, gibt es die Platzhalter-Figur.

## Was automatisch passiert

- Die Knochennamen werden angepasst (Animation `mixamorig_…`, Figur `mixamorig1_…`).
- Die Vorwärtsbewegung der Hüfte wird entfernt („In Place“), damit die KI die Figur bewegt.
  Ein Häkchen bei „In Place“ in Mixamo ist deshalb nicht nötig, schadet aber nicht.
- Beim Tod wird die Figur zur Ragdoll (physikalisches Skelett) und fällt je nach Treffer anders.
  Die Animation `Rifle Death.fbx` wird dafür nicht gebraucht.
- Das Gewehr ist vorerst ein Platzhalter und wird an die rechte Hand gehängt.

Neue Animationen: Datei hier ablegen und in `mixamo_soldiers.tres` unter `animation_files` eintragen
(Download aus Mixamo: Format FBX, „Without Skin“, 30 fps).
