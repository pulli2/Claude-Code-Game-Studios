extends SceneTree
## Legt aus den Dateien von tools/terrain3d_daten.py das Terrain3D-Gelände in assets/berge/terrain3d an.
## godot -s tools/terrain3d_backen.gd -- <ordner>   (braucht ein Bild, also nicht headless: die fernen Bäume werden fotografiert)

const P := 1024 ## Kantenlänge eines Baumbilds
var von: String


func _init() -> void: _go.call_deferred()
func _go() -> void:
	von = OS.get_cmdline_user_args()[0]
	var ziel := Bergland.ORDNER
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(ziel + "gebiete"))
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(von + "/terrain3d.json"))
	var assets := Terrain3DAssets.new()
	for i in Bergland.BELAEGE.size():
		var q: Array = Bergland.BELAEGE[i]
		var a := Terrain3DTextureAsset.new()
		a.name = q[0]
		a.id = i
		a.albedo_texture = load(ziel + "%s_farbe_hoehe.png" % q[0])
		a.normal_texture = load(ziel + "%s_normal_rau.png" % q[0])
		a.uv_scale = 1.0 / q[1]
		a.normal_depth = q[2]
		assets.set_texture_asset(i, a)
	for i in Bergland.BAEUME.size():
		var a := Terrain3DMeshAsset.new()
		a.name = Bergland.BAEUME[i]
		a.id = i
		a.scene_file = await _baum(Bergland.BAEUME[i])
		for k in 4:
			a.set_lod_range(k, Bergland.WEITEN[k])
		a.last_lod = 3
		a.last_shadow_lod = 2
		a.shadow_impostor = 2
		assets.set_mesh_asset(i, a)
	ResourceSaver.save(assets, ziel + "belaege.res", ResourceSaver.FLAG_COMPRESS)

	var stoff := Terrain3DMaterial.new()
	stoff.world_background = Terrain3DMaterial.NONE
	stoff.projection_enabled = true
	stoff.macro_variation_enabled = false
	stoff.dual_scaling_enabled = true
	stoff.shader_override = load("res://src/shaders/bergland.gdshader")
	stoff.shader_override_enabled = true
	stoff.set_shader_param("dual_scale_texture", 2)
	stoff.set_shader_param("dual_scale_reduction", 0.18)
	stoff.set_shader_param("dual_scale_near", 40.0)
	stoff.set_shader_param("dual_scale_far", 260.0)
	stoff.set_shader_param("blend_sharpness", 0.6)
	ResourceSaver.save(stoff, ziel + "stoff.res")

	var t := Terrain3D.new()
	t.assets = assets
	t.material = stoff
	root.add_child(t)
	t.change_region_size(Terrain3D.SIZE_512) # erst im Baum wirksam
	t.vertex_spacing = Bergland.RASTER
	var nx := int(d.nx)
	var nz := int(d.nz)
	var bilder: Array[Image] = []
	for q in [["hoehe", Image.FORMAT_RF], ["belag", Image.FORMAT_RF], ["farbe", Image.FORMAT_RGBA8]]:
		bilder.append(Image.create_from_data(nx, nz, false, q[1], FileAccess.get_file_as_bytes(von + "/%s.raw" % q[0])))
	t.data.import_images(bilder, Vector3(d.x0, 0, d.z0))
	print("Gebiete ", t.data.get_region_count(), " Höhen ", t.data.get_height_range())
	var b := FileAccess.get_file_as_bytes(von + "/baeume.raw").to_float32_array()
	var orte: Array = [[], [], [], []]
	for i in range(0, b.size(), 14):
		orte[int(round(b[i + 13] * 4.0))].append(Transform3D(Vector3(b[i], b[i + 4], b[i + 8]), Vector3(b[i + 1], b[i + 5], b[i + 9]), Vector3(b[i + 2], b[i + 6], b[i + 10]), Vector3(b[i + 3], b[i + 7], b[i + 11])))
	for i in 4:
		var o: Array[Transform3D] = []
		o.assign(orte[i])
		t.instancer.add_transforms(i, o, PackedColorArray(), i == 3)
		print(Bergland.BAEUME[i], " ", o.size())
	t.data.save_directory(ziel + "gebiete")
	print("fertig")
	OS.kill(OS.get_process_id())


