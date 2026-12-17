class_name Player
extends CharacterBody3D
## Spielfigur aus der Ich-Perspektive: Laufen, Sprinten, Springen, Ducken, Lehnen (Q/E),
## Zielen (rechte Maustaste), Schießen mit Streuung, Rückstoß und Schadensabfall.
## Werte der Waffen kommen aus [WeaponData]; Munition verwaltet [PlayerArsenal].

signal health_changed(hp: float, armor: float)
signal hurt(from_dir: Vector3)
signal died
signal hit_confirmed(headshot: bool, kill: bool)
signal message(text: String)

const GRAVITY := 18.0
const STAND_HEIGHT := 1.75
const CROUCH_HEIGHT := 1.15
const STAND_EYE := 1.62
const CROUCH_EYE := 1.05
const RADIUS := 0.3

## Bewegungswerte (Tuning).
@export var walk_speed: float = 4.6
@export var sprint_speed: float = 7.0
@export var crouch_speed: float = 2.3
@export var aim_speed: float = 2.8
@export var jump_velocity: float = 6.4
@export var accel_ground: float = 14.0
@export var accel_air: float = 3.0
@export var mouse_sensitivity: float = 0.0022
@export var fov_normal: float = 78.0
@export var fov_aim: float = 56.0
@export var lean_angle: float = 0.22
@export var lean_offset: float = 0.38

var hp: float = 100.0
var armor: float = 0.0
var arsenal: PlayerArsenal
var difficulty: DifficultyData
var input_enabled: bool = false

var _yaw: float = 0.0
var _pitch: float = 0.0
var _recoil: float = 0.0
var _crouching: bool = false
var _crouch_k: float = 0.0
var _lean: float = 0.0
var _aim_k: float = 0.0
var _bob: float = 0.0
var _step_i: int = 0
var _kick: float = 0.0
var _shake: float = 0.0
var _alive: bool = true
var _fire_latch: bool = false
var _rng := RandomNumberGenerator.new()

var head: Node3D
var camera: Camera3D
var _shape: CollisionShape3D
var _viewmodel: Viewmodel
var _director: AIDirector
var _fx: Effects
var _sfx: SfxBank


func setup(weapons: Array[WeaponData], diff: DifficultyData, director: AIDirector, fx: Effects, sfx: SfxBank) -> void:
	difficulty = diff
	arsenal = PlayerArsenal.new(weapons)
	_director = director
	_fx = fx
	_sfx = sfx
	_rng.seed = 12345
	name = "Spieler"
	collision_layer = 1 << 1
	collision_mask = 1 | (1 << 2)
	floor_snap_length = 0.35
	floor_max_angle = deg_to_rad(50.0)
	_shape = CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = RADIUS
	cap.height = STAND_HEIGHT
	_shape.shape = cap
	_shape.position.y = STAND_HEIGHT * 0.5
	add_child(_shape)
	head = Node3D.new()
	head.name = "Kopf"
	head.position.y = STAND_EYE
	add_child(head)
	camera = Camera3D.new()
	camera.fov = fov_normal
	camera.near = 0.04
	camera.far = 600.0
	head.add_child(camera)
	_viewmodel = Viewmodel.new()
	camera.add_child(_viewmodel)


## Setzt Position und Blickrichtung (yaw wie im Original: Richtung = (cos, 0, sin)).
func place(pos: Vector3, yaw_html: float) -> void:
	global_position = pos
	velocity = Vector3.ZERO
	var dir := Vector3(cos(yaw_html), 0, sin(yaw_html))
	_yaw = atan2(-dir.x, -dir.z)
	_pitch = 0.0
	rotation.y = _yaw


func give_loadout(ids: Array, current_id: String) -> void:
	for id in ids:
		arsenal.give_weapon(StringName(id), 0)
	arsenal.current = maxi(arsenal.index_of(StringName(current_id)), 0)
	_viewmodel.show_weapon(arsenal.weapon())


func eye_position() -> Vector3:
	return head.global_position


func is_alive() -> bool:
	return _alive


func is_moving() -> bool:
	return Vector2(velocity.x, velocity.z).length() > 0.5


func is_on_ground() -> bool:
	return is_on_floor()


func is_crouching() -> bool:
	return _crouching


func is_aiming() -> bool:
	return _aim_k > 0.5


func _unhandled_input(event: InputEvent) -> void:
	if not input_enabled or not _alive:
		return
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		var sens := mouse_sensitivity * lerpf(1.0, 0.6, _aim_k)
		_yaw -= event.relative.x * sens
		_pitch = clampf(_pitch - event.relative.y * sens, -1.45, 1.45)
	for i in 4:
		if event.is_action_pressed("weapon_%d" % (i + 1)):
			if arsenal.switch_to(i):
				_viewmodel.show_weapon(arsenal.weapon())
				_sfx.play(&"reload", -10.0)
	if event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP or event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			if arsenal.cycle(1 if event.button_index == MOUSE_BUTTON_WHEEL_DOWN else -1):
				_viewmodel.show_weapon(arsenal.weapon())
	if event.is_action_pressed("reload"):
		if arsenal.start_reload():
			_sfx.play(&"reload", -4.0)


