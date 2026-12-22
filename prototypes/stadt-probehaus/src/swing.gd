class_name Swing
extends Movable
## Schaukel: jedes Bedienen gibt Schwung, danach pendelt sie gedämpft aus.

const LENGTH := 1.76
const DAMPING := 0.16

var swing := 0.0 ## Auslenkung (rad)
var speed := 0.0


func toggle(_seconds := 0.9) -> void:
	speed += 1.5 if speed >= 0.0 else -1.5
	used.emit(true)


func _physics_process(dt: float) -> void:
	if absf(swing) + absf(speed) < 0.002:
		return
	speed += (-9.81 / LENGTH * sin(swing) - DAMPING * speed) * dt
	swing += speed * dt
	set_amount(rad_to_deg(swing) / angle)
