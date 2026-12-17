class_name Enemy
extends CharacterBody3D
## Ein Gegner: Körper, Navigation, Sinne und Waffe. Die Entscheidungen trifft [EnemyBrain],
## die Salven-Taktung [BurstFire]; dieser Knoten führt sie aus.
## Blickwinkel wie im Original: Richtung = (cos yaw, 0, sin yaw).

signal killed(enemy: Enemy)

const GRAVITY := 18.0
const EYE_HEIGHT := 1.6
const SIGHT_RANGE := 45.0

var data: EnemyData
var difficulty: DifficultyData
var brain: EnemyBrain
var burst: BurstFire
var visual: SoldierVisual
## Frühester Zeitpunkt für den nächsten Schmerzlaut (gegen Dauerstöhnen bei Schrotladungen).
var _pain_ready_ms := 0
var nav: NavigationAgent3D
var health: float
var yaw: float = 0.0
## Ruhe-Verhalten aus den Leveldaten.
var yaw0: float = 0.0
var sweep: float = 0.8
var route: Array = []
var _route_i: int = 0
var _route_wait: float = 0.0
var _idle_t: float = 0.0

var _player: Node3D
var _director: AIDirector
var _fx: Effects
var _sfx: SfxBank
var _rng := RandomNumberGenerator.new()
var _senses := EnemySenses.new()
var _see_timer: float = 0.0
var _sees: bool = false
var _hit_pending: bool = false
var _hit_from: Vector3
var _strafe: float = 1.0
var _strafe_t: float = 1.0
var _shoot_hold: float = 0.0
var _aim_pitch: float = 0.0
var _level_time_ref: Callable
var _alive: bool = true
var _crouch: bool = false
var _repath: float = 0.0


## Muss vor dem Einfügen in den Baum aufgerufen werden.
func setup(p_data: EnemyData, p_diff: DifficultyData, model_cfg: CharacterModelData, spawn: Dictionary, index: int,
		player: Node3D, director: AIDirector, fx: Effects, sfx: SfxBank, level_time: Callable) -> void:
	data = p_data
	difficulty = p_diff
	health = data.max_health
	_player = player
	_director = director
	_fx = fx
	_sfx = sfx
	_level_time_ref = level_time
	_rng.seed = 1000 + index * 7919
	brain = EnemyBrain.new(_rng)
	brain.reaction = difficulty.reaction
	brain.idle_kind = StringName(spawn.get("idle", "look"))
	brain.stationary = spawn.get("stationary", false)
	brain.hearing_height = spawn.get("hearing_height", 1.6)
	burst = BurstFire.new(data, _rng, difficulty.reaction, difficulty.fire_rate)
	yaw = spawn.get("yaw", spawn.get("yaw0", 0.0))
	yaw0 = spawn.get("yaw0", yaw)
	sweep = spawn.get("sweep", 0.8)
	route = spawn.get("route", [])
	position = Vector3(spawn["x"], spawn.get("y", 0.0), spawn["z"])
	name = "Gegner_%02d_%s" % [index, data.id]

	collision_layer = 1 << 2
	collision_mask = 1 | (1 << 1) | (1 << 2)
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = data.radius
	cap.height = 1.8
	cs.shape = cap
	cs.position.y = 0.9
	add_child(cs)

	nav = NavigationAgent3D.new()
	nav.path_desired_distance = 0.6
	nav.target_desired_distance = 0.8
	nav.radius = data.radius + 0.1
	nav.height = 1.8
	nav.avoidance_enabled = true
	nav.max_speed = data.speed * 1.4
	add_child(nav)
	nav.velocity_computed.connect(_on_velocity_computed)

	visual = SoldierVisual.new()
	visual.name = "Figur"
	add_child(visual)
	visual.setup(data, model_cfg, index, self)
	_face(yaw)


func is_alive() -> bool:
	return _alive


func can_flank() -> bool:
	return data.can_flank and not brain.stationary


