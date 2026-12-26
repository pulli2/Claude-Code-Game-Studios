class_name StadtViertelMaterial
extends RefCounted
## Materialien der Straßenmöbel aus assets/haus/viertel.glb. Schreibweise wie StadtMaterials.T; was hier fehlt, kommt von dort.
## Die Werte der Kleinteile stammen aus prototypes/stadt-blaulicht und stadt-gewerbe, damit beide gleich aussehen.

const T := {
	"corten": {"tex": "scan_beton", "tile": 1.3, "tint": Color(0.52, 0.21, 0.10), "rough_mul": 1.0},
	"lack_ampel": {"color": Color(0.030, 0.050, 0.044), "metal": 0.35, "rough": 0.42},
	"lack_kiosk": {"color": Color(0.018, 0.17, 0.155), "rough": 0.36, "bump": "eigen_lack", "tile": 1.2, "bumpy": 0.3},
	"alu_anthrazit": {"color": Color(0.060, 0.064, 0.070), "metal": 0.55, "rough": 0.42, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.05},
	"alu_hell": {"color": Color(0.62, 0.63, 0.64), "metal": 0.9, "rough": 0.38},
	"bank_holz": {"tex": "oak_veneer_01", "tile": 1.2, "tint": Color(0.60, 0.46, 0.33), "rough_mul": 0.62, "coat": 0.35},
	"blatt_dunkel": {"color": Color(0.248, 0.424, 0.172), "rough": 0.5},
	"blatt_hell": {"color": Color(0.601, 0.708, 0.396), "rough": 0.42, "bump": "painted_plaster_wall", "tile": 0.1, "bumpy": 0.5},
	"blatt_salat": {"color": Color(0.485, 0.665, 0.26), "rough": 0.42, "bump": "painted_plaster_wall", "tile": 0.1, "bumpy": 0.6},
	"brot_krume": {"color": Color(0.876, 0.767, 0.61), "rough": 0.8, "bump": "concrete_floor_worn_001", "tile": 0.12, "bumpy": 0.7},
	"brot_kruste": {"color": Color(0.68, 0.467, 0.26), "rough": 0.72, "bump": "concrete_floor_worn_001", "tile": 0.18, "bumpy": 0.8},
	"folie_rot": {"color": Color(0.58, 0.03, 0.02), "rough": 0.4},
	"gestell_schwarz": {"color": Color(0.028, 0.029, 0.031), "metal": 0.25, "rough": 0.46},
	"handlauf_gelb": {"color": Color(0.78, 0.50, 0.02), "rough": 0.42},
	"kaese_blau": {"color": Color(0.854, 0.865, 0.809), "rough": 0.45, "bump": "concrete_floor_worn_001", "tile": 0.05, "bumpy": 0.9},
	"kaese_gelb": {"color": Color(0.926, 0.798, 0.473), "rough": 0.42},
	"kaese_hell": {"color": Color(0.936, 0.886, 0.735), "rough": 0.42},
	"kaese_orange": {"color": Color(0.916, 0.65, 0.293), "rough": 0.42},
	"kaese_rinde": {"color": Color(0.735, 0.584, 0.349), "rough": 0.6, "bump": "concrete_floor_worn_001", "tile": 0.15, "bumpy": 0.5},
	"kaese_weiss": {"color": Color(0.926, 0.916, 0.886), "rough": 0.6, "bump": "concrete_floor_worn_001", "tile": 0.12, "bumpy": 0.4},
	"kiste": {"tex": "wood_planks_grey", "tile": 1.1, "tint": Color(1.25, 1.02, 0.74)},
	"kiste_gruen": {"color": Color(0.206, 0.437, 0.283), "rough": 0.5, "bump": "painted_plaster_wall", "tile": 0.5, "bumpy": 0.2},
	"kiste_schwarz": {"color": Color(0.16, 0.164, 0.172), "rough": 0.5, "bump": "painted_plaster_wall", "tile": 0.5, "bumpy": 0.2},
	"lack_weiss_matt": {"color": Color(0.80, 0.80, 0.785), "rough": 0.5},
	"leder_braun": {"color": Color(0.16, 0.070, 0.030), "rough": 0.45, "bump": "fabric_leather_01", "tile": 0.25, "bumpy": 0.4},
	"obst_gurke": {"color": Color(0.235, 0.449, 0.19), "rough": 0.34, "bump": "concrete_floor_worn_001", "tile": 0.08, "bumpy": 0.35},
	"obst_kartoffel": {"color": Color(0.694, 0.566, 0.389), "rough": 0.75, "bump": "concrete_floor_worn_001", "tile": 0.1, "bumpy": 0.5},
	"obst_moehre": {"color": Color(0.906, 0.527, 0.19), "rough": 0.5, "bump": "concrete_floor_worn_001", "tile": 0.08, "bumpy": 0.4},
	"obst_orange": {"color": Color(0.936, 0.556, 0.143), "rough": 0.42, "bump": "concrete_floor_worn_001", "tile": 0.06, "bumpy": 0.35},
	"obst_paprika_gelb": {"color": Color(0.936, 0.735, 0.152), "rough": 0.16},
	"obst_rotkohl": {"color": Color(0.473, 0.19, 0.373), "rough": 0.36, "bump": "painted_plaster_wall", "tile": 0.1, "bumpy": 0.5},
	"obst_tomate": {"color": Color(0.809, 0.16, 0.112), "rough": 0.16},
	"rad_blau": {"color": Color(0.03, 0.13, 0.36), "metal": 0.3, "rough": 0.25, "coat": 0.8},
	"rad_gruen": {"color": Color(0.03, 0.22, 0.13), "metal": 0.3, "rough": 0.25, "coat": 0.8},
	"rad_orange": {"color": Color(0.70, 0.17, 0.02), "metal": 0.3, "rough": 0.25, "coat": 0.8},
	"rad_rot": {"color": Color(0.55, 0.035, 0.03), "metal": 0.3, "rough": 0.25, "coat": 0.8},
	"rad_weiss": {"color": Color(0.70, 0.71, 0.70), "metal": 0.2, "rough": 0.25, "coat": 0.8},
	"schirm_dunkel": {"color": Color(0.010, 0.013, 0.018), "rough": 0.10},
	"sitz_koralle": {"color": Color(0.809, 0.323, 0.248), "rough": 0.45},
	"sitz_petrol": {"color": Color(0.128, 0.304, 0.341), "rough": 0.45},
	"sitz_senf": {"color": Color(0.62, 0.36, 0.045), "rough": 0.45, "bump": "fabric_leather_01", "tile": 0.18, "bumpy": 0.15},
	"sitz_tuerkis": {"color": Color(0.04, 0.27, 0.28), "rough": 0.55, "bump": "fabric_leather_01", "tile": 0.22, "bumpy": 0.35},
	"solarzelle": {"color": Color(0.010, 0.016, 0.045), "metal": 0.6, "rough": 0.16, "coat": 1.0},
	"stahl_gebuerstet": {"color": Color(0.58, 0.585, 0.59), "metal": 1.0, "rough": 0.30, "bump": "fine_grained_wood", "tile": 0.5, "bumpy": 0.10},
	"tonne_gruen": {"color": Color(0.05, 0.28, 0.08), "rough": 0.45},
	"tuete_papier": {"color": Color(0.74, 0.60, 0.43), "rough": 0.85, "bump": "concrete_floor_worn_001", "tile": 0.5, "bumpy": 0.3},
	"wachs_rot": {"color": Color(0.701, 0.16, 0.143), "rough": 0.28},
}
## Leuchten: [Farbe, Stärke bei Tag, Stärke bei Nacht]
const LEUCHTET := {"leuchtband": [Color(1.0, 0.93, 0.80), 0.4, 3.2], "birne_markt": [Color(1.0, 0.70, 0.36), 0.0, 9.0]}

