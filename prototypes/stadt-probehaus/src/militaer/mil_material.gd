class_name MilMaterial
extends RefCounted
## Materialien der Militärfahrzeuge und des Stützpunkts. Die Blender-Modelle bringen nur Namen mit.

const GRUEN := Color(0.315, 0.345, 0.205)
const BRAUN := Color(0.285, 0.205, 0.140)
const SCHWARZ := Color(0.105, 0.108, 0.098)

## Name -> Werte für src/shaders/militaer.gdshader
const LACK := {
	"lack": {"grund": GRUEN, "tarn": 1.0, "rauh": 0.66},
	"lack_b": {"grund": Color(0.255, 0.275, 0.165), "rauh": 0.6},
	"dunkel": {"grund": Color(0.020, 0.021, 0.021), "rauh": 0.7, "abrieb": 0.3},
	"russ": {"grund": Color(0.026, 0.023, 0.021), "rauh": 0.9, "abrieb": 0.1, "staub": 0.3},
	"gummi": {"grund": Color(0.026, 0.026, 0.027), "rauh": 0.84, "abrieb": 0.0, "fein": 5.0, "tiefe": 0.5},
	"stahl": {"grund": Color(0.17, 0.16, 0.15), "metall": 0.85, "rauh": 0.44, "abrieb": 0.8, "staub": 0.6},
	"kette": {"grund": Color(0.105, 0.088, 0.074), "metall": 0.75, "rauh": 0.52, "abrieb": 1.4, "blank": Color(0.46, 0.45, 0.43), "staub": 0.8},
	"stoff": {"grund": Color(0.155, 0.150, 0.092), "rauh": 0.95, "abrieb": 0.0, "bump": "rough_linen", "fein": 5.0, "tiefe": 1.6},
	"stoff_b": {"grund": Color(0.215, 0.180, 0.110), "rauh": 0.95, "abrieb": 0.0, "bump": "rough_linen", "fein": 5.0, "tiefe": 1.6},
	"segel": {"grund": Color(0.27, 0.285, 0.18), "rauh": 0.93, "abrieb": 0.35, "blank": Color(0.33, 0.33, 0.24), "bump": "rough_linen", "fein": 3.0, "tiefe": 1.3},
	"t_stoff": {"grund": Color(0.37, 0.39, 0.25), "tarn": 1.0, "rauh": 0.95, "abrieb": 0.0, "staub": 0.6, "bump": "rough_linen", "fein": 6.0, "tiefe": 1.4, "tarngroesse": 3.6},
	"t_gurt": {"grund": Color(0.205, 0.205, 0.125), "rauh": 0.9, "abrieb": 0.0, "bump": "rough_linen", "fein": 9.0},
	"gurt": {"grund": Color(0.060, 0.062, 0.038), "rauh": 0.9, "abrieb": 0.0, "bump": "rough_linen", "fein": 9.0},
	"sitz": {"grund": Color(0.050, 0.054, 0.042), "rauh": 0.82, "abrieb": 0.0, "staub": 0.4, "bump": "fabric_leather_01", "fein": 3.0, "tiefe": 0.9},
	"kanister": {"grund": Color(0.100, 0.112, 0.060), "rauh": 0.5},
	"innen": {"grund": Color(0.36, 0.42, 0.36), "rauh": 0.55, "staub": 0.35, "abrieb": 0.7},
	"innen_dunkel": {"grund": Color(0.060, 0.064, 0.060), "rauh": 0.72, "staub": 0.3, "abrieb": 0.4},
	"boden": {"grund": Color(0.13, 0.13, 0.125), "metall": 0.6, "rauh": 0.55, "bump": "rubber_tiles", "fein": 2.0, "tiefe": 1.2, "staub": 0.8},
	"bank": {"grund": Color(0.24, 0.165, 0.095), "rauh": 0.8, "abrieb": 0.6, "blank": Color(0.36, 0.27, 0.17)},
	"bretter_boden_m": {"grund": Color(0.15, 0.115, 0.075), "rauh": 0.88, "abrieb": 0.3, "bump": "rubber_tiles", "fein": 1.5, "tiefe": 0.6},
	"holz": {"grund": Color(0.36, 0.23, 0.115), "rauh": 0.72, "abrieb": 0.4, "blank": Color(0.45, 0.33, 0.2)},
	"messing": {"grund": Color(0.62, 0.43, 0.16), "metall": 1.0, "rauh": 0.32, "staub": 0.3},
	"schrift": {"grund": Color(0.66, 0.65, 0.58), "rauh": 0.78, "abrieb": 0.0},
	"schrift_dunkel": {"grund": Color(0.03, 0.03, 0.03), "rauh": 0.78, "abrieb": 0.0},
	"rot": {"grund": Color(0.42, 0.035, 0.025), "rauh": 0.45},
	"gelb": {"grund": Color(0.70, 0.42, 0.03), "rauh": 0.5},
}

