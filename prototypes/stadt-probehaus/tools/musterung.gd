extends SceneTree
## Zeigt einzelne Modelle aus schule.glb / schulteile.glb vor neutralem Grund, zur Prüfung aus der Nähe.
## godot -s tools/musterung.gd -- <zielbild> <breite> <spalten> <name[@drehung]> ...
func _init() -> void: _go.call_deferred()

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var w := int(a[1])
	var cols := int(a[2])
	var names := a.slice(3)
	var cell := w / cols
	var src := {}
	for f: String in ["schulteile", "muster"]:
		var p := "res://assets/haus/%s.glb" % f
		if ResourceLoader.exists(p):
			for m: MeshInstance3D in (load(p) as PackedScene).instantiate().find_children("*", "MeshInstance3D", true, false):
				src[String(m.name)] = m.mesh
	var sheet := Image.create(w, cell * ceili(float(names.size()) / cols), false, Image.FORMAT_RGB8)
	root.size = Vector2i(cell, cell)
	var world := Node3D.new()
	root.add_child(world)
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.42, 0.41, 0.39)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.8, 0.88, 1.0)
	e.ambient_light_energy = 0.35
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.ssao_enabled = true
	var we := WorldEnvironment.new()
	we.environment = e
	world.add_child(we)
	var key := DirectionalLight3D.new()
	key.rotation_degrees = Vector3(-42, 35, 0)
	key.light_energy = 1.7
	key.light_color = Color(1, 0.95, 0.87)
	key.shadow_enabled = true
	key.directional_shadow_max_distance = 12.0
	world.add_child(key)
	var cam := Camera3D.new()
	cam.fov = 28
	world.add_child(cam)
	for i in names.size():
		var n := names[i].get_slice("@", 0)
		var deg := float(names[i].get_slice("@", 1)) if names[i].contains("@") else 25.0
		if not src.has(n):
			print("fehlt: ", n)
			continue
		var m := MeshInstance3D.new()
		m.mesh = src[n]
		for k in m.mesh.get_surface_count():
			m.set_surface_override_material(k, StadtMaterials.get_mat(m.mesh.surface_get_material(k).resource_name))
		m.rotation_degrees.y = deg
		world.add_child(m)
		var b := m.mesh.get_aabb()
		var c := m.transform * b.get_center()
		var r := b.size.length() / 2.0
		var ground := MeshInstance3D.new()
		var pm := PlaneMesh.new()
		pm.size = Vector2.ONE * r * 30
		var gm := StandardMaterial3D.new()
		gm.albedo_color = Color(0.42, 0.41, 0.39)
		pm.material = gm
		ground.mesh = pm
		ground.position.y = b.position.y - 0.0005
		world.add_child(ground)
		cam.position = c + Vector3(0, 0.42, 1).normalized() * r * 4.3
		cam.look_at(c)
		cam.near = r * 0.05
		for q in 4: await process_frame
		await RenderingServer.frame_post_draw
		var im := root.get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		sheet.blit_rect(im, Rect2i(0, 0, cell, cell), Vector2i(i % cols * cell, i / cols * cell))
		print(n, " ", b.size)
		m.free()
		ground.free()
	sheet.save_png(a[0])
	quit()
