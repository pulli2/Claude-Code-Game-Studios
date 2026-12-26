class_name BahnTeil
extends Movable
## Bewegliches Teil am Bahnhof und in den Zügen: Drehtür, Schiebetür, Schwenktür (erst heraus, dann zur Seite), Knopf.

var out := Vector3.ZERO ## erster Weg (lokal)
var along := Vector3.ZERO ## zweiter Weg (lokal)
var hint := "" ## Text beim Anvisieren
var action := Callable() ## Aktion statt Bewegung
var locked := Callable() ## liefert einen Grund, wenn das Teil gerade gesperrt ist
var sound := "" ## Geräusch beim Bewegen


func set_amount(a: float) -> void:
	if out == Vector3.ZERO:
		super(a)
		return
	amount = a
	target.transform = closed.translated_local(out * smoothstep(0.0, 0.42, a) + along * smoothstep(0.30, 1.0, a))


func toggle(seconds := 0.9) -> void:
	if locked.is_valid() and locked.call() != "":
		return
	if action.is_valid():
		action.call()
		used.emit(true)
		return
	if sound != "":
		BahnKlang.play(self, sound, -6.0, 14.0)
	super(seconds if out == Vector3.ZERO else 2.0)


## Fährt ohne Bedienung auf den Wert (Automatiktüren).
func go(goal: float, seconds: float) -> void:
	if is_equal_approx(_goal, goal) and (_tween != null or is_equal_approx(amount, goal)):
		return
	_goal = goal
	if _tween:
		_tween.kill()
	_tween = create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_tween.tween_method(set_amount, amount, goal, seconds)