## Gebäude: Name -> Textur und Werte für src/shaders/militaer_bau.gdshader. ton färbt, kachel in m.
const BAU := {
	"b_beton": {"tex": "scan_beton", "mittel": 0.478, "ton": Color(0.5, 0.49, 0.46), "satt": 0.5, "kachel": 2.4, "moos": 0.5},
	"b_beton_glatt": {"tex": "rough_concrete", "mittel": 0.456, "ton": Color(0.56, 0.55, 0.51), "satt": 0.5, "kachel": 2.4, "moos": 0.4},
	"b_stein": {"tex": "concrete_block_wall", "mittel": 0.05, "ton": Color(0.52, 0.51, 0.48), "satt": 0.6, "kachel": 2.0, "moos": 0.4},
	"b_hallenboden": {"tex": "hangar_concrete_floor", "mittel": 0.03, "ton": Color(0.42, 0.42, 0.41), "satt": 0.5, "kachel": 4.0, "moos": 0.0, "schmutz": 0.7},
	"b_putz": {"tex": "scan_kratzputz", "mittel": 0.064, "ton": Color(0.74, 0.69, 0.55), "satt": 0.2, "kachel": 2.0, "moos": 0.35},
	"b_putz_sockel": {"tex": "scan_kratzputz", "mittel": 0.064, "ton": Color(0.36, 0.36, 0.33), "satt": 0.2, "kachel": 1.6, "moos": 0.6},
	"b_putz_oliv": {"tex": "scan_kratzputz", "mittel": 0.064, "ton": Color(0.42, 0.44, 0.31), "satt": 0.2, "kachel": 2.0, "moos": 0.35},
	"b_wand": {"tex": "scan_putz", "mittel": 0.655, "ton": Color(0.8, 0.79, 0.72), "satt": 0.3, "kachel": 2.2, "schmutz": 0.25},
	"b_wand_gruen": {"tex": "scan_putz", "mittel": 0.655, "ton": Color(0.36, 0.46, 0.35), "satt": 0.2, "kachel": 2.2, "rauh": 0.75, "schmutz": 0.3},
	"b_oelfarbe": {"tex": "scan_putz", "mittel": 0.655, "kachel": 2.2, "ton": Color(0.40, 0.49, 0.38), "satt": 0.1, "rauh": 0.5, "schmutz": 0.4, "abrieb": 0.35, "blank": Color(0.62, 0.60, 0.52)},
	"b_decke": {"tex": "scan_putz", "mittel": 0.655, "ton": Color(0.86, 0.85, 0.81), "satt": 0.3, "kachel": 2.2, "schmutz": 0.15},
	"b_linol": {"tex": "concrete_floor_worn_001", "mittel": 0.093, "ton": Color(0.34, 0.4, 0.32), "satt": 0.2, "kachel": 2.4, "rauh": 0.55, "relief": 0.3, "schmutz": 0.6},
	"b_blech": {"tex": "box_profile_metal_sheet", "mittel": 0.056, "ton": Color(0.34, 0.38, 0.27), "satt": 0.05, "kachel": 2.0, "metall": 0.25, "rost_menge": 0.55, "abrieb": 0.8},
	"b_dach": {"tex": "box_profile_metal_sheet", "mittel": 0.056, "ton": Color(0.44, 0.46, 0.46), "satt": 0.05, "kachel": 2.0, "metall": 0.4, "rost_menge": 0.6, "abrieb": 0.6, "moos": 0.25},
	"b_blech_innen": {"tex": "box_profile_metal_sheet", "mittel": 0.056, "ton": Color(0.66, 0.67, 0.62), "satt": 0.05, "kachel": 2.0, "metall": 0.1, "schmutz": 0.6, "rost_menge": 0.25},
	"b_strich": {"tex": "rough_concrete", "mittel": 0.456, "ton": Color(0.8, 0.55, 0.06), "satt": 0.1, "kachel": 1.7, "abrieb": 0.8, "blank": Color(0.20, 0.19, 0.18)},
	"b_fliesen": {"tex": "interior_tiles", "kachel": 1.6, "schmutz": 0.6},
	"b_tuerblatt": {"tex": "eigen_blech", "mittel": 0.474, "kachel": 1.6, "ton": Color(0.36, 0.42, 0.44), "satt": 0.0, "abrieb": 0.7, "schmutz": 0.4, "relief": 0.4},
	"b_ziegelwand": {"tex": "red_brick_03", "kachel": 2.0, "moos": 0.3},
	"b_schwarz": {"tex": "eigen_blech", "mittel": 0.474, "ton": Color(0.03, 0.03, 0.03), "satt": 0, "kachel": 1.6},
	"b_vorhang": {"tex": "rough_linen", "mittel": 0.393, "ton": Color(0.58, 0.54, 0.4), "satt": 0, "kachel": 0.5, "schmutz": 0.2, "beidseitig": true},
	"b_well": {"tex": "corrugated_iron_03", "kachel": 2.0, "rost_menge": 0.6, "metall": 0.4},
	"b_stahl": {"tex": "eigen_blech", "mittel": 0.474, "ton": Color(0.48, 0.5, 0.51), "satt": 0.2, "kachel": 1.6, "metall": 0.6, "rost_menge": 0.4, "abrieb": 0.8, "schmutz": 0.6},
	"b_stahl_gruen": {"tex": "eigen_blech", "mittel": 0.474, "ton": Color(0.27, 0.32, 0.18), "satt": 0, "kachel": 1.6, "metall": 0.1, "rost_menge": 0.7, "abrieb": 1.0},
	"b_stahl_dunkel": {"tex": "eigen_blech", "mittel": 0.474, "ton": Color(0.1, 0.105, 0.105), "satt": 0, "kachel": 1.6, "metall": 0.2, "rost_menge": 0.4, "abrieb": 0.8},
	"b_stahl_weiss": {"tex": "eigen_blech", "mittel": 0.474, "ton": Color(0.8, 0.8, 0.76), "satt": 0, "kachel": 1.6, "relief": 0.4, "rost_menge": 0.6, "abrieb": 0.9},
	"b_gelb": {"tex": "eigen_blech", "mittel": 0.474, "ton": Color(0.86, 0.56, 0.05), "satt": 0, "kachel": 1.6, "rost_menge": 0.4, "abrieb": 1.2},
	"b_rot": {"tex": "eigen_blech", "mittel": 0.474, "ton": Color(0.55, 0.06, 0.04), "satt": 0, "kachel": 1.6, "rost_menge": 0.3, "abrieb": 1.0},
	"b_blank": {"tex": "eigen_blech", "mittel": 0.474, "ton": Color(0.62, 0.63, 0.64), "satt": 0, "kachel": 1.6, "metall": 0.9, "rauh": 0.8, "abrieb": 0.3, "schmutz": 0.4},
	"b_riffel": {"tex": "metal_plate", "mittel": 0.036, "ton": Color(0.4, 0.4, 0.39), "satt": 0.1, "kachel": 1.2, "metall": 0.7, "rost_menge": 0.3},
	"b_rost": {"tex": "rusty_metal_02", "kachel": 1.5, "metall": 0.2},
	"b_bitumen": {"tex": "bitumen", "mittel": 0.039, "ton": Color(0.2, 0.2, 0.2), "satt": 0.5, "kachel": 2.0, "moos": 0.4},
	"b_ziegeldach": {"tex": "clay_roof_tiles_02", "mittel": 0.144, "ton": Color(0.45, 0.31, 0.25), "satt": 0.3, "kachel": 2.0, "moos": 0.5},
	"b_holz": {"tex": "brown_planks_03", "mittel": 0.136, "ton": Color(0.42, 0.37, 0.3), "satt": 0.8, "kachel": 2.0},
	"b_sand": {"tex": "rough_linen", "mittel": 0.393, "ton": Color(0.5, 0.43, 0.31), "satt": 0.0, "kachel": 0.7, "schmutz": 1.0},
	"b_zelt": {"tex": "rough_linen", "mittel": 0.393, "ton": Color(0.27, 0.3, 0.18), "satt": 0.0, "kachel": 0.9, "schmutz": 1.0},
	"b_plane": {"tex": "rough_linen", "mittel": 0.393, "kachel": 0.9, "ton": Color(0.27, 0.30, 0.18), "satt": 0.0, "schmutz": 1.0, "beidseitig": true},
	"b_plane_s": {"tex": "rough_linen", "mittel": 0.393, "kachel": 0.9, "ton": Color(0.52, 0.46, 0.33), "satt": 0.0},
	"b_wiese": {"tex": "sparse_grass", "kachel": 3.0, "ton": Color(0.72, 0.86, 0.62), "schmutz": 0.4},
	"b_rundholz": {"tex": "brown_planks_03", "mittel": 0.136, "kachel": 1.2, "ton": Color(0.44, 0.34, 0.24), "satt": 0.6, "moos": 0.4},
	"b_seil": {"tex": "rough_linen", "mittel": 0.393, "kachel": 0.3, "ton": Color(0.50, 0.42, 0.28), "satt": 0.0},
	"b_gurt": {"tex": "rough_linen", "mittel": 0.393, "kachel": 0.3, "ton": Color(0.20, 0.21, 0.13), "satt": 0.0},
	"b_matratze": {"tex": "rough_linen", "mittel": 0.393, "kachel": 0.5, "ton": Color(0.62, 0.62, 0.58), "satt": 0.0, "schmutz": 0.4},
	"b_laken": {"tex": "rough_linen", "mittel": 0.393, "kachel": 0.5, "ton": Color(0.80, 0.80, 0.76), "satt": 0.0, "schmutz": 0.2},
	"b_decke_oliv": {"tex": "rough_linen", "mittel": 0.393, "kachel": 0.35, "ton": Color(0.27, 0.29, 0.18), "satt": 0.0, "schmutz": 0.4},
	"b_stoff_grau": {"tex": "rough_linen", "mittel": 0.393, "kachel": 0.3, "ton": Color(0.15, 0.16, 0.18), "satt": 0.0, "schmutz": 0.4},
	"b_kork": {"tex": "farm_soil", "kachel": 0.6, "ton": Color(0.55, 0.40, 0.25), "mittel": 0.25, "satt": 0.1, "relief": 0.4, "schmutz": 0.3},
	"b_papier": {"tex": "eigen_blech", "mittel": 0.474, "kachel": 1.0, "ton": Color(0.82, 0.80, 0.74), "satt": 0.0, "schmutz": 0.3},
	"b_porzellan": {"tex": "eigen_blech", "mittel": 0.474, "kachel": 1.6, "ton": Color(0.85, 0.85, 0.83), "satt": 0.0, "rauh": 0.25, "relief": 0.1, "schmutz": 0.2},
	"b_plastik": {"tex": "eigen_blech", "mittel": 0.474, "kachel": 1.0, "ton": Color(0.30, 0.42, 0.46), "satt": 0.0, "schmutz": 0.3},
	"b_hell": {"tex": "eigen_blech", "mittel": 0.474, "kachel": 1.6, "ton": Color(0.68, 0.64, 0.54), "satt": 0.0, "rauh": 0.8, "relief": 0.2, "abrieb": 0.3, "schmutz": 0.15},
	"b_blau": {"tex": "eigen_blech", "mittel": 0.474, "kachel": 1.6, "ton": Color(0.08, 0.17, 0.32), "satt": 0.0, "abrieb": 1.0},
	"b_orange": {"tex": "eigen_blech", "mittel": 0.474, "kachel": 1.0, "ton": Color(0.85, 0.22, 0.03), "satt": 0.0, "abrieb": 0.6},
	"b_oel": {"tex": "eigen_blech", "mittel": 0.474, "kachel": 1.0, "ton": Color(0.02, 0.016, 0.012), "satt": 0.0, "rauh": 0.12, "relief": 0.05},
	"b_waffe": {"tex": "eigen_blech", "mittel": 0.474, "kachel": 0.4, "ton": Color(0.19, 0.17, 0.12), "satt": 0.0, "abrieb": 0.8},
	"b_gummi": {"tex": "rubber_tiles", "mittel": 0.015, "ton": Color(0.09, 0.09, 0.09), "satt": 0.2, "kachel": 1.5},
	"b_erde": {"tex": "grass_path_2", "kachel": 3.0},
}

