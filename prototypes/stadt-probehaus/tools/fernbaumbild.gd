extends SceneTree
## Malt die Bildtafeln der fernen Bäume aus den echten Modellen: godot -s tools/fernbaumbild.gd
## Danach tools/fernbaumrand.py, das die Blattfarbe über den Rand zieht. Maße stehen in src/strassen_wald.gd.

func _init() -> void:
	_go.call_deferred()


func _go() -> void:
	for art: String in ["linde_strasse_a", "linde_strasse_b", "ahorn_strasse_a", "ahorn_strasse_b", "buche_park_a", "hasel", "hartriegel", "pinie_a", "pinie_b", "fichte_a", "fichte_b", "kiefer_a", "kiefer_b"] if OS.get_cmdline_user_args().is_empty() else OS.get_cmdline_user_args():
		var netz := StadtPflanzen.netze(art)[1] as Mesh
		var a := netz.get_aabb()
		var w := maxf(-a.position.x, a.end.x) * 2.0
		var h := a.end.y
		var g := maxf(w, h)
		var v := SubViewport.new()
		v.size = Vector2i(1024, 1024)
		v.transparent_bg = true
		v.own_world_3d = true
		v.msaa_3d = Viewport.MSAA_8X
		v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		var e := WorldEnvironment.new()
		e.environment = Environment.new()
		e.environment.background_mode = Environment.BG_COLOR
		e.environment.background_color = Color(0, 0, 0, 0)
		e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		e.environment.ambient_light_color = Color.WHITE
		e.environment.ambient_light_energy = 0.62
		v.add_child(e)
		var l := DirectionalLight3D.new()
		l.rotation_degrees = Vector3(-62, 20, 0)
		l.light_energy = 0.75
		l.shadow_enabled = true
		l.directional_shadow_max_distance = 80.0
		v.add_child(l)
		var m := MeshInstance3D.new()
		m.mesh = netz
		v.add_child(m)
		var c := Camera3D.new()
		c.projection = Camera3D.PROJECTION_ORTHOGONAL
		c.size = g
		v.add_child(c)
		root.add_child(v)
		c.look_at_from_position(Vector3(0, g * 0.5, 40), Vector3(0, g * 0.5, 0))
		c.current = true
		for i in 6: await process_frame
		await RenderingServer.frame_post_draw
		v.get_texture().get_image().save_png("res://assets/bilder/fernbaum/%s.png" % art)
		print("\"%s\": %.2f," % [art, g])
		v.queue_free()
	quit()
