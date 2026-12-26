class_name StadtStrassenMaterial
extends RefCounted
## Materialien des Straßennetzes nach den Namen aus tools/strassennetz.py. UVs sind in Metern, Tafeln haben UVs von 0 bis 1.

const WASSER := -1.55 ## Wasserspiegel des Flusses

## Beton und Naturstein über strassenbeton.gdshader: Textur, Kachel in m, Ton, Regenfahnen, Moos, Entfärbung
const STEIN := {
	"strassenbeton": ["concrete_layers_02", 3.2, Color(1.02, 1.01, 0.97), 0.8, 0.30, 0.6],
	"sandstein_quader": ["sandstone_blocks_08", 2.6, Color(1.02, 0.96, 0.84), 0.9, 0.7, 0.0],
	"stein_werk": ["concrete_wall_008", 1.8, Color(1.20, 1.05, 0.82), 1.0, 0.8, 0.0],
	"gehwegplatten": ["square_concrete_pavers", 3.0, Color(1.12, 1.12, 1.10), 0.0, 0.10, 0.80],
	"bordstein": ["concrete_wall_008", 1.2, Color(0.80, 0.80, 0.79), 0.0, 0.10, 0.5],
	"boeschungspflaster": ["square_cobblestone", 1.5, Color(0.90, 0.92, 0.95), 0.2, 0.9, 0.3],
}
## Glatte Stoffe: Farbe, Metall, Rauheit, Relief (Textur, Kachel, Stärke)
const GLATT := {
	"verzinkt": [Color(0.60, 0.62, 0.63), 0.30, 0.52, "concrete_wall_008", 0.7, 0.25],
	"brueckenstahl": [Color(0.105, 0.165, 0.185), 0.25, 0.46, "painted_plaster_wall", 1.4, 0.18],
	"gelaenderlack": [Color(0.090, 0.140, 0.155), 0.30, 0.42, "painted_plaster_wall", 1.2, 0.15],
	"leitweiss": [Color(0.80, 0.80, 0.78), 0.0, 0.42, "", 1.0, 0.0],
	"leitschwarz": [Color(0.020, 0.020, 0.022), 0.0, 0.50, "", 1.0, 0.0],
	"leitrot": [Color(0.55, 0.030, 0.025), 0.0, 0.40, "", 1.0, 0.0],
	"leitgruen": [Color(0.030, 0.30, 0.12), 0.0, 0.42, "", 1.0, 0.0],
	"reflektor": [Color(0.86, 0.87, 0.88), 0.55, 0.16, "", 1.0, 0.0],
	"warnorange": [Color(0.85, 0.25, 0.025), 0.0, 0.44, "", 1.0, 0.0],
	"blaufolie": [Color(0.015, 0.075, 0.33), 0.0, 0.38, "", 1.0, 0.0],
	"gusseisen": [Color(0.085, 0.083, 0.080), 0.55, 0.62, "rough_concrete", 0.5, 0.6],
	"schacht": [Color(0.008, 0.008, 0.008), 0.0, 1.0, "", 1.0, 0.0],
	"gummi": [Color(0.035, 0.035, 0.036), 0.0, 0.80, "", 1.0, 0.0],
	"laerm_gruen": [Color(0.115, 0.175, 0.125), 0.20, 0.55, "painted_plaster_wall", 1.6, 0.2],
	"laerm_hell": [Color(0.42, 0.44, 0.42), 0.20, 0.55, "painted_plaster_wall", 1.6, 0.2],
}
## Platten und Pflaster: Textur, Kachel in m, Ton
const PFLASTER := {
	"rinnenpflaster": ["square_cobblestone", 1.1, Color(0.90, 0.92, 0.98)],
	"baumscheibe": ["gravel_floor_02", 1.2, Color(0.62, 0.55, 0.45)],
}

static var _cache := {}


## Liefert das Material zu einem Namen aus der glb-Datei.
static func get_mat(n: String) -> Material:
	if not _cache.has(n):
		_cache[n] = _make(n)
	return _cache[n]


static func _werte(m: ShaderMaterial, map: Dictionary) -> ShaderMaterial:
	for k: String in map:
		m.set_shader_parameter(k, StadtMaterials.tex(map[k][0], map[k][1]) if map[k] is Array else map[k])
	return m


