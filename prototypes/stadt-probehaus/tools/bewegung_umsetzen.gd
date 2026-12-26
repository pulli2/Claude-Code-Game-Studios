extends SceneTree
## Überträgt Bewegungen von Mesh2Motion (static/assets/human/animations/*.glb, CC0) auf das 24-Knochen-Skelett unserer Menschen.
## godot --headless -s tools/bewegung_umsetzen.gd -- <figur.glb> <ziel.res> <bewegung.glb> …   (alles mit res:// im Projekt)
## Ergebnis: AnimationLibrary, je Bewegung ein Eintrag mit dem Dateinamen; Fußpunkt und Hüfthöhe sind auf die Figur umgerechnet.

## Knochen der Figur -> [Knochen der Bewegung, Kind für die Richtung in der Figur, Kind in der Bewegung]
const PAARE := {
	"root": ["pelvis", "", ""],
	"spine05": ["spine_01", "", ""], "spine03": ["spine_02", "", ""], "spine01": ["spine_03", "", ""],
	"neck01": ["neck_01", "", ""], "head": ["head", "", ""],
}
const SEITEN := {
	"clavicle": ["clavicle", "", ""], "upperarm01": ["upperarm", "lowerarm01", "lowerarm"], "lowerarm01": ["lowerarm", "wrist", "hand"],
	"wrist": ["hand", "", ""], "upperleg01": ["thigh", "lowerleg01", "calf"], "lowerleg01": ["calf", "foot", "foot"], "foot": ["foot", "", ""],
}
const TAKT := 30.0


func _init() -> void: _go.call_deferred()
func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var ziel := _skelett(a[0])
	if a.size() < 3:
		for i in ziel.get_bone_count(): print(i, " ", ziel.get_bone_name(i), " < ", ziel.get_bone_parent(i), " ", ziel.get_bone_global_rest(i).origin.snapped(Vector3.ONE * 0.01))
		quit()
		return
	var lib := AnimationLibrary.new()
	for pfad: String in a.slice(2):
		lib.add_animation(pfad.get_file().get_basename(), _uebertrage(ziel, pfad))
	ResourceSaver.save(lib, a[1], ResourceSaver.FLAG_COMPRESS)
	print("geschrieben ", a[1], " ", lib.get_animation_list())
	quit()


func _skelett(pfad: String) -> Skeleton3D:
	var s := (load(pfad) as PackedScene).instantiate()
	root.add_child(s)
	return s.find_children("*", "Skeleton3D", true, false)[0]


func _uebertrage(ziel: Skeleton3D, pfad: String) -> Animation:
	var quelle := _skelett(pfad)
	var spieler: AnimationPlayer = quelle.owner.find_children("*", "AnimationPlayer", true, false)[0]
	var n: String = spieler.get_animation_list()[0]
	if n == "RESET": n = spieler.get_animation_list()[1]
	var paare := {}
	for k: String in PAARE: paare[k] = PAARE[k]
	for k: String in SEITEN:
		for q in [["_L", "_l"], ["_R", "_r"]]:
			var p: Array = SEITEN[k]
			paare[k + q[0]] = [p[0] + q[1], p[1] + q[0] if p[1] else "", p[2] + q[1] if p[2] else ""]
	# feste Drehung je Knochen: gleicht die unterschiedliche Armhaltung (A gegen T) aus
	var fest := {}
	for k: String in paare:
		var i := ziel.find_bone(k)
		var j := quelle.find_bone(paare[k][0])
		if i < 0 or j < 0:
			push_warning("Knochen fehlt: %s / %s" % [k, paare[k][0]])
			continue
		var dreh := Basis()
		if paare[k][1]:
			var dz := (ziel.get_bone_global_rest(ziel.find_bone(paare[k][1])).origin - ziel.get_bone_global_rest(i).origin).normalized()
			var dq := (quelle.get_bone_global_rest(quelle.find_bone(paare[k][2])).origin - quelle.get_bone_global_rest(j).origin).normalized()
			dreh = Basis(Quaternion(dz, dq))
		fest[i] = [j, quelle.get_bone_global_rest(j).basis.orthonormalized().inverse() * dreh * ziel.get_bone_global_rest(i).basis.orthonormalized()]
	var huefte := ziel.find_bone("root")
	var becken := quelle.find_bone("pelvis")
	var mass := ziel.get_bone_global_rest(ziel.find_bone("upperleg01_L")).origin.y / quelle.get_bone_global_rest(quelle.find_bone("thigh_l")).origin.y
	var an := Animation.new()
	var lang := spieler.get_animation(n).length
	an.length = lang
	an.loop_mode = Animation.LOOP_LINEAR
	var weg := str(ziel.owner.get_path_to(ziel)) + ":"
	var spur := {}
	for i: int in fest:
		spur[i] = an.add_track(Animation.TYPE_ROTATION_3D)
		an.track_set_path(spur[i], weg + ziel.get_bone_name(i))
	var ort := an.add_track(Animation.TYPE_POSITION_3D)
	an.track_set_path(ort, weg + "root")
	spieler.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	spieler.play(n)
	for b in int(lang * TAKT) + 1:
		var t := minf(b / TAKT, lang)
		spieler.seek(t, true)
		var welt := {}
		for i in ziel.get_bone_count(): # Eltern stehen vor Kindern
			var p := ziel.get_bone_parent(i)
			var eltern: Basis = welt[p] if p >= 0 else Basis()
			if fest.has(i):
				welt[i] = quelle.get_bone_global_pose(fest[i][0]).basis.orthonormalized() * fest[i][1]
				an.rotation_track_insert_key(spur[i], t, (eltern.inverse() * welt[i]).orthonormalized().get_rotation_quaternion())
			else:
				welt[i] = eltern * ziel.get_bone_rest(i).basis.orthonormalized()
		var d := (quelle.get_bone_global_pose(becken).origin - quelle.get_bone_global_rest(becken).origin) * mass
		an.position_track_insert_key(ort, t, ziel.get_bone_rest(huefte).origin + d)
	quelle.owner.queue_free()
	return an