## Schaden durch den Spieler. [param hit_body]: getroffene Zone (für Ragdoll-Stoß), [param dir]: Schussrichtung.
func take_damage(amount: float, headshot: bool, dir: Vector3, hit_body: PhysicalBone3D = null, impulse: float = 6.0) -> void:
	if not _alive:
		if hit_body:
			hit_body.apply_central_impulse(dir.normalized() * impulse * 0.5)
		return
	health -= amount
	_hit_pending = true
	_hit_from = _player.global_position if _player else global_position - dir
	visual.play_hit(dir)
	var head := global_position + Vector3(0, 1.6, 0)
	if health <= 0.0:
		# Kopfschuss: sofort still; sonst ein Todesschrei
		if _sfx and not headshot:
			_sfx.play_at(&"enemy_death", head, 2.0)
		_die(dir.normalized() * impulse * (1.6 if headshot else 1.0), hit_body)
	elif _sfx and Time.get_ticks_msec() >= _pain_ready_ms:
		_pain_ready_ms = Time.get_ticks_msec() + 700
		_sfx.play_at(&"enemy_pain", head, 0.0)


func _die(impulse: Vector3, hit_body: PhysicalBone3D) -> void:
	_alive = false
	brain.die()
	collision_layer = 0
	collision_mask = 1
	velocity = Vector3.ZERO
	nav.avoidance_enabled = false
	visual.die(impulse + Vector3(0, 1.2, 0), hit_body)
	_director.raise_alert(global_position, _player.global_position, 14.0)
	killed.emit(self)


func _physics_process(dt: float) -> void:
	if not _alive:
		return
	_gather_senses(dt)
	brain.update(dt, _senses, burst.reloading)
	if brain.just_alerted:
		_director.raise_alert(global_position, brain.last_known_position, 14.0)
		_sfx.play_at(&"alert", global_position + Vector3(0, 1.6, 0), -6.0)
	if brain.wants_cover:
		var cover: Variant = _director.find_cover(self, _player_eye())
		brain.set_cover_point(cover != null, cover if cover != null else Vector3.ZERO)
	_act(dt)
	_shoot(dt)
	if not is_on_floor():
		velocity.y -= GRAVITY * dt
	else:
		velocity.y = maxf(velocity.y, -0.1)
	move_and_slide()
	_face_smooth(dt)
	var local := _local_velocity()
	visual.animate(dt, local, brain.is_alert(), _crouch, _aim_pitch, _shoot_hold > 0.0)


func _player_eye() -> Vector3:
	return _player.call("eye_position") if _player.has_method("eye_position") else _player.global_position + Vector3(0, 1.6, 0)


func _gather_senses(dt: float) -> void:
	var s := _senses
	var eye := global_position + Vector3(0, EYE_HEIGHT, 0)
	var pp: Vector3 = _player.global_position
	var to_p := pp - global_position
	s.player_distance = Vector2(to_p.x, to_p.z).length()
	s.player_height_delta = to_p.y
	var dir := Vector3(cos(yaw), 0, sin(yaw))
	var flat := Vector3(to_p.x, 0, to_p.z).normalized()
	s.player_angle = acos(clampf(dir.dot(flat), -1.0, 1.0))
	s.player_position = pp
	_see_timer -= dt
	if _see_timer <= 0.0:
		_see_timer = 0.2 + _rng.randf() * 0.1
		_sees = s.player_distance < SIGHT_RANGE and _player.call("is_alive") and _line_of_sight(eye, _player_eye())
	s.sees_player = _sees
	var h: Variant = _director.heard_noise(global_position, brain.hearing_range, brain.hearing_height)
	s.heard_noise = h != null
	if h != null:
		s.noise_position = h
	var al: Variant = null
	if not brain.is_alert() and not _director.alerts.is_empty():
		al = _director.heard_alert(global_position, brain.hearing_height, get_world_3d().direct_space_state)
	s.ally_alerted = al != null
	if al != null:
		s.ally_alert_position = al
	s.was_hit = _hit_pending
	s.damage_from = _hit_from
	_hit_pending = false
	s.level_time = _level_time_ref.call()
	s.player_has_fired = _director.player_has_fired
	s.sees_body = false
	if not brain.is_alert() and _see_timer > 0.25:
		for e in _director.enemies:
			if e != self and is_instance_valid(e) and not e.is_alive():
				var d: Vector3 = e.global_position - global_position
				if d.length() < 18.0 and acos(clampf(dir.dot(Vector3(d.x, 0, d.z).normalized()), -1, 1)) < brain.view_cone and _line_of_sight(eye, e.global_position + Vector3(0, 0.4, 0)):
					s.sees_body = true
					s.body_position = e.global_position
					break


