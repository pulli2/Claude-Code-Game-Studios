extends SceneTree
## Bilder ferner Bäume: je Art zwei Seitenansichten und eine von oben, nebeneinander in assets/textures/fernhaus/baum_N.png.
## godot -s tools/baumbacken.gd; verwendet von src/fernbaum.gd.
const P := 768

func _init() -> void: _go.call_deferred()
func _go() -> void:
	var vp := SubViewport.new()
	vp.size = Vector2i(P, P)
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
	for nr in StadtFernbaum.ARTEN.size():
		var m := MeshInstance3D.new()
		m.mesh = StadtPflanzen.netze(StadtFernbaum.ARTEN[nr][0])[1]
		vp.add_child(m)
		var a := m.mesh.get_aabb()
		var b: float = StadtFernbaum.ARTEN[nr][1]
		print(StadtFernbaum.ARTEN[nr], a)
		var bild := Image.create_empty(P * 3, P, false, Image.FORMAT_RGBA8)
		for k in 3:
			cam.size = b
			var mitte := Vector3(0, b / 2.0, 0)
			if k < 2:
				cam.look_at_from_position(mitte + [Vector3(0, 0, 40), Vector3(40, 0, 0)][k], mitte)
			else:
				cam.look_at_from_position(Vector3(0, 50, 0), Vector3.ZERO, Vector3.FORWARD)
			for i in 4: await process_frame
			await RenderingServer.frame_post_draw
			var im := vp.get_texture().get_image()
			im.convert(Image.FORMAT_RGBA8)
			im.fix_alpha_edges()
			bild.blit_rect(im, Rect2i(0, 0, P, P), Vector2i(P * k, 0))
		bild.save_png("res://assets/textures/fernhaus/baum_%d.png" % nr)
		m.queue_free()
	OS.kill(OS.get_process_id())