const LICHT := {"licht_flut": Color(1.0, 0.95, 0.84), "licht_rot_an": Color(1.0, 0.05, 0.03), "licht_weiss": Color(1.0, 0.94, 0.82), "licht_rot": Color(0.85, 0.03, 0.02), "licht_orange": Color(1.0, 0.36, 0.03), "display_bild": Color(0.16, 0.55, 0.30), "innenlicht": Color(1.0, 0.95, 0.82)}

static var _cache := {} ## Name -> Material oder Shader
static var _fleck: Texture3D


static func _rauschen() -> Texture3D:
	if _fleck == null:
		var n := FastNoiseLite.new()
		n.seed = 5
		n.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		n.frequency = 0.075
		n.fractal_octaves = 2
		n.fractal_gain = 0.28
		var bilder := n.get_seamless_image_3d(64, 64, 64, false, 0.15, false)
		var t := ImageTexture3D.new()
		t.create(Image.FORMAT_L8, 64, 64, 64, false, bilder)
		_fleck = t
	return _fleck


## Material zu einem Namen; ao ist der Pfad der gebackenen Verschattung des Fahrzeugs.
static func hole(n: String, ao := "") -> Material:
	var key := n + ao
	if _cache.has(key):
		return _cache[key]
	var m: Material
	if LACK.has(n):
		m = _lack(LACK[n], ao)
	elif BAU.has(n):
		m = _bau(BAU[n], ao)
	elif LICHT.has(n):
		m = _licht(LICHT[n], n in ["display_bild", "innenlicht", "licht_rot_an"])
	elif n == "optik" or n == "spiegel":
		var s := StandardMaterial3D.new()
		s.albedo_color = Color(0.045, 0.035, 0.060) if n == "optik" else Color(0.55, 0.58, 0.6)
		s.metallic = 0.85
		s.roughness = 0.06
		m = s
	elif n == "glas_matt": # Lichtplatten aus Kunststoff
		var k := StandardMaterial3D.new()
		k.albedo_color = Color(0.66, 0.70, 0.66)
		k.roughness = 0.45
		k.cull_mode = BaseMaterial3D.CULL_DISABLED
		k.backlight_enabled = true
		k.backlight = Color(0.75, 0.80, 0.74)
		k.normal_enabled = true
		k.normal_texture = StadtMaterials.tex("eigen_blech", "nor")
		m = k
	elif n == "glas":
		var g := StandardMaterial3D.new()
		g.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		g.albedo_color = Color(0.10, 0.15, 0.13, 0.22)
		g.roughness = 0.04
		g.metallic_specular = 0.8
		g.cull_mode = BaseMaterial3D.CULL_DISABLED
		m = g
	elif StadtMaterials.T.has(n):
		m = StadtMaterials.get_mat(n)
	else:
		push_warning("Militärmaterial fehlt: " + n)
		m = StandardMaterial3D.new()
	m.resource_name = n
	_cache[key] = m
	return m


