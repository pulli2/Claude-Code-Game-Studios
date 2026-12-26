class_name FlugSpieler
extends FahrSpieler
## Spielfigur am Flughafen: geht durch Kabinen, setzt sich in jeden Flugzeugsitz, fliegt mit oder selbst und fährt die
## Vorfeldfahrzeuge. Braucht nur Flugzeuge und Fahrzeuge in der Szene, keinen bestimmten Ort.

signal took_off_controls(p: Flugzeug) ## Pilot sitzt am Steuer
signal skip_wanted(p: Flugzeug) ## N: zur Startbahn oder zurück zum Stand

var plane: Flugzeug:
	get: return fzg as Flugzeug
var car: Fahrzeug:
	get: return fzg as Fahrzeug
var seat: int:
	get: return platz_nr
var wagen: Node3D ## geschobener Gepäckwagen
var bahn := {} ## pos (Schwelle), dir, len, side: für den einfachen Autopiloten
var zoom := false: ## Fernrohr, immer aus den eigenen Augen
	set(an):
		if an != zoom and (an and sieht_figur() or not an and _nach_zoom):
			_nach_zoom = an
			ich_sicht(an)
		zoom = an
var _nach_zoom := false ## danach wieder von hinten


func _init() -> void:
	super()
	(_shape.shape as CapsuleShape3D).radius = 0.235 # passt durch den Gang der Regionalmaschine


func key(k: Key) -> void:
	if k == KEY_N and plane:
		skip_wanted.emit(plane)
	else:
		super(k)


## Im Cockpit lassen sich Schalter auch im Sitzen drücken.
func _griff(m: Movable) -> bool:
	return plane != null and String(m.target.name).begins_with("schalter")


func use() -> Movable:
	if wagen:
		wagen = null
		return null
	if zoom:
		zoom = false
		return null
	var m := _ray().get("collider") as Movable
	if m is FlugTeil and m.has_meta("sitz"):
		sit(m.get_parent().get_parent() as Flugzeug, int(m.get_meta("sitz")))
		return m
	if m is FlugTeil and (m as FlugTeil).locked.is_valid():
		var why: String = (m as FlugTeil).locked.call()
		if why != "":
			hud.say(why, 4)
			return m
	return super()


# --- Flugzeug ---------------------------------------------------------------------------------------------
func sit(p: Flugzeug, i: int) -> void:
	p.bahn = bahn
	einsteigen(p, i)


func _modus() -> Mode:
	return Mode.FLIEGEN if plane else super()


func umschalten() -> void:
	super()
	if plane and mode == Mode.FLIEGEN:
		took_off_controls.emit(plane)


func pilot_seat(p: Flugzeug) -> int:
	for i in p.seats.size():
		if p.seats[i].art == "sitz_pilot":
			return i
	return 0


func stand_up() -> void:
	aufstehen()


## Lässt den Autopiloten fliegen, die Figur fliegt mit.
func auto_flight() -> void:
	if plane == null or plane.autopilot:
		return
	var why := plane.selbst_steuern(false)
	if why != "":
		hud.say(why, 5)
		return
	mode = Mode.SITZEN


# --- Fahrzeuge ----------------------------------------------------------------------------------------------
func drive(f: Fahrzeug) -> void:
	einsteigen(f, 0)
	outside = true
	_orbit = Vector2(0.0, 0.22)


# --- Ablauf ---------------------------------------------------------------------------------------------------
func _physics_process(dt: float) -> void:
	super(dt)
	if mode == Mode.GEHEN and wagen:
		var ahead := -global_basis.z
		wagen.global_transform = wagen.global_transform.interpolate_with(Transform3D(Basis(Vector3.UP, rotation.y), global_position + ahead * 0.92), minf(1.0, dt * 14.0))
	var p := plane
	if p and p.autopilot and not p.autopilot is Linienpilot and p.autopilot.phase == Autopilot.Phase.DONE:
		p.autopilot = null
		p.brake = 1.0
		hud.say("Gelandet. N: zurück zum Stand   E: aufstehen", 9)


func _look_at() -> void:
	if wagen:
		hud.prompt.text = "E  Gepäckwagen loslassen"
	else:
		super()


func _process(dt: float) -> void:
	super(dt)
	if mode == Mode.GEHEN and (ich or zoom):
		eye.fov = lerpf(eye.fov, 9.0 if zoom else 72.0, minf(1.0, dt * 8.0))


## Zieht den Kopf ein, wenn nur die Körpergröße im Weg ist (niedrige Türen der Regionalflugzeuge).
func _duck(dt: float) -> void:
	var full := CapsuleShape3D.new()
	full.radius = 0.22
	full.height = EYE_TALL
	var low := CapsuleShape3D.new()
	low.radius = 0.22
	low.height = 1.5
	var ahead := Vector3(velocity.x, 0, velocity.z).normalized() * 0.16
	var need := not _fits(full, 0.03, Vector3.ZERO) or (ahead != Vector3.ZERO and not _fits(full, 0.03, ahead) and _fits(low, 0.32, ahead))
	var c := _shape.shape as CapsuleShape3D
	var h := 1.5 if need else 1.8
	if c.height != h:
		c.height = h
		_shape.position.y = h / 2.0
	if need: # das Aufrichten übernimmt die Grundfigur
		augenhoehe = maxf(EYE - 0.26, augenhoehe - dt * 4.3)


const EYE_TALL := 1.8


func _fits(c: Shape3D, lift: float, off: Vector3) -> bool:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = c
	q.transform = Transform3D(Basis.IDENTITY, global_position + off + Vector3.UP * ((c as CapsuleShape3D).height / 2.0 + lift))
	q.collision_mask = collision_mask
	q.exclude = [get_rid()]
	return get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()


## Wie bei der Grundfigur, aber mit höherer Stufe: die Schwelle zum Cockpit liegt 28 cm über dem Kabinenboden.
func _step_up(dt: float) -> void:
	_duck(dt)
	super(dt)
	var h := Vector3(velocity.x, 0, velocity.z) * dt
	if not is_on_floor() or h.length() < 0.001 or not test_move(global_transform, h):
		return
	const HIGH := 0.31
	var up := global_transform.translated(Vector3.UP * HIGH)
	if test_move(global_transform, Vector3.UP * HIGH) or test_move(up, h.normalized() * 0.08):
		return
	var hit := KinematicCollision3D.new()
	if test_move(up.translated(h.normalized() * 0.08), Vector3.DOWN * HIGH, hit) and hit.get_normal().y > 0.7:
		global_position.y += HIGH + hit.get_travel().y + 0.004
