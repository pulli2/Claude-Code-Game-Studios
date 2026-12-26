class_name Autopilot
extends RefCounted
## Fliegt eine Platzrunde: Startlauf, Steigflug, Gegenanflug, Endanflug, Landung und Ausrollen.

signal phase_changed(p: Phase)

enum Phase { ROLL, CLIMB, DOWNWIND, BASE, FINAL, FLARE, STOP, DONE }

const NAMES := ["Startlauf", "Steigflug", "Gegenanflug", "Queranflug", "Endanflug", "Aufsetzen", "Ausrollen", "Gelandet"]

var origin: Vector3 ## Schwelle auf der Mittellinie
var dir: Vector3 ## Startrichtung (waagerecht)
var length: float ## Bahnlänge
var side := 1.0 ## 1 = Rechtsplatzrunde
var aufsetz := 300.0 ## Zielpunkt der Landung hinter der Schwelle (m)
var gleit := 0.0524 ## Gleitweg als Steigung
var phase := Phase.ROLL
var _alt: float
var _off: float
var _cruise: float
var _alpha := 0.0
var _thr := 0.0


func _init(threshold: Vector3, direction: Vector3, len_: float, side_ := 1.0) -> void:
	origin = threshold
	dir = direction.normalized()
	length = len_
	side = side_


## Beginnt mitten im Flug: erst auf Platzrundenhöhe, dann in den Gegenanflug.
func join() -> void:
	phase = Phase.CLIMB


## Was der Autopilot gerade tut, für die Anzeige.
func titel() -> String:
	return NAMES[phase]


## Solange er unterwegs ist, bleiben Fahrgäste sitzen.
func unterwegs() -> bool:
	return phase != Phase.DONE


func _go(p: Phase) -> void:
	phase = p
	phase_changed.emit(p)


func steer(a: Flugzeug, dt: float) -> void:
	var f: Dictionary = a.d.flug
	var right := dir.cross(Vector3.UP)
	var rel := a.global_position - origin
	var along := rel.dot(dir)
	var cross := rel.dot(right)
	var alt := rel.y
	var v := a.airspeed()
	var vapp: float = f.vapp
	_cruise = minf(vapp * 1.32, float(f.vmax) * 0.85)
	var radius := _cruise * _cruise / (FlugModell.G * tan(deg_to_rad(24.0)))
	_off = maxf(1100.0, radius * 2.25)
	_alt = clampf(vapp * 7.0, 300.0, 560.0)
	_alpha = lerpf(_alpha, a.model.alpha, minf(1.0, dt * 1.5))
	a.stick = Vector2.ZERO
	a.pedal = 0.0
	a.brake = 0.0
	match phase:
		Phase.ROLL:
			a.parked = false
			a.throttle = move_toward(a.throttle, 1.0, dt * 0.4)
			a.flap_goal = 0.35
			_centre(a, cross)
			if a.on_ground:
				if v > float(f.vr):
					a.stick.y = 0.75 if rad_to_deg(a.pitch()) < 9.0 else 0.0
			else:
				a._hold = Vector2(deg_to_rad(9.0), 0.0)
				if a.height > 25.0:
					a.gear_down = false
					_go(Phase.CLIMB)
		Phase.CLIMB:
			_speed(a, _cruise, dt, 1.0 if alt < _alt * 0.85 else -1.0)
			_climb(a, clampf((_alt - alt) * 0.12, -4.0, 9.0 if v > vapp * 1.12 else 3.5))
			if v > vapp * 1.2:
				a.flap_goal = 0.0
			_track(a, dir if alt < _alt * 0.45 or along < length else -dir, 0.0 if alt < _alt * 0.45 else side * _off, cross, along)
			if alt > _alt * 0.45 and along > length:
				_go(Phase.DOWNWIND)
		Phase.DOWNWIND:
			_speed(a, _cruise, dt)
			_climb(a, clampf((_alt - alt) * 0.12, -5.0, 7.0))
			_turn_to(a, _course(-dir, -(cross - side * _off)))
			if along < length * 0.3:
				a.flap_goal = 0.35
			if along < -(_alt / gleit - aufsetz) * (0.72 if gleit < 0.06 else 0.95):
				_go(Phase.BASE)
		Phase.BASE:
			a.gear_down = true
			a.flap_goal = 0.6
			_speed(a, vapp * 1.15, dt)
			_climb(a, clampf((minf(_alt, _slope(along) + 20.0) - alt) * 0.12, -5.0, 3.0))
			_turn_to(a, _course(dir, cross, 0.9))
			if absf(cross) < 60.0 and (-a.global_basis.z).dot(dir) > 0.97:
				_go(Phase.FINAL)
		Phase.FINAL:
			a.gear_down = true
			a.flap_goal = 1.0
			_speed(a, vapp, dt)
			_climb(a, clampf(-v * gleit + (_slope(along) - alt) * 0.22, -7.5, 2.0))
			_turn_to(a, _course(dir, cross, 0.55), 18.0)
			if a.height < vapp * 0.2:
				_go(Phase.FLARE)
		Phase.FLARE:
			a.throttle = move_toward(a.throttle, 0.0, dt * (0.05 if a.height > 2.0 else 0.35))
			_climb(a, clampf(-a.height * 0.24 - 0.3, -4.0, -0.3))
			_turn_to(a, _course(dir, cross, 0.8), 4.0)
			if a.on_ground:
				_go(Phase.STOP)
		Phase.STOP:
			_centre(a, cross)
			a.spoiler_goal = 1.0
			a.reverse = v > 28.0
			a.throttle = move_toward(a.throttle, 0.7 if v > 28.0 else 0.0, dt * 0.6)
			a.brake = 0.65 if v > 1.0 else 1.0
			if v < 0.6:
				a.spoiler_goal = 0.0
				a.flap_goal = 0.0
				a.reverse = false
				a.throttle = 0.0
				a.parked = true
				_go(Phase.DONE)


