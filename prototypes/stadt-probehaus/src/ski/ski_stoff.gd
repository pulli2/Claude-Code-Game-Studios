class_name SkiStoff
extends RefCounted
## Oberflächen des Skigebiets. Die glb-Dateien aus blender/ski bringen nur Materialnamen mit; Texturen aus tools/ski_bilder.py.
## UVs sind in Metern, tile ist die Kantenlänge einer Kachel. bild_<name> lädt assets/ski/tex/bild_<name>.jpg auf 0 bis 1.

const ORDNER := "res://assets/ski/tex/"
const T := {
	# Lack auf Blech
	"blech_weiss": {"tex": "blech", "tint": Color(1.12, 1.13, 1.13), "rough": 0.8, "klar": 0.35},
	"blech_grau": {"tex": "blech", "tint": Color(0.62, 0.64, 0.66), "rough": 0.9},
	"blech_anthrazit": {"tex": "blech", "tint": Color(0.10, 0.11, 0.12), "rough": 0.85, "klar": 0.3},
	"blech_rot": {"tex": "blech", "tint": Color(0.86, 0.05, 0.035), "rough": 0.75, "klar": 0.6},
	"blech_blau": {"tex": "blech", "tint": Color(0.04, 0.19, 0.52), "rough": 0.75, "klar": 0.6},
	"blech_gelb": {"tex": "blech", "tint": Color(1.12, 0.60, 0.02), "rough": 0.8, "klar": 0.4},
	"blech_orange": {"tex": "blech", "tint": Color(1.10, 0.26, 0.02), "rough": 0.75, "klar": 0.6},
	"lack": {"tex": "blech", "tint": Color(0.86, 0.05, 0.035), "rough": 0.7, "klar": 0.9}, # Schneemobil, Farbe je Fahrzeug
	"trapezblech": {"tex": "box_profile_metal_sheet", "tile": 1.6, "tint": Color(0.75, 0.77, 0.80), "metal": 0.4},
	"stahl_zink": {"tex": "blech", "tile": 0.9, "tint": Color(0.92, 0.95, 0.98), "metal": 0.75, "rough": 1.15},
	"stahl_dunkel": {"tex": "blech", "tile": 0.8, "tint": Color(0.24, 0.25, 0.27), "metal": 0.8, "rough": 1.0},
	"aluminium": {"tex": "metal_plate", "tile": 0.8, "tint": Color(1.7, 1.74, 1.8), "metal": 0.85, "rough": 0.9},
	"gitterrost": {"tex": "metal_plate", "tile": 0.5, "tint": Color(1.2, 1.24, 1.3), "metal": 0.8},
	"chrom": {"color": Color(0.80, 0.81, 0.82), "metal": 1.0, "rough": 0.14},
	"messing": {"color": Color(0.78, 0.58, 0.28), "metal": 1.0, "rough": 0.26},
	"kupfer": {"color": Color(0.76, 0.36, 0.20), "metal": 1.0, "rough": 0.3},
	"gusseisen": {"tex": "blech", "tint": Color(0.05, 0.05, 0.055), "metal": 0.3, "rough": 1.2},
	# Gummi, Kunststoff, Polster
	"gummi": {"color": Color(0.028, 0.028, 0.030), "rough": 0.82},
	"rolle": {"color": Color(0.05, 0.05, 0.052), "rough": 0.7},
	"kunststoff_schwarz": {"color": Color(0.030, 0.031, 0.034), "rough": 0.55, "nor": "fabric_leather_02", "tile": 0.25, "tief": 0.25},
	"kunststoff_weiss": {"color": Color(0.82, 0.83, 0.83), "rough": 0.42},
	"polster": {"tex": "fabric_leather_02", "tile": 0.5, "tint": Color(0.22, 0.23, 0.26), "rough": 0.9},
	"polster_rot": {"tex": "fabric_leather_02", "tile": 0.5, "tint": Color(0.95, 0.12, 0.08), "rough": 0.9},
	"matte_blau": {"tex": "fabric_leather_02", "tile": 0.6, "tint": Color(0.06, 0.24, 0.72), "rough": 0.8},
	"matte_gelb": {"tex": "fabric_leather_02", "tile": 0.6, "tint": Color(1.5, 0.92, 0.05), "rough": 0.8},
	"plane_gruen": {"tex": "fabric_leather_02", "tile": 0.8, "tint": Color(0.10, 0.34, 0.20), "rough": 0.8},
	# Glas und Licht
	"glas": {"glas": Color(0.78, 0.86, 0.88, 0.14)},
	"glas_dunkel": {"color": Color(0.030, 0.042, 0.050), "metal": 0.55, "rough": 0.07},
	"glas_getoent": {"glas": Color(0.10, 0.14, 0.16, 0.55)},
	"glas_orange": {"glas": Color(0.95, 0.42, 0.08, 0.55)},
	"visier": {"color": Color(0.55, 0.20, 0.03), "metal": 0.75, "rough": 0.08},
	"scheinwerfer": {"color": Color(0.85, 0.88, 0.90), "metal": 0.6, "rough": 0.08},
	"leucht_weiss": {"glow": Color(1.0, 0.95, 0.86), "energy": 1.6},
	"leucht_warm": {"glow": Color(1.0, 0.74, 0.42), "energy": 2.4},
	"leucht_rot": {"glow": Color(1.0, 0.07, 0.04), "energy": 1.8},
	"leucht_gruen": {"glow": Color(0.10, 0.95, 0.35), "energy": 1.6},
	"glut": {"glow": Color(1.0, 0.32, 0.05), "energy": 2.6},
	# Holz, Stein, Stoff
	"blockwand": {"tex": "wood_trunk_wall", "tile": 2.0, "tint": Color(1.05, 0.86, 0.68)},
	"holz_alt": {"tex": "weathered_brown_planks", "tile": 2.0, "tint": Color(1.0, 0.92, 0.84)},
	"holz_braun": {"tex": "brown_planks_03", "tile": 1.4, "tint": Color(0.92, 0.78, 0.62)},
	"holz_deck": {"tex": "wood_planks_grey", "tile": 1.6, "tint": Color(1.35, 1.18, 1.02)},
	"holz_fein": {"tex": "fine_grained_wood", "tile": 1.1, "tint": Color(1.05, 0.98, 0.90)},
	"holz_balken": {"tex": "fine_grained_wood", "tile": 1.3, "tint": Color(0.52, 0.38, 0.28)},
	"eiche": {"tex": "oak_veneer_01", "tile": 1.2, "rough": 0.8},
	"eiche_dunkel": {"tex": "oak_veneer_01", "tile": 1.3, "tint": Color(0.46, 0.32, 0.22), "rough": 0.8},
	"taefer": {"tex": "plank_flooring_02", "tile": 1.7, "tint": Color(0.98, 0.84, 0.70), "rough": 1.1},
	"dielen": {"tex": "plank_flooring_02", "tile": 2.2, "rough": 0.9},
	"steinwand": {"tex": "stacked_stone_wall", "tile": 2.2},
	"schieferboden": {"tex": "slate_floor_02", "tile": 2.0, "rough": 0.8},
	"gummiboden": {"tex": "rubber_tiles", "tile": 1.6, "tint": Color(0.9, 0.92, 0.95)},
	"putz": {"tex": "white_plaster_02", "tile": 2.0, "tint": Color(1.0, 0.98, 0.93)},
	"putz_blau": {"tex": "white_plaster_02", "tile": 2.0, "tint": Color(0.22, 0.38, 0.52)},
	"beton": {"tex": "white_plaster_02", "tile": 2.6, "tint": Color(1.05, 1.04, 1.01), "rough": 1.1},
	"wolle_rot": {"tex": "poly_wool_herringbone", "tile": 0.5, "tint": Color(1.3, 0.26, 0.20), "tuch": true},
	"wolle_natur": {"tex": "wool_boucle", "tile": 0.5, "tint": Color(1.15, 1.08, 0.95), "tuch": true},
	"teppich": {"tex": "quatrefoil_jacquard_fabric", "tile": 0.9, "tint": Color(1.15, 0.42, 0.32), "tuch": true},
	"tuch_weiss": {"tex": "poly_wool_herringbone", "tile": 0.4, "tint": Color(1.7, 1.7, 1.68), "tuch": true},
	"fell": {"tex": "wool_boucle", "tile": 0.25, "tint": Color(1.35, 1.28, 1.14), "tuch": true},
	# Schnee und Eis
	"schnee": {"tex": "snow_02", "tile": 2.4, "tint": Color(1.55, 1.60, 1.68), "satt": 0.2, "rough": 0.95, "schnee": true},
	"schnee_haufen": {"tex": "snow_02", "tile": 5.5, "tint": Color(1.55, 1.60, 1.68), "satt": 0.2, "rough": 0.95, "schnee": true},
	"schnee_dach": {"tex": "snow_02", "tile": 3.1, "tint": Color(1.5, 1.55, 1.63), "satt": 0.2, "rough": 0.95, "schnee": true},
	"eis": {"glas": Color(0.80, 0.90, 0.96, 0.45)},
	# Kleinteile
	"papier": {"color": Color(0.88, 0.86, 0.80), "rough": 0.9},
	"porzellan": {"color": Color(0.90, 0.90, 0.88), "rough": 0.12},
	"kakao": {"color": Color(0.14, 0.06, 0.03), "rough": 0.25},
	"gluehwein": {"color": Color(0.22, 0.01, 0.02), "rough": 0.12},
	"karotte": {"color": Color(0.90, 0.28, 0.03), "rough": 0.7},
	"kohle": {"color": Color(0.02, 0.02, 0.022), "rough": 0.7},
	"flasche_gruen": {"color": Color(0.03, 0.12, 0.05), "rough": 0.06},
	"flasche_braun": {"color": Color(0.12, 0.05, 0.015), "rough": 0.06},
	"flasche_klar": {"color": Color(0.60, 0.66, 0.66), "rough": 0.06},
	"flasche_bernstein": {"color": Color(0.55, 0.26, 0.05), "rough": 0.06},
	"netz_orange": {"netz": true},
}
## Farben, in denen dieselbe Form mehrfach vorkommt (Schuhe, Helme, Schneemobile)
const FARBEN := {"rot": Color(0.72, 0.04, 0.03), "blau": Color(0.03, 0.17, 0.50), "gelb": Color(0.95, 0.55, 0.02), "gruen": Color(0.03, 0.34, 0.17), "weiss": Color(0.86, 0.87, 0.88), "schwarz": Color(0.03, 0.03, 0.035), "orange": Color(0.92, 0.22, 0.02), "tuerkis": Color(0.02, 0.42, 0.46), "violett": Color(0.26, 0.09, 0.42), "grau": Color(0.36, 0.38, 0.40)}

