class_name SoldierVisual
extends Node3D
## Sichtbare Figur eines Gegners. Benutzt Chris' Mixamo-Soldaten, wenn die Dateien lokal
## vorhanden sind, sonst die Platzhalter-Figur aus [HumanoidRig] mit Bewegung aus Code.
## Beide Wege teilen dieselben Trefferzonen und dieselbe Ragdoll ([RagdollBuilder]).
##
## Die Figur schaut in +Z; der Elternknoten dreht sie in Blickrichtung.

signal died_settled

var skeleton: Skeleton3D
var ragdoll: PhysicalBoneSimulator3D
var uses_mixamo: bool = false
var _anim: AnimationPlayer
var _prefix: String = ""
var _gun: Node3D
var _muzzle: Node3D
var _dead: bool = false
var _current: StringName = &""
var _oneshot_left: float = 0.0
var _cfg: CharacterModelData
var _proc: ProceduralAnimator


## Baut die Figur. [param owner_ref] wird an jeder Trefferzone als Meta "enemy" hinterlegt.
func setup(data: EnemyData, model_cfg: CharacterModelData, seed_value: int, owner_ref: Node) -> void:
	if MixamoLibrary.is_available(model_cfg):
		_setup_mixamo(data, model_cfg, seed_value)
	if skeleton == null:
		skeleton = HumanoidRig.build(data.tint, data.gun_model, seed_value)
		add_child(skeleton)
		_prefix = HumanoidRig.PREFIX
		_gun = skeleton.get_node("GunSocket/Gun")
		_proc = ProceduralAnimator.new(skeleton, _prefix, seed_value)
		if data.heavy:
			scale = Vector3.ONE * 1.06
	_muzzle = _gun.find_child("Muzzle", true, false) if _gun else null
	ragdoll = RagdollBuilder.build(skeleton, 85.0 if data.heavy else 75.0)
	for pb in ragdoll.get_children():
		pb.set_meta("enemy", owner_ref)
	if _proc:
		_align_gun()


func _ready() -> void:
	# Mixamo: Die Animation wirkt erst im Szenenbaum, daher hier ausrichten.
	if uses_mixamo:
		_align_gun()


func _setup_mixamo(data: EnemyData, cfg: CharacterModelData, seed_value: int) -> void:
	_cfg = cfg
	var chars := MixamoLibrary.available_characters(cfg)
	var ps := load(chars[seed_value % chars.size()]) as PackedScene
	if ps == null:
		return
	var inst := ps.instantiate() as Node3D
	var sk := inst.find_child("Skeleton3D", true, false) as Skeleton3D
	if sk == null:
		inst.free()
		return
	add_child(inst)
	skeleton = sk
	uses_mixamo = true
	_prefix = RagdollBuilder.bone_prefix(sk)
	_anim = inst.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if _anim == null:
		_anim = AnimationPlayer.new()
		inst.add_child(_anim)
	for lib_name in _anim.get_animation_library_list():
		_anim.remove_animation_library(lib_name)
	_anim.add_animation_library(&"", MixamoLibrary.library_for(cfg, _prefix))
	# Größe angleichen
	var top := sk.find_bone(_prefix + "HeadTop_End")
	if top >= 0:
		var h := (sk.transform * sk.get_bone_global_rest(top)).origin.y
		if h > 0.5 and absf(h - cfg.target_height) > 0.12:
			inst.scale = Vector3.ONE * (cfg.target_height / h)
	# Waffe (Platzhalter-Gewehr) an die rechte Hand
	var att := BoneAttachment3D.new()
	att.name = "GunSocket"
	att.bone_name = _prefix + "RightHand"
	sk.add_child(att)
	var rig := HumanoidRig.build(data.tint, data.gun_model, seed_value)
	_gun = rig.get_node("GunSocket/Gun")
	_gun.get_parent().remove_child(_gun)
	rig.free()
	att.add_child(_gun)
	_play(&"idle", 0.0)


## Richtet die Waffe einmalig aus: Lauf zeigt in Zielhaltung nach vorn (+Z der Figur).
func _align_gun() -> void:
	if _gun == null:
		return
	if uses_mixamo and _anim.has_animation(&"fire"):
		_anim.play(&"fire")
		_anim.seek(0.1, true)
		_anim.advance(0.0)
	elif _proc:
		_proc.apply_pose(0.0, Vector2.ZERO, true, false, 0.0)
	var hand := skeleton.find_bone(_prefix + "RightHand")
	# Pose von Hand über die Elternkette berechnen (funktioniert auch außerhalb des Szenenbaums)
	var hand_g := Transform3D.IDENTITY
	var bi := hand
	while bi >= 0:
		hand_g = skeleton.get_bone_pose(bi) * hand_g
		bi = skeleton.get_bone_parent(bi)
	# Gewünscht im Skelettraum: Lauf nach +Z, oben = +Y; Skelett kann skaliert sein
	var sk_scale := 1.0
	var n: Node = skeleton
	while n != null and n != self:
		if n is Node3D:
			sk_scale *= (n as Node3D).scale.x
		n = n.get_parent()
	var desired := Basis().scaled(Vector3.ONE / maxf(sk_scale, 0.0001)) if uses_mixamo else Basis()
	var local_basis := hand_g.basis.inverse() * desired
	_gun.transform = Transform3D(local_basis, Vector3.ZERO)
	if uses_mixamo:
		_play(&"idle", 0.0)


