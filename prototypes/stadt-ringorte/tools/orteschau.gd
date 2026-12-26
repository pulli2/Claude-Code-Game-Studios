extends SceneTree
## Prüfbilder der Orte an der Ringstraße: godot -s tools/orteschau.gd -- <ordner> <ort|alle> <breite> name:x:h:z:zielx:zielh:zielz:blickfeld …
## Alle Orte in Weltmetern, h und zielh über dem Boden an dieser Stelle. Zeit in Stunden mit ZEIT=21.

func _init() -> void:
	_go.call_deferred()


func _boden(s: StadtUmland, x: float, z: float) -> float:
	for n: String in RingBoden.info():
		var h := RingBoden.hoehe(n, x, z)
		if not is_nan(h):
			return h
	return s.boden(x, z)


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var t0 := Time.get_ticks_msec()
	RingOrte.nur = "" if a[1] == "alle" else a[1]
	if OS.has_environment("OHNE"):
		StadtPlatz.ohne = OS.get_environment("OHNE").split(",")
	var breite := int(a[2])
	root.size = Vector2i(breite, breite * 9 / 16)
	var s: StadtUmland = StadtUmland.new() if OS.has_environment("GANZ") else (load("res://tools/orteszene.gd") as GDScript).new()
	root.add_child(s)
	print("Aufbau ms ", Time.get_ticks_msec() - t0)
	var cam := Camera3D.new()
	cam.far = 9000.0
	cam.near = 0.08
	root.add_child(cam)
	cam.make_current()
	if s.ski:
		s.ski.gelaende.set_camera(cam)
	for v: String in a.slice(3):
		var f := v.split(":")
		var p := Vector3(float(f[1]), 0, float(f[3]))
		p.y = _boden(s, p.x, p.z) + float(f[2])
		var q := Vector3(float(f[4]), 0, float(f[6]))
		q.y = _boden(s, q.x, q.z) + float(f[5])
		cam.fov = float(f[7])
		cam.look_at_from_position(p, q)
		(s.player as Node3D).global_position = p + Vector3(0, 30, 0)
		if s.has_method("_umkreis"):
			s.call("_umkreis", s.to_local(cam.position))
		cam.attributes = s.player.eye.attributes.duplicate()
		(cam.attributes as CameraAttributesPractical).auto_exposure_speed = 40.0
		for i in 5: await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(a[0] + "/%s.jpg" % f[0], 0.92)
		print(f[0], "  Aufrufe ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), "  Dreiecke ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), "  s ", (Time.get_ticks_msec() - t0) / 1000)
	OS.kill(OS.get_process_id())