## Ein Schritt pro halber Kopfwipp-Schwingung; leiser beim Schleichen, lauter beim Rennen.
func _footstep(flat_speed: float) -> void:
	var i := int(_bob * 2.0 / PI)
	if i == _step_i or _sfx == null:
		return
	_step_i = i
	var db := -16.0 if _crouching else (-9.0 if flat_speed > walk_speed * 1.2 else -12.0)
	_sfx.play(&"step", db)


func _physics_process(dt: float) -> void:
	arsenal.tick(dt)
	if not _alive:
		head.position.y = lerpf(head.position.y, 0.3, dt * 3.0)
		head.rotation.z = lerpf(head.rotation.z, 0.6, dt * 2.0)
		velocity.x = 0.0
		velocity.z = 0.0
		velocity.y -= GRAVITY * dt
		move_and_slide()
		return
	var in_dir := Vector2.ZERO
	var want_crouch := false
	var sprint := false
	var aim := false
	var lean := 0.0
	if input_enabled:
		in_dir = Input.get_vector("move_left", "move_right", "move_forward", "move_back")
		want_crouch = Input.is_action_pressed("crouch")
		sprint = Input.is_action_pressed("sprint") and in_dir.y < -0.1
		aim = Input.is_action_pressed("aim")
		lean = Input.get_action_strength("lean_right") - Input.get_action_strength("lean_left")
	_update_crouch(dt, want_crouch)
	if aim or _crouching:
		sprint = false
	_aim_k = move_toward(_aim_k, 1.0 if aim and arsenal.switch_left <= 0.0 else 0.0, dt * 6.0)

	# Bewegung
	rotation.y = _yaw
	var speed := walk_speed
	if _crouching:
		speed = crouch_speed
	elif aim:
		speed = aim_speed
	elif sprint:
		speed = sprint_speed
	var wish := (transform.basis * Vector3(in_dir.x, 0, in_dir.y))
	wish.y = 0.0
	if wish.length() > 1.0:
		wish = wish.normalized()
	var target := wish * speed
	var acc := accel_ground if is_on_floor() else accel_air
	velocity.x = move_toward(velocity.x, target.x, acc * speed * dt)
	velocity.z = move_toward(velocity.z, target.z, acc * speed * dt)
	if is_on_floor():
		if input_enabled and Input.is_action_just_pressed("jump") and not _crouching:
			velocity.y = jump_velocity
	else:
		velocity.y -= GRAVITY * dt
	move_and_slide()

	# Lehnen: nur so weit, wie Platz ist
	var lean_room := _lean_room(signf(lean)) if lean != 0.0 else 0.0
	_lean = move_toward(_lean, lean * lean_room, dt * 4.0)
	# Kamera
	_recoil = move_toward(_recoil, 0.0, dt * 0.35)
	var flat_speed := Vector2(velocity.x, velocity.z).length()
	if is_on_floor() and flat_speed > 0.5:
		_bob += dt * flat_speed * 1.9
		_footstep(flat_speed)
	var bob_y := sin(_bob * 2.0) * 0.035 * clampf(flat_speed / walk_speed, 0.0, 1.4) * (1.0 - _aim_k * 0.8)
	var eye := lerpf(STAND_EYE, CROUCH_EYE, _crouch_k)
	head.position = Vector3(_lean * lean_offset, eye + bob_y - absf(_lean) * 0.06, 0)
	head.rotation.x = _pitch + _recoil
	head.rotation.z = -_lean * lean_angle
	_shake = maxf(_shake - dt * 1.5, 0.0)
	if _shake > 0.0:
		head.rotation.x += _rng.randf_range(-1.0, 1.0) * _shake * 0.02
		head.rotation.z += _rng.randf_range(-1.0, 1.0) * _shake * 0.02
	camera.fov = lerpf(fov_normal, fov_aim, _aim_k)
	_kick = maxf(_kick - dt * 6.0, 0.0)
	_viewmodel.animate(dt, flat_speed / walk_speed, _aim_k, _kick, arsenal.reload_left > 0.0, is_on_floor())

	# Schießen
	if input_enabled:
		var w := arsenal.weapon()
		var trig := Input.is_action_pressed("fire")
		if not trig:
			_fire_latch = false
		if trig and (w.automatic or not _fire_latch):
			_try_fire()
			_fire_latch = true


func _update_crouch(dt: float, want: bool) -> void:
	if not want and _crouching:
		# Aufstehen nur, wenn über dem Kopf Platz ist
		var q := PhysicsShapeQueryParameters3D.new()
		var s := SphereShape3D.new()
		s.radius = RADIUS * 0.9
		q.shape = s
		q.transform = Transform3D(Basis(), global_position + Vector3(0, STAND_HEIGHT - RADIUS, 0))
		q.collision_mask = 1
		if not get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty():
			want = true
	_crouching = want
	_crouch_k = move_toward(_crouch_k, 1.0 if want else 0.0, dt * 6.0)
	var cap := _shape.shape as CapsuleShape3D
	var h := lerpf(STAND_HEIGHT, CROUCH_HEIGHT, _crouch_k)
	cap.height = h
	_shape.position.y = h * 0.5


