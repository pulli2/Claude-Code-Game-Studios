extends SceneTree
## Speicher und Last des Bahnhofs an festen Punkten: godot -s tools/bahnlast.gd -- [punkt …] (Schreibweise wie bahnbild.gd)

func _init() -> void:
	_go.call_deferred()


func _mb(k: int) -> int:
	return int(RenderingServer.get_rendering_info(k) / 1048576)


func _go() -> void:
	root.size = Vector2i(640, 360)
	var s := (load("res://src/bahnhof.tscn") as PackedScene).instantiate() as StadtBahnhof
	root.add_child(s)
	var cam := Camera3D.new()
	cam.far = 6000.0
	s.add_child(cam)
	cam.make_current()
	for i in 3:
		await process_frame
	print("Texturen %d MB, Puffer %d MB" % [_mb(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED), _mb(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED)])
	var alle := {}
	for g in s.find_children("*", "GeometryInstance3D", true, false):
		var stoffe := []
		if g.material_override:
			stoffe.append(g.material_override)
		var netz: Mesh = g.mesh if g is MeshInstance3D else (g.multimesh.mesh if g is MultiMeshInstance3D else null)
		if netz:
			for i in netz.get_surface_count():
				stoffe.append(netz.surface_get_material(i))
		for m: Material in stoffe:
			if m is ShaderMaterial and m.shader:
				for u: Dictionary in m.shader.get_shader_uniform_list():
					var t = m.get_shader_parameter(u.name)
					if t is Texture2D:
						alle[t] = String(g.name)
			elif m is BaseMaterial3D:
				for i in BaseMaterial3D.TEXTURE_MAX:
					if m.get_texture(i):
						alle[m.get_texture(i)] = String(g.name)
	var summe := {}
	for t: Texture2D in alle:
		var k := "%dx%d Format %d" % [t.get_width(), t.get_height(), RenderingServer.texture_get_format(t.get_rid())]
		summe[k] = summe.get(k, 0) + 1
	print(alle.size(), " Texturen ", summe)
	if OS.has_environment("LISTE"):
		for t: Texture2D in alle:
			print("T ", t.get_width(), " ", t.resource_path if t.resource_path != "" else alle[t])
	for p in OS.get_cmdline_user_args():
		var q := Array(p.split(":")).slice(1).map(func(t: String) -> float: return float(t))
		cam.position = s.v(q[0], q[1], q[2])
		cam.look_at(s.v(q[3], q[4], q[5]))
		for i in 12:
			await process_frame
		var w := func(art: int, was: int) -> int: return root.get_render_info(art, was)
		print("%s: sichtbar %d Aufrufe, %.2f Mio. | Schatten %d Aufrufe, %.2f Mio." % [p.get_slice(":", 0), w.call(0, 2), w.call(0, 1) / 1e6, w.call(1, 2), w.call(1, 1) / 1e6])
	quit()
