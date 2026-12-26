class_name RingStoff
extends RefCounted
## Oberflächen der Orte an der Ringstraße. Die glb-Dateien aus blender/ bringen nur Materialnamen mit, UVs sind in Metern.
## Reihenfolge der Suche: diese Tabelle, bild_<name> aus assets/orte/tex, dann SkiStoff und StadtMaterials.

const TEX := "res://assets/orte/tex/"
const T := {
	# Putz, Stein, Dach
	"putz_creme": {"tex": "plastered_wall", "tile": 2.4, "tint": Color(1.05, 0.97, 0.80)},
	"putz_ocker": {"tex": "plastered_wall", "tile": 2.4, "tint": Color(1.02, 0.78, 0.46)},
	"putz_rose": {"tex": "plastered_wall", "tile": 2.4, "tint": Color(0.98, 0.70, 0.58)},
	"putz_kalk": {"tex": "plastered_wall", "tile": 2.4, "tint": Color(1.12, 1.10, 1.03)},
	"putz_blaugrau": {"tex": "plastered_wall", "tile": 2.4, "tint": Color(0.70, 0.80, 0.84)},
	"putz_innen": {"tex": "white_stucco", "tile": 1.8, "tint": Color(0.98, 0.95, 0.88)},
	"feldstein": {"tex": "rustic_stone_wall", "tile": 2.6, "tint": Color(1.02, 0.98, 0.92)},
	"trockenmauer": {"tex": "stacked_stone_wall", "tile": 1.8, "tint": Color(0.95, 0.98, 1.0), "satt": 0.55},
	"quader": {"tex": "medieval_blocks_03", "tile": 2.6, "tint": Color(1.25, 1.18, 1.05)},
	"dachziegel": {"tex": "clay_roof_tiles_03", "tile": 2.0, "tint": Color(0.86, 0.74, 0.68)},
	"dachziegel_alt": {"tex": "clay_roof_tiles_03", "tile": 2.0, "tint": Color(0.58, 0.50, 0.46)},
	"fachwerkholz": {"tex": "weathered_planks", "tile": 2.2, "tint": Color(0.70, 0.62, 0.56)},
	"scheunenholz": {"tex": "weathered_planks", "tile": 2.4, "tint": Color(1.35, 1.12, 0.92)},
	"scheunenrot": {"tex": "weathered_planks", "tile": 2.4, "tint": Color(1.75, 0.42, 0.30)},
	"ziegelwand": {"tex": "scan_ziegel_brand", "tile": 3.0, "tint": Color(0.95, 0.80, 0.72)},
	"beton_alt": {"tex": "dirty_concrete", "tile": 4.0, "tint": Color(1.0, 0.99, 0.95)},
	"beton_glatt": {"tex": "concrete_wall_008", "tile": 2.4, "tint": Color(0.92, 0.92, 0.90)},
	"wellblech": {"tex": "worn_corrugated_iron", "tile": 1.7, "tint": Color(1.0, 1.0, 1.0), "metal": 0.35, "satt": 0.5},
	"wellblech_gruen": {"tex": "worn_corrugated_iron", "tile": 1.7, "tint": Color(0.42, 0.62, 0.45), "metal": 0.2, "satt": 0.4},
	"fliesen_hell": {"tex": "long_white_tiles", "tile": 1.1, "rough": 0.6},
	"bodenfliesen": {"tex": "floor_tiles_06", "tile": 1.7, "rough": 0.7, "tint": Color(0.86, 0.82, 0.76)},
	"steinboden": {"tex": "slate_floor_02", "tile": 2.2, "rough": 0.8, "tint": Color(1.2, 1.1, 0.98)},
	"dielenboden": {"tex": "plank_flooring_02", "tile": 2.2, "rough": 0.85, "tint": Color(0.95, 0.82, 0.68)},
	"dielen_stube": {"tex": "plank_flooring_02", "tile": 2.2, "rough": 0.7, "tint": Color(0.60, 0.52, 0.44), "satt": 0.7},
	"eiche_stube": {"tex": "oak_veneer_01", "tile": 1.3, "tint": Color(0.36, 0.28, 0.21), "rough": 0.8, "satt": 0.7},
	"eiche_natur": {"tex": "oak_veneer_01", "tile": 1.2, "tint": Color(0.74, 0.62, 0.49), "rough": 0.75, "satt": 0.75},
	"holzdecke": {"tex": "weathered_planks", "tile": 2.4, "tint": Color(1.20, 0.92, 0.68)},
	"gardine": {"color": Color(0.80, 0.77, 0.70), "rough": 0.9, "nor": "wool_boucle", "tile": 0.3, "tief": 0.3, "beidseitig": true, "durch": 0.45},
	"kies": {"tex": "gravel_floor_02", "tile": 1.6, "tint": Color(1.05, 1.0, 0.94), "tri": true},
	"sandhaufen": {"tex": "playground_sand", "tile": 2.2, "tint": Color(1.45, 1.28, 1.08), "satt": 0.6, "tri": true},
	"schotterhaufen": {"tex": "rubble", "tile": 2.4, "tint": Color(0.85, 0.82, 0.78), "tri": true},
	"erdreich": {"tex": "farm_soil", "tile": 1.6, "tint": Color(0.78, 0.70, 0.62), "tri": true},
	"mist": {"tex": "brown_mud_leaves_01", "tile": 1.3, "tint": Color(0.62, 0.52, 0.36), "tri": true},
	"schiefertafel": {"color": Color(0.045, 0.055, 0.05), "rough": 0.85},
	# Holz und Stroh
	"stroh": {"tex": "withered_grass", "tile": 0.9, "tint": Color(1.18, 1.0, 0.60), "satt": 0.7},
	"heu": {"tex": "withered_grass", "tile": 1.0, "tint": Color(1.0, 0.96, 0.58), "satt": 0.75, "tri": true},
	"halm": {"color": Color(0.72, 0.55, 0.24), "rough": 0.8, "beidseitig": true},
	"aehre": {"color": Color(0.80, 0.60, 0.25), "rough": 0.85, "beidseitig": true},
	"getreide": {"tex": "gravel_floor_02", "tile": 0.35, "tint": Color(1.7, 1.12, 0.45), "tri": true},
	"decke_weizen": {"tex": "ORT:feld_weizen", "tile": 4.0, "rough": 0.9},
	"decke_mais": {"tex": "ORT:feld_mais", "tile": 4.0, "rough": 0.8},
	"decke_sonnenblume": {"tex": "ORT:feld_sonnenblume", "tile": 4.0, "rough": 0.85},
	"decke_weizen_seite": {"tex": "withered_grass", "tile": 0.8, "tint": Color(0.98, 0.80, 0.46), "satt": 0.75},
	"decke_mais_seite": {"tex": "leafy_grass", "tile": 0.9, "tint": Color(0.22, 0.30, 0.14)},
	"decke_sonnenblume_seite": {"tex": "leafy_grass", "tile": 0.9, "tint": Color(0.24, 0.30, 0.15)},
	"markierung_weiss": {"color": Color(0.74, 0.74, 0.71), "rough": 0.85},
	"rinde": {"tex": "pine_bark", "tile": 0.8, "tint": Color(0.95, 0.85, 0.75)},
	"maisblatt": {"color": Color(0.10, 0.23, 0.035), "rough": 0.55, "beidseitig": true, "durch": 0.5},
	"maisstiel": {"color": Color(0.20, 0.30, 0.08), "rough": 0.6},
	"maiskolben": {"color": Color(0.36, 0.42, 0.12), "rough": 0.7},
	"kohlblatt": {"color": Color(0.16, 0.30, 0.13), "rough": 0.5, "beidseitig": true, "durch": 0.3},
	"salatblatt": {"color": Color(0.24, 0.42, 0.06), "rough": 0.5, "beidseitig": true, "durch": 0.5},
	"kuerbis": {"color": Color(0.80, 0.27, 0.02), "rough": 0.45},
	"tomate": {"color": Color(0.70, 0.04, 0.02), "rough": 0.25},
	"blumenerde": {"color": Color(0.055, 0.036, 0.024), "rough": 0.95},
	"laub": {"color": Color(0.09, 0.19, 0.04), "rough": 0.6, "beidseitig": true, "durch": 0.5},
	"bluete_rot": {"color": Color(0.78, 0.03, 0.05), "rough": 0.6, "beidseitig": true, "durch": 0.4},
	"bluete_rosa": {"color": Color(0.88, 0.22, 0.42), "rough": 0.6, "beidseitig": true, "durch": 0.4},
	"bluete_weiss": {"color": Color(0.90, 0.90, 0.84), "rough": 0.6, "beidseitig": true, "durch": 0.4},
	"bluete_gelb": {"color": Color(0.92, 0.55, 0.02), "rough": 0.6, "beidseitig": true, "durch": 0.4},
	"kernscheibe": {"color": Color(0.09, 0.045, 0.02), "rough": 0.95},
	# Lack und Metall der Maschinen
	"maschinengelb": {"tex": "SKI:blech", "tint": Color(1.10, 0.62, 0.03), "rough": 0.9, "klar": 0.25},
	"maschinengelb_schmutz": {"tex": "SKI:blech", "tint": Color(0.80, 0.50, 0.10), "rough": 1.3},
	"traktorgruen": {"tex": "SKI:blech", "tint": Color(0.06, 0.28, 0.07), "rough": 0.8, "klar": 0.5},
	"traktorrot": {"tex": "SKI:blech", "tint": Color(0.62, 0.05, 0.03), "rough": 0.8, "klar": 0.5},
	"felgengelb": {"tex": "SKI:blech", "tint": Color(0.95, 0.62, 0.05), "rough": 0.9},
	"lkw_rot": {"tex": "SKI:blech", "tint": Color(0.62, 0.035, 0.03), "rough": 0.65, "klar": 0.8},
	"lkw_blau": {"tex": "SKI:blech", "tint": Color(0.03, 0.13, 0.38), "rough": 0.65, "klar": 0.8},
	"lkw_weiss": {"tex": "SKI:blech", "tint": Color(1.05, 1.05, 1.03), "rough": 0.65, "klar": 0.8},
	"lkw_gruen": {"tex": "SKI:blech", "tint": Color(0.03, 0.22, 0.13), "rough": 0.65, "klar": 0.8},
	"stahl_rostig": {"tex": "green_metal_rust", "tile": 1.6, "tint": Color(1.5, 0.75, 0.5), "satt": 0.6, "metal": 0.3},
	"stahl_blank": {"tex": "SKI:blech", "tile": 0.8, "tint": Color(0.55, 0.56, 0.58), "metal": 0.9, "rough": 0.7},
	"blech_gruen": {"tex": "SKI:blech", "tint": Color(0.05, 0.22, 0.12), "rough": 0.8, "klar": 0.4},
	"blech_creme": {"tex": "SKI:blech", "tint": Color(1.0, 0.90, 0.70), "rough": 0.75, "klar": 0.4},
	"reifen": {"color": Color(0.026, 0.026, 0.027), "rough": 0.9, "nor": "rubber_tiles", "tile": 0.5, "tief": 0.4},
	"foerdergurt": {"color": Color(0.045, 0.044, 0.043), "rough": 0.85, "nor": "rubber_tiles", "tile": 0.7, "tief": 0.3},
	"plane_weiss": {"tex": "fabric_leather_02", "tile": 1.4, "tint": Color(2.3, 2.3, 2.25), "rough": 0.75},
	"plane_rot": {"tex": "fabric_leather_02", "tile": 1.4, "tint": Color(1.15, 0.10, 0.07), "rough": 0.8, "durch": 0.35},
	"plane_gelb": {"tex": "fabric_leather_02", "tile": 1.4, "tint": Color(1.7, 1.05, 0.14), "rough": 0.8, "durch": 0.35},
	"apfelrot": {"color": Color(0.55, 0.03, 0.03), "rough": 0.22},
	"plane_blau": {"tex": "fabric_leather_02", "tile": 1.4, "tint": Color(0.06, 0.25, 0.75), "rough": 0.75},
	"rueckleuchte": {"color": Color(0.42, 0.01, 0.01), "rough": 0.12},
	"blinker": {"color": Color(0.80, 0.26, 0.01), "rough": 0.12},
	"spiegelglas": {"color": Color(0.62, 0.66, 0.68), "metal": 0.95, "rough": 0.04},
	# Laden und Küche
	"polster_gruen": {"tex": "fabric_leather_02", "tile": 0.5, "tint": Color(0.10, 0.36, 0.22), "rough": 0.85},
	"polster_koralle": {"tex": "fabric_leather_02", "tile": 0.5, "tint": Color(1.35, 0.36, 0.22), "rough": 0.85},
	"tischplatte": {"tex": "oak_veneer_01", "tile": 1.2, "rough": 0.7, "tint": Color(1.1, 0.98, 0.82)},
	"brotkruste": {"color": Color(0.46, 0.22, 0.065), "rough": 0.75, "nor": "plastered_wall", "tile": 0.35, "tief": 0.8},
	"kaese": {"color": Color(0.88, 0.60, 0.16), "rough": 0.5},
	"salami": {"color": Color(0.36, 0.05, 0.035), "rough": 0.5},
	"pommes": {"color": Color(0.90, 0.60, 0.14), "rough": 0.6},
	"saft_orange": {"color": Color(0.92, 0.38, 0.02), "rough": 0.12},
	"bier": {"color": Color(0.80, 0.42, 0.03), "rough": 0.08},
	"schaum": {"color": Color(0.94, 0.92, 0.86), "rough": 0.7},
	"wachs": {"color": Color(0.92, 0.87, 0.74), "rough": 0.5},
	"gold": {"color": Color(0.86, 0.60, 0.18), "metal": 1.0, "rough": 0.25},
	"wasser_ruhig": {"color": Color(0.045, 0.075, 0.070), "metal": 0.0, "rough": 0.04, "nor": "", "alpha": 0.86},
	"wasser_teich": {"color": Color(0.05, 0.115, 0.105), "rough": 0.04, "alpha": 0.93},
	# Tiere
	"fell_weiss": {"tex": "wool_boucle", "tile": 0.5, "tint": Color(1.35, 1.30, 1.18), "satt": 0.6},
	"fell_schwarz": {"tex": "wool_boucle", "tile": 0.5, "tint": Color(0.05, 0.045, 0.045)},
	"fell_braun": {"tex": "wool_boucle", "tile": 0.5, "tint": Color(0.52, 0.27, 0.13)},
	"fell_rosa": {"color": Color(0.72, 0.42, 0.36), "rough": 0.6},
	"horn": {"color": Color(0.62, 0.55, 0.43), "rough": 0.4},
	"huf": {"color": Color(0.06, 0.05, 0.045), "rough": 0.6},
	"tierauge": {"color": Color(0.012, 0.010, 0.010), "rough": 0.05},
	"gefieder_weiss": {"color": Color(0.88, 0.86, 0.80), "rough": 0.8},
	"gefieder_braun": {"color": Color(0.36, 0.15, 0.05), "rough": 0.75},
	"kamm": {"color": Color(0.62, 0.03, 0.03), "rough": 0.5},
	"schnabel": {"color": Color(0.80, 0.48, 0.10), "rough": 0.4},
}

