class_name Viewmodel
extends Node3D
## Die Waffe in der Hand (Ich-Perspektive): zuerst FPS-Arme mit Animationen (ArmsRig, Fach
## viewmodels/<id>/), sonst das Waffenmodell (Fach weapons/<id>/), sonst Grundformen.
## Dazu Schwanken beim Laufen, Rückschlag, Zielhaltung und Nachladebewegung.

var _models: Dictionary = {}
var _current: Node3D
var _muzzle: Node3D
var _t: float = 0.0
var _swap: float = 0.0
var _arms: ArmsRig
var _rigs: Dictionary = {}
const HIP := Vector3(0.16, -0.17, -0.46)
const ADS := Vector3(0.0, -0.118, -0.3)


func show_weapon(w: WeaponData) -> void:
	if _current:
		_current.visible = false
	if not _models.has(w.id):
		_models[w.id] = _build(w.id)
		add_child(_models[w.id])
	_current = _models[w.id]
	_current.visible = true
	_arms = _rigs.get(w.id)
	if _arms:
		_arms.play_idle()
	_muzzle = _current.get_node("Muzzle")
	_swap = 1.0


func muzzle_position() -> Vector3:
	return _muzzle.global_position if _muzzle else global_position


func animate(dt: float, move_k: float, aim_k: float, kick: float, reloading: bool, grounded: bool) -> void:
	_t += dt * (1.0 + move_k * 6.0)
	_swap = maxf(_swap - dt * 3.0, 0.0)
	var sway := Vector3(sin(_t * 0.9) * 0.006 * (1.0 + move_k * 1.5), absf(sin(_t * 0.9)) * 0.008 * move_k, 0) * (1.0 - aim_k * 0.85)
	var p := HIP.lerp(ADS, aim_k) + sway
	p.z += kick * 0.06
	p.y += kick * 0.012
	var rot := Vector3(kick * 0.12, 0, 0)
	if _arms:
		# Hände (und, wo vorhanden, Nachladen) kommen aus den Animationen des Arm-Pakets
		_arms.update(move_k, kick, reloading)
		if _arms.has_reload():
			rot.x *= 0.4
			reloading = false
	if reloading:
		p.y -= 0.08
		rot += Vector3(-0.35, 0.3, 0.5)
	if not grounded:
		p.y += 0.02
	p.y -= _swap * 0.25
	position = position.lerp(p, clampf(dt * 18.0, 0.0, 1.0))
	rotation = rotation.lerp(rot, clampf(dt * 12.0, 0.0, 1.0))


## Lage echter Waffenmodelle (Fach res://assets/models/weapons/<id>/): hinteres Ende (z) und
## Oberkante (y) in der Hand, passend zu den Platzhaltern. Lauf zeigt nach -z.
const MODEL_FIT := {
	&"pistol": Vector2(0.06, 0.05),
	&"mg": Vector2(0.3, 0.07),
	&"shotgun": Vector2(0.32, 0.04),
	&"rocket": Vector2(0.3, 0.1),
}