## Weltposition der Mündung (für Mündungsfeuer und Leuchtspur).
func muzzle_position() -> Vector3:
	if _muzzle and is_instance_valid(_muzzle):
		return _muzzle.global_position
	return global_position + Vector3(0, 1.45, 0)


## Bewegung/Haltung pro Bild. [param local_velocity]: x = seitwärts (links +), y = vorwärts, in m/s.
func animate(dt: float, local_velocity: Vector2, aiming: bool, crouching: bool, aim_pitch: float, firing: bool) -> void:
	if _dead:
		return
	if _oneshot_left > 0.0:
		_oneshot_left -= dt
		if _proc:
			_proc.update(dt, local_velocity, aiming, crouching, aim_pitch)
		return
	if _proc:
		_proc.update(dt, local_velocity, aiming, crouching, aim_pitch)
		if firing:
			_proc.kick()
		return
	var speed := local_velocity.length()
	var anim := &"idle"
	if speed < 0.25:
		if crouching and _anim.has_animation(&"crouch_idle"):
			anim = &"crouch_idle"
		elif aiming and _anim.has_animation(&"fire"):
			anim = &"fire" if firing or _current == &"fire" else &"idle"
	elif absf(local_velocity.x) > absf(local_velocity.y) * 1.2:
		anim = &"strafe_left" if local_velocity.x > 0.0 else &"strafe_right"
	elif local_velocity.y < -0.2 and _anim.has_animation(&"walk_back"):
		anim = &"walk_back"
	else:
		anim = &"run" if speed > 2.2 else &"walk"
	if not _anim.has_animation(anim):
		anim = &"walk" if speed >= 0.25 and _anim.has_animation(&"walk") else &"idle"
	_play(anim, 0.2)
	if anim in [&"walk", &"run", &"walk_back", &"strafe_left", &"strafe_right"]:
		var natural: float = _cfg.natural_speed.get(String(anim), 3.6 if anim == &"run" else 1.4) if _cfg else 1.4
		_anim.speed_scale = clampf(speed / natural, 0.6, 2.2)
	else:
		_anim.speed_scale = 1.0


## true, solange eine Ganzkörper-Animation (Nachladen, Trefferreaktion) läuft und die
## Beine nicht laufen können.
func is_busy() -> bool:
	return _oneshot_left > 0.0 and _proc == null


## Kurze Trefferreaktion.
func play_hit(from_dir: Vector3) -> void:
	if _dead:
		return
	if _proc:
		_proc.flinch(from_dir)
	elif _anim.has_animation(&"hit"):
		_play(&"hit", 0.08, true)
		_oneshot_left = minf(_anim.get_animation(&"hit").length, 0.6)


## Nachladen abspielen; gibt die Dauer zurück.
func play_reload() -> float:
	if _dead:
		return 0.0
	if _anim and _anim.has_animation(&"reload"):
		_play(&"reload", 0.15, true)
		_oneshot_left = _anim.get_animation(&"reload").length
		return _oneshot_left
	if _proc:
		_proc.reload()
	return 0.0


## Tod: Ragdoll an, Stoß [param impulse] auf die getroffene Zone [param hit_body].
func die(impulse: Vector3, hit_body: PhysicalBone3D) -> void:
	if _dead:
		return
	_dead = true
	if _anim:
		_anim.stop()
	if _proc:
		_proc = null
	# Waffe fällt aus der Hand
	if _gun and is_instance_valid(_gun):
		_drop_gun()
	RagdollBuilder.activate(ragdoll, impulse, hit_body)
	get_tree().create_timer(6.0).timeout.connect(_freeze)


func _drop_gun() -> void:
	var xf := _gun.global_transform
	var body := RigidBody3D.new()
	body.collision_layer = 1 << 4
	body.collision_mask = 1
	body.mass = 3.5
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(0.08, 0.14, 0.75)
	cs.shape = box
	cs.position = Vector3(0, 0, 0.2)
	body.add_child(cs)
	_gun.get_parent().remove_child(_gun)
	_gun.transform = Transform3D.IDENTITY
	body.add_child(_gun)
	_world_root().add_child(body)
	body.global_transform = xf.orthonormalized()
	body.apply_central_impulse(Vector3(randf_range(-0.6, 0.6), 0.8, randf_range(-0.6, 0.6)))
	_gun = null


## Nach einigen Sekunden die Ragdoll einfrieren (spart Rechenzeit, Leiche bleibt liegen).
func _freeze() -> void:
	if not is_instance_valid(ragdoll):
		return
	for pb in ragdoll.get_children():
		if pb is PhysicalBone3D:
			pb.linear_velocity = Vector3.ZERO
			pb.angular_velocity = Vector3.ZERO
	died_settled.emit()


func _play(anim: StringName, blend: float, restart: bool = false) -> void:
	if _anim == null or not _anim.has_animation(anim):
		return
	if _current == anim and not restart:
		return
	_current = anim
	_anim.play(anim, blend)
	if restart:
		_anim.seek(0.0, true)


func _world_root() -> Node:
	var cs := get_tree().current_scene
	return cs if cs else get_tree().root
