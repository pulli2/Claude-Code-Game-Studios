extends SceneTree
## Prüfbilder einzelner Häuser ohne den Rest der Stadt: godot -s tools/turm.gd -- <ordner> <breite> <bild,bild> [abend]
## Eine Kamera ist [Haus, Standort, Ziel, Öffnung, Datei] in Blender-Metern relativ zum Turm.
const BILDER := {
	"wohn_nah": ["wohnturm", [2.0, -7.0, 14.6], [6.5, 0, 15.6], 58], "wohn_dicht": ["wohnturm", [7.2, -3.4, 13.9], [6.2, 0, 13.9], 58],
	"wohn_fuss": ["wohnturm", [-9.5, -13.0, 1.7], [-1, 0, 6.5], 70], "wohn_seite": ["wohnturm", [23.0, -8.0, 12.5], [13.0, 7, 14.0], 60],
	"kontor_nah": ["kontor", [-3.0, -7.5, 13.0], [2.0, 0, 14.6], 60], "kontor_dicht": ["kontor", [3.6, -2.6, 12.6], [2.4, 0, 12.4], 60],
	"kontor_fuss": ["kontor", [-9.0, -9.0, 1.7], [1.5, 0, 4.2], 70],
	"deco_nah": ["deco", [-5.0, -8.0, 21.0], [2.0, 0, 22.4], 60], "deco_dicht": ["deco", [3.4, -3.2, 20.4], [2.6, 0, 20.0], 60],
	"deco_fuss": ["deco", [-10.0, -12.0, 1.7], [0, 0, 6.0], 72],
	"glas_nah": ["glas", [4.0, -9.0, 20.0], [0, 3, 21.5], 62], "glas_dicht": ["glas", [1.6, -4.0, 20.2], [0, 1, 20.4], 60],
	"glas_fuss": ["glas", [-12.0, -14.0, 1.7], [0, 0, 7.0], 72],
	"klinker_strasse": ["klinker", [1.0, -8.5, 1.4], [5.6, 0, 2.8], 66, "wohnhaus"], "klinker_dach": ["klinker", [-4.0, -6.0, 6.4], [4.5, 3.0, 5.4], 56, "wohnhaus"],
	"klinker_garten": ["klinker", [13.5, 16.5, 1.5], [5.0, 8.5, 2.6], 62, "wohnhaus"], "klinker_dicht": ["klinker", [1.2, -2.0, 1.6], [3.2, 0, 1.6], 60, "wohnhaus"],
	"flach_strasse": ["flachdach", [3.0, -9.0, 1.4], [7.5, 0, 2.8], 66, "wohnhaus"], "flach_dicht": ["flachdach", [8.4, -3.6, 1.5], [6.0, 0, 2.2], 64, "wohnhaus"], "flach_garten": ["flachdach", [-3.0, 19.5, 1.7], [7.0, 9.5, 2.0], 66, "wohnhaus"],
	"kita_gruppe": ["kindergarten", [1.0, 1.0, 1.5], [6.0, 5.5, 0.6], 74, "schule"], "kita_fische": ["kindergarten", [15.4, 9.8, 1.5], [21.0, 5.0, 0.7], 74, "schule"], "kita_dicht": ["kindergarten", [2.6, 2.6, 1.0], [4.4, 4.2, 0.45], 60, "schule"],
	"kita_vorn": ["kindergarten", [2.0, -10.0, 1.6], [11.0, 0, 2.4], 66, "schule"], "schule_vorn": ["schule", [2.0, -13.0, 1.6], [14.0, 0, 5.0], 72, "schule"], "schule_klasse": ["schule", [1.0, 1.0, 1.6], [7.0, 6.5, 0.7], 74, "schule"],
	"schule_portal": ["schule", [9.6, -6.2, 1.6], [13.6, 0, 2.7], 62, "schule"], "kita_portal": ["kindergarten", [8.6, -5.6, 1.6], [12.4, 0, 2.2], 64, "schule"],
	"wohn_eingang": ["wohnturm", [-6.0, -5.5, 1.7], [-.5, 0, 2.3], 66], "kontor_eingang": ["kontor", [-4.5, -5.0, 1.7], [1.5, 0, 2.6], 66], "deco_eingang": ["deco", [-5.0, -6.5, 1.7], [0.5, 0, 3.2], 66], "glas_eingang": ["glas", [-4.0, -9.5, 1.7], [2.0, 0, 2.6], 66],
	"platz": ["spielplatz", [3.0, 3.0, 1.7], [14.0, 13.0, 1.2], 70, "schule"], "platz_turm": ["spielplatz", [19.0, 9.0, 1.6], [13.0, 16.0, 1.6], 66, "schule"], "platz_b": ["spielplatz", [24.0, 23.0, 1.6], [13.0, 11.0, 1.0], 66, "schule"],
}

func _init() -> void: _go.call_deferred()
func _p(a: Array) -> Vector3: return Vector3(a[0], a[2], -a[1])
func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var w := int(a[1])
	var nacht := a.size() > 3 and a[3] == "abend"
	root.size = Vector2i(w, w * 9 / 16)
	var we := WorldEnvironment.new()
	var e := Environment.new()
	var sky := Sky.new()
	var pm := PanoramaSkyMaterial.new()
	pm.panorama = load("res://assets/hdri/sky.hdr")
	pm.energy_multiplier = 0.06 if nacht else 1.0
	sky.sky_material = pm
	e.background_mode = Environment.BG_SKY
	e.sky = sky
	e.sky_rotation = Vector3(0, deg_to_rad(-8), 0)
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.tonemap_exposure = 1.5 if nacht else 0.8
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = 0.75
	e.ssao_enabled = true
	e.ssao_radius = 0.7
	e.ssao_intensity = 2.2
	we.environment = e
	root.add_child(we)
	if not nacht:
		var sun := DirectionalLight3D.new()
		sun.light_color = Color(1.0, 0.93, 0.82)
		sun.light_energy = 2.6
		sun.shadow_enabled = true
		sun.directional_shadow_max_distance = 60.0
		sun.shadow_bias = 0.03
		root.add_child(sun)
		var el := deg_to_rad(42)
		sun.look_at_from_position(Vector3(-0.6 * cos(el), sin(el), 0.8 * cos(el)) * 50.0, Vector3.ZERO)
	StadtMaterials.abend(nacht)
	var glb: String = BILDER[a[2].split(",")[0]][4] if BILDER[a[2].split(",")[0]].size() > 4 else "hochhaus" # alle Bilder eines Laufs aus derselben Datei
	var g := (load("res://assets/haus/%s.glb" % glb) as PackedScene).instantiate() as Node3D
	for m: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var mat := m.mesh.surface_get_material(i)
			if mat and not mat is ShaderMaterial:
				if StadtMaterials.kennt(mat.resource_name): m.mesh.surface_set_material(i, StadtMaterials.get_mat(mat.resource_name))
				else: print("Material fehlt: ", mat.resource_name)
	root.add_child(g)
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
	for n: String in a[2].split(","):
		for h: Node3D in g.get_children():
			h.visible = String(h.name) == BILDER[n][0]
			h.transform = Transform3D.IDENTITY
		c.fov = BILDER[n][3]
		c.look_at_from_position(_p(BILDER[n][1]), _p(BILDER[n][2]))
		for i in 4: await process_frame
		root.get_texture().get_image().save_png(a[0] + "/" + n + ("_abend" if nacht else "") + ".png")
		print("bild ", n)
	quit()
