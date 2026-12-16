class_name DifficultyData
extends Resource
## Schwierigkeitsgrad. Übernommen aus Einsatz Falke 3D (Tabelle DIFFS).

@export var id: int = 1
@export var display_name: String = "Normal"
## Faktor auf die Treffsicherheit der Gegner.
@export var accuracy: float = 1.0
## Faktor auf den Schaden der Gegner.
@export var damage: float = 1.0
## Zusätzliche Reaktionszeit der Gegner in Sekunden (negativ = schneller).
@export var reaction: float = 0.0
## Faktor auf die Pause zwischen Salven.
@export var fire_rate: float = 1.0
## Heilung je Medipack.
@export var medkit_heal: int = 35
## Checkpoint füllt Gesundheit auf mindestens diesen Wert auf (0 = aus).
@export var checkpoint_heal: int = 0
@export_multiline var description: String = ""
