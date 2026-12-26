extends SceneTree
## Prüfbild der Fernhäuser ohne den Rest der Stadt: godot -s tools/fernschau.gd -- <datei.png> <breite> [abend]
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var w := int(a[1])
	root.size = Vector2i(w, w * 9 / 16)
	root.msaa_3d = Viewport.MSAA_4X
	var we := WorldEnvironment.new()
	var e := Environment.new()
	var sky := Sky.new()
	var pm := PanoramaSkyMaterial.new()
	pm.panorama = load("res://assets/hdri/%s.hdr" % ("abend" if a.size() > 2 else "sky"))
	sky.sky_material = pm
	e.background_mode = Environment.BG_SKY
	e.sky = sky
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.tonemap_exposure = 0.8
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = 0.75 if a.size() < 3 else 0.35
	we.environment = e
	root.add_child(we)
	if a.size() < 3:
		var sun := DirectionalLight3D.new()
		sun.light_color = Color(1.0, 0.93, 0.82)
		sun.light_energy = 2.6
		sun.shadow_enabled = true
		sun.directional_shadow_max_distance = 300.0
		root.add_child(sun)
		var el := deg_to_rad(48)
		sun.look_at_from_position(Vector3(-0.766 * cos(el), sin(el), 0.643 * cos(el)) * 50.0, Vector3.ZERO)
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	StadtFernhaus.abend(a.size() > 2)
	var k := 0
	for stufe: int in [0, -1, 1, 0]:
		var x := -75.0
		for n: String in StadtFernhaus.HAUS:
			if stufe and not StadtFernhaus.HAUS[n].has("s"):
				continue
			var t := Transform3D(Basis.IDENTITY, Vector3(x, 0, 20 - k * 38)) if k < 3 else Transform3D(Basis(Vector3.UP, PI), Vector3(x + StadtFernhaus.HAUS[n].W, 0, 40))
			root.add_child(StadtFernhaus.stapel(n, stufe, true, [t], rng, true))
			x += StadtFernhaus.HAUS[n].W
			if x > 75.0:
				x = -75.0
				k += 0
		k += 1
	for i in 24:
		root.add_child(StadtFernbaum.stapel(i % 3, [Transform3D(Basis(Vector3.UP, i * 0.7), Vector3(i * 6.3 - 75.0, 0, 28 - (i % 2) * 30))], rng))
	var f := MeshInstance3D.new()
	var pl := PlaneMesh.new()
	pl.size = Vector2(900, 900)
	pl.material = StadtMaterials.get_mat("gehweg")
	f.mesh = pl
	root.add_child(f)
	var c := Camera3D.new()
	c.fov = 50
	c.far = 2000.0
	root.add_child(c)
	c.look_at_from_position(Vector3(-20, 42, 95), Vector3(-12, 4, 0))
	for i in 6: await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(a[0])
	OS.kill(OS.get_process_id())
