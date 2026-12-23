extends SceneTree
## Prüfbilder einzelner Straßenhäuser ohne den Rest der Stadt: godot -s tools/haus.gd -- res://assets/haus/strasse.glb <ordner> <breite> <haus,haus> <ganz,nah,unten,oben,d<x>_<z>>

func _init() -> void: _go.call_deferred()
func _p(a: Array) -> Vector3: return Vector3(a[0], a[2], -a[1])
func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var w := int(a[2])
	root.size = Vector2i(w, w * 9 / 16)
	var we := WorldEnvironment.new()
	var e := Environment.new()
	var sky := Sky.new()
	var pm := PanoramaSkyMaterial.new()
	pm.panorama = load("res://assets/hdri/sky.hdr")
	sky.sky_material = pm
	e.background_mode = Environment.BG_SKY
	e.sky = sky
	e.sky_rotation = Vector3(0, deg_to_rad(-8), 0)
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.tonemap_exposure = 0.8
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = 0.75
	e.ssao_enabled = true
	e.ssao_radius = 0.7
	e.ssao_intensity = 2.2
	e.adjustment_enabled = true
	e.adjustment_contrast = 1.06
	e.adjustment_saturation = 1.04
	we.environment = e
	root.add_child(we)
	var sun := DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.93, 0.82)
	sun.light_energy = 2.6
	sun.light_angular_distance = 0.5
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 40.0
	sun.shadow_bias = 0.03
	sun.shadow_normal_bias = 1.0
	root.add_child(sun)
	var el := deg_to_rad(48)
	sun.look_at_from_position(Vector3(-0.766 * cos(el), sin(el), 0.643 * cos(el)) * 50.0, Vector3.ZERO)
	var g := (load(a[0]) as PackedScene).instantiate() as Node3D
	var tris := 0
	for m: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			tris += (m.mesh as ArrayMesh).surface_get_array_index_len(i) / 3
			var mat := m.mesh.surface_get_material(i)
			if mat and not mat is ShaderMaterial:
				if StadtMaterials.T.has(mat.resource_name): m.mesh.surface_set_material(i, StadtMaterials.get_mat(mat.resource_name))
				else: print("Material fehlt: ", mat.resource_name)
	print("Dreiecke ", tris)
	root.add_child(g)
	var maske := {}
	for d: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://assets/haus/strasse.json")): maske[d.name] = d
	var f := MeshInstance3D.new()
	var pl := PlaneMesh.new()
	pl.size = Vector2(200, 200)
	pl.material = StadtMaterials.get_mat("gehweg")
	f.mesh = pl
	f.position.y = -0.02
	root.add_child(f)
	var c := Camera3D.new()
	c.near = 0.03
	root.add_child(c)
	var alle: Array = g.get_children()
	for hn: String in a[3].split(","):
		for h: Node3D in alle:
			h.transform = Transform3D.IDENTITY
			h.visible = String(h.name) == hn
		var d: Dictionary = maske[hn.trim_prefix("fern_")]
		var W: float = d.W; var T: float = d.top; var F1: float = d.F[1]
		var cams := {"ganz": [[W * 0.32, -(W * 0.5 + T * 0.62), 1.7], [W * 0.5, 0, T * 0.54], 62], "nah": [[W * 0.5 - 2.2, -3.6, F1 + 0.4], [W * 0.5 - 0.6, 0, F1 + 1.3], 62],
			"unten": [[W * 0.24, -3.4, 1.7], [W * 0.62, 0, F1 * 0.95], 74], "oben": [[W * 0.2, -6.0, T - 3.0], [W * 0.5, 0, T - 1.2], 62]}
		for n: String in a[4].split(","):
			if n.begins_with("d"): # Nahaufnahme d<x>_<z>
				var xz := n.substr(1).split("_")
				cams[n] = [[float(xz[0]) + 0.5, -1.5, float(xz[1]) + 0.25], [float(xz[0]), 0, float(xz[1])], 58]
			c.fov = cams[n][2]
			c.look_at_from_position(_p(cams[n][0]), _p(cams[n][1]))
			for i in 4: await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png("%s/%s_%s.png" % [a[1], hn, n])
			print(hn, n)
	OS.kill(OS.get_process_id())
