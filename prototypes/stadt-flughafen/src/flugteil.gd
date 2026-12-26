class_name FlugTeil
extends Movable
## Flugzeugtür, die erst nach außen und dann am Rumpf entlang fährt, und bewegliche Teile mit eigener Aktion.

var out := Vector3.ZERO ## erster Weg (lokal)
var along := Vector3.ZERO ## zweiter Weg (lokal)
var hint := "" ## Text für die Anzeige beim Anvisieren
var action := Callable() ## statt zu bewegen
var locked := Callable() ## liefert einen Grund, wenn das Teil gerade gesperrt ist


func set_amount(a: float) -> void:
	if out == Vector3.ZERO:
		super(a)
		return
	amount = a
	target.transform = closed.translated_local(out * smoothstep(0.0, 0.42, a) + along * smoothstep(0.36, 1.0, a))


func toggle(seconds := 0.9) -> void:
	if locked.is_valid() and locked.call() != "":
		return
	if action.is_valid():
		action.call()
		used.emit(true)
		return
	super(seconds if out == Vector3.ZERO else 2.6)
