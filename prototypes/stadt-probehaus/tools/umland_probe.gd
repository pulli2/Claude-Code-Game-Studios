extends SceneTree
## Prüfbilder und Messwerte am Übergang von Stadt, Straßen und Bergen: godot -s tools/umland_probe.gd -- <ordner|-> <umland|zentrum> [ansicht …]
## Mit "-" statt eines Ordners nur Messung ohne Bild (auch --headless): Fahrbahn gegen Gelände, Kante bei Welt x 2170 bis 2190.

const ANSICHTEN := { ## Welt: Auge x, Höhe über Boden, z; Ziel x, y, z; Blickfeld
	"naht_dorf": [[2060, 2.0, -745], [2790, 90, -745], 65], "naht_sued": [[2120, 2.0, 700], [2900, 160, 300], 65], "naht_oben": [[1900, 160, -900], [2500, 60, -500], 65],
	"kante": [[2120, 30, -300], [2300, 0, -240], 65], "bergstrasse": [[2466.6, 1.8, -1110.2], [2379, 26.5, -987], 68], "flug": [[1300, 420, 900], [2900, 150, -400], 62], "strasse": [[2360, 3.0, -1060], [2700, 90, -800], 65], "autobahn": [[2100, 14.0, 2380], [2900, 60, 2380], 65],
	"dach": [[260, 150, -60], [2790, 260, -745], 50], "stadtrand": [[1250, 60, -300], [2790, 200, -745], 62], "ring": [[2380, 60, -1250], [2520, 40, -1050], 65]}


func _init() -> void: _go.call_deferred()
func _go() -> void:
	var arg := OS.get_cmdline_user_args()
	var t0 := Time.get_ticks_msec()
	if OS.has_environment("OHNE"):
		StadtPlatz.ohne = OS.get_environment("OHNE").split(",")
	var s: Node3D = (load(arg[1] if arg[1].begins_with("/") else "res://src/%s.gd" % arg[1]) as GDScript).new()
	root.add_child(s)
	print("Aufbau ms ", Time.get_ticks_msec() - t0)
	var ski := s.get("ski") as Skigebiet
	if not ski:
		print("FEHLER Skigebiet fehlt")
		OS.kill(OS.get_process_id())
	if arg[0] == "-":
		_messen(s, ski)
		OS.kill(OS.get_process_id())
	var cam := Camera3D.new()
	cam.far = 9000.0
	cam.attributes = (s.get("player") as StadtPlayer).eye.attributes
	root.add_child(cam)
	cam.make_current()
	ski.gelaende.set_camera(cam)
	for n: String in (arg.slice(2) if arg.size() > 2 else ANSICHTEN.keys()):
		var a: Array = ANSICHTEN[n]
		var h := Bergland.hoehe(ski.gelaende, a[0][0], a[0][2])
		cam.fov = a[2]
		cam.look_at_from_position(Vector3(a[0][0], (0.0 if is_nan(h) else h) + a[0][1], a[0][2]), Vector3(a[1][0], a[1][1], a[1][2]))
		if s.has_method("_umkreis"):
			s.call("_umkreis", s.to_local(cam.position))
		cam.attributes = (s.get("player") as StadtPlayer).eye.attributes.duplicate() # Belichtung sofort neu messen statt langsam nachführen
		(cam.attributes as CameraAttributesPractical).auto_exposure_speed = 40.0
		for i in 7: await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(arg[0] + "/%s.jpg" % n, 0.92)
		print(n, "  Boden ", h, "  Zeichenaufrufe ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), "  Dreiecke ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
	OS.kill(OS.get_process_id())


## Vergleicht die Netze des Straßengeländes mit dem Bergland auf einem 6-m-Raster.
func _messen(s: Node3D, ski: Skigebiet) -> void:
	var t := ski.gelaende
	var stoffe := {}
	for m: MeshInstance3D in (s.get("netz") as Node3D).find_children("*", "MeshInstance3D", true, false):
		var g := m.global_transform
		if (g * m.get_aabb()).end.x < 2160.0:
			continue
		for f in m.mesh.get_surface_count():
			var a := m.mesh.surface_get_arrays(f)
			var name_ := String(m.name).get_slice("_", 0)
			for v: Vector3 in a[Mesh.ARRAY_VERTEX]:
				var p := g * v
				if p.x < 2160.0:
					continue
				var h := Bergland.hoehe(t, p.x, p.z)
				var e: Dictionary = stoffe.get_or_add(name_, {"n": 0, "ohne": 0, "drueber": 0, "min": 1e9, "max": -1e9, "wo": Vector3.ZERO})
				e.n += 1
				if is_nan(h):
					e.ohne += 1
					continue
				if h - p.y > 0.02:
					e.drueber += 1
				if h - p.y > e.max:
					e.max = h - p.y
					e.wo = p
				e.min = minf(e.min, h - p.y)
	for n: String in stoffe:
		var e: Dictionary = stoffe[n]
		print("%-16s Ecken %7d  ohne Gelände %6d  unter dem Gelände %6d  Gelände minus Straße %.2f bis %.2f m, höchste Stelle %s" % [n, e.n, e.ohne, e.drueber, e.min, e.max, (e.wo as Vector3).snapped(Vector3.ONE)])
	var luecke := []
	for z in range(-3000, 3200, 50):
		var x := 2150.0
		while x < 2300.0 and is_nan(Bergland.hoehe(t, x, z)):
			x += 2.0
		luecke.append([z, x, snappedf(Bergland.hoehe(t, x, z), 0.01) if x < 2300.0 else NAN])
	print("Beginn des Berglands [z, x, y]: ", luecke)