static var zeit: StadtTageszeit ## schaltet die Leuchten
static var _cache := {}


static func get_mat(n: String) -> Material:
	if not _cache.has(n):
		_cache[n] = _make(n)
	return _cache[n]


static func leeren() -> void:
	_cache.clear()


static func _make(n: String) -> Material:
	if n.begins_with("scan_"): # Obst aus Poly-Haven-Modellen
		var modell := n.trim_prefix("scan_")
		var o := StandardMaterial3D.new()
		var bild := func(art: String) -> Texture2D:
			var pfad := "res://assets/models/%s/textures/%s_%s_2k.jpg" % [modell, modell, art]
			return load(pfad) if ResourceLoader.exists(pfad) else null
		o.albedo_texture = bild.call("diff")
		o.normal_enabled = true
		o.normal_texture = bild.call("nor_gl")
		o.roughness = 0.6
		return o
	if n.begins_with("ampel_"):
		var a := ShaderMaterial.new()
		a.shader = load("res://src/shaders/ampel.gdshader")
		a.set_shader_parameter("lampe", ["rot", "gelb", "gruen", "steh", "geh"].find(n.trim_prefix("ampel_")))
		return a
	if LEUCHTET.has(n):
		var l := StandardMaterial3D.new()
		l.albedo_color = Color(0.85, 0.83, 0.78)
		l.emission_enabled = true
		l.emission = LEUCHTET[n][0]
		zeit.gluehen(l, LEUCHTET[n][1], LEUCHTET[n][2])
		return l
	match n:
		"schild":
			var s := StandardMaterial3D.new()
			s.albedo_texture = load("res://assets/bilder/gewerbe/schild.jpg")
			s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
			s.roughness = 0.5
			return s
		"schild_strasse":
			var s := StandardMaterial3D.new()
			s.albedo_color = Color(0.015, 0.16, 0.10)
			s.roughness = 0.4
			return s
		"glas_klar":
			var g := StandardMaterial3D.new()
			g.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			g.albedo_color = Color(0.62, 0.70, 0.70, 0.14)
			g.roughness = 0.05
			g.metallic_specular = 0.7
			return g
		"brunnenwasser":
			var w := StadtMaterials.water(0.0).duplicate() as ShaderMaterial
			w.set_shader_parameter("cover", 0.62)
			w.set_shader_parameter("tint", Color(0.012, 0.045, 0.050))
			w.set_shader_parameter("repeat", Vector2(3.0, 3.0))
			return w
	if not T.has(n):
		return StadtMaterials.get_mat(n)
	var c: Dictionary = T[n]
	var m := StandardMaterial3D.new()
	m.resource_name = n
	var k := 1.0 / float(c.get("tile", 1.0))
	m.uv1_scale = Vector3(k, k, 1)
	if c.has("tex"):
		m.albedo_texture = StadtMaterials.tex(c.tex, "diff")
		m.albedo_color = c.get("tint", Color.WHITE)
		m.normal_enabled = true
		m.normal_texture = StadtMaterials.tex(c.tex, "nor")
		m.roughness_texture = StadtMaterials.tex(c.tex, "arm")
		m.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
		m.roughness = c.get("rough_mul", 1.0)
	else:
		m.albedo_color = c.color
		m.metallic = c.get("metal", 0.0)
		m.roughness = c.get("rough", 0.5)
		if c.has("bump"):
			m.normal_enabled = true
			m.normal_texture = StadtMaterials.tex(c.bump, "nor")
			m.normal_scale = c.get("bumpy", 0.5)
	if c.has("coat"):
		m.clearcoat_enabled = true
		m.clearcoat = c.coat
		m.clearcoat_roughness = 0.1
	return m
