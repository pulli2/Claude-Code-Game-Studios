class_name StadtPlayer
extends CharacterBody3D
## Einfache Ego-Figur (1,8 m): WASD, Maus, Umschalt = laufen, Leertaste = springen,
## E = bedienen oder aufsitzen, linke Maustaste = Gegenstand halten/werfen.
## Klettern: gegen Leiter, Netz oder Sprossenwand laufen (W hinauf, S hinab, A/D seitlich, Leertaste loslassen).
## Rutschen: oben auf die Rutsche treten. Schaukel und Karussell: mit W Schwung geben, E steigt ab.

const SPEED := 2.6
const RUN := 4.6
const REACH := 2.2
const STEP := 0.22

var eye: Camera3D
var held: RigidBody3D
## Laufrichtung von außen (Test, Film); leer = Tastatur.
var auto_dir := Vector3.INF
## Rutschen als Punktzüge in Weltkoordinaten (oben zuerst).
var slides: Array[PackedVector3Array] = []
## Gerät, auf dem die Figur sitzt.
var ride: Spielgeraet
var climbing := false

const CLIMB_LAYER := 16
const EYE := 1.68
var _slide: PackedVector3Array
var _slid := 0.0 ## zurückgelegter Weg auf der Rutsche
var _pace := 0.0
var _rest := 0.0 ## Sperre nach dem Loslassen oder Rutschen
var _from: Vector3


func _init() -> void:
	var s := CollisionShape3D.new()
	var c := CapsuleShape3D.new()
	c.radius = 0.27
	c.height = 1.8
	s.shape = c
	s.position.y = 0.9
	add_child(s)
	eye = Camera3D.new()
	eye.position.y = 1.68
	eye.fov = 72.0
	eye.near = 0.03
	add_child(eye)
	collision_mask = 1 | 2 | 4
	floor_snap_length = 0.3
	floor_max_angle = deg_to_rad(46)


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		rotation.y -= e.relative.x * 0.0022
		eye.rotation.x = clampf(eye.rotation.x - e.relative.y * 0.0022, -1.45, 1.45)
	elif e is InputEventMouseButton and e.pressed:
		if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		elif e.button_index == MOUSE_BUTTON_LEFT:
			grab()
	elif e is InputEventKey and e.pressed and not e.echo:
		if e.physical_keycode == KEY_E:
			use()
		elif e.physical_keycode == KEY_ESCAPE:
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func _ray() -> Dictionary:
	var a := eye.global_position
	var q := PhysicsRayQueryParameters3D.create(a, a - eye.global_basis.z * REACH, 1 | 2 | 4, [get_rid()])
	return get_world_3d().direct_space_state.intersect_ray(q)


## Bedient Tür, Fenster oder Schublade im Blick. Gibt das Teil zurück (oder null).
func use() -> Movable:
	if ride:
		leave()
		return null
	var m := _ray().get("collider") as Movable
	if m is Spielgeraet and (m as Spielgeraet).rideable():
		mount(m)
	elif m:
		m.toggle()
	return m


func grab() -> RigidBody3D:
	if held:
		held.gravity_scale = 1.0
		held.apply_central_impulse(-eye.global_basis.z * held.mass * 3.5)
		held = null
		return null
	held = _ray().get("collider") as RigidBody3D
	if held:
		held.sleeping = false
		held.gravity_scale = 0.0
	return held


## Setzt die Figur auf den nächsten freien Platz eines Spielgeräts.
func mount(g: Spielgeraet) -> void:
	_from = global_position
	ride = g
	g.board(global_position)
	velocity = Vector3.ZERO
	var look := g.facing()
	rotation.y = atan2(-look.x, -look.z)


func leave() -> void:
	if ride.has_method("ausstieg"): # Sessellift: Absteigen nur an der Station, dann neben dem Sessel
		var p: Vector3 = ride.call("ausstieg")
		if p == Vector3.INF:
			return
		_from = p
		ride.call("verlassen")
	ride.rider = -1
	ride = null
	global_position = _from + Vector3.UP * 0.02
	velocity = Vector3.ZERO
	eye.position.y = EYE


