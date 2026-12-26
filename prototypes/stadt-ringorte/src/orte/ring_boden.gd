class_name RingBoden
extends RefCounted
## Boden der Orte an der Ringstraße: Belag je Ort, Höhenabfrage und Bewuchs. Flächen aus tools/orte_form.py, Karten aus tools/orte_plan.py.

const ORDNER := "res://assets/orte/"
## Name -> sieben Beläge [Textur, Kachel in m, Ton, Rauheit, Schärfe des Randes, Sättigung, nimmt Pfützen an]. Belag 6 ist Fels.
const BELAEGE := {
	"raststaette": [["asphalt_pit_lane", 4.6, Color(0.85, 0.86, 0.88), 0.92, 1.0, 0.25, 0.35], ["square_concrete_pavers", 3.0, Color(1.05, 1.02, 0.96), 0.88, 1.0, 0.8, 0.0], ["gravel_floor_02", 1.6, Color(0.56, 0.52, 0.46), 0.95, 0.65, 0.9, 0.0],
		["park_dirt", 2.4, Color(0.62, 0.58, 0.56), 0.95, 0.1, 0.7, 0.3], ["playground_sand", 2.2, Color(1.35, 1.2, 1.05), 0.95, 0.9, 0.8, 0.0], ["rock_face_03", 5.0, Color(0.8, 0.8, 0.8), 0.9, 0.2, 0.6, 0.0], ["wood_chips", 1.6, Color(0.9, 0.85, 0.8), 0.95, 0.6, 0.9, 0.0]],
	"dorf": [["cobblestone_floor_08", 1.5, Color(0.80, 0.76, 0.71), 0.72, 1.0, 0.8, 0.45], ["grey_stone_path", 2.6, Color(1.15, 1.1, 1.0), 0.88, 1.0, 0.8, 0.0], ["gravel_floor_02", 1.6, Color(0.56, 0.52, 0.46), 0.95, 0.65, 0.9, 0.0],
		["park_dirt", 2.4, Color(0.66, 0.60, 0.58), 0.95, 0.1, 0.8, 0.3], ["farm_soil", 1.6, Color(0.75, 0.68, 0.62), 0.97, 0.7, 1.0, 0.0], ["rock_face_03", 5.0, Color(0.8, 0.8, 0.8), 0.9, 0.2, 0.6, 0.0], ["wood_chips", 1.6, Color(0.9, 0.85, 0.8), 0.95, 0.5, 0.9, 0.0]],
	"hof": [["square_cobblestone", 1.5, Color(0.95, 0.93, 0.90), 0.86, 1.0, 0.55, 0.35], ["dirty_concrete", 4.0, Color(0.95, 0.93, 0.90), 0.88, 1.0, 0.7, 0.35], ["gravel_floor_02", 1.6, Color(0.58, 0.54, 0.48), 0.95, 0.25, 0.9, 0.2],
		["brown_mud_02", 2.4, Color(0.95, 0.88, 0.80), 0.9, 0.05, 0.9, 1.0], ["farm_soil", 2.0, Color(0.92, 0.80, 0.70), 0.97, 0.5, 1.0, 0.1], ["rock_face_03", 5.0, Color(0.8, 0.8, 0.8), 0.9, 0.2, 0.6, 0.0], ["withered_grass", 2.4, Color(1.0, 0.86, 0.52), 0.95, 0.4, 1.0, 0.0]],
	"steinbruch": [["dirty_concrete", 4.0, Color(0.92, 0.90, 0.86), 0.88, 1.0, 0.6, 0.4], ["gravel_road", 3.4, Color(0.92, 0.86, 0.79), 0.95, 0.1, 0.4, 0.6], ["gravel_floor_02", 1.7, Color(0.66, 0.62, 0.57), 0.95, 0.15, 0.7, 0.3],
		["brown_mud_02", 2.6, Color(0.80, 0.74, 0.66), 0.9, 0.05, 0.6, 1.0], ["rubble", 3.6, Color(0.60, 0.57, 0.53), 0.95, 0.1, 0.7, 0.2], ["quarry_wall", 6.5, Color(1.55, 1.44, 1.30), 0.93, 0.2, 0.45, 0.0], ["withered_grass", 2.4, Color(0.62, 0.60, 0.42), 0.95, 0.1, 0.9, 0.0]],
	"aussicht": [["grey_stone_path", 2.8, Color(1.2, 1.14, 1.02), 0.88, 1.0, 0.8, 0.1], ["asphalt_pit_lane", 4.6, Color(0.85, 0.86, 0.88), 0.92, 1.0, 0.25, 0.2], ["gravel_floor_02", 1.6, Color(0.56, 0.52, 0.46), 0.95, 0.65, 0.9, 0.0],
		["park_dirt", 2.4, Color(0.66, 0.60, 0.58), 0.95, 0.1, 0.8, 0.2], ["rocks_ground_02", 3.0, Color(0.9, 0.86, 0.8), 0.95, 0.1, 0.7, 0.0], ["rock_face_03", 5.0, Color(0.78, 0.80, 0.82), 0.92, 0.2, 0.5, 0.0], ["withered_grass", 2.4, Color(0.55, 0.62, 0.36), 0.95, 0.1, 0.9, 0.0]],
	"skidorf": [["asphalt_snow", 3.0, Color(0.85, 0.87, 0.92), 0.85, 0.7, 0.4, 0.35], ["square_concrete_pavers", 3.0, Color(0.95, 0.97, 1.0), 0.85, 1.0, 0.5, 0.0], ["gravel_floor_02", 1.6, Color(0.95, 0.97, 1.0), 0.95, 0.3, 0.5, 0.0],
		["brown_mud_02", 2.4, Color(0.8, 0.78, 0.76), 0.9, 0.05, 0.6, 0.6], ["snow_02", 2.4, Color(1.5, 1.55, 1.62), 0.9, 0.2, 0.2, 0.0], ["rock_face_03", 5.0, Color(0.85, 0.87, 0.92), 0.9, 0.2, 0.3, 0.0], ["withered_grass", 2.4, Color(0.6, 0.62, 0.45), 0.95, 0.1, 0.8, 0.0]],
}

