extends OmniLight3D
## Ruhiges Feuerflackern (Original g_fire: "ruhiges Flackerlicht").

var _base: float
var _t: float = 0.0


func _ready() -> void:
	_base = light_energy
	_t = randf() * 10.0


func _process(delta: float) -> void:
	_t += delta
	light_energy = _base * (0.82 + 0.12 * sin(_t * 9.1) + 0.08 * sin(_t * 23.7 + 1.3))
