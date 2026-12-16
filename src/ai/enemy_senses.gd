class_name EnemySenses
extends RefCounted
## Momentaufnahme dessen, was ein Gegner in diesem Takt wahrnimmt.
## Wird von [Enemy] befüllt (Raycasts, Lärm) und an [EnemyBrain] übergeben.
## So bleibt das Gehirn ohne Szene testbar.

## Freie Sichtlinie zum Spieler (Raycast, Entfernung ≤ 45 m).
var sees_player: bool = false
## Waagerechte Entfernung zum Spieler in Metern.
var player_distance: float = 999.0
## Höhenunterschied Spieler − Gegner in Metern.
var player_height_delta: float = 0.0
## Winkel zwischen Blickrichtung und Richtung zum Spieler (Radiant, 0..π).
var player_angle: float = PI
## Aktuelle Spielerposition (nur gültig, wenn [member sees_player] oder Kontakt).
var player_position: Vector3 = Vector3.ZERO
## Ein Schuss/Lärm war hörbar; [member noise_position] ist die Quelle.
var heard_noise: bool = false
var noise_position: Vector3 = Vector3.ZERO
## Ein Kamerad hat Alarm geschlagen; [member ally_alert_position] ist sein Ziel.
var ally_alerted: bool = false
var ally_alert_position: Vector3 = Vector3.ZERO
## Eine Leiche eines Kameraden ist im Blickfeld.
var sees_body: bool = false
var body_position: Vector3 = Vector3.ZERO
## In diesem Takt Schaden genommen; [member damage_from] ist die Schussquelle.
var was_hit: bool = false
var damage_from: Vector3 = Vector3.ZERO
## Sekunden seit Levelstart.
var level_time: float = 0.0
## Der Spieler hat im Level schon geschossen.
var player_has_fired: bool = false
