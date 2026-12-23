class_name BahnMaterial
extends RefCounted
## Materialien für Bahnhof und Züge. Gleiche Schreibweise wie StadtMaterials.T, die Tabelle dort bleibt unberührt.
## `zug` = Fahrzeuglack mit Bremsstaub, Läufern und Rost (shaders/zuglack.gdshader); `scheibe` = Glas; `glas` = getöntes Glas.

const T := {
	# Lackierungen
	"lok_rot": {"zug": Color(0.36, 0.018, 0.022), "lack": 0.9, "rauh": 0.30, "schmutz": 0.42},
	"lok_creme": {"zug": Color(0.74, 0.66, 0.50), "lack": 0.8, "rauh": 0.32, "schmutz": 0.42},
	"lok_dach": {"zug": Color(0.20, 0.205, 0.21), "rauh": 0.55, "lack": 0.1, "schmutz": 0.75},
	"lok_grau": {"zug": Color(0.13, 0.135, 0.145), "rauh": 0.45, "lack": 0.3, "schmutz": 0.6},
	"eclair_perl": {"zug": Color(0.80, 0.80, 0.785), "lack": 1.0, "rauh": 0.24, "schmutz": 0.30},
	"eclair_petrol": {"zug": Color(0.008, 0.075, 0.095), "lack": 1.0, "rauh": 0.22, "schmutz": 0.34},
	"eclair_kupfer": {"zug": Color(0.62, 0.24, 0.09), "metall": 0.75, "lack": 1.0, "rauh": 0.28, "schmutz": 0.25},
	"regio_creme": {"zug": Color(0.80, 0.77, 0.69), "lack": 0.9, "rauh": 0.28, "schmutz": 0.36},
	"regio_gelb": {"zug": Color(0.80, 0.40, 0.025), "lack": 0.9, "rauh": 0.28, "schmutz": 0.34},
	"regio_blau": {"zug": Color(0.014, 0.075, 0.17), "lack": 0.9, "rauh": 0.28, "schmutz": 0.40},
	"fret_gruen": {"zug": Color(0.022, 0.105, 0.072), "lack": 0.6, "rauh": 0.36, "schmutz": 0.62, "rost": 0.10},
	"fret_ocker": {"zug": Color(0.72, 0.36, 0.03), "lack": 0.6, "rauh": 0.38, "schmutz": 0.55, "rost": 0.10},
	"werk_gelb": {"zug": Color(0.74, 0.40, 0.02), "lack": 0.4, "rauh": 0.42, "schmutz": 0.62, "rost": 0.20},
	"werk_blau": {"zug": Color(0.03, 0.10, 0.19), "lack": 0.4, "rauh": 0.42, "schmutz": 0.62, "rost": 0.16},
	"dampf_schwarz": {"zug": Color(0.013, 0.013, 0.015), "lack": 0.7, "rauh": 0.34, "schmutz": 0.38, "metall": 0.2},
	"dampf_gruen": {"zug": Color(0.014, 0.082, 0.046), "lack": 0.9, "rauh": 0.27, "schmutz": 0.40},
	"dampf_rot": {"zug": Color(0.40, 0.022, 0.016), "lack": 0.6, "rauh": 0.36, "schmutz": 0.38},
	"dampf_kessel": {"zug": Color(0.055, 0.060, 0.068), "metall": 0.55, "lack": 0.5, "rauh": 0.34, "schmutz": 0.22},
	"wagen_wein": {"zug": Color(0.155, 0.012, 0.020), "lack": 0.95, "rauh": 0.26, "schmutz": 0.36},
	"wagen_elfenbein": {"zug": Color(0.72, 0.62, 0.43), "lack": 0.95, "rauh": 0.28, "schmutz": 0.32},
	"wagen_nacht": {"zug": Color(0.012, 0.022, 0.055), "lack": 0.95, "rauh": 0.25, "schmutz": 0.36},
	"gueter_grau": {"zug": Color(0.42, 0.43, 0.44), "lack": 0.2, "rauh": 0.5, "schmutz": 0.80, "rost": 0.20},
	"gueter_braun": {"zug": Color(0.20, 0.060, 0.032), "lack": 0.15, "rauh": 0.55, "schmutz": 0.72, "rost": 0.26},
	"gueter_weiss": {"zug": Color(0.66, 0.66, 0.63), "lack": 0.4, "rauh": 0.42, "schmutz": 0.75, "rost": 0.12},
	"gueter_silber": {"zug": Color(0.60, 0.61, 0.62), "metall": 0.85, "lack": 0.0, "rauh": 0.38, "schmutz": 0.55, "rost": 0.05},
	"container_blau": {"zug": Color(0.020, 0.105, 0.27), "lack": 0.2, "rauh": 0.45, "schmutz": 0.5, "rost": 0.24},
	"container_rot": {"zug": Color(0.36, 0.035, 0.022), "lack": 0.2, "rauh": 0.45, "schmutz": 0.5, "rost": 0.24},
	"container_gruen": {"zug": Color(0.035, 0.16, 0.10), "lack": 0.2, "rauh": 0.45, "schmutz": 0.5, "rost": 0.24},
	"container_grau": {"zug": Color(0.50, 0.51, 0.50), "lack": 0.2, "rauh": 0.45, "schmutz": 0.55, "rost": 0.20},
	"container_orange": {"zug": Color(0.62, 0.17, 0.025), "lack": 0.2, "rauh": 0.45, "schmutz": 0.5, "rost": 0.22},
	# Fahrwerk und Technik
	"zug_dg": {"zug": Color(0.062, 0.064, 0.068), "rauh": 0.55, "lack": 0.1, "schmutz": 0.72, "relief": 0.4},
	"zug_dg_hell": {"zug": Color(0.17, 0.175, 0.18), "rauh": 0.5, "lack": 0.1, "schmutz": 0.66, "relief": 0.4},
	"zug_dg_rost": {"zug": Color(0.085, 0.062, 0.050), "rauh": 0.7, "lack": 0.0, "schmutz": 0.8, "rost": 0.42, "relief": 0.6},
	"zug_feder": {"zug": Color(0.045, 0.05, 0.055), "rauh": 0.45, "lack": 0.3, "schmutz": 0.6},
	"zug_feder_rost": {"zug": Color(0.075, 0.055, 0.045), "rauh": 0.7, "lack": 0.0, "schmutz": 0.8, "rost": 0.4},
	"zug_welle": {"zug": Color(0.20, 0.19, 0.18), "metall": 0.6, "rauh": 0.55, "lack": 0.0, "schmutz": 0.75},
	"zug_lauf": {"color": Color(0.56, 0.55, 0.54), "metal": 1.0, "rough": 0.24},
	"zug_radscheibe": {"zug": Color(0.105, 0.090, 0.078), "rauh": 0.7, "lack": 0.0, "schmutz": 0.8},
	"zug_bremse": {"zug": Color(0.30, 0.27, 0.24), "metall": 0.7, "rauh": 0.5, "lack": 0.0, "schmutz": 0.45},
	"zug_schraube": {"zug": Color(0.16, 0.155, 0.15), "metall": 0.6, "rauh": 0.5, "lack": 0.0, "schmutz": 0.6},
	"zug_daempfer": {"zug": Color(0.055, 0.075, 0.12), "rauh": 0.4, "lack": 0.3, "schmutz": 0.55},
	"zug_balg": {"color": Color(0.028, 0.028, 0.030), "rough": 0.78, "bump": "rough_linen", "tile": 0.4, "bumpy": 0.4},
	"schlauch_zug": {"color": Color(0.028, 0.028, 0.030), "rough": 0.68},
	"zug_schild": {"color": Color(0.55, 0.54, 0.50), "metal": 0.7, "rough": 0.4},
	"zug_unterflur": {"zug": Color(0.115, 0.12, 0.125), "rauh": 0.55, "lack": 0.1, "schmutz": 0.74, "relief": 0.4},
	"zug_schwarz": {"zug": Color(0.024, 0.024, 0.026), "rauh": 0.5, "lack": 0.2, "schmutz": 0.5},
	"zug_blank": {"zug": Color(0.42, 0.40, 0.37), "metall": 0.95, "rauh": 0.34, "lack": 0.0, "schmutz": 0.38},
	"zug_teller": {"zug": Color(0.20, 0.185, 0.165), "metall": 0.85, "rauh": 0.42, "lack": 0.0, "schmutz": 0.4},
	"zug_strom": {"zug": Color(0.30, 0.05, 0.035), "rauh": 0.45, "lack": 0.2, "schmutz": 0.6},
	"zug_kohle": {"color": Color(0.03, 0.03, 0.032), "rough": 0.6, "metal": 0.3},
	"zug_isolator": {"color": Color(0.27, 0.10, 0.055), "rough": 0.22},
	"zug_gitter": {"zug": Color(0.10, 0.105, 0.11), "rauh": 0.5, "lack": 0.1, "schmutz": 0.6},
	"zug_dunkel": {"color": Color(0.012, 0.012, 0.013), "rough": 0.8},
	"zug_riffel": {"tex": "metal_plate", "tile": 0.9, "tint": Color(0.75, 0.80, 0.85), "metal": 0.5},
	"zug_warngelb": {"color": Color(0.82, 0.52, 0.03), "rough": 0.5},
	"zug_hahn_rot": {"color": Color(0.55, 0.03, 0.02), "rough": 0.45},
	"zug_hahn_gelb": {"color": Color(0.78, 0.50, 0.03), "rough": 0.45},
	"zug_griff": {"color": Color(0.72, 0.71, 0.69), "metal": 0.9, "rough": 0.30},
	"zug_gelbgriff": {"color": Color(0.85, 0.50, 0.03), "rough": 0.32},
	"zug_gummi": {"color": Color(0.018, 0.018, 0.019), "rough": 0.62},
	"zug_chrom": {"color": Color(0.78, 0.78, 0.78), "metal": 1.0, "rough": 0.14},
	"zug_maske": {"zug": Color(0.010, 0.011, 0.013), "lack": 1.0, "rauh": 0.16, "schmutz": 0.18, "relief": 0.05},
	"zug_glaslinse": {"scheibe": Color(0.85, 0.90, 0.92, 0.16)},
	"glas_zug": {"glas": Color(0.030, 0.042, 0.045, 0.46)},
	"glas_front": {"glas": Color(0.020, 0.028, 0.030, 0.55)},
	"glas_klar": {"scheibe": Color(0.62, 0.70, 0.70, 0.12)},
	"zug_licht": {"glow": Color(1.0, 0.93, 0.80), "energy": 4.0},
	"zug_licht_rot": {"glow": Color(1.0, 0.03, 0.02), "energy": 2.5},
	"zug_licht_aus": {"color": Color(0.75, 0.74, 0.70), "rough": 0.12},
	"zug_licht_rot_aus": {"color": Color(0.30, 0.012, 0.010), "rough": 0.12},
	# Innenraum
	"zug_innen": {"color": Color(0.74, 0.73, 0.70), "rough": 0.48, "bump": "fabric_leather_01", "tile": 0.35, "bumpy": 0.12},
	"zug_innen_warm": {"color": Color(0.70, 0.64, 0.53), "rough": 0.50, "bump": "fabric_leather_01", "tile": 0.35, "bumpy": 0.12},
	"zug_decke": {"color": Color(0.84, 0.83, 0.80), "rough": 0.55},
	"zug_schale": {"color": Color(0.19, 0.20, 0.215), "rough": 0.42, "bump": "fabric_leather_01", "tile": 0.25, "bumpy": 0.2},
	"zug_schale_hell": {"color": Color(0.46, 0.46, 0.45), "rough": 0.42, "bump": "fabric_leather_01", "tile": 0.25, "bumpy": 0.2},
	"zug_netz": {"tex": "rough_linen", "tile": 0.12, "tint": Color(0.12, 0.12, 0.13)},
	"zug_boden": {"tex": "poly_wool_herringbone", "tile": 0.5, "tint": Color(0.30, 0.31, 0.34)},
	"zug_boden_gang": {"tex": "poly_wool_herringbone", "tile": 0.5, "tint": Color(0.22, 0.36, 0.38)},
	"zug_boden_regio": {"tex": "terrazzo_tiles", "tile": 1.2, "tint": Color(0.40, 0.42, 0.45), "rough_mul": 0.8},
	"zug_boden_holz": {"tex": "wood_floor_worn", "tile": 1.8, "tint": Color(0.72, 0.62, 0.55)},
	"zug_mahagoni": {"tex": "oak_veneer_01", "tile": 1.2, "tint": Color(0.50, 0.24, 0.13), "rough_mul": 0.55, "coat": 0.5},
	"zug_nussbaum": {"tex": "oak_veneer_01", "tile": 1.2, "tint": Color(0.56, 0.40, 0.28), "rough_mul": 0.6, "coat": 0.4},
	"zug_lichtband": {"glow": Color(1.0, 0.92, 0.80), "energy": 2.4},
	"polster_petrol": {"tex": "poly_wool_herringbone", "tile": 0.28, "tint": Color(0.16, 0.42, 0.48)},
	"polster_gelb": {"tex": "poly_wool_herringbone", "tile": 0.28, "tint": Color(0.28, 0.42, 0.66)},
	"polster_rot": {"tex": "velour_velvet", "tile": 0.4, "tint": Color(0.78, 0.40, 0.36)},
	"polster_gruen": {"tex": "velour_velvet", "tile": 0.4, "tint": Color(0.24, 0.46, 0.30)},
	"polster_leder": {"color": Color(0.23, 0.095, 0.045), "rough": 0.45, "bump": "fabric_leather_01", "tile": 0.45, "bumpy": 0.8},
	"polster_grau": {"color": Color(0.060, 0.066, 0.075), "rough": 0.60, "bump": "poly_wool_herringbone", "tile": 0.25, "bumpy": 1.0},
	"pult_grau": {"color": Color(0.16, 0.175, 0.19), "rough": 0.55, "bump": "fabric_leather_01", "tile": 0.22, "bumpy": 0.35},
	"pult_dunkel": {"color": Color(0.020, 0.021, 0.023), "rough": 0.6, "bump": "fabric_leather_01", "tile": 0.2, "bumpy": 0.3},
	"taste_weiss": {"color": Color(0.80, 0.80, 0.76), "rough": 0.45},
	"taste_rot": {"color": Color(0.62, 0.025, 0.02), "rough": 0.35},
	"taste_gruen": {"glow": Color(0.10, 0.85, 0.30), "energy": 1.1},
	"taste_gelb": {"glow": Color(1.0, 0.55, 0.06), "energy": 1.1},
	"schirm": {"color": Color(0.008, 0.010, 0.013), "rough": 0.12},
	"schrift_weiss": {"color": Color(0.88, 0.87, 0.83), "rough": 0.4},
	"schrift_dunkel": {"color": Color(0.030, 0.032, 0.036), "rough": 0.45},
	"schrift_kupfer": {"color": Color(0.70, 0.33, 0.15), "metal": 0.85, "rough": 0.3},
	"schrift_messing": {"color": Color(0.80, 0.58, 0.24), "metal": 0.95, "rough": 0.26},
}