func _slope(along: float) -> float:
	return maxf(0.0, (aufsetz - along) * gleit)


## Kurs entlang `d`, der die seitliche Ablage `off` (rechts positiv) abbaut.
func _course(d: Vector3, off: float, gain := 1.0) -> Vector3:
	var right := d.cross(Vector3.UP)
	return (d - right * clampf(off / (_cruise * 11.0) * gain, -0.95, 0.95) * 1.2).normalized()


func _track(a: Flugzeug, d: Vector3, off: float, cross: float, _along: float) -> void:
	_turn_to(a, _course(d, cross - off if d.dot(dir) > 0.0 else off - cross))


func _turn_to(a: Flugzeug, want: Vector3, most := 25.0) -> void:
	var flat := Vector3(a.linear_velocity.x, 0, a.linear_velocity.z).normalized()
	var err := atan2(flat.cross(want).dot(Vector3.DOWN), flat.dot(want)) # positiv = nach rechts
	if absf(err) > 2.6: # Umkehren immer zur Platzrundenseite
		err = absf(err) * side
	a._hold.y = clampf(err * 3.5, -1.0, 1.0) * deg_to_rad(most)


func _climb(a: Flugzeug, vs: float) -> void:
	a._hold.x = clampf(asin(clampf(vs / maxf(a.airspeed(), 20.0), -0.3, 0.3)) + _alpha, deg_to_rad(-9.0), deg_to_rad(15.0))


func _speed(a: Flugzeug, want: float, dt: float, force := -1.0) -> void:
	var acc := (a.airspeed() - _thr) / maxf(dt, 0.001)
	_thr = a.airspeed()
	if force >= 0.0:
		a.throttle = move_toward(a.throttle, 0.92 * force, dt * 0.4)
		return
	var goal := clampf((want - a.airspeed()) * 0.12, -1.2, 1.2)
	a.throttle = clampf(a.throttle + clampf(goal - acc, -2.0, 2.0) * dt * 0.09, 0.0, 1.0)


func _centre(a: Flugzeug, cross: float) -> void:
	var nose := -a.global_basis.z
	var err := atan2(nose.cross(dir).dot(Vector3.DOWN), nose.dot(dir))
	a.pedal = clampf(err * 3.0 - cross * 0.035, -0.6, 0.6)
