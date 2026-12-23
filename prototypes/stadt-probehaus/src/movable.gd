class_name Movable
extends AnimatableBody3D
## Beweglicher Teil (Tür, Fensterflügel, Schublade, Deckel, Schirm). Bewegt sein Elternobjekt zwischen zu und offen.

## Meldet nach dem Bedienen den neuen Zustand (true = offen/an).
signal used(on: bool)

var target: Node3D
var closed: Transform3D
var angle := 0.0 ## Grad um `axis`
var axis := Vector3.UP
var slide := Vector3.ZERO ## Verschiebung im lokalen Raum (Meter)
var folded := Vector3.ONE ## Maßstab im offenen Zustand (Schirm, Markise)
var amount := 0.0
var _tween: Tween
var _goal := 0.0


func _init() -> void:
	sync_to_physics = false # sonst wird die Lage beim Aufbau zurückgesetzt


func setup(node: Node3D, deg: float, offset: Vector3) -> void:
	target = node
	closed = node.transform
	angle = deg
	slide = offset
	collision_layer = 2


## 0 = geschlossen, 1 = ganz offen.
func set_amount(a: float) -> void:
	amount = a
	target.transform = closed * Transform3D(Basis(axis, deg_to_rad(angle * a)) * Basis.from_scale(Vector3.ONE.lerp(folded, a)), slide * a)


func toggle(seconds := 0.9) -> void:
	var goal := 0.0 if amount > 0.5 else 1.0
	if _tween and _tween.is_running(): # noch unterwegs: umkehren
		goal = 1.0 - _goal
	_goal = goal
	if _tween:
		_tween.kill()
	_tween = create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_tween.tween_method(set_amount, amount, goal, seconds)
	used.emit(goal > 0.5)