static var _cache := {}


static func has(n: String) -> bool:
	return T.has(n) or StadtMaterials.T.has(n)


static func get_mat(n: String) -> Material:
	if not T.has(n):
		return StadtMaterials.get_mat(n)
	if not _cache.has(n):
		_cache[n] = _make(n, T[n])
	return _cache[n]


static func _make(n: String, c: Dictionary) -> Material:
	if c.has("zug"):
		var z := ShaderMaterial.new()
		z.resource_name = n
		z.shader = load("res://src/shaders/zuglack.gdshader")
		z.set_shader_parameter("t_maske", StadtMaterials.tex("rusty_metal_04", "diff"))
		z.set_shader_parameter("t_rost", StadtMaterials.tex("rust_coarse_01", "diff"))
		z.set_shader_parameter("t_nor", StadtMaterials.tex("painted_plaster_wall", "nor"))
		z.set_shader_parameter("farbe", c.zug)
		for k: String in ["metall", "rauh", "lack", "schmutz", "rost", "relief", "kachel"]:
			if c.has(k):
				z.set_shader_parameter(k, c[k])
		return z
	if c.has("glas") or c.has("scheibe"):
		var g := StandardMaterial3D.new()
		g.resource_name = n
		g.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		g.albedo_color = c.glas if c.has("glas") else c.scheibe
		g.roughness = 0.05
		g.metallic_specular = 0.8 if c.has("glas") else 0.6
		g.cull_mode = BaseMaterial3D.CULL_DISABLED
		return g
	var m := StadtMaterials._make(n, c)
	if m is StandardMaterial3D:
		var s := m as StandardMaterial3D
		s.resource_name = n
		if c.has("tex") and c.has("metal"):
			s.metallic = c.metal
		if c.has("coat"):
			s.clearcoat_enabled = true
			s.clearcoat = c.coat
			s.clearcoat_roughness = 0.1
	return m


## Setzt alle Materialien eines geladenen Modells nach ihren Namen.
static func dress(root: Node) -> void:
	for m: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		if m.mesh:
			dress_mesh(m.mesh)


static func dress_mesh(mesh: Mesh) -> void:
	for i in mesh.get_surface_count():
		var mat := mesh.surface_get_material(i)
		if mat and has(mat.resource_name) and mat != _cache.get(mat.resource_name):
			mesh.surface_set_material(i, get_mat(mat.resource_name))
