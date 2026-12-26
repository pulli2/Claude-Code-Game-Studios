class_name Linienpilot
extends Autopilot
## Fliegt ein Flugzeug ohne Zutun von Stand zu Stand: zurückschieben, rollen, starten, Strecke, Anflug, landen, einparken.
## Start und Landung fliegt der Autopilot. Freigaben kommen vom Flugverkehr.

signal lage_gewechselt(l: Lage)

enum Lage { SCHUB, ROLLEN, START, STRECKE, KREIS, ANFLUG, HEIM, STAND }

const TEXT := ["Schlepper schiebt zurück", "Rollt zur Startbahn", "Start", "Auf Strecke", "Warteschleife", "Landeanflug", "Rollt zum Stand", "Am Stand"]
const ABSTAND_BAHN := 75.0 ## Haltelinie vor der Mittellinie

var lage := Lage.SCHUB
var von: Dictionary ## Startbahn: pos, dir, len, side
var nach: Dictionary ## Landebahn
var schub := PackedVector3Array() ## Weg beim Zurückschieben; leer, wenn die Nase schon zum Rollweg zeigt
var hinweg := PackedVector3Array()
var heimweg := PackedVector3Array()
var reise := 650.0 ## Höhe über dem Platz
var frei_bahn := Callable() ## (bahn) -> bool: niemand auf der Bahn
var frei_platz := Callable() ## () -> bool: Zielflughafen nimmt uns an
var vorn_frei := Callable() ## (spur) -> bool: Rollweg voraus frei
var _pause := 0.0
var _kreis := 0.0
var _tick := 0


func _init(start: Dictionary, ziel: Dictionary) -> void:
	von = start
	nach = ziel
	_bahn(von)


func _bahn(b: Dictionary) -> void:
	origin = b.pos
	dir = (b.dir as Vector3).normalized()
	length = b.len
	side = b.side
	aufsetz = b.get("ziel", 300.0)
	gleit = b.get("gleit", 0.0524)


func _zu(l: Lage) -> void:
	lage = l
	lage_gewechselt.emit(l)


func titel() -> String:
	if lage == Lage.START or lage == Lage.ANFLUG:
		return super()
	return TEXT[lage]


## Fliegt schon: weiter auf der Strecke zum Ziel.
func uebernimm_im_flug() -> void:
	_bahn(nach)
	phase = Phase.CLIMB
	_zu(Lage.STRECKE)


func am_boden() -> bool:
	return lage in [Lage.SCHUB, Lage.ROLLEN, Lage.HEIM, Lage.STAND]


func unterwegs() -> bool:
	return lage != Lage.STAND


func steer(a: Flugzeug, dt: float) -> void:
	_tick += 1
	match lage:
		Lage.SCHUB:
			_schub(a, dt)
		Lage.ROLLEN:
			_rollen(a)
		Lage.START:
			super(a, dt)
			if phase != Phase.ROLL and a.height > 130.0:
				_bahn(nach)
				a.flap_goal = 0.0
				_zu(Lage.STRECKE)
		Lage.STRECKE, Lage.KREIS:
			_strecke(a, dt)
		Lage.ANFLUG:
			super(a, dt)
			if phase == Phase.FINAL and a.height < 90.0 and a.height > 35.0 and _tick % 10 == 0 and frei_bahn.is_valid() and not frei_bahn.call(nach):
				a.gear_down = false # Durchstarten
				_go(Phase.CLIMB)
			elif phase == Phase.STOP and a.airspeed() < 15.0 or phase == Phase.DONE:
				_heim(a)
		Lage.HEIM:
			if _tick % 15 == 0:
				a.spur.hindernis = vorn_frei.is_valid() and not vorn_frei.call(a.spur)
			a.stick = Vector2.ZERO
			a.throttle = 0.06
			if a.spur.fertig():
				a.spur = null
				a.pushing = 0.0
				a.throttle = 0.0
				a.parked = true
				_zu(Lage.STAND)


func _schub(a: Flugzeug, dt: float) -> void:
	a.throttle = 0.0
	if a.spur == null and _pause == 0.0:
		if schub.size() > 1:
			a.spur = Rollspur.new(schub, SCHUB_BOGEN if a.model.m > 9000.0 else 14.0, 2.4, true)
			a.spur.a_an = 0.35
		else:
			_pause = 4.0
	if a.spur:
		if _tick % 15 == 0:
			a.spur.hindernis = vorn_frei.is_valid() and not vorn_frei.call(a.spur)
		if a.spur.s > a.spur.laenge() * 0.4:
			for i in a.running.size():
				a.start_engine(i, true)
		if a.spur.fertig():
			a.spur = null
			_pause = 5.0
	elif _pause > 0.0: # Schlepper koppelt ab
		for i in a.running.size():
			a.start_engine(i, true)
		_pause -= dt
		if _pause <= 0.0:
			_pause = -1.0
			a.flap_goal = 0.35
			var w := hinweg.duplicate()
			w.append(w[-1] + dir * 60.0) # auf der Bahn ausrichten
			a.spur = Rollspur.new(w, radius(a), 13.0)
			for i in range(a.spur.punkte.size() - 1, 0, -1):
				if absf((a.spur.punkte[i] - origin).dot(dir.cross(Vector3.UP))) > ABSTAND_BAHN:
					a.spur.halt = float(i)
					break
			_zu(Lage.ROLLEN)


