extends SceneTree
## Backt Vorder- und Rückseite aller Altbauten (fern.glb, nachbarn.glb) orthografisch: Farbe ohne Licht sowie Höhe, Glas und Wandfläche.
## godot -s tools/fernbacken.gd -- <ordner>; danach macht tools/fernfassaden.py daraus die Texturen der Fernhäuser.
const P := 1536
const DATEN := "shader_type spatial;\nrender_mode unshaded, cull_disabled, shadows_disabled;\nuniform vec2 art;\nvarying float h;\nvoid vertex() { h = (MODEL_MATRIX * vec4(VERTEX, 1.0)).z; }\nvoid fragment() { ALBEDO = vec3(h * 0.02 + 0.5, art); }"

func _init() -> void: _go.call_deferred()

func _haeuser() -> Array:
	var out := []
	for d: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://assets/haus/strasse.json")):
		out.append(["fern", "fern_" + d.name, d.W, StadtFernhaus.HAUS[d.name].hoch])
	for n: String in StadtFernhaus.HAUS:
		if n.begins_with("gegen") or n.begins_with("nachbar"):
			out.append(["nachbarn", n, StadtFernhaus.HAUS[n].W, StadtFernhaus.HAUS[n].hoch])
	return out

func _go() -> void:
	var ziel: String = OS.get_cmdline_user_args()[0]
	var vp := SubViewport.new()
	vp.size = Vector2i(P, P)
	vp.use_hdr_2d = true
	vp.transparent_bg = true
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.debug_draw = Viewport.DEBUG_DRAW_UNSHADED
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	cam.far = 60.0
	vp.add_child(cam)
	var sh := Shader.new()
	sh.code = DATEN
	var quelle := {}
	var daten := {}
	for f: String in ["fern", "nachbarn"]:
		quelle[f] = (load("res://assets/haus/%s.glb" % f) as PackedScene).instantiate()
		vp.add_child(quelle[f])
	for q: Array in _haeuser():
		if FileAccess.file_exists("%s/%s_1_1.raw" % [ziel, String(q[1]).trim_prefix("fern_")]): continue # schon gebacken
		var h: Node3D
		for f: String in quelle:
			for c: Node3D in quelle[f].get_children():
				c.visible = f == q[0] and String(c.name) == q[1]
				c.transform = Transform3D.IDENTITY
				if c.visible: h = c
		for pass_ in 2:
			for m: MeshInstance3D in h.find_children("*", "MeshInstance3D", true, false):
				for i in m.mesh.get_surface_count():
					var n: String = m.mesh.surface_get_material(i).resource_name
					var glas := n in ["glas", "fensterscheibe"]
					if pass_ == 0:
						if glas:
							var leer := StandardMaterial3D.new()
							leer.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
							leer.albedo_color = Color(0, 0, 0, 0)
							m.set_surface_override_material(i, leer)
						else:
							m.set_surface_override_material(i, StadtMaterials.get_mat(n) if StadtMaterials.kennt(n) else null)
							if not StadtMaterials.kennt(n): print("Material fehlt: ", n)
					else:
						var wand := n.begins_with("fassade_") or n.begins_with("putz_") or n.begins_with("ziegel_") or n.begins_with("sandstein")
						var key := "%s%s" % [glas, wand]
						if not daten.has(key):
							var sm := ShaderMaterial.new()
							sm.shader = sh
							sm.set_shader_parameter("art", Vector2(1.0 if glas else 0.0, 1.0 if wand else 0.0))
							daten[key] = sm
						m.set_surface_override_material(i, daten[key])
			for seite in 2:
				# quadratisches Bild: Breite und Höhe werden getrennt gestreckt
				var w: float = q[2]
				var hoch: float = q[3]
				vp.size = Vector2i(roundi(P * w / hoch), P)
				cam.size = hoch
				var z := 20.0 if seite == 0 else -32.0
				cam.look_at_from_position(Vector3(w / 2, hoch / 2, z), Vector3(w / 2, hoch / 2, -6))
				for i in 3: await process_frame
				await RenderingServer.frame_post_draw
				var im := vp.get_texture().get_image()
				im.convert(Image.FORMAT_RGBAH)
				var fa := FileAccess.open("%s/%s_%d_%d.raw" % [ziel, q[1].trim_prefix("fern_"), seite, pass_], FileAccess.WRITE)
				fa.store_32(im.get_width())
				fa.store_32(im.get_height())
				fa.store_buffer(im.get_data())
				fa.close()
		print("gebacken ", q[1])
	OS.kill(OS.get_process_id())