func _key(k: Key) -> int:
	return int(Input.is_physical_key_pressed(k))


## Eingabe nach vorn (1), zurück (-1); im Test aus auto_dir.
func _ahead() -> float:
	if auto_dir == Vector3.INF:
		return _key(KEY_W) - _key(KEY_S)
	return 1.0 if auto_dir.length() > 0.1 and auto_dir.dot(-global_basis.z) > 0.5 else 0.0


func _ride(dt: float) -> void:
	rotation.y += ride.turned
	ride.push(_ahead(), dt)
	eye.position.y = Spielgeraet.SIT
	global_position = ride.seat()
	if ride.has_method("fertig") and ride.call("fertig"):
		leave()


# --- Klettern ---------------------------------------------------------------------------------------
func _wall(height: float, reach := 0.85) -> Dictionary:
	var a := global_position + Vector3.UP * height
	return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, a - global_basis.z * reach, CLIMB_LAYER))


## Gibt es vor der Figur, zwischen Fuß und Kopf, eine Fläche zum Daraufsteigen?
func _ledge(ahead: Vector3) -> bool:
	var a := global_position + ahead * 0.75
	var q := PhysicsRayQueryParameters3D.create(a + Vector3.UP * 1.7, a + Vector3.UP * 0.05, 1, [get_rid()])
	q.hit_from_inside = true
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	return not hit.is_empty() and hit.normal.y > 0.7


func _climb() -> bool:
	var go := _ahead()
	var chest := _wall(1.0, 1.4 if climbing else 0.85) # Netze und Kuppeln weichen nach oben zurück
	var foot := _wall(0.15)
	var hit := chest if chest and (chest.normal.y <= 0.72 or not foot) else foot
	if not hit or hit.normal.y > 0.72 or _rest > 0.0 or (not climbing and go <= 0.0) or (climbing and go < 0.0 and is_on_floor()):
		climbing = false
		return false
	climbing = true
	var n: Vector3 = hit.normal
	var flat := Vector3(n.x, 0, n.z).normalized()
	if auto_dir == Vector3.INF and Input.is_physical_key_pressed(KEY_SPACE):
		velocity = flat * 2.4 + Vector3.UP * 1.5
		climbing = false
		_rest = 0.5
		return false
	var up := (Vector3.UP - n * n.y).normalized()
	if chest or n.y > 0.12: # Wand oder schräges Netz
		velocity = up * 1.35 * go
		if auto_dir == Vector3.INF:
			velocity += global_basis.x * (_key(KEY_D) - _key(KEY_A)) * 0.9
		var gap := (Vector3(hit.position.x, 0, hit.position.z) - Vector3(global_position.x, 0, global_position.z)).length()
		velocity -= flat * clampf((gap - 0.42) * 6.0, -1.0, 1.0)
	elif test_move(global_transform.translated(Vector3.UP * 0.1), -flat * 0.3): # Kante noch vor der Brust oder gar kein Absatz
		velocity = up * (go if go < 0.0 or _ledge(-flat) else 0.0) * 1.35
	else:
		velocity = Vector3.UP * 1.3 * go - flat * 1.1 * maxf(go, 0.0)
	move_and_slide()
	return true


# --- Rutschen ---------------------------------------------------------------------------------------
## Wer oben auf eine Rutsche zugeht, setzt sich und rutscht.
func _find_slide() -> void:
	if _rest > 0.0 or _ahead() <= 0.0:
		return
	for s in slides:
		var way := ((s[1] - s[0]) * Vector3(1, 0, 1)).normalized()
		var d := global_position - s[0]
		var along := d.dot(way)
		if absf(d.y) < 0.4 and along > -0.6 and along < 0.4 and absf(d.dot(way.cross(Vector3.UP))) < 0.28 and way.dot(-global_basis.z) > 0.6:
			_slide = s
			_slid = along
			_pace = 1.0
			return


