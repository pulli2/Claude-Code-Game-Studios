extends SceneTree
## Schnelle Ansicht einzelner Häuser ohne Einrichtung und ohne GI: -- <bild.png> <glb> <breite> <name,name…>; Fassaden nebeneinander.
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var a := OS.get_cmdline_user_args()
	root.size = Vector2i(int(a[2]), int(a[2]) * 9 / 16)
	var w := WorldEnvironment.new()
	var e := Environment.new()
	var sky := Sky.new()
	var pm := PanoramaSkyMaterial.new()
	pm.panorama = load("res://assets/hdri/sky.hdr")
	sky.sky_material = pm
	e.background_mode = Environment.BG_SKY
	e.sky = sky
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.ssao_enabled = true
	w.environment = e
	root.add_child(w)
	var sun := DirectionalLight3D.new()
	sun.shadow_enabled = true
	sun.light_energy = 2.4
	root.add_child(sun)
	sun.look_at_from_position(Vector3(-0.5, 0.75, 0.643) * 50.0, Vector3.ZERO)
	var g := (load("res://assets/haus/" + a[1]) as PackedScene).instantiate()
	for m: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var mat := m.mesh.surface_get_material(i)
			if mat and not mat is ShaderMaterial:
				if StadtMaterials.T.has(mat.resource_name):
					m.mesh.surface_set_material(i, StadtMaterials.get_mat(mat.resource_name))
				else:
					print("Material fehlt: ", mat.resource_name)
	root.add_child(g)
	var floor_ := MeshInstance3D.new()
	var pl := PlaneMesh.new()
	pl.size = Vector2(400, 400)
	pl.material = StadtMaterials.get_mat("gehweg")
	floor_.mesh = pl
	floor_.position.y = -0.02
	root.add_child(floor_)
	var names := a[3].split(",")
	var x := 0.0
	for h: Node3D in g.get_children():
		h.visible = false
	var top := 0.0
	for n in names:
		var h := g.find_child(n, true, false) as Node3D
		h.visible = true
		var lo := 1e9
		var hi := -1e9
		for m: MeshInstance3D in h.find_children("*_wand", "MeshInstance3D", true, false):
			lo = minf(lo, m.mesh.get_aabb().position.x + m.position.x)
			hi = maxf(hi, m.mesh.get_aabb().end.x + m.position.x)
			top = maxf(top, m.mesh.get_aabb().end.y)
		h.transform = Transform3D(Basis.IDENTITY, Vector3(x - lo, 0, 0))
		x += hi - lo + 0.02
	var c := Camera3D.new()
	c.fov = 40
	root.add_child(c)
	var d := maxf(x / 2.0 / tan(deg_to_rad(20)) / 16.0 * 9.0, top * 0.62 / tan(deg_to_rad(20))) + 3.0
	c.look_at_from_position(Vector3(x / 2.0 - 4.0, 5.0, d), Vector3(x / 2.0, top * 0.52, 0))
	for i in 6: await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(a[0])
	quit()
