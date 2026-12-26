extends SceneTree
## Rendert den Rundgang als Einzelbilder: -- <ordner> <breite> <von-bis,von-bis in Sekunden> <fps>; ohne Bereich nur Zeitplan
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var a := OS.get_cmdline_user_args()
	root.size = Vector2i(int(a[1]), int(a[1]) * 9 / 16)
	var s := (load("res://src/main.tscn") as PackedScene).instantiate()
	root.add_child(s)
	var e: Environment = s.env.environment
	e.sdfgi_enabled = false
	e.ssr_enabled = false
	e.ssil_enabled = false
	root.msaa_3d = Viewport.MSAA_2X
	root.mesh_lod_threshold = 3.0
	s.sun.directional_shadow_max_distance = 30.0
	s.sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	var p: StadtPlayer = s.player
	p.eye.attributes = null
	p.eye.make_current()
	RenderingServer.render_loop_enabled = false
	var fps := int(a[3])
	var ranges: Array[Vector2i] = []
	for q in a[2].split(",", false):
		var t := q.split("-")
		ranges.append(Vector2i(int(float(t[0]) * fps), int(float(t[1]) * fps)))
	var full := root.size
	for i in 60: await physics_frame
	var tour := StadtTour.new(p)
	tour.turn = 5.5
	var sub := 60 / fps
	var n := 0
	var ev := 0.78
	var run := true
	while run and (ranges.is_empty() or n < ranges[-1].y):
		for i in sub:
			run = tour.tick(1.0 / 60.0) and run
			await physics_frame
		var inside := -p.position.z > 0.3 and -p.position.z < 11.9
		ev = lerpf(ev, 1.12 if inside else 0.78, 1.0 - exp(-2.2 / fps))
		for q in ranges:
			if n < q.x or n >= q.y:
				continue
			e.tonemap_exposure = ev
			if n == q.x: # Schatten und Spiegelsonden klein vorwärmen
				root.size = Vector2i(192, 108)
				for i in 10: RenderingServer.force_draw(false)
				root.size = full
				RenderingServer.force_draw(false)
			RenderingServer.force_draw(false, 1.0 / fps)
			root.get_texture().get_image().save_jpg("%s/f_%05d.jpg" % [a[0], n], 0.93)
			break
		if n % fps == 0 and ranges.is_empty(): print("t=", n / fps, "s Schritt ", tour.step, " ", StadtTour.ROUTE[mini(tour.step, StadtTour.ROUTE.size() - 1)])
		n += 1
	print("Bilder ", n, " Schritte ", tour.step, " Fehler ", tour.failed)
	quit()
