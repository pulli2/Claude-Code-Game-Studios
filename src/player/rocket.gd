class_name Rocket
extends Node3D
## Rakete des Raketenwerfers: fliegt geradeaus, explodiert beim ersten Kontakt.
## Explosionsschaden nach [method CombatMath.blast_damage] (Original: explode, R = 3,8 m).

var _w: WeaponData
var _dir: Vector3
var _owner: Player
var _director: AIDirector
var _fx: Effects
var _sfx: SfxBank
var _life: float = 6.0
var _trail: CPUParticles3D


func setup(w: WeaponData, pos: Vector3, dir: Vector3, owner_ref: Player, director: AIDirector, fx: Effects, sfx: SfxBank) -> void:
	_w = w
	_dir = dir.normalized()
	_owner = owner_ref
	_director = director
	_fx = fx
	_sfx = sfx
	position = pos
	var round_model := _round_model()
	if round_model:
		add_child(round_model)
	else:
		var mi := MeshInstance3D.new()
		var c := CylinderMesh.new()
		c.top_radius = 0.03
		c.bottom_radius = 0.05
		c.height = 0.45
		mi.mesh = c
		mi.rotation.x = PI * 0.5
		add_child(mi)
	var l := OmniLight3D.new()
	l.light_color = Color(1.0, 0.6, 0.3)
	l.light_energy = 1.5
	l.omni_range = 4.0
	add_child(l)


## Echte Panzerbüchsen-Granate (Fach weapons/rocket_round, Spitze nach -z), sonst null.
static func _round_model() -> Node3D:
	var list := ModelSlots.files("weapons/rocket_round")
	if list.is_empty():
		return null
	var ps := load(list[0]) as PackedScene
	return ps.instantiate() as Node3D if ps else null


func _ready() -> void:
	look_at(global_position + _dir, Vector3.UP if absf(_dir.y) < 0.99 else Vector3.RIGHT)


func _physics_process(dt: float) -> void:
	_life -= dt
	var from := global_position
	var to := from + _dir * _w.projectile_speed * dt
	var q := PhysicsRayQueryParameters3D.create(from, to, 1 | RagdollBuilder.HITBOX_LAYER)
	q.exclude = [_owner.get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	if not hit.is_empty() or _life <= 0.0:
		var p: Vector3 = hit.get("position", to)
		var direct: Enemy = null
		var col: Object = hit.get("collider")
		if col is PhysicalBone3D and col.has_meta("enemy"):
			direct = col.get_meta("enemy")
		_explode(p - _dir * 0.1, direct, col as PhysicalBone3D)
		return
	global_position = to


func _explode(p: Vector3, direct: Enemy, direct_body: PhysicalBone3D) -> void:
	_fx.explosion(p)
	_sfx.play_at(&"explosion", p, 4.0)
	_director.noise(p, 40.0, 6.0, true)
	var space := get_world_3d().direct_space_state
	var any := false
	var killed := false
	for e in _director.enemies:
		if not is_instance_valid(e):
			continue
		var c: Vector3 = e.global_position + Vector3(0, 0.9, 0)
		var d := c.distance_to(p)
		var is_direct: bool = e == direct
		if not is_direct and d > _w.blast_radius:
			continue
		if not is_direct:
			var q := PhysicsRayQueryParameters3D.create(p + Vector3(0, 0.2, 0), c, 1)
			if not space.intersect_ray(q).is_empty():
				continue
		var dmg := CombatMath.blast_damage(d, _w.blast_radius, _w.blast_direct_damage, _w.blast_min_damage, is_direct)
		var push := (c - p + Vector3(0, 0.8, 0)).normalized() * 14.0
		var alive: bool = e.is_alive()
		e.take_damage(dmg, false, push, direct_body if is_direct else null, 14.0)
		if alive:
			any = true
			killed = killed or not e.is_alive()
			_fx.blood(c, push, true)
			if not e.is_alive():
				for pb in e.visual.ragdoll.get_children():
					if pb is PhysicalBone3D:
						_fx.blood_pool(pb, 1.6)
						break
		else:
			# Leichen fliegen mit
			for pb in e.visual.ragdoll.get_children():
				if pb is PhysicalBone3D:
					pb.apply_central_impulse(push * 0.4)
	var pd := _owner.global_position.distance_to(p)
	if pd < _w.blast_radius:
		_owner.take_damage(CombatMath.blast_damage(pd, _w.blast_radius, _w.blast_direct_damage, _w.blast_min_damage, false) * 0.5, p)
	if pd < 12.0:
		_owner.shake(0.8 * (1.0 - pd / 12.0))
	if any:
		_owner.hit_confirmed.emit(false, killed)
	queue_free()
