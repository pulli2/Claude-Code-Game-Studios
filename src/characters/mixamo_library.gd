class_name MixamoLibrary
extends RefCounted
## Lädt Chris' Mixamo-Dateien (FBX) zur Laufzeit und baut daraus eine [AnimationLibrary].
## - passt die Knochennamen an (Animation "mixamorig_…" → Figur "mixamorig1_…"),
## - entfernt die Vorwärtsbewegung der Hüfte ("In Place"), damit die KI die Figur bewegt,
## - stellt Schleifen ein (Gehen, Laufen, Zielen …).
## Fehlen die Dateien, liefert [method is_available] false und das Spiel nutzt die Platzhalter-Figur.

static var _cache: Dictionary = {}


## Sind mindestens eine Figur und die Animationen "idle" und "death" vorhanden?
static func is_available(cfg: CharacterModelData) -> bool:
	if cfg == null:
		return false
	return not available_characters(cfg).is_empty() and _exists(cfg, cfg.animation_files.get("idle", ""))


## Pfade der vorhandenen Figuren-Dateien.
static func available_characters(cfg: CharacterModelData) -> PackedStringArray:
	var out := PackedStringArray()
	for f in cfg.character_files:
		if _exists(cfg, f):
			out.append(cfg.folder.path_join(f))
	return out


static func _exists(cfg: CharacterModelData, file: String) -> bool:
	return file != "" and ResourceLoader.exists(cfg.folder.path_join(file))


## Baut (einmal je Knochen-Präfix) die Animationsbibliothek für eine Figur mit [param target_prefix].
static func library_for(cfg: CharacterModelData, target_prefix: String) -> AnimationLibrary:
	var key := cfg.resource_path + "|" + target_prefix
	if _cache.has(key):
		return _cache[key]
	var lib := AnimationLibrary.new()
	for anim_name in cfg.animation_files:
		var file: String = cfg.animation_files[anim_name]
		if not _exists(cfg, file):
			continue
		var anim := _extract(cfg.folder.path_join(file))
		if anim == null:
			continue
		anim = retarget(anim, target_prefix, cfg.strip_root_motion)
		anim.loop_mode = Animation.LOOP_LINEAR if anim_name in cfg.looping else Animation.LOOP_NONE
		lib.add_animation(StringName(anim_name), anim)
	_cache[key] = lib
	return lib


## Holt die (längste) Animation aus einer Mixamo-FBX-Datei.
static func _extract(path: String) -> Animation:
	var ps := load(path) as PackedScene
	if ps == null:
		return null
	var inst := ps.instantiate()
	var ap := inst.find_child("AnimationPlayer", true, false) as AnimationPlayer
	var best: Animation = null
	if ap:
		for n in ap.get_animation_list():
			var a := ap.get_animation(n)
			if best == null or a.length > best.length:
				best = a
	inst.free()
	return best.duplicate(true) if best else null


## Schreibt die Spurpfade auf das Knochen-Präfix der Zielfigur um und entfernt optional die Hüft-Wanderung.
static func retarget(src: Animation, target_prefix: String, strip_root: bool) -> Animation:
	var anim := src.duplicate(true) as Animation
	for t in anim.get_track_count():
		var path := String(anim.track_get_path(t))
		var colon := path.find(":")
		if colon < 0:
			continue
		var node_part := path.substr(0, colon)
		var bone := path.substr(colon + 1)
		var hips_at := bone.find("Hips")
		var us := bone.find("_")
		if us >= 0 and bone.begins_with("mixamorig"):
			bone = target_prefix + bone.substr(us + 1)
		anim.track_set_path(t, NodePath(node_part + ":" + bone))
		if strip_root and anim.track_get_type(t) == Animation.TYPE_POSITION_3D and bone.ends_with("Hips") and hips_at >= 0:
			var n := anim.track_get_key_count(t)
			if n > 0:
				var first: Vector3 = anim.track_get_key_value(t, 0)
				for k in n:
					var v: Vector3 = anim.track_get_key_value(t, k)
					anim.track_set_key_value(t, k, Vector3(first.x, v.y, first.z))
	return anim