static var _da := {}


static func stoff(n: String) -> Material:
	if not _da.has(n):
		_da[n] = _neu(n)
	return _da[n]


static func _tex(n: String, k: String) -> Texture2D:
	if n.begins_with("SKI:"):
		return SkiStoff._tex(n.trim_prefix("SKI:"), k)
	if n.begins_with("ORT:"):
		return load(TEX + n.trim_prefix("ORT:") + ".png") if k == "diff" else null
	if not ResourceLoader.exists("res://assets/textures/%s/%s.jpg" % [n, k]):
		return SkiStoff._tex(n, k)
	return StadtMaterials.tex(n, k)


static func _neu(n: String) -> Material:
	if T.has(n):
		return _aus(n, T[n])
	if n.begins_with("bild_") or n.begins_with("leuchtbild_"):
		var b := StandardMaterial3D.new()
		b.resource_name = n
		b.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		b.albedo_texture = load(TEX + n.trim_prefix("leucht") + ".png")
		if n == "bild_dosen": # einmal um die Dose, UV in Metern
			b.uv1_scale = Vector3(1.0 / 0.239, 1.0 / 0.118, 1.0)
		b.roughness = 0.5
		if n.begins_with("leucht"):
			b.emission_enabled = true
			b.emission_texture = b.albedo_texture
			b.emission_energy_multiplier = 0.9
			b.roughness = 0.25
		return b
	if SkiStoff.T.has(n) or n.begins_with("farbe_"):
		return SkiStoff.stoff(n)
	if StadtMaterials.T.has(n):
		return StadtMaterials.get_mat(n)
	push_warning("RingStoff fehlt: " + n)
	return StandardMaterial3D.new()


