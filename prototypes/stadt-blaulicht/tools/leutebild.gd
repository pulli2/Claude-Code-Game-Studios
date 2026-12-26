extends SceneTree
## Prüfbild der Figuren nebeneinander: godot -s tools/leutebild.gd -- <ziel.png> <bewegung> <art> [art …]; zweite Reihe zeigt sie von hinten.


func _init() -> void:
	_go.call_deferred()


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	root.size = Vector2i(1700, 1000)
	var w := WorldEnvironment.new()
	w.environment = Environment.new()
	w.environment.background_mode = Environment.BG_COLOR
	w.environment.background_color = Color(0.45, 0.48, 0.52)
	w.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	w.environment.ambient_light_color = Color(0.75, 0.8, 0.9)
	w.environment.ambient_light_energy = 0.55
	w.environment.tonemap_mode = Environment.TONE_MAPPER_AGX
	root.add_child(w)
	var sonne := DirectionalLight3D.new()
	sonne.rotation_degrees = Vector3(-40, 30, 0)
	sonne.shadow_enabled = true
	sonne.light_energy = 1.6
	root.add_child(sonne)
	var boden := MeshInstance3D.new()
	boden.mesh = PlaneMesh.new()
	boden.mesh.size = Vector2(60, 60)
	root.add_child(boden)
	var l := WacheLeute.new()
	root.add_child(l)
	var n := a.size() - 2
	for i in n:
		l.steht(a[i + 2], a[1], Vector3((i - (n - 1) / 2.0) * 0.95, 0, 0), 10.0)
		l.steht(a[i + 2], a[1], Vector3((i - (n - 1) / 2.0) * 0.95, 2.6, -1.0), 170.0)
	var cam := Camera3D.new()
	root.add_child(cam)
	cam.position = Vector3(0, 2.3, 7.4)
	cam.fov = maxf(37.0, n * 5.2)
	cam.make_current()
	for i in 12:
		await process_frame
	root.get_viewport().get_texture().get_image().save_png(a[0])
	OS.kill(OS.get_process_id())
