extends SceneTree
## Malt die Vorderseite jeder Fernfassade als Textur (nur Grundfarben) nach assets/bilder/fern_<name>.jpg.
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var g := (load("res://assets/haus/fern.glb") as PackedScene).instantiate() as Node3D
	for m: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var mat := m.mesh.surface_get_material(i)
			if mat and not mat is ShaderMaterial and StadtMaterials.kennt(mat.resource_name):
				m.mesh.surface_set_material(i, StadtMaterials.get_mat("fensterglas" if mat.resource_name == "glas" else mat.resource_name))
	root.add_child(g)
	root.size = Vector2i(512, 1024)
	root.debug_draw = Viewport.DEBUG_DRAW_UNSHADED
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	root.add_child(cam)
	for d: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://assets/haus/strasse.json")):
		for h: Node3D in g.get_children():
			h.visible = h.name == "fern_" + d.name
			h.transform = Transform3D.IDENTITY
		root.size = Vector2i(roundi(1024.0 * d.W / d.top), 1024)
		cam.size = d.top
		cam.look_at_from_position(Vector3(d.W / 2.0, d.top / 2.0, 30), Vector3(d.W / 2.0, d.top / 2.0, 0))
		for i in 3: await process_frame
		await RenderingServer.frame_post_draw
		var im := root.get_texture().get_image()
		im.resize(512, 512, Image.INTERPOLATE_LANCZOS)
		im.save_jpg("res://assets/bilder/fern_%s.jpg" % d.name, 0.92)
	quit()
