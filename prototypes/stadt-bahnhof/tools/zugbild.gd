extends SceneTree
## Prüfbilder einzelner Fahrzeuge auf einem Gleisstück: godot -s tools/zugbild.gd -- <ordner> <fahrzeug> <bild,...|alle> [breite]
## Freier Punkt: name:x:y:z:zielx:ziely:zielz:öffnung[:belichtung], Fahrzeugkoordinaten (y vorn, z oben).


func _init() -> void:
	_go.call_deferred()


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var w := int(a[3]) if a.size() > 3 else 1280
	root.size = Vector2i(w, w * 9 / 16)
	var s := (load("res://src/street.gd") as GDScript).new() as Node3D
	var world := Node3D.new()
	root.add_child(world)
	s._light()
	for n: Node in [s.env, s.sun]:
		s.remove_child(n)
		world.add_child(n)
	var e: Environment = s.env.environment
	e.sdfgi_enabled = false
	e.fog_enabled = false
	e.ssil_enabled = false
	s.sun.directional_shadow_max_distance = 80.0
	var schotter := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(200, 200)
	schotter.mesh = pm
	var gm := StandardMaterial3D.new()
	gm.albedo_texture = StadtMaterials.tex("gray_rocks", "diff")
	gm.normal_enabled = true
	gm.normal_texture = StadtMaterials.tex("gray_rocks", "nor")
	gm.uv1_scale = Vector3(90, 90, 1)
	schotter.material_override = gm
	schotter.position.y = -0.2
	world.add_child(schotter)
	for x: float in [-0.7525, 0.7525]:
		var r := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(0.07, 0.17, 200)
		r.mesh = bm
		r.position = Vector3(x, -0.085, 0)
		r.material_override = BahnMaterial.get_mat("zug_lauf")
		world.add_child(r)
	var z := BahnWagen.new()
	BahnWagen.roh = true
	z.setup(a[1])
	world.add_child(z)
	for i in z.strom.size():
		z.buegel(i, 1.34 if i == 0 else 0.12)
	for l: Array in z.d.lampen:
		var o := OmniLight3D.new()
		o.position = BahnWagen.v(l[0], l[1], l[2])
		o.light_energy = l[3]
		o.omni_range = l[4]
		o.light_color = Color(1, 0.9, 0.76)
		z.add_child(o)
	var h: float = z.d.L / 2.0
	var f := h / 9.7
	var out := {
		"vorn": [[-6.5, h + 7.5, 2.0], [0.2, h - 3.0, 1.9], 46], "stirn": [[-1.6, h + 4.2, 1.8], [0.0, h - 1.0, 2.0], 50],
		"seite": [[-15.0 * f, 0.0, 2.2], [0.0, 0.0, 1.9], 70], "schraeg": [[8.0, -h - 4.0, 3.2], [0.0, -h * 0.2, 1.8], 58],
		"dach": [[-6.0, h + 1.0, 7.5], [0.0, h * 0.3, 3.4], 55], "dg": [[-3.6, float(z.d.dg[0]) + 1.6 if z.d.dg.size() else 1.0, 0.75], [-1.0, float(z.d.dg[0]) if z.d.dg.size() else 0.0, 0.62], 52],
		"unten": [[-3.0, h + 1.5, 0.4], [0.3, h - 4.0, 0.9], 65],
	}
	for n: String in (Array(out.keys()) if a[2] == "alle" else Array(a[2].split(","))):
		var c: Array
		e.tonemap_exposure = 1.0
		if n.contains(":"):
			var p := n.split(":")
			c = [[float(p[1]), float(p[2]), float(p[3])], [float(p[4]), float(p[5]), float(p[6])], float(p[7])]
			e.tonemap_exposure = float(p[8]) if p.size() > 8 else 1.0
			n = p[0]
		else:
			c = out[n]
		var cam := Camera3D.new()
		cam.near = 0.03
		cam.fov = c[2]
		world.add_child(cam)
		cam.look_at_from_position(BahnWagen.v(c[0][0], c[0][1], c[0][2]), BahnWagen.v(c[1][0], c[1][1], c[1][2]))
		cam.make_current()
		for i in 3: await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/%s_%s.png" % [a[0], a[1], n])
		cam.queue_free()
		print(n, " Dreiecke ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
	OS.kill(OS.get_process_id())