const SCHUB_BOGEN := 26.0 ## Kurvenradius beim Zurückschieben großer Maschinen (m)


static func radius(a: Flugzeug) -> float:
	return 38.0 if a.model.m > 100000.0 else (28.0 if a.model.m > 9000.0 else 16.0)


func _rollen(a: Flugzeug) -> void:
	if _tick % 15 == 0:
		a.spur.hindernis = vorn_frei.is_valid() and not vorn_frei.call(a.spur)
		if a.spur.wartet() and (not frei_bahn.is_valid() or frei_bahn.call(von)):
			a.spur.halt = INF
	a.throttle = 0.06
	a.stick = Vector2.ZERO
	if a.spur.fertig():
		a.spur = null
		a.throttle = 0.1
		phase = Phase.ROLL
		_zu(Lage.START)


## Zum Beginn des Gegenanflugs am Ziel; ist der Platz belegt, kreisen.
func _strecke(a: Flugzeug, dt: float) -> void:
	var f: Dictionary = a.d.flug
	var v := a.airspeed()
	_cruise = minf(float(f.vapp) * 1.45, float(f.vmax) * 0.85)
	var radius := _cruise * _cruise / (FlugModell.G * tan(deg_to_rad(24.0)))
	_off = maxf(1100.0, radius * 2.25)
	_alt = clampf(float(f.vapp) * 7.0, 300.0, 560.0)
	_alpha = lerpf(_alpha, a.model.alpha, minf(1.0, dt * 1.5))
	a.stick = Vector2.ZERO
	a.pedal = 0.0
	a.brake = 0.0
	a.gear_down = false
	a.flap_goal = 0.0 if v > float(f.vapp) * 1.15 else 0.35
	var right := dir.cross(Vector3.UP)
	var ziel := origin + dir * (length + _cruise * 14.0) + right * side * _off
	var rel := ziel - a.global_position
	rel.y = 0.0
	var alt := a.global_position.y - origin.y
	var soll := minf(reise, _alt + rel.length() * 0.05)
	_speed(a, _cruise, dt, 1.0 if alt < soll * 0.7 and v < _cruise else -1.0)
	_climb(a, clampf((soll - alt) * 0.10, -5.0, 9.0 if v > float(f.vapp) * 1.12 else 3.5))
	if lage == Lage.KREIS:
		var hin := rel.length() > radius * 2.4 and rel.normalized().dot(-a.global_basis.z) > 0.85 # abgetrieben: erst wieder heran
		a._hold.y = deg_to_rad(3.0 if hin else 22.0) * side
		_kreis -= dt
		if _kreis <= 0.0:
			_kreis = 2.0
			if frei_platz.is_valid() and frei_platz.call():
				_zu(Lage.STRECKE)
		return
	if a.height < 60.0: # erst Höhe, dann Kurve
		_turn_to(a, dir if dir.dot(-a.global_basis.z) > 0.0 else -dir, 4.0)
		return
	_turn_to(a, rel.normalized(), 25.0)
	if rel.length() < radius * 1.4 + 300.0:
		if frei_platz.is_valid() and not frei_platz.call():
			_kreis = 2.0
			_zu(Lage.KREIS)
			return
		phase = Phase.DOWNWIND
		_zu(Lage.ANFLUG)


func _heim(a: Flugzeug) -> void:
	a.reverse = false
	a.spoiler_goal = 0.0
	a.flap_goal = 0.0
	a.brake = 0.0
	a.pedal = 0.0
	var p := a.global_position
	p.y = heimweg[0].y
	var w := PackedVector3Array([p])
	var vorne := -a.global_basis.z
	vorne.y = 0.0
	vorne = vorne.normalized()
	if (heimweg[0] - p).dot(dir) < 45.0: # an der Ausfahrt vorbei: auf der Bahn umdrehen
		var r := dir.cross(Vector3.UP)
		w.append_array([p + dir * 45.0 - r * 14.0, p + dir * 85.0 - r * 14.0, p + dir * 85.0 + r * 22.0, p + dir * 20.0 + r * 22.0, p - dir * 40.0])
	else:
		w.append(p + vorne * 20.0)
	w.append_array(heimweg)
	a.spur = Rollspur.new(w, radius(a), 13.0)
	a.spur.v = a.airspeed()
	_zu(Lage.HEIM)
