class_name StadtPlayer
extends CharacterBody3D
## Einfache Ego-Figur (1,8 m): WASD, Maus, Umschalt = laufen, Leertaste = springen,
## E = bedienen, linke Maustaste = Gegenstand halten/werfen.

const SPEED := 2.6
const RUN := 4.6
const REACH := 2.2
const STEP := 0.22

var eye: Camera3D
var held: RigidBody3D
## Laufrichtung von außen (Test, Film); leer = Tastatur.
var auto_dir := Vector3.INF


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
	var m := _ray().get("collider") as Movable
	if m:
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


func _physics_process(dt: float) -> void:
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