func _line_of_sight(a: Vector3, b: Vector3) -> bool:
	var q := PhysicsRayQueryParameters3D.create(a, b, 1)
	return get_world_3d().direct_space_state.intersect_ray(q).is_empty()


# --- Verhalten je Zustand ---------------------------------------------------------

func _act(dt: float) -> void:
	_crouch = false
	var want := Vector3.ZERO
	match brain.state:
		EnemyBrain.State.IDLE:
			want = _idle(dt)
		EnemyBrain.State.SUSPICIOUS:
			_turn_to(brain.move_target, dt, 2.4)
			if brain.has_move_target and not _senses.sees_player and not brain.stationary:
				want = _nav_toward(brain.move_target, data.walk_speed)
		EnemyBrain.State.COMBAT:
			want = _combat(dt)
		EnemyBrain.State.TAKE_COVER:
			var d := global_position.distance_to(brain.move_target)
			if d > 0.7:
				want = _nav_toward(brain.move_target, data.speed * 1.3)
			else:
				_crouch = true
				if burst.needs_reload():
					_reload()
			if _senses.sees_player:
				_turn_to(_player.global_position, dt, 5.0)
		EnemyBrain.State.FLANK:
			want = _nav_toward(brain.move_target, data.speed * 1.25)
			if _senses.sees_player:
				_turn_to(_player.global_position, dt, 5.0)
		EnemyBrain.State.SEARCH:
			want = _nav_toward(brain.move_target, data.walk_speed * 1.4)
	if burst.needs_reload() and brain.state != EnemyBrain.State.TAKE_COVER:
		_reload()
	if _shoot_hold > 0.0:
		want *= 0.0
	# Während Nachladen oder Trefferreaktion bleibt der Gegner stehen; sonst gleitet er
	# mit stillen Beinen seitwärts, weil die Ganzkörper-Animation die Laufbewegung ersetzt.
	if visual.is_busy():
		want *= 0.0
	if nav.avoidance_enabled and want.length() > 0.01:
		nav.velocity = want
	else:
		velocity.x = want.x
		velocity.z = want.z


func _on_velocity_computed(safe: Vector3) -> void:
	velocity.x = safe.x
	velocity.z = safe.z


func _idle(dt: float) -> Vector3:
	_idle_t += dt
	match brain.idle_kind:
		&"talk":
			yaw = yaw0 + sin(_idle_t * 0.5 + _rng.seed % 7) * 0.12
		&"smoke":
			yaw = yaw0 + sin(_idle_t * 0.23) * 0.25
		&"patrol":
			if route.is_empty():
				return Vector3.ZERO
			var pt: Array = route[_route_i % route.size()]
			var target := Vector3(pt[0], global_position.y, pt[1])
			if _route_wait > 0.0:
				_route_wait -= dt
				return Vector3.ZERO
			if Vector2(target.x - global_position.x, target.z - global_position.z).length() < 0.4:
				_route_i += 1
				_route_wait = _rng.randf_range(1.5, 3.0)
				return Vector3.ZERO
			return _nav_toward(target, data.walk_speed)
		_:
			yaw = yaw0 + sin(_idle_t * 0.3 + float(_rng.seed % 11) * 1.7) * sweep
	return Vector3.ZERO


func _combat(dt: float) -> Vector3:
	var pp := _player.global_position
	var to_p := pp - global_position
	to_p.y = 0.0
	var dist := to_p.length()
	_turn_to(pp, dt, 5.0)
	if brain.stationary:
		return Vector3.ZERO
	if not _senses.sees_player:
		if brain.has_move_target:
			return _nav_toward(brain.move_target, data.speed)
		return Vector3.ZERO
	var dirp := to_p / maxf(dist, 0.01)
	var move := Vector3.ZERO
	if dist > data.keep_distance:
		return _nav_toward(pp, data.speed)
	elif dist < data.keep_distance * 0.5 and not data.heavy:
		move -= dirp
	if not data.heavy:
		_strafe_t -= dt
		if _strafe_t <= 0.0:
			_strafe_t = _rng.randf_range(0.8, 2.2)
			_strafe = -_strafe
		move += Vector3(-dirp.z, 0, dirp.x) * _strafe * 0.8
	if move.length() < 0.01:
		return Vector3.ZERO
	move = move.normalized() * data.speed
	# Nicht vom Navigationsnetz laufen (Wände, Autos)
	var ahead := global_position + move * 0.5
	var on_nav := NavigationServer3D.map_get_closest_point(get_world_3d().navigation_map, ahead)
	if Vector2(on_nav.x - ahead.x, on_nav.z - ahead.z).length() > 0.25:
		_strafe = -_strafe
		return Vector3.ZERO
	return move


