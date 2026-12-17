class_name EnemyData
extends Resource
## Werte eines Gegnertyps. Übernommen aus Einsatz Falke 3D (Tabelle EN: scout, heavy).

@export var id: StringName = &"scout"
@export var display_name: String = "Späher"
## Lebenspunkte.
@export var max_health: float = 50.0
## Lauftempo im Kampf (m/s).
@export var speed: float = 2.6
## Gehtempo auf Streife (m/s).
@export var walk_speed: float = 1.2
## Grund-Treffsicherheit (0..1), wird mit Entfernung und Schwierigkeit verrechnet.
@export var accuracy: float = 0.6
## Schaden je Treffer (zufällig zwischen x und y).
@export var damage_range: Vector2 = Vector2(6, 9)
## Pause zwischen Salven in Sekunden (zufällig zwischen x und y).
@export var burst_pause: Vector2 = Vector2(1.1, 1.7)
## Schüsse je Salve (schwere Gegner); leichte Gegner schießen 1–2.
@export var burst_size: int = 2
## Sekunden zwischen Schüssen innerhalb einer Salve.
@export var burst_interval: float = 0.25
## Wunschabstand zum Spieler in Metern.
@export var keep_distance: float = 9.0
## Körperradius in Metern.
@export var radius: float = 0.3
## Schwerer Gegner: kein Seitwärtslaufen, weicht nicht zurück, längere Salven.
@export var heavy: bool = false
## Schadensfaktor bei Kopftreffern.
@export var head_multiplier: float = 2.3
## Sucht Deckung, wenn getroffen oder beim Nachladen.
@export var uses_cover: bool = true
## Darf flankieren (Seitenposition zum Spieler suchen).
@export var can_flank: bool = true
## Schüsse bis zum Nachladen (Mixamo-Animation "Reloading").
@export var magazine: int = 12
## Nachladezeit in Sekunden.
@export var reload_time: float = 2.2
## Farbton für die Platzhalter-Figur.
@export var tint: Color = Color(0.38, 0.36, 0.24)
## Waffenmodell für die Platzhalter-Figur: "rifle" oder "lmg".
@export var gun_model: StringName = &"rifle"