## Szene mit vier Stufen LOD0 bis LOD3 in der Form, die der Instancer von Terrain3D erwartet.
func _baum(art: String) -> PackedScene:
	var n := Node3D.new()
	n.name = art
	var netze := StadtPflanzen.netze(art)
	var hoch: float = netze[0].get_aabb().size.y * 1.04
	var breit: float = 2.0 * maxf(maxf(-netze[0].get_aabb().position.x, netze[0].get_aabb().end.x), maxf(-netze[0].get_aabb().position.z, netze[0].get_aabb().end.z)) * 1.04
	for i in 3:
		var netz := (netze[i] as ArrayMesh).duplicate() as ArrayMesh
		for k in netz.get_surface_count():
			var s := netz.surface_get_material(k)
			if s is ShaderMaterial and s.shader.resource_path.ends_with("nadeln.gdshader"):
				s = s.duplicate()
				s.shader = load("res://src/shaders/nadeln_schnee.gdshader")
				netz.surface_set_material(k, s)
		_dazu(n, netz, i)
	_dazu(n, await _fern(art, n.get_child(1).mesh, breit, hoch), 3)
	var p := PackedScene.new()
	p.pack(n)
	var pfad := Bergland.ORDNER + art + ".scn"
	ResourceSaver.save(p, pfad, ResourceSaver.FLAG_COMPRESS)
	return load(pfad)


func _dazu(n: Node3D, netz: Mesh, stufe: int) -> void:
	var m := MeshInstance3D.new()
	m.name = "%sLOD%d" % [n.name, stufe]
	m.mesh = netz
	n.add_child(m)
	m.owner = n


func _fern(art: String, netz: Mesh, breit: float, hoch: float) -> Mesh:
	var vp := SubViewport.new()
	vp.size = Vector2i(P / 2, P)
	vp.transparent_bg = true
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.debug_draw = Viewport.DEBUG_DRAW_UNSHADED
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.far = 100.0
	vp.add_child(cam)
	var b := maxf(breit, hoch * 0.5)
	cam.size = b * 2.0
	cam.look_at_from_position(Vector3(0, b, 40), Vector3(0, b, 0))
	var m := MeshInstance3D.new()
	m.mesh = netz
	vp.add_child(m)
	var bild := Image.create_empty(P, P, false, Image.FORMAT_RGBA8)
	for k in 2:
		for s in netz.get_surface_count():
			var stoff := netz.surface_get_material(s)
			if stoff is ShaderMaterial and stoff.shader.resource_path.ends_with("nadeln_schnee.gdshader"):
				stoff.set_shader_parameter("schnee_fest", float(k))
		for i in 4: await process_frame
		await RenderingServer.frame_post_draw
		var im := vp.get_texture().get_image()
		im.convert(Image.FORMAT_RGBA8)
		im.fix_alpha_edges()
		bild.blit_rect(im, Rect2i(0, 0, P / 2, P), Vector2i(P / 2 * k, 0))
	for s in netz.get_surface_count():
		var stoff := netz.surface_get_material(s)
		if stoff is ShaderMaterial and stoff.shader.resource_path.ends_with("nadeln_schnee.gdshader"):
			stoff.set_shader_parameter("schnee_fest", -1.0)
	vp.queue_free()
	bild.save_png(von + "/fern_%s.png" % art)
	bild.generate_mipmaps()
	bild.compress(Image.COMPRESS_BPTC)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i: int in [0, 1, 2, 0, 2, 3]:
		st.set_normal(Vector3.BACK)
		st.set_uv(Vector2([0, 0, 1, 1][i], [1, 0, 0, 1][i]))
		st.add_vertex(Vector3([-0.5, -0.5, 0.5, 0.5][i] * b, [0.0, 2.0, 2.0, 0.0][i] * b, 0))
	var f := ShaderMaterial.new()
	f.shader = load("res://src/shaders/fernnadel.gdshader")
	f.set_shader_parameter("bild", ImageTexture.create_from_image(bild))
	st.set_material(f)
	return st.commit()
