extends SceneTree
## Bogen aller Möbelmodelle mit Maßen (Breite × Tiefe × Höhe), Front nach vorn: -- <ordner> <name,name…|alle>
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var names: Array = []
	if a[1] == "alle":
		for n in DirAccess.get_directories_at("res://assets/models"): names.append(n)
	else: names = Array(a[1].split(","))
	var cell := 230
	var cols := 8
	root.size = Vector2i(cell, cell)
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.5, 0.5, 0.5)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color.WHITE
	e.ambient_light_energy = 0.6
	var we := WorldEnvironment.new()
	we.environment = e
	root.add_child(we)
	var key := DirectionalLight3D.new()
	key.rotation_degrees = Vector3(-42, 35, 0)
	key.light_energy = 1.3
	root.add_child(key)
	var cam := Camera3D.new()
	cam.fov = 28
	root.add_child(cam)
	var lab := Label.new()
	lab.add_theme_font_size_override("font_size", 13)
	lab.add_theme_color_override("font_color", Color.BLACK)
	root.add_child(lab)
	var per := cols * 6
	var out := []
	for page in ceili(names.size() / float(per)):
		var sheet := Image.create(cell * cols, cell * 6, false, Image.FORMAT_RGB8)
		for i in mini(per, names.size() - page * per):
			var n: String = names[page * per + i]
			var path := "res://assets/models/%s/%s.gltf" % [n, n]
			if not ResourceLoader.exists(path): continue
			var m := (load(path) as PackedScene).instantiate() as Node3D
			root.add_child(m)
			var b := StadtOrt.bounds(m)
			var c := b.get_center()
			var r := b.size.length() / 2.0
			cam.position = c + Vector3(0.45, 0.42, 1).normalized() * r * 4.4
			cam.look_at(c)
			cam.near = r * 0.05
			cam.far = r * 40
			lab.text = "%s\n%.2f x %.2f x %.2f" % [n, b.size.x, b.size.z, b.size.y]
			var parts := m.find_children("*", "MeshInstance3D", true, false).size()
			out.append("%s: %.2f x %.2f x %.2f, %d Teile" % [n, b.size.x, b.size.z, b.size.y, parts])
			for q in 2: await process_frame
			await RenderingServer.frame_post_draw
			var im := root.get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			sheet.blit_rect(im, Rect2i(0, 0, cell, cell), Vector2i(i % cols * cell, i / cols * cell))
			m.free()
		sheet.save_png("%s/katalog_%d.png" % [a[0], page + 1])
	var f := FileAccess.open(a[0] + "/katalog.txt", FileAccess.WRITE)
	f.store_string("\n".join(out))
	f.close()
	OS.kill(OS.get_process_id())