static func _aus(n: String, c: Dictionary) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.resource_name = n
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	var s := 1.0 / float(c.get("tile", 1.4))
	m.uv1_scale = Vector3(s, s, s)
	if c.has("tri"): # Haufen und Büschel: rundum gleichmäßig
		m.uv1_triplanar = true
	m.metallic = c.get("metal", 0.0)
	m.roughness = c.get("rough", 1.0)
	if c.has("tex"):
		m.albedo_texture = _tex(c.tex, "diff")
		m.albedo_color = c.get("tint", Color.WHITE)
		if String(c.tex).begins_with("ORT:"):
			return m
		m.roughness_texture = _tex(c.tex, "arm")
		m.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
		m.ao_enabled = true
		m.ao_texture = m.roughness_texture
		m.ao_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
		m.normal_enabled = true
		m.normal_texture = _tex(c.tex, "nor")
	else:
		m.albedo_color = c.color
		if c.get("nor", "") != "":
			m.normal_enabled = true
			m.normal_texture = _tex(c.nor, "nor")
			m.normal_scale = c.get("tief", 1.0)
	if c.has("klar"):
		m.clearcoat_enabled = true
		m.clearcoat = c.klar
		m.clearcoat_roughness = 0.12
	if c.has("beidseitig"):
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
	if c.has("durch"): # Licht scheint durch Blätter
		m.backlight_enabled = true
		m.backlight = (c.get("color", c.get("tint")) as Color) * float(c.durch)
	if c.has("alpha"):
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.albedo_color.a = c.alpha
		m.metallic_specular = 0.7
		var r := NoiseTexture2D.new()
		r.noise = FastNoiseLite.new()
		(r.noise as FastNoiseLite).frequency = 0.02
		r.seamless = true
		r.as_normal_map = true
		r.bump_strength = 2.0
		m.normal_enabled = true
		m.normal_texture = r
		m.normal_scale = 0.25
		m.uv1_scale = Vector3.ONE * 0.3
	return m