func _glide(dt: float) -> void:
	if _slid < 0.0: # Anlauf: hinsetzen und an die Kante rutschen
		var way := ((_slide[1] - _slide[0]) * Vector3(1, 0, 1)).normalized()
		_slid += _pace * dt
		global_position = global_position.lerp(_slide[0] + way * _slid, minf(1.0, dt * 12.0))
		eye.position.y = lerpf(eye.position.y, 0.62, minf(1.0, dt * 7.0))
		return
	var rest := _slid
	for i in _slide.size() - 1:
		var seg := _slide[i + 1] - _slide[i]
		var l := seg.length()
		if rest <= l:
			var dir := seg / l
			_pace = clampf(_pace + (-dir.y * 9.81 * 0.62 - 0.9 - _pace * 0.12) * dt, 0.5, 6.0)
			_slid += _pace * dt
			global_position = _slide[i] + dir * rest
			eye.position.y = lerpf(eye.position.y, 0.62, minf(1.0, dt * 7.0))
			var to := atan2(-dir.x, -dir.z)
			if Vector2(dir.x, dir.z).length() > 0.05:
				rotation.y = lerp_angle(rotation.y, to, minf(1.0, dt * 5.0))
			return
		rest -= l
	var last := (_slide[-1] - _slide[-2]).normalized()
	global_position = _slide[-1] + Vector3(last.x, 0, last.z) * 0.35 + Vector3.UP * 0.05
	velocity = Vector3(last.x, 0, last.z) * _pace * 0.6
	_slide = PackedVector3Array()
	_rest = 0.6


func sliding() -> bool:
	return not _slide.is_empty()


func _physics_process(dt: float) -> void:
	_rest = maxf(0.0, _rest - dt)
	if ride:
		_ride(dt)
		return
	if sliding():
		_glide(dt)
		return
	if eye.position.y != EYE:
		eye.position.y = move_toward(eye.position.y, EYE, dt * 2.5)
	if _climb():
		return
	_find_slide()
	var d := auto_dir
	var run := false
	if d == Vector3.INF:
		d = Vector3(int(Input.is_physical_key_pressed(KEY_D)) - int(Input.is_physical_key_pressed(KEY_A)), 0,
			int(Input.is_physical_key_pressed(KEY_S)) - int(Input.is_physical_key_pressed(KEY_W)))
		d = global_basis * d.normalized()
		run = Input.is_physical_key_pressed(KEY_SHIFT)
		if is_on_floor() and Input.is_physical_key_pressed(KEY_SPACE):
			velocity.y = 4.2
	var v := d * (RUN if run else SPEED)
	velocity.x = move_toward(velocity.x, v.x, dt * 18.0)
	velocity.z = move_toward(velocity.z, v.z, dt * 18.0)
	velocity.y -= 9.81 * dt
	_step_up(dt)
	move_and_slide()
	for i in get_slide_collision_count():
		var b := get_slide_collision(i).get_collider() as RigidBody3D
		if b:
			b.apply_central_impulse(-get_slide_collision(i).get_normal() * 0.25)
	if held:
		var goal := eye.global_position - eye.global_basis.z * 0.9
		held.linear_velocity = (goal - held.global_position) * 12.0
		held.angular_velocity *= 0.8


## Hebt die Figur über niedrige Kanten (Schwellen, Stufen bis STEP).
func _step_up(dt: float) -> void:
	var h := Vector3(velocity.x, 0, velocity.z) * dt
	if not is_on_floor() or h.length() < 0.001 or not test_move(global_transform, h):
		return
	var up := global_transform.translated(Vector3.UP * STEP)
	if test_move(global_transform, Vector3.UP * STEP) or test_move(up, h.normalized() * 0.08):
		return
	var hit := KinematicCollision3D.new()
	if test_move(up.translated(h.normalized() * 0.08), Vector3.DOWN * STEP, hit) and hit.get_normal().y > 0.7:
		global_position.y += STEP + hit.get_travel().y + 0.004