static func _lack(c: Dictionary, ao: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://src/shaders/militaer.gdshader")
	for k: String in ["grund", "tarn", "metall", "rauh", "abrieb", "staub", "fein", "tiefe", "blank", "tarngroesse"]:
		if c.has(k):
			m.set_shader_parameter(k, c[k])
	m.set_shader_parameter("fleck_a", BRAUN)
	m.set_shader_parameter("fleck_b", SCHWARZ)
	m.set_shader_parameter("t_nor", StadtMaterials.tex(c.get("bump", "rough_concrete"), "nor"))
	m.set_shader_parameter("t_grob", load("res://assets/militaer/abnutzung.png"))
	m.set_shader_parameter("t_fleck", _rauschen())
	if ao != "":
		m.set_shader_parameter("t_ao", load(ao))
	return m


## Derselbe Gebäudeshader für dünne Flächen wie Vorhänge und Planen.
static func _beidseitig() -> Shader:
	if not _cache.has("beidseitig"):
		var s := Shader.new()
		s.code = (load("res://src/shaders/militaer_bau.gdshader") as Shader).code.replace("cull_back", "cull_disabled").replace("vec3 a = abs(n);", "vec3 a = abs(n);\n\tvec3 seite_n = FRONT_FACING ? n : -n;").replace("normalize(n + (tu", "normalize(seite_n + (tu")
		_cache["beidseitig"] = s
	return _cache["beidseitig"]


static func _bau(c: Dictionary, ao: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://src/shaders/militaer_bau.gdshader")
	for k: String in ["diff", "nor", "arm"]:
		m.set_shader_parameter("t_" + k, StadtMaterials.tex(c.tex, k) if ResourceLoader.exists("res://assets/textures/%s/%s.jpg" % [c.tex, k]) else StadtMaterials.tex("eigen_blech", k))
	m.set_shader_parameter("t_spur", load("res://assets/militaer/abnutzung.png"))
	for k: String in c:
		if k == "beidseitig":
			m.shader = _beidseitig()
		elif k != "tex":
			m.set_shader_parameter(k, c[k])
	if ao != "":
		m.set_shader_parameter("t_ao", load(ao))
	return m


static func _licht(f: Color, an: bool) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.75, 0.76, 0.76) if f.b > 0.7 else f * 0.55
	m.roughness = 0.08
	m.metallic = 0.5 if f.b > 0.7 else 0.0
	m.emission_enabled = true
	m.emission = f
	m.emission_energy_multiplier = 1.4 if an else 0.0
	return m


## Ersetzt alle Materialnamen unterhalb von root.
static func anlegen(root: Node, ao := "") -> void:
	for m: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var alt := m.mesh.surface_get_material(i)
			if alt:
				m.set_surface_override_material(i, hole(alt.resource_name, ao))