func _build(id: StringName) -> Node3D:
	var rig := ArmsRig.create(id, -HIP)
	if rig:
		_rigs[id] = rig
		_no_shadow(rig.root)
		return rig.root
	var real := _build_model(id)
	if real:
		return real
	var root := Node3D.new()
	root.name = String(id)
	var dark := _mat(Color(0.08, 0.085, 0.09), 0.6, 0.4)
	var grey := _mat(Color(0.22, 0.23, 0.24), 0.5, 0.5)
	var wood := _mat(Color(0.35, 0.22, 0.12), 0.0, 0.6)
	var olive := _mat(Color(0.25, 0.3, 0.2), 0.1, 0.7)
	var muzzle_z := -0.3
	match id:
		&"pistol":
			_box(root, Vector3(0.035, 0.05, 0.2), Vector3(0, 0.02, -0.06), dark)
			_box(root, Vector3(0.03, 0.1, 0.05), Vector3(0, -0.045, 0.01), grey, Vector3(0.25, 0, 0))
			_box(root, Vector3(0.006, 0.012, 0.01), Vector3(0, 0.051, -0.15), dark)
			muzzle_z = -0.17
		&"mg":
			_box(root, Vector3(0.05, 0.08, 0.5), Vector3(0, 0, -0.15), dark)
			_box(root, Vector3(0.02, 0.02, 0.25), Vector3(0, 0.02, -0.52), dark)
			_box(root, Vector3(0.04, 0.14, 0.06), Vector3(0, -0.1, -0.12), grey, Vector3(0.2, 0, 0))
			_box(root, Vector3(0.045, 0.09, 0.22), Vector3(0, -0.02, 0.16), grey)
			_box(root, Vector3(0.03, 0.035, 0.16), Vector3(0, 0.065, -0.1), dark)
			muzzle_z = -0.66
		&"shotgun":
			_box(root, Vector3(0.045, 0.06, 0.62), Vector3(0, 0.01, -0.2), dark)
			_box(root, Vector3(0.05, 0.05, 0.22), Vector3(0, -0.04, -0.3), wood)
			_box(root, Vector3(0.05, 0.1, 0.24), Vector3(0, -0.03, 0.18), wood)
			muzzle_z = -0.52
		&"rocket":
			var tube := CylinderMesh.new()
			tube.top_radius = 0.055
			tube.bottom_radius = 0.055
			tube.height = 0.95
			var mi := MeshInstance3D.new()
			mi.mesh = tube
			mi.material_override = olive
			mi.rotation.x = PI * 0.5
			mi.position = Vector3(0.02, 0.04, -0.2)
			root.add_child(mi)
			_box(root, Vector3(0.04, 0.12, 0.05), Vector3(0.02, -0.06, -0.05), dark, Vector3(0.2, 0, 0))
			muzzle_z = -0.68
	var m := Marker3D.new()
	m.name = "Muzzle"
	m.position = Vector3(0, 0.02, muzzle_z)
	root.add_child(m)
	for c in root.get_children():
		if c is GeometryInstance3D:
			c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return root


## Echtes Waffenmodell aus dem Fach, falls vorhanden; Mündung an das vordere Ende gesetzt.
func _build_model(id: StringName) -> Node3D:
	var list := ModelSlots.files("weapons/" + String(id))
	if list.is_empty() or not MODEL_FIT.has(id):
		return null
	var ps := load(list[0]) as PackedScene
	if ps == null:
		return null
	var model := ps.instantiate() as Node3D
	var root := Node3D.new()
	root.name = String(id)
	root.add_child(model)
	var box := ModelSlots._bounds(model, Transform3D.IDENTITY)
	var fit: Vector2 = MODEL_FIT[id]
	model.position = Vector3(-box.get_center().x, fit.y - box.end.y, fit.x - box.end.z)
	# leicht nach innen gedreht, damit die Seite der Waffe sichtbar ist
	var turn := Node3D.new()
	turn.rotation.y = 0.1
	root.add_child(turn)
	model.reparent(turn, false)
	var m := Marker3D.new()
	m.name = "Muzzle"
	m.position = Vector3(0, fit.y - box.size.y * 0.3, fit.x - box.size.z)
	root.add_child(m)
	_no_shadow(model)
	return root


func _no_shadow(n: Node) -> void:
	if n is GeometryInstance3D:
		(n as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for c in n.get_children():
		_no_shadow(c)


func _box(parent: Node3D, size: Vector3, pos: Vector3, mat: Material, rot: Vector3 = Vector3.ZERO) -> void:
	var mi := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = size
	mi.mesh = b
	mi.material_override = mat
	mi.position = pos
	mi.rotation = rot
	parent.add_child(mi)


func _mat(c: Color, metallic: float, rough: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.metallic = metallic
	m.roughness = rough
	return m
