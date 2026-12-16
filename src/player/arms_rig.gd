class_name ArmsRig
extends RefCounted
## FPS-Arme aus dem Fach res://assets/models/viewmodels/<id>/: ein Paket mit Händen, Waffe und
## Animationen (Idle, Walk, Fire/Shot/Shoot, Reload). Die Kamera des Pakets ist der Knochen
## „Head_Cam“ (blickt entlang +z, oben +y). Er wird jedes Bild auf die Spielkamera gelegt,
## damit die Hände so im Bild stehen, wie der Künstler sie angelegt hat.

## Je Waffe, abgestimmt per Screenshot bei FOV 78: Neigung (pitch, rad, + = nach oben), Drehung um
## die Blickachse (roll) und um die Hochachse (yaw, - = nach rechts), Verschiebung im Kamerabild
## (x rechts, y oben, z nach hinten) und Mündung im Kamerabild (für Mündungsfeuer und Leuchtspur).
const FIT := {
	&"pistol": {"pitch": 0.05, "roll": 0.0, "yaw": -0.08, "offset": Vector3(0.08, -0.06, 0.03), "muzzle": Vector3(0.14, -0.14, -0.4)},
	&"mg": {"pitch": -0.05, "roll": 0.0, "yaw": -0.15, "offset": Vector3(0.12, -0.1, 0.06), "muzzle": Vector3(0.25, -0.15, -0.7)},
	# Schuss-, Lauf- und Nachlade-Animation der Flinte sind nach der Skelett-Reparatur verzerrt
	# (Ärmel füllen das Bild): nur Idle, Rückstoß und Nachladen kommen aus der Prozedur.
	&"shotgun": {"pitch": -0.15, "roll": 0.0, "yaw": -0.3, "offset": Vector3(0.1, -0.04, 0.0), "muzzle": Vector3(0.23, -0.13, -0.55), "anims": ["idle"]},
}
const BLEND := 0.12

var root: Node3D
var _model: Node3D
var _skel: Skeleton3D
var _cam_bone := -1
var _player: AnimationPlayer
var _anims: Dictionary = {}
var _anchor: Transform3D
var _last_kick := 0.0
var _was_reloading := false


## Baut die Arme für eine Waffe oder gibt null zurück, wenn das Fach leer ist.
## [param origin] ist der Ort der Spielkamera im Raum des Waffenknotens.
static func create(id: StringName, origin: Vector3) -> ArmsRig:
	var list := ModelSlots.files("viewmodels/" + String(id))
	if list.is_empty():
		return null
	var ps := load(list[0]) as PackedScene
	if ps == null:
		return null
	var rig := ArmsRig.new()
	if not rig._setup(id, ps.instantiate() as Node3D, origin):
		return null
	return rig


func _setup(id: StringName, model: Node3D, origin: Vector3) -> bool:
	_model = model
	var skels := model.find_children("*", "Skeleton3D", true, false)
	_player = model.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if skels.is_empty() or _player == null:
		return false
	_skel = skels[0]
	for i in _skel.get_bone_count():
		var n := _skel.get_bone_name(i)
		if n.begins_with("Head_Cam") and not "end" in n:
			_cam_bone = i
	if _cam_bone < 0:
		return false
	for a in _player.get_animation_list():
		var low := a.to_lower()
		if "reload" in low and not _anims.has("reload"):
			_anims["reload"] = a
		elif "idle" in low:
			_anims["idle"] = a
		elif "walk" in low:
			_anims["walk"] = a
		elif ("fire" in low or "shot" in low or "shoot" in low) and not "oneshot" in low:
			_anims["fire"] = a
	if fit_has_anims(id):
		for k in _anims.keys():
			if not k in FIT[id]["anims"]:
				_anims.erase(k)
	for k in ["idle", "walk"]:
		if _anims.has(k):
			_player.get_animation(_anims[k]).loop_mode = Animation.LOOP_LINEAR
	var fit: Dictionary = FIT.get(id, {"pitch": 0.0, "roll": 0.0, "yaw": 0.0, "offset": Vector3.ZERO, "muzzle": Vector3(0.1, -0.1, -0.6)})
	_anchor = Transform3D(Basis(Vector3.UP, fit["yaw"]) * Basis(Vector3.BACK, fit["roll"]) * Basis(Vector3.RIGHT, fit["pitch"]) * Basis(Vector3.UP, PI), origin + fit["offset"])
	root = Node3D.new()
	root.name = String(id)
	root.add_child(model)
	for mi in model.find_children("*", "MeshInstance3D", true, false):
		(mi as MeshInstance3D).extra_cull_margin = 2.0
	var m := Marker3D.new()
	m.name = "Muzzle"
	m.position = origin + fit["muzzle"]
	root.add_child(m)
	return true


static func fit_has_anims(id: StringName) -> bool:
	return FIT.has(id) and FIT[id].has("anims")


## True, wenn die Animationen des Pakets das Nachladen zeigen (sonst übernimmt die Prozedur).
func has_reload() -> bool:
	return _anims.has("reload")


func play_idle() -> void:
	_play("idle")


## Wählt die Animation nach Bewegung, Rückstoß und Nachladen und legt den Kameraknochen auf die Spielkamera.
func update(move_k: float, kick: float, reloading: bool) -> void:
	if reloading and not _was_reloading:
		_play("reload", true)
	elif kick > _last_kick + 0.05:
		_play("fire", true)
	elif not _busy():
		_play("walk" if move_k > 0.3 and _anims.has("walk") else "idle")
	_was_reloading = reloading
	_last_kick = kick
	_align()


func _busy() -> bool:
	if not _player.is_playing():
		return false
	var cur := _player.current_animation
	return cur == _anims.get("fire", "") or cur == _anims.get("reload", "")


func _play(key: String, restart := false) -> void:
	if not _anims.has(key):
		return
	var a: String = _anims[key]
	if _player.current_animation == a and not restart and _player.is_playing():
		return
	_player.play(a, BLEND)
	if restart:
		_player.seek(0.0, true)


## Legt den Kameraknochen jedes Bild auf die Spielkamera. Einige Animationen verschieben das ganze
## Rig (Wurzel an anderer Stelle); so bleibt es trotzdem im Bild.
func _align() -> void:
	if not _model.is_inside_tree():
		return
	var cam := _model.global_transform.affine_inverse() * _skel.global_transform * _skel.get_bone_global_pose(_cam_bone)
	_model.transform = _anchor * cam.affine_inverse()