func _nav_toward(target: Vector3, speed: float) -> Vector3:
	_repath -= get_physics_process_delta_time()
	if _repath <= 0.0 or nav.target_position.distance_to(target) > 1.5:
		nav.target_position = target
		_repath = 0.5
	if nav.is_navigation_finished():
		return Vector3.ZERO
	var next := nav.get_next_path_position()
	var d := next - global_position
	d.y = 0.0
	if d.length() < 0.05:
		return Vector3.ZERO
	if not _senses.sees_player or brain.state != EnemyBrain.State.COMBAT:
		yaw = lerp_angle(yaw, atan2(d.z, d.x), clampf(get_physics_process_delta_time() * 6.0, 0.0, 1.0))
	return d.normalized() * speed


func _turn_to(p: Vector3, dt: float, rate: float) -> void:
	var want := atan2(p.z - global_position.z, p.x - global_position.x)
	var diff := wrapf(want - yaw, -PI, PI)
	yaw += clampf(diff, -rate * dt, rate * dt)


func _face(a: float) -> void:
	visual.rotation.y = atan2(cos(a), sin(a))


func _face_smooth(_dt: float) -> void:
	_face(yaw)


func _local_velocity() -> Vector2:
	var v := Vector3(velocity.x, 0, velocity.z)
	var fwd := Vector3(cos(yaw), 0, sin(yaw))
	var left := Vector3(sin(yaw), 0, -cos(yaw))
	return Vector2(v.dot(left), v.dot(fwd))


# --- Schießen ----------------------------------------------------------------------

func _shoot(dt: float) -> void:
	_shoot_hold = maxf(_shoot_hold - dt, 0.0)
	var pe := _player_eye()
	_aim_pitch = atan2(pe.y - 0.25 - (global_position.y + 1.4), maxf(1.0, _senses.player_distance))
	var facing := absf(wrapf(atan2(_player.global_position.z - global_position.z, _player.global_position.x - global_position.x) - yaw, -PI, PI)) < 0.35
	var may: bool = brain.is_alert() and brain.state != EnemyBrain.State.TAKE_COVER and _senses.sees_player and facing and _player.call("is_alive")
	var shots := burst.update(dt, may)
	if shots > 0:
		_fire_shot()


func _fire_shot() -> void:
	_shoot_hold = 0.12
	var muzzle := visual.muzzle_position()
	var dist := Vector3(_player.global_position - global_position).length()
	_director.raise_alert(global_position, _player.global_position, 24.0)
	_sfx.play_at(&"enemy_heavy" if data.heavy else &"enemy_shot", muzzle, 0.0)
	_fx.muzzle_flash(muzzle, 7.0)
	var p := CombatMath.enemy_hit_chance(data.accuracy, difficulty.accuracy, dist,
		_player.call("is_moving"), not _player.call("is_on_ground"), _player.call("is_crouching"))
	var hit := _rng.randf() < p
	var target := _player_eye() + Vector3(0, -0.3, 0)
	if not hit:
		target += Vector3(_rng.randf_range(-1.5, 1.5), _rng.randf_range(-1.0, 0.8), _rng.randf_range(-1.5, 1.5))
	var q := PhysicsRayQueryParameters3D.create(muzzle, target + (target - muzzle).normalized() * 30.0, 1)
	var wall := get_world_3d().direct_space_state.intersect_ray(q)
	var end := target
	if not hit and not wall.is_empty():
		end = wall["position"]
		_fx.impact(end, wall["normal"], false)
	_fx.tracer(muzzle, end)
	if hit:
		_player.call("take_damage", CombatMath.enemy_damage(data.damage_range, difficulty.damage, _rng.randf()), global_position)


func _reload() -> void:
	if burst.reloading:
		return
	burst.start_reload()
	visual.play_reload()
