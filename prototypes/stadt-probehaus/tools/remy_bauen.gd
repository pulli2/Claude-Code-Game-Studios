extends SceneTree
## godot --headless -s tools/remy_bauen.gd -- <remy.json von tools/remy.py>: rechnet die Weltdrehungen in Clips für Remys Skelett um
## und speichert sie als assets/menschen/remy/bewegungen.res

const ZIEL := "res://assets/menschen/remy/"


func _init() -> void:
	var clips: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0]))
	var szene := (load(ZIEL + "Remy.fbx") as PackedScene).instantiate()
	var sk := szene.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	var pfad := str(szene.get_path_to(sk))
	var lib := AnimationLibrary.new()
	for name: String in clips:
		lib.add_animation(name, _clip(clips[name], sk, pfad))
		print("%s %.2f s" % [name, clips[name].dauer])
	lib.set_meta("weg", float(clips.gehen.weg))
	ResourceSaver.save(lib, ZIEL + "bewegungen.res", ResourceSaver.FLAG_COMPRESS)
	szene.free()
	quit()


func _clip(c: Dictionary, sk: Skeleton3D, pfad: String) -> Animation:
	var an := Animation.new()
	an.length = c.dauer
	an.loop_mode = Animation.LOOP_LINEAR
	var bein := sk.get_bone_global_rest(0).origin.y
	var spur := []
	for i in sk.get_bone_count():
		spur.append(an.add_track(Animation.TYPE_ROTATION_3D))
		an.track_set_path(spur[i], "%s:%s" % [pfad, sk.get_bone_name(i)])
	var huefte := an.add_track(Animation.TYPE_POSITION_3D)
	an.track_set_path(huefte, "%s:%s" % [pfad, sk.get_bone_name(0)])
	for k in c.bilder.size():
		var t: float = c.dauer * k / (c.bilder.size() - 1)
		var welt: Array[Basis] = []
		for i in sk.get_bone_count():
			var e := sk.get_bone_parent(i)
			var n := sk.get_bone_name(i).trim_prefix("mixamorig").lstrip("0123456789").lstrip("_:")
			var b := (welt[e] if e >= 0 else Basis()) * sk.get_bone_rest(i).basis.orthonormalized()
			if c.bilder[k].D.has(n):
				var q: Array = c.bilder[k].D[n]
				b = Basis(Quaternion(q[0], q[1], q[2], q[3]).normalized()) * sk.get_bone_global_rest(i).basis.orthonormalized()
			welt.append(b)
			an.rotation_track_insert_key(spur[i], t, ((welt[e].inverse() if e >= 0 else Basis()) * b).get_rotation_quaternion())
		var o: Array = c.bilder[k].ort
		an.position_track_insert_key(huefte, t, Vector3(o[0], o[1], o[2]) * bein)
	return an
