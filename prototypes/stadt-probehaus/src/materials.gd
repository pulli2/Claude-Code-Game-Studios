class_name StadtMaterials
extends RefCounted
## Materialtabelle: Die Blender-Modelle bringen nur Materialnamen mit, hier bekommen sie PBR-Texturen.
## UVs sind in Metern, `tile` ist die Kantenlänge einer Texturkachel in Metern.

const T := {
	"putz": {"tex": "plastered_wall", "tile": 2.2, "tint": Color(0.93, 0.80, 0.58), "wall": true, "flat": 0.8},
	"putz_eg": {"tex": "plastered_wall", "tile": 2.2, "tint": Color(0.83, 0.70, 0.51), "wall": true, "flat": 0.8},
	"putz_b": {"tex": "plastered_wall", "tile": 2.2, "tint": Color(0.62, 0.69, 0.66), "wall": true, "flat": 0.8},
	"putz_c": {"tex": "plastered_wall", "tile": 2.2, "tint": Color(0.80, 0.56, 0.44), "wall": true, "flat": 0.8},
	"putz_d": {"tex": "plastered_wall", "tile": 2.2, "tint": Color(0.86, 0.83, 0.76), "wall": true, "flat": 0.8},
	"stuck": {"tex": "painted_plaster_wall", "tile": 2.0, "tint": Color(0.90, 0.86, 0.77), "wall": true, "flat": 0.7},
	"ziegel": {"tex": "brick_4", "tile": 2.0, "tint": Color(0.75, 0.68, 0.64), "wall": true},
	"ziegel_hell": {"tex": "brick_4", "tile": 2.0, "tint": Color(0.74, 0.62, 0.56), "wall": true},
	"granit": {"tex": "concrete_wall_008", "tile": 1.6, "tint": Color(0.62, 0.61, 0.60), "wall": true, "flat": 0.4},
	"schiefer": {"tex": "roof_slates_03", "tile": 2.4},
	"bitumen": {"tex": "bitumen", "tile": 2.0},
	"zink": {"color": Color(0.42, 0.45, 0.47), "metal": 0.75, "rough": 0.48, "bump": "concrete_wall_008", "tile": 1.4},
	"terrakotta": {"color": Color(0.50, 0.24, 0.14), "rough": 0.85, "bump": "plastered_wall", "tile": 1.0},
	"lack_weiss": {"color": Color(0.86, 0.845, 0.79), "rough": 0.38, "bump": "painted_plaster_wall", "tile": 1.2, "bumpy": 0.25},
	"lack_laden": {"color": Color(0.030, 0.105, 0.085), "rough": 0.34, "bump": "painted_plaster_wall", "tile": 1.2, "bumpy": 0.3},
	"lack_kueche": {"color": Color(0.34, 0.42, 0.38), "rough": 0.42, "bump": "painted_plaster_wall", "tile": 1.2, "bumpy": 0.2},
	"schmiedeeisen": {"color": Color(0.022, 0.022, 0.024), "metal": 0.35, "rough": 0.46},
	"messing": {"color": Color(0.78, 0.62, 0.36), "metal": 1.0, "rough": 0.27},
	"edelstahl": {"color": Color(0.70, 0.70, 0.69), "metal": 1.0, "rough": 0.26},
	"porzellan": {"color": Color(0.88, 0.88, 0.86), "rough": 0.10},
	"heizkoerper": {"color": Color(0.80, 0.79, 0.74), "rough": 0.40},
	"eiche": {"tex": "oak_veneer_01", "tile": 1.2, "rot": true},
	"eiche_dunkel": {"tex": "oak_veneer_01", "tile": 1.3, "tint": Color(0.40, 0.27, 0.18), "rough_mul": 0.8},
	"marmor": {"color": Color(0.84, 0.83, 0.81), "rough": 0.16, "bump": "marble_01", "tile": 3.0, "bumpy": 0.0, "veins": true},
	"fliesen": {"tex": "long_white_tiles", "tile": 1.1, "rough_mul": 0.6},
	"boden_laden": {"tex": "floor_tiles_06", "tile": 1.7, "rough_mul": 0.75, "tint": Color(0.80, 0.77, 0.72)},
	"boden_flur": {"tex": "interior_tiles", "tile": 1.6},
	"boden_kueche": {"tex": "floor_tiles_08", "tile": 1.6},
	"boden_bad": {"tex": "interior_tiles", "tile": 1.2, "tint": Color(0.9, 0.95, 0.97)},
	"parkett": {"tex": "herringbone_parquet", "tile": 2.2, "rough_mul": 0.85},
	"decke": {"color": Color(0.88, 0.87, 0.84), "rough": 0.92, "bump": "plastered_wall", "tile": 1.6, "bumpy": 0.3},
	"stuck_innen": {"color": Color(0.90, 0.89, 0.86), "rough": 0.85},
	"wand_innen": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.93, 0.92, 0.88)},
	"wand_laden": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.86, 0.79, 0.66)},
	"wand_treppe": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.80, 0.80, 0.70)},
	"wand_salon": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.38, 0.49, 0.47)},
	"wand_kueche": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.91, 0.87, 0.76)},
	"wand_schlaf": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.60, 0.65, 0.72)},
	"wand_flur": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.86, 0.81, 0.72)},
	"wand_arbeit": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.60, 0.53, 0.42)},
	"wand_bad": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.70, 0.79, 0.78)},
	"wand_dunkel": {"color": Color(0.10, 0.09, 0.08), "rough": 0.95},
	"vorhang": {"tex": "rough_linen", "tile": 0.5, "gray": Color(0.47, 0.36, 0.28), "cloth": true},
	"vorhang_b": {"tex": "rough_linen", "tile": 0.5, "gray": Color(0.72, 0.66, 0.54), "cloth": true},
	"vorhang_c": {"tex": "rough_linen", "tile": 0.5, "gray": Color(0.28, 0.36, 0.42), "cloth": true},
	"gardine": {"tex": "rough_linen", "tile": 0.35, "gray": Color(0.93, 0.92, 0.89), "cloth": true, "alpha": 0.62},
	"markise_a": {"tex": "rough_linen", "tile": 0.5, "gray": Color(0.90, 0.85, 0.74), "cloth": true},
	"markise_b": {"tex": "rough_linen", "tile": 0.5, "gray": Color(0.07, 0.24, 0.19), "cloth": true},
	"teppich": {"tex": "floral_jacquard", "tile": 0.7, "tint": Color(1.7, 0.75, 0.55)},
	"gehweg": {"tex": "square_concrete_pavers", "tile": 3.0, "tint": Color(0.95, 1.0, 1.06)},
	"mosaik": {"tex": "square_cobblestone", "tile": 1.1, "tint": Color(1.0, 1.0, 1.1)},
	"asphalt": {"tex": "asphalt_02", "tile": 3.4},
	"hofmauer": {"tex": "rough_plaster_brick", "tile": 2.4, "tint": Color(1.12, 1.06, 0.98), "wall": true},
	"pflaster": {"tex": "cobblestone_floor_04", "tile": 2.6, "tint": Color(0.92, 0.92, 0.96)},
	"kies": {"tex": "gravel_floor_02", "tile": 1.5, "tint": Color(0.66, 0.60, 0.50)},
	"kantstein": {"tex": "concrete_wall_008", "tile": 0.8, "tint": Color(0.66, 0.65, 0.63)},
	"rasen": {"tex": "leafy_grass", "tile": 2.0, "tint": Color(0.55, 0.70, 0.40)},
	"erde": {"tex": "farm_soil", "tile": 1.4, "tint": Color(0.62, 0.58, 0.55)},
	"bretter": {"tex": "brown_planks_03", "tile": 1.26, "tint": Color(0.92, 0.80, 0.66)},
	"bretter_boden": {"tex": "wood_planks_grey", "tile": 1.2, "tint": Color(1.3, 1.15, 1.0)},
	"kantholz": {"tex": "fine_grained_wood", "tile": 1.1, "tint": Color(1.15, 1.32, 1.42)},
	"dachziegel": {"tex": "roof_07", "tile": 1.7},
	"gusseisen": {"color": Color(0.025, 0.075, 0.055), "metal": 0.3, "rough": 0.42, "bump": "concrete_wall_008", "tile": 0.7, "bumpy": 0.35},
	"seil": {"color": Color(0.50, 0.40, 0.26), "rough": 0.95, "bump": "rough_linen", "tile": 0.06, "bumpy": 1.0},
	"gummi": {"color": Color(0.03, 0.03, 0.03), "rough": 0.85},
	"tonne_blau": {"color": Color(0.03, 0.09, 0.22), "rough": 0.5, "bump": "painted_plaster_wall", "tile": 0.5, "bumpy": 0.25},
	"tonne_schwarz": {"color": Color(0.045, 0.047, 0.05), "rough": 0.55, "bump": "painted_plaster_wall", "tile": 0.5, "bumpy": 0.25},
	"tonne_braun": {"color": Color(0.13, 0.07, 0.035), "rough": 0.55, "bump": "painted_plaster_wall", "tile": 0.5, "bumpy": 0.25},
	"wasser": {"water": true},
	"glas": {"glass": true},
}