func _lean_room(side: float) -> float:
	var from := global_position + Vector3(0, STAND_EYE, 0)
	var right := global_transform.basis.x * side
	var q := PhysicsRayQueryParameters3D.create(from, from + right * (lean_offset + 0.25), 1)
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	if hit.is_empty():
		return 1.0
	return clampf((from.distance_to(hit["position"]) - 0.25) / lean_offset, 0.0, 1.0)


func _try_fire() -> void:
	var w := arsenal.weapon()
	if arsenal.reload_left > 0.0 or arsenal.switch_left > 0.0 or arsenal.cooldown > 0.0:
		return
	if arsenal.magazine[w.id] <= 0:
		if not arsenal.start_reload():
			_sfx.play(&"empty", -6.0)
			arsenal.cooldown = 0.3
			if arsenal.cycle(-1):
				_viewmodel.show_weapon(arsenal.weapon())
		return
	arsenal.consume()
	_kick = w.kick
	_recoil += w.recoil
	_sfx.play(w.id, -2.0)
	var muzzle := _viewmodel.muzzle_position()
	_fx.muzzle_flash(muzzle, w.flash_range)
	_director.noise(global_position, w.noise_radius, 1.6, true)
	var eye := head.global_position
	if w.projectile:
		_fire_rocket(eye, -camera.global_basis.z, w)
		return
	var spread := w.spread * CombatMath.spread_factor(is_moving(), is_on_floor(), _crouching, _aim_k > 0.5)
	var hits_enemy := false
	var head_hit := false
	var killed := false
	for k in w.pellets:
		var b := camera.global_basis
		var d := (-b.z + b.x * _rng.randf_range(-1.0, 1.0) * spread + b.y * _rng.randf_range(-1.0, 1.0) * spread).normalized()
		var q := PhysicsRayQueryParameters3D.create(eye, eye + d * w.range_m, 1 | RagdollBuilder.HITBOX_LAYER)
		q.exclude = [get_rid()]
		var hit := get_world_3d().direct_space_state.intersect_ray(q)
		var end := eye + d * w.range_m
		if not hit.is_empty():
			end = hit["position"]
			var col: Object = hit["collider"]
			if col is PhysicalBone3D and col.has_meta("enemy"):
				var enemy: Enemy = col.get_meta("enemy")
				var headshot: bool = col.get_meta("is_head", false)
				var was_alive := enemy.is_alive()
				var dmg := CombatMath.player_hit_damage(w.damage, w.falloff, eye.distance_to(end), headshot, enemy.data.head_multiplier)
				enemy.take_damage(dmg, headshot, d, col, 5.0 + w.damage * 0.12)
				_fx.blood(end, d, headshot)
				if was_alive and not enemy.is_alive():
					_fx.blood_pool(col)
				if was_alive:
					hits_enemy = true
					head_hit = head_hit or headshot
					killed = killed or not enemy.is_alive()
			else:
				_fx.impact(end, hit["normal"])
		if k == 0 or k % 3 == 0:
			_fx.tracer(muzzle, end)
	if hits_enemy:
		hit_confirmed.emit(head_hit, killed)
		_sfx.play(&"kill" if killed else (&"head" if head_hit else &"hit"), -4.0)


func _fire_rocket(eye: Vector3, dir: Vector3, w: WeaponData) -> void:
	var r := Rocket.new()
	r.setup(w, eye + dir * 0.6, dir, self, _director, _fx, _sfx)
	_world_root().add_child(r)


## Schaden durch Gegner (Rüstung fängt 60 % ab, solange sie reicht).
func take_damage(amount: float, from: Vector3) -> void:
	if not _alive:
		return
	var res := CombatMath.absorb_armor(amount, armor)
	armor = res.y
	hp -= res.x
	_shake = maxf(_shake, 0.6)
	_sfx.play(&"hurt", -6.0)
	hurt.emit(from - global_position)
	if hp <= 0.0:
		hp = 0.0
		_alive = false
		died.emit()
	health_changed.emit(hp, armor)


func heal(amount: int) -> bool:
	if hp >= 100.0:
		return false
	hp = minf(100.0, hp + amount)
	health_changed.emit(hp, armor)
	return true


func add_armor(amount: float) -> void:
	armor = minf(100.0, armor + amount)
	health_changed.emit(hp, armor)


## Explosionsdruck (z. B. eigene Rakete): Kamera wackeln.
func shake(amount: float) -> void:
	_shake = maxf(_shake, amount)


## Wiederbeleben am Checkpoint.
func revive(pos: Vector3, yaw_html: float, new_hp: float) -> void:
	_alive = true
	hp = new_hp
	head.rotation.z = 0.0
	place(pos, yaw_html)
	health_changed.emit(hp, armor)


func show_current_weapon() -> void:
	_viewmodel.show_weapon(arsenal.weapon())


func _world_root() -> Node:
	var cs := get_tree().current_scene
	return cs if cs else get_tree().root
