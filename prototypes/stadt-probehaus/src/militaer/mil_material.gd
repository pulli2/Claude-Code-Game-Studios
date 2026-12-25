class_name MilMaterial
extends RefCounted
## Materialien der Militärfahrzeuge und des Stützpunkts. Die Blender-Modelle bringen nur Namen mit.

const GRUEN := Color(0.172, 0.192, 0.098)
const BRAUN := Color(0.150, 0.092, 0.054)
const SCHWARZ := Color(0.032, 0.034, 0.030)

## Name -> Werte für src/shaders/militaer.gdshader
const LACK := {
	"lack": {"grund": GRUEN, "tarn": 1.0, "rauh": 0.66},
	"lack_b": {"grund": Color(0.115, 0.125, 0.070), "rauh": 0.6},
	"dunkel": {"grund": Color(0.020, 0.021, 0.021), "rauh": 0.7, "abrieb": 0.3},
	"russ": {"grund": Color(0.026, 0.023, 0.021), "rauh": 0.9, "abrieb": 0.1, "staub": 0.3},
	"gummi": {"grund": Color(0.026, 0.026, 0.027), "rauh": 0.84, "abrieb": 0.0, "fein": 5.0, "tiefe": 0.5},
	"stahl": {"grund": Color(0.17, 0.16, 0.15), "metall": 0.85, "rauh": 0.44, "abrieb": 0.8, "staub": 0.6},
	"kette": {"grund": Color(0.105, 0.088, 0.074), "metall": 0.75, "rauh": 0.52, "abrieb": 1.4, "blank": Color(0.46, 0.45, 0.43), "staub": 0.8},
	"stoff": {"grund": Color(0.155, 0.150, 0.092), "rauh": 0.95, "abrieb": 0.0, "bump": "rough_linen", "fein": 5.0, "tiefe": 1.6},
	"stoff_b": {"grund": Color(0.215, 0.180, 0.110), "rauh": 0.95, "abrieb": 0.0, "bump": "rough_linen", "fein": 5.0, "tiefe": 1.6},
	"segel": {"grund": Color(0.128, 0.136, 0.078), "rauh": 0.93, "abrieb": 0.35, "blank": Color(0.17, 0.17, 0.12), "bump": "rough_linen", "fein": 3.0, "tiefe": 1.3},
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

const LICHT := {"licht_weiss": Color(1.0, 0.94, 0.82), "licht_rot": Color(0.85, 0.03, 0.02), "licht_orange": Color(1.0, 0.36, 0.03), "display_bild": Color(0.16, 0.55, 0.30), "innenlicht": Color(1.0, 0.95, 0.82)}

static var _cache := {}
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
	elif LICHT.has(n):
		m = _licht(LICHT[n], n in ["display_bild", "innenlicht"])
	elif n == "optik" or n == "spiegel":
		var s := StandardMaterial3D.new()
		s.albedo_color = Color(0.045, 0.035, 0.060) if n == "optik" else Color(0.55, 0.58, 0.6)
		s.metallic = 0.85
		s.roughness = 0.06
		m = s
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
	for k: String in ["grund", "tarn", "metall", "rauh", "abrieb", "staub", "fein", "tiefe", "blank"]:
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