static var _da := {}


static func _tex(n: String, k: String) -> Texture2D:
	return load(ORDNER + ("blech/%s.jpg" % k if n == "blech" else "%s_%s.jpg" % [n, k]))


static func stoff(n: String) -> Material:
	if not _da.has(n):
		_da[n] = _neu(n)
	return _da[n]


static func _neu(n: String) -> Material:
	var m := StandardMaterial3D.new()
	m.resource_name = n
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if n.begins_with("bild_"):
		m.albedo_texture = load(ORDNER + n + ".jpg")
		m.roughness = 0.22 if n == "bild_ski" else 0.5
		if n == "bild_monitor":
			m.emission_enabled = true
			m.emission_texture = m.albedo_texture
			m.emission_energy_multiplier = 1.1
		return m
	var c: Dictionary = T.get(n, {})
	if n.begins_with("farbe_"):
		c = {"color": FARBEN[n.trim_prefix("farbe_")], "rough": 0.34, "klar": 0.5}
	if c.is_empty():
		push_warning("SkiStoff fehlt: " + n)
		return m
	if c.has("netz"):
		m.albedo_texture = load(ORDNER + "netz.png")
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
		m.alpha_scissor_threshold = 0.4
		m.alpha_antialiasing_mode = BaseMaterial3D.ALPHA_ANTIALIASING_ALPHA_TO_COVERAGE
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.uv1_scale = Vector3.ONE * 2.5
		m.roughness = 0.6
		m.backlight_enabled = true
		m.backlight = Color(0.5, 0.16, 0.03)
		return m
	if c.has("glow"):
		m.albedo_color = c.glow
		m.emission_enabled = true
		m.emission = c.glow
		m.emission_energy_multiplier = c.energy
		return m
	if c.has("glas"):
		m.albedo_color = c.glas
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.roughness = 0.06
		m.metallic_specular = 0.8
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		return m
	var s := 1.0 / float(c.get("tile", 1.4))
	m.uv1_scale = Vector3(s, s, 1)
	if n == "schnee_haufen": # rundum gleichmäßig statt an den Flanken gezogen
		m.uv1_triplanar = true
		m.uv1_world_triplanar = true
		m.uv1_scale = Vector3.ONE * s
	m.metallic = c.get("metal", 0.0)
	m.roughness = c.get("rough", 1.0)
	if c.has("tex"):
		m.albedo_texture = _tex(c.tex, "diff")
		m.albedo_color = c.get("tint", Color.WHITE)
		m.roughness_texture = _tex(c.tex, "arm")
		m.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
		m.ao_enabled = true
		m.ao_texture = m.roughness_texture
		m.ao_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
		m.normal_enabled = true
		m.normal_texture = _tex(c.tex, "nor")
	else:
		m.albedo_color = c.color
		if c.has("nor"):
			m.normal_enabled = true
			m.normal_texture = _tex(c.nor, "nor")
			m.normal_scale = c.get("tief", 1.0)
	if c.has("klar"):
		m.clearcoat_enabled = true
		m.clearcoat = c.klar
		m.clearcoat_roughness = 0.12
	if c.has("tuch"):
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
	if c.has("schnee"): # Lichtstreuung im Schnee: schwacher Eigenschein in Schattenfarbe statt teurer Streuung
		m.emission_enabled = true
		m.emission = Color(0.045, 0.055, 0.075)
		m.rim_enabled = true
		m.rim = 0.25
		m.rim_tint = 0.3
	return m


## Gibt jedem Netz unter k seine Oberflächen; tausch ersetzt Namen.
static func ankleiden(k: Node, tausch := {}) -> void:
	for m: MeshInstance3D in k.find_children("*", "MeshInstance3D", true, false) + ([k] if k is MeshInstance3D else []):
		for i in m.mesh.get_surface_count():
			var n := m.mesh.surface_get_material(i).resource_name
			m.set_surface_override_material(i, stoff(tausch.get(n, n)))
		m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED


## Netz eines Teils aus einer glb-Datei, mit Oberflächen, für MultiMesh.
static func netz(datei: String, teil: String) -> Mesh:
	var key := datei + "/" + teil
	if not _da.has(key):
		var w := (load("res://assets/ski/%s.glb" % datei) as PackedScene).instantiate()
		for m: MeshInstance3D in w.find_children("*", "MeshInstance3D", true, false):
			for i in m.mesh.get_surface_count():
				m.mesh.surface_set_material(i, stoff(m.mesh.surface_get_material(i).resource_name))
			_da[datei + "/" + String(m.name)] = m.mesh
		w.free()
	return _da.get(key)
