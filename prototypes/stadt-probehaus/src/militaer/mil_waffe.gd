class_name MilWaffe
extends Node3D
## Turm, Rohr und Schuss: stabilisiert die Richtung, Rückstoß, Mündungsfeuer, Geschoss mit Flugzeit, Einschlag.

var f: MilFahrzeug
var ziel_yaw := 0.0 ## Richtung in der Welt
var ziel_pitch := 0.0
var aktiv := false ## erst nach der ersten Eingabe hält der Turm die Richtung
var dreh_tempo := 0.7
var _rest := 0.0
var _rueck := 0.0
var _lauf_ruhe := Vector3.ZERO
var _serie := 0.0


func _init(fz: MilFahrzeug) -> void:
	f = fz
	name = "Waffe"
	dreh_tempo = float(f.info.get("turmtempo", 0.7))
	if f.teile.has("lauf"):
		_lauf_ruhe = (f.teile.lauf as Node3D).position


func turm() -> Node3D:
	return f.teile.turm


func rohr() -> Node3D:
	return f.teile.rohr


func bereit() -> bool:
	return _rest <= 0.0


## Mausweg in rad: x nach rechts, y nach unten.
func richten(d: Vector2) -> void:
	if not aktiv:
		aktiv = true
		ziel_yaw = f.global_rotation.y + turm().rotation.y
		ziel_pitch = rohr().rotation.x
	ziel_yaw -= d.x
	var g: Array = f.info.rohr_grenzen
	ziel_pitch = clampf(ziel_pitch - d.y, deg_to_rad(g[0]), deg_to_rad(g[1]))


## Richtet auf einen Punkt der Welt.
func auf(p: Vector3) -> void:
	aktiv = true
	var a := rohr().global_position
	var d := p - a
	ziel_yaw = atan2(-d.x, -d.z)
	ziel_pitch = atan2(d.y, Vector2(d.x, d.z).length())


func muendung() -> Transform3D:
	var m := MilFahrzeug.o(f.info.muendung) - (f.ruhe.rohr as Transform3D).origin
	return rohr().global_transform * Transform3D(Basis.IDENTITY, m)


func _process(dt: float) -> void:
	_rest = maxf(0.0, _rest - dt)
	if aktiv:
		var t := turm()
		var soll := wrapf(ziel_yaw - f.global_rotation.y, -PI, PI)
		t.rotation.y += clampf(wrapf(soll - t.rotation.y, -PI, PI), -dreh_tempo * dt, dreh_tempo * dt)
		var neig := ziel_pitch - f.global_basis.get_euler().x * cos(t.rotation.y)
		var g: Array = f.info.rohr_grenzen
		neig = clampf(neig, deg_to_rad(g[0]), deg_to_rad(g[1]))
		rohr().rotation.x = move_toward(rohr().rotation.x, neig, 0.6 * dt)
	if _rueck > 0.0:
		_rueck = maxf(0.0, _rueck - dt * 1.7)
		if f.teile.has("lauf"):
			var hub := float(f.info.get("rueckstoss", 0.38))
			(f.teile.lauf as Node3D).position = _lauf_ruhe + Vector3(0, 0, hub * (_rueck if _rueck < 0.9 else (1.0 - _rueck) * 9.0))


func feuern() -> void:
	if _rest > 0.0:
		return
	var kal: float = f.info.get("kaliber", 120.0)
	_rest = float(f.info.get("ladezeit", 5.5))
	_rueck = 1.0
	var m := muendung()
	MilEffekt.muendung(f.get_parent(), m, kal)
	if not f.freeze:
		f.apply_impulse(m.basis.z * kal * kal * 1.6, m.origin - f.global_position)
	var g := MilGeschoss.new()
	f.get_parent().add_child(g)
	g.los(m.origin, -m.basis.z, f, kal)
