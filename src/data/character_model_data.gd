class_name CharacterModelData
extends Resource
## Beschreibt, welche Mixamo-Dateien für Gegnerfiguren benutzt werden.
## Die FBX-Dateien selbst liegen nur lokal (assets/characters/mixamo/, nicht im Repo).
## Fehlen sie, benutzt das Spiel automatisch die Platzhalter-Figur.

## Ordner mit den FBX-Dateien.
@export_dir var folder: String = "res://assets/characters/mixamo"
## Figuren-Dateien (mit Skin). Jeder Gegner bekommt eine davon.
@export var character_files: PackedStringArray = []
## Animationen: interner Name -> Dateiname. Interne Namen: idle, walk, run, fire, reload,
## hit, death, crouch_idle, strafe_left, strafe_right, walk_back.
@export var animation_files: Dictionary = {}
## Diese Animationen laufen in Schleife.
@export var looping: PackedStringArray = ["idle", "walk", "run", "fire", "crouch_idle", "strafe_left", "strafe_right", "walk_back"]
## Hüftbewegung aus den Animationen entfernen ("In Place"), damit die KI die Figur bewegt.
@export var strip_root_motion: bool = true
## Größe der Figur in Metern (Mixamo-Figuren werden darauf skaliert).
@export var target_height: float = 1.8
## Natürliche Laufgeschwindigkeit jeder Animation in m/s (aus der Hüftbewegung der Mixamo-Datei).
## Die Abspielgeschwindigkeit wird daran angepasst, damit die Füße nicht rutschen.
@export var natural_speed: Dictionary = {}
