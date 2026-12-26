extends SceneTree
## Wo stecken die Dreiecke eines Kamerabilds? -- <kamera aus shots.gd: laden_x als x,y,z,bx,by,bz>
func _init() -> void: _go.call_deferred()
func _go() -> void:
	root.size = Vector2i(320, 180)
	var s := (load("res://src/%s.tscn" % (OS.get_environment("ORT") if OS.get_environment("ORT") else "main")) as PackedScene).instantiate()
	root.add_child(s)
	var e: Environment = s.env.environment
	e.sdfgi_enabled = false; e.ssr_enabled = false; e.ssil_enabled = false; e.ssao_enabled = false
	var q := OS.get_cmdline_user_args()[0].split_floats(",")
	var cam := Camera3D.new()
	s.add_child(cam)
	cam.fov = 80
	cam.look_at_from_position(Vector3(q[0], q[2], -q[1]), Vector3(q[3], q[5], -q[4]))
	cam.make_current()
	for i in 4: await process_frame
	print("alles ", await _count())
	s.sun.shadow_enabled = false
	print("ohne Sonnenschatten ", await _count())
	var on := []
	for l in s.lamps:
		if l.shadow_enabled: on.append(l)
		l.shadow_enabled = false
	print("ohne Lampenschatten (", on.size(), ") ", await _count())
	for f in s.row.flats:
		if f.shop.visible or f.flat.visible:
			var a: int = await _count()
			var was := [f.shop.visible, f.flat.visible]
			f.node.visible = false
			var b: int = await _count()
			print("  Haus ", f.name, " Laden ", was[0], " Wohnung ", was[1], ": ", a - b)
	print("Rest ", await _count())
	OS.kill(OS.get_process_id())
func _count() -> int:
	for i in 2: await process_frame
	await RenderingServer.frame_post_draw
	return RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)
