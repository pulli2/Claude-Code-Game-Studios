extends SceneTree
## Zeichenlast auf den oberen Etagen im ganzen Spiel: godot -s tools/last_oben.gd -- [haus_k …]
## Je Ansicht: sichtbare Dreiecke und Aufrufe, dazu Schatten je Bild (Durchschnitt aus vier ruhigen Bildern), dann die schwersten Teile.
const VIEWS := {
	"kino_1": [-27.0, 5, 7.0, -24, 11, 6], "buch_2": [-8.0, 1.2, 9.2, -4, 5, 8.6], "hotel_2": [-21, -25, 9.6, -17, -21, 9],
	"brasserie_3": [8, -21, 12.6, 13, -27, 12], "apotheke_4": [26, -20, 14, 31, -24, 13.6], "strasse": [-4.5, -12.2, 1.7, 14, 0, 5.6],
}


func _init() -> void:
	_go.call_deferred()


func _go() -> void:
	root.size = Vector2i(960, 540)
	root.mesh_lod_threshold = 0.5 # entspricht 1920 x 1080
	var s := (load("res://src/main.tscn") as PackedScene).instantiate()
	root.add_child(s)
	Engine.max_physics_steps_per_frame = 90 # lose Teile kommen trotz langsamer Bilder zur Ruhe
	var e: Environment = s.env.environment
	e.sdfgi_enabled = false
	e.ssr_enabled = false
	e.ssil_enabled = false
	e.ssao_enabled = false
	var cam := Camera3D.new()
	s.add_child(cam)
	cam.fov = 75
	var names := OS.get_cmdline_user_args()
	for n: String in names if not names.is_empty() else PackedStringArray(VIEWS.keys()):
		var q: Array = VIEWS[n]
		cam.look_at_from_position(Vector3(q[0], q[2], -q[1]), Vector3(q[3], q[5], -q[4]))
		cam.make_current()
		var until := Time.get_ticks_msec() + 60000
		while Time.get_ticks_msec() < until:
			s.upper.tick(cam)
			OS.delay_msec(4)
			if n == "strasse" or (not s.upper.active.is_empty() and s.upper.active.state == 2):
				break
		for i in 6:
			await process_frame
		var out := []
		for kind: int in [Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_TYPE_SHADOW]:
			var tri := 0
			var calls := 0
			for i in 4:
				await RenderingServer.frame_post_draw
				tri += root.get_render_info(kind, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME)
				calls += root.get_render_info(kind, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)
			out.append("%d k / %d" % [tri / 4000, calls / 4])
		var sun := 0
		for l: DirectionalLight3D in root.find_children("*", "DirectionalLight3D", true, false):
			l.set_meta("war", l.shadow_enabled)
			l.shadow_enabled = false
		for i in 2:
			await RenderingServer.frame_post_draw
			sun = root.get_render_info(Viewport.RENDER_INFO_TYPE_SHADOW, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME)
		for l: DirectionalLight3D in root.find_children("*", "DirectionalLight3D", true, false):
			l.shadow_enabled = l.get_meta("war")
		out[1] += " (davon Lampen %d k)" % (sun / 1000)
		var wach := root.find_children("*", "RigidBody3D", true, false).filter(func(b: RigidBody3D) -> bool: return not b.sleeping and not b.freeze)
		print(wach.size(), " wache Körper: ", wach.slice(0, 5).map(func(b: Node) -> String: return String(b.name)))
		print(n, " | Bild ", out[0], " | Schatten ", out[1], " | aktiv ", s.upper.active.get("d", {}).get("name", "-"))
		if not s.upper.active.is_empty():
			var sums := {}
			for m: Node in (s.upper.active.node as Node).find_children("*", "GeometryInstance3D", true, false):
				if not (m as GeometryInstance3D).is_visible_in_tree():
					continue
				var mesh: Mesh = m.mesh if m is MeshInstance3D else (m.multimesh.mesh if m is MultiMeshInstance3D and m.multimesh else null)
				if mesh == null:
					continue
				var t := 0
				for k in mesh.get_surface_count():
					if mesh is ArrayMesh:
						t += maxi((mesh as ArrayMesh).surface_get_array_index_len(k), 0) / 3
				var key := mesh.resource_path.get_file() if mesh.resource_path else String(m.name)
				var parent: Node = m.get_parent()
				key = "%s<%s" % [key.left(40), String(parent.name).left(24)]
				sums[key] = sums.get(key, 0) + t * (m.multimesh.instance_count if m is MultiMeshInstance3D else 1)
			var keys := sums.keys()
			keys.sort_custom(func(a: String, b: String) -> bool: return sums[a] > sums[b])
			var total := 0
			for k: String in keys: total += sums[k]
			print("   Etage gesamt ", total / 1000, " k, Teile ", keys.size(), ": ", ", ".join(keys.slice(0, 10).map(func(k: String) -> String: return "%s %d k" % [k, sums[k] / 1000])))
	OS.kill(OS.get_process_id())