static var _cache := {}


static func tex(set_name: String, map: String) -> Texture2D:
	return load("res://assets/textures/%s/%s.jpg" % [set_name, map])


static func get_mat(n: String) -> Material:
	if _cache.has(n):
		return _cache[n]
	var m := _make(n, T.get(n, {}))
	_cache[n] = m
	return m


static func _make(n: String, c: Dictionary) -> Material:
	if c.is_empty():
		push_warning("Material fehlt: " + n)
		return StandardMaterial3D.new()
	if c.has("water"):
		return water(0.0)
	if c.has("wall") or c.has("gray") or c.has("veins"):
		return _shader(c)
	var m := StandardMaterial3D.new()
	m.resource_name = n
	if c.has("glass"):
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.albedo_color = Color(0.55, 0.62, 0.60, 0.10)
		m.roughness = 0.12
		m.metallic_specular = 0.75
		m.specular_mode = BaseMaterial3D.SPECULAR_SCHLICK_GGX
		return m
	var s := 1.0 / float(c.get("tile", 1.0))
	m.uv1_scale = Vector3(s, s, 1)
	if c.has("tex"):
		m.albedo_texture = tex(c.tex, "diff")
		m.albedo_color = c.get("tint", Color.WHITE)
		m.normal_enabled = true
		m.normal_texture = tex(c.tex, "nor")
		m.roughness_texture = tex(c.tex, "arm")
		m.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
		m.roughness = c.get("rough_mul", 1.0)
		m.ao_enabled = true
		m.ao_texture = tex(c.tex, "arm")
		m.ao_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
	else:
		m.albedo_color = c.color
		m.roughness = c.get("rough", 0.5)
		m.metallic = c.get("metal", 0.0)
		if c.has("bump"):
			m.normal_enabled = true
			m.normal_texture = tex(c.bump, "nor")
			m.normal_scale = c.get("bumpy", 0.5)
	return m