static func _shader(file: String, map: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://src/shaders/%s.gdshader" % file)
	return _werte(m, map)


static func _make(n: String) -> Material:
	if n.begins_with("ort_"): # Orte an der Ringstraße, prototypes/stadt-ringorte
		return RingBoden.stoff(n.trim_prefix("ort_")) if RingBoden.da() else get_mat("gelaende")
	if STEIN.has(n):
		var c: Array = STEIN[n]
		return _shader("strassenbeton", {"t_diff": [c[0], "diff"], "t_nor": [c[0], "nor"], "t_arm": [c[0], "arm"], "tile": c[1], "tint": c[2],
			"fahnen": c[3], "moos": c[4], "grau": c[5], "wasser": WASSER})
	match n:
		"fahrbahn":
			return _shader("fahrbahn", {"t_neu": ["asphalt_pit_lane", "diff"], "t_neu_n": ["asphalt_pit_lane", "nor"], "t_alt": ["asphalt_04", "diff"], "t_alt_n": ["asphalt_04", "nor"],
				"t_riss": ["asphalt_02", "diff"], "t_riss_n": ["asphalt_02", "nor"]})
		"markierung":
			return _shader("fahrbahnmarke", {"t_korn": ["asphalt_04", "diff"]})
		"gelaende":
			return _shader("strassengelaende", {"t_gras": ["leafy_grass", "diff"], "t_gras_n": ["leafy_grass", "nor"], "t_kurz": ["withered_grass", "diff"],
				"t_schotter": ["gravel_floor_02", "diff"], "t_schotter_n": ["gravel_floor_02", "nor"], "t_kies": ["gravel_floor_02", "diff"]})
		"flusswasser":
			var t := NoiseTexture2D.new()
			t.width = 512
			t.height = 512
			t.noise = FastNoiseLite.new()
			(t.noise as FastNoiseLite).frequency = 0.02
			t.seamless = true
			t.as_normal_map = true
			t.generate_mipmaps = true
			t.bump_strength = 6.0
			return _shader("fluss", {"wellen": t})
	if StadtMaterials.T.has(n) and not GLATT.has(n) and not PFLASTER.has(n): # Ziegel, Bretter und Lacke der übrigen Stadt
		return StadtMaterials.get_mat(n)
	var m := StandardMaterial3D.new()
	m.resource_name = n
	if n.begins_with("schild_"):
		m.albedo_texture = load("res://assets/bilder/strassen/%s.png" % n.trim_prefix("schild_"))
		m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		m.roughness = 0.42
		m.metallic_specular = 0.45
	elif n == "leuchtflaeche":
		m.albedo_color = Color(0.9, 0.9, 0.86)
		m.emission_enabled = true
		m.emission = Color(1.0, 0.94, 0.82)
		m.emission_energy_multiplier = 5.0
	elif n == "schallglas":
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.albedo_color = Color(0.55, 0.66, 0.62, 0.16)
		m.roughness = 0.08
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
	elif PFLASTER.has(n):
		var c: Array = PFLASTER[n]
		m.uv1_scale = Vector3(1.0 / c[1], 1.0 / c[1], 1)
		m.albedo_texture = StadtMaterials.tex(c[0], "diff")
		m.albedo_color = c[2]
		m.normal_enabled = true
		m.normal_texture = StadtMaterials.tex(c[0], "nor")
		m.roughness_texture = StadtMaterials.tex(c[0], "arm")
		m.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
		m.ao_enabled = true
		m.ao_texture = m.roughness_texture
		m.ao_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
		m.metallic_specular = 0.3
	elif GLATT.has(n):
		var c: Array = GLATT[n]
		m.albedo_color = c[0]
		m.metallic = c[1]
		m.roughness = c[2]
		if c[3] != "":
			m.uv1_scale = Vector3(1.0 / c[4], 1.0 / c[4], 1)
			m.normal_enabled = true
			m.normal_texture = StadtMaterials.tex(c[3], "nor")
			m.normal_scale = c[5]
	else:
		push_warning("Straßenmaterial fehlt: " + n)
	return m