static var _info := {}
static var _hoehen := {} ## Name -> PackedFloat32Array


static func info() -> Dictionary:
	if _info.is_empty():
		_info = JSON.parse_string(FileAccess.get_file_as_string(ORDNER + "orte.json"))
	return _info


static func da() -> bool:
	return FileAccess.file_exists(ORDNER + "orte.json")


## Belag zu einer Fläche ort_<name> aus tools/strassennetz.py.
static func stoff(n: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://src/shaders/ortsboden.gdshader")
	m.resource_name = "ort_" + n
	var i: Dictionary = info()[n]
	var s := float(i.mass)
	m.set_shader_parameter("feld", Vector4(float(i.x0) - s / 2.0, float(i.z0) - s / 2.0, float(i.nx) * s, float(i.nz) * s)) # Bildpunkte liegen mittig auf den Rasterpunkten
	m.set_shader_parameter("karte_a", load(ORDNER + n + "_a.png"))
	m.set_shader_parameter("karte_b", load(ORDNER + n + "_b.png"))
	m.set_shader_parameter("t_gras", StadtMaterials.tex("leafy_grass", "diff"))
	m.set_shader_parameter("t_gras_n", StadtMaterials.tex("leafy_grass", "nor"))
	m.set_shader_parameter("t_kurz", StadtMaterials.tex("withered_grass", "diff"))
	var ton := []
	var art := []
	for k in 7:
		var b: Array = BELAEGE[n][k]
		m.set_shader_parameter("t%d" % (k + 1), StadtMaterials.tex(b[0], "diff"))
		m.set_shader_parameter("n%d" % (k + 1), StadtMaterials.tex(b[0], "nor"))
		var c: Color = b[2]
		ton.append(Vector4(c.r, c.g, c.b, b[1]))
		art.append(Vector4(b[3], b[4], b[5], b[6]))
	m.set_shader_parameter("ton", ton)
	m.set_shader_parameter("art", art)
	if n == "steinbruch":
		m.set_shader_parameter("fels_ab", 0.78)
		m.set_shader_parameter("schichten", 0.75)
	if n == "aussicht":
		m.set_shader_parameter("berg_ab", UmlandNaht.AB)
	if n == "skidorf":
		m.set_shader_parameter("schnee", 1.0)
	return m


## Bodenhöhe in Weltkoordinaten aus dem Raster eines Orts, NAN außerhalb.
static func hoehe(n: String, x: float, z: float) -> float:
	var i: Dictionary = info()[n]
	if not _hoehen.has(n):
		_hoehen[n] = FileAccess.get_file_as_bytes(ORDNER + n + "_h.raw").to_float32_array()
	var h: PackedFloat32Array = _hoehen[n]
	var nx := int(i.nx)
	var u := (x - float(i.x0)) / float(i.mass)
	var w := (z - float(i.z0)) / float(i.mass)
	if u < 0.0 or w < 0.0 or u >= nx - 1 or w >= int(i.nz) - 1:
		return NAN
	var a := int(u)
	var b := int(w)
	return lerpf(lerpf(h[b * nx + a], h[b * nx + a + 1], u - a), lerpf(h[(b + 1) * nx + a], h[(b + 1) * nx + a + 1], u - a), w - b)


## Setzt auf der Halmkarte (1 m, Grün = Höhe, Blau = Dichte) den Bewuchs nach den Belägen der Orte.
static func halme(bild: Image, h: Dictionary, ursprung: Vector2) -> void:
	if not da():
		return
	var m := float(h.mass)
	for n: String in info():
		var i: Dictionary = info()[n]
		var a := (load(ORDNER + n + "_a.png") as Texture2D).get_image()
		var b := (load(ORDNER + n + "_b.png") as Texture2D).get_image()
		for k: Image in [a, b]:
			if k.is_compressed():
				k.decompress()
		for z in range(0, int(i.nz) - 1, 2):
			for x in range(0, int(i.nx) - 1, 2):
				var ca := a.get_pixel(x, z)
				var cb := b.get_pixel(x, z)
				var deckt := maxf(maxf(ca.r, ca.g), maxf(maxf(ca.b, ca.a), maxf(cb.r, cb.g)))
				deckt = maxf(deckt, cb.b * 0.7)
				if n == "skidorf":
					deckt = 1.0
				if deckt < 0.03:
					continue
				var p := Vector2(float(i.x0) + x * 0.5, float(i.z0) + z * 0.5) - ursprung
				var px := int((p.x - float(h.x0)) / m)
				var py := int((float(h.y1) + p.y) / m)
				if px >= 0 and py >= 0 and px < bild.get_width() and py < bild.get_height():
					var c := bild.get_pixel(px, py)
					bild.set_pixel(px, py, Color(c.r, c.g, c.b * clampf(1.0 - deckt * 1.25, 0.0, 1.0)))