static func _shader(c: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	var kind := "marble" if c.has("veins") else ("cloth" if c.has("gray") else "wall")
	if kind == "cloth" and c.has("alpha"):
		kind = "sheer"
	m.shader = load("res://src/shaders/%s.gdshader" % kind)
	m.set_shader_parameter("tile", float(c.tile))
	if kind == "marble":
		return m
	m.set_shader_parameter("t_diff", tex(c.tex, "diff"))
	m.set_shader_parameter("t_nor", tex(c.tex, "nor"))
	m.set_shader_parameter("t_arm", tex(c.tex, "arm"))
	m.set_shader_parameter("tint", c.get("gray", c.get("tint", Color.WHITE)))
	if kind == "wall":
		m.set_shader_parameter("flatten", float(c.get("flat", 0.0)))
	if kind == "sheer":
		m.set_shader_parameter("alpha", float(c.alpha))
	return m


## Wasser: flow 0 = stehend, 1 = Strahl.
static func water(flow: float) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://src/shaders/wasser.gdshader")
	var t := NoiseTexture2D.new()
	t.noise = FastNoiseLite.new()
	(t.noise as FastNoiseLite).frequency = 0.02
	t.seamless = true
	t.as_normal_map = true
	t.bump_strength = 6.0
	m.set_shader_parameter("ripple", t)
	m.set_shader_parameter("flow", flow)
	return m
