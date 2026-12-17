class_name ShopFronts
extends RefCounted
## Ladenfronten im Erdgeschoss: Schaufenster mit beleuchtetem Innenraum (Innenraum-Shader),
## Ladentür, Rahmen, Sockel, Ladenschild mit Namen und teils Markise. Ein Teil der Läden ist
## im Kampfgebiet verrammelt, halb zugerollt oder zerstört. Auswahl deterministisch per Seed.

const INTERIOR_SHADER := preload("res://src/level/shaders/shop_interior.gdshader")
## Gemalte Ladeneinrichtungen: NN.jpg = Rückwand, NNf.png = Auslage hinter der Scheibe.
const INTERIOR_DIR := "res://assets/textures/shop_interiors/"

## Ladentypen: Name, Schildfarbe, Schriftfarbe, Wand-/Bodenfarbe, Licht, Warenfarben, Einrichtung.
const SHOPS := [
	{"name": "Bäckerei Krause", "sign": Color(0.45, 0.26, 0.1), "text": Color(1.0, 0.93, 0.78), "wall": Color(0.86, 0.78, 0.64), "floor": Color(0.55, 0.42, 0.3), "light": Color(1.0, 0.88, 0.7), "goods": [Color(0.78, 0.55, 0.27), Color(0.62, 0.4, 0.2), Color(0.9, 0.8, 0.6)], "style": "counter"},
	{"name": "Apotheke", "sign": Color(0.75, 0.08, 0.1), "text": Color(1, 1, 1), "wall": Color(0.92, 0.93, 0.92), "floor": Color(0.7, 0.72, 0.72), "light": Color(0.92, 0.97, 1.0), "goods": [Color(0.95, 0.95, 0.95), Color(0.3, 0.6, 0.4), Color(0.25, 0.45, 0.75), Color(0.85, 0.3, 0.3)], "style": "shelves"},
	{"name": "Kiosk am Eck", "sign": Color(0.08, 0.18, 0.42), "text": Color(1, 0.86, 0.2), "wall": Color(0.7, 0.68, 0.62), "floor": Color(0.45, 0.43, 0.4), "light": Color(1.0, 0.95, 0.85), "goods": [Color(0.9, 0.2, 0.2), Color(0.2, 0.5, 0.9), Color(0.95, 0.85, 0.2), Color(0.9, 0.9, 0.9), Color(0.3, 0.7, 0.3)], "style": "magazines"},
	{"name": "Döner Kebab", "sign": Color(0.7, 0.1, 0.06), "text": Color(1, 0.85, 0.15), "wall": Color(0.9, 0.9, 0.88), "floor": Color(0.6, 0.6, 0.6), "light": Color(1.0, 0.97, 0.9), "goods": [Color(0.75, 0.75, 0.78), Color(0.6, 0.35, 0.2), Color(0.3, 0.55, 0.25)], "style": "menu"},
	{"name": "Friseur Elif", "sign": Color(0.08, 0.08, 0.09), "text": Color(0.9, 0.75, 0.4), "wall": Color(0.82, 0.8, 0.78), "floor": Color(0.2, 0.2, 0.22), "light": Color(1.0, 0.95, 0.9), "goods": [Color(0.12, 0.12, 0.12), Color(0.6, 0.7, 0.78)], "style": "mirrors"},
	{"name": "Spätkauf", "sign": Color(0.1, 0.38, 0.2), "text": Color(1, 1, 1), "wall": Color(0.75, 0.75, 0.72), "floor": Color(0.42, 0.42, 0.42), "light": Color(0.95, 0.98, 1.0), "goods": [Color(0.85, 0.15, 0.1), Color(0.2, 0.45, 0.2), Color(0.95, 0.75, 0.15), Color(0.15, 0.3, 0.7), Color(0.55, 0.3, 0.1)], "style": "fridges"},
	{"name": "Blumen Meyer", "sign": Color(0.16, 0.3, 0.16), "text": Color(0.98, 0.95, 0.88), "wall": Color(0.8, 0.82, 0.76), "floor": Color(0.5, 0.45, 0.38), "light": Color(1.0, 0.96, 0.88), "goods": [Color(0.2, 0.45, 0.18), Color(0.3, 0.55, 0.22), Color(0.85, 0.25, 0.45), Color(0.95, 0.85, 0.3), Color(0.9, 0.5, 0.6)], "style": "plants"},
	{"name": "Getränke Wolf", "sign": Color(0.1, 0.25, 0.55), "text": Color(1, 1, 1), "wall": Color(0.72, 0.72, 0.7), "floor": Color(0.4, 0.4, 0.4), "light": Color(0.95, 0.97, 1.0), "goods": [Color(0.2, 0.35, 0.15), Color(0.45, 0.25, 0.1), Color(0.85, 0.8, 0.2), Color(0.7, 0.1, 0.1)], "style": "crates"},
	{"name": "Handy Reparatur", "sign": Color(0.95, 0.95, 0.95), "text": Color(0.1, 0.2, 0.5), "wall": Color(0.88, 0.88, 0.9), "floor": Color(0.55, 0.55, 0.58), "light": Color(0.92, 0.96, 1.0), "goods": [Color(0.1, 0.1, 0.12), Color(0.7, 0.7, 0.75), Color(0.2, 0.5, 0.9)], "style": "shelves"},
	{"name": "Café Lindner", "sign": Color(0.2, 0.14, 0.1), "text": Color(0.95, 0.88, 0.7), "wall": Color(0.7, 0.58, 0.45), "floor": Color(0.4, 0.28, 0.18), "light": Color(1.0, 0.85, 0.62), "goods": [Color(0.35, 0.22, 0.12), Color(0.85, 0.8, 0.7), Color(0.6, 0.4, 0.25)], "style": "cafe"},
	{"name": "Reisebüro Sonne", "sign": Color(0.95, 0.6, 0.1), "text": Color(1, 1, 1), "wall": Color(0.9, 0.9, 0.86), "floor": Color(0.6, 0.58, 0.55), "light": Color(1.0, 0.97, 0.9), "goods": [Color(0.2, 0.55, 0.85), Color(0.95, 0.8, 0.3), Color(0.3, 0.7, 0.6)], "style": "posters"},
	{"name": "Wettbüro", "sign": Color(0.12, 0.12, 0.14), "text": Color(0.2, 0.85, 0.3), "wall": Color(0.3, 0.3, 0.33), "floor": Color(0.25, 0.25, 0.27), "light": Color(0.85, 0.9, 1.0), "goods": [Color(0.1, 0.1, 0.12), Color(0.2, 0.6, 0.9)], "style": "screens"},
]

## Zustand und Gewicht: intakt, Rollladen halb unten, mit Brettern verrammelt, zerstört (dunkel).
const STATES := {"intact": 5, "shutter": 2, "boarded": 2, "broken": 1}
const AWNING_CHANCE := 0.45
const DOOR_W := 1.1
const PILLAR := 0.22
const SILL := 0.5
const GLASS_TOP := 2.35
const SIGN_LO := 2.45
const SIGN_HI := 2.92
const MIN_WIDTH := 2.6

var _mats: LevelMaterials
var _cache: Dictionary = {}


func _init(mats: LevelMaterials) -> void:
	_mats = mats


## Plant die Läden für die Erdgeschoss-Abschnitte [param fronts] (vom Levelbauer).
## Nur Abschnitte der Art shop/shop2 werden Läden. Ergebnis je Laden:
## {"a", "c", "n", "shop" (Index in SHOPS), "state", "awning", "slot" (Nummer des Abschnitts, ab 1)}.
static func plan(fronts: Array, seed_value: int) -> Array[Dictionary]:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	var order: Array[int] = []
	for i in SHOPS.size():
		order.append(i)
	_shuffle(order, rng)
	var out: Array[Dictionary] = []
	var slot := 0
	var next := 0
	for f in fronts:
		slot += 1
		if not (f["kind"] == &"shop" or f["kind"] == &"shop2"):
			continue
		var a: Vector3 = f["a"]
		var c: Vector3 = f["c"]
		if a.distance_to(c) < MIN_WIDTH:
			continue
		var state := _weighted(rng)
		# Ausleger-Schild der Streudeko sitzt bei jedem dritten Abschnitt am Anfang: dort keine Markise
		var awning := state != "boarded" and slot % 3 != 0 and rng.randf() < AWNING_CHANCE
		out.append({"a": a, "c": c, "n": f["n"], "shop": order[next % order.size()], "state": state, "awning": awning, "slot": slot})
		next += 1
	return out


static func _shuffle(arr: Array[int], rng: RandomNumberGenerator) -> void:
	for i in range(arr.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var t := arr[i]
		arr[i] = arr[j]
		arr[j] = t


static func _weighted(rng: RandomNumberGenerator) -> String:
	var total := 0
	for k in STATES:
		total += int(STATES[k])
	var r := rng.randi_range(0, total - 1)
	for k in STATES:
		r -= int(STATES[k])
		if r < 0:
			return k
	return "intact"


## Abschnitte entlang der Fassade (Meter ab Anfang): Fenster [u0, u1] und Tür [u0, u1].
static func layout_span(width: float) -> Dictionary:
	var door_u1 := width - PILLAR
	var door_u0 := door_u1 - DOOR_W
	return {"window": Vector2(PILLAR, door_u0 - 0.15), "door": Vector2(door_u0, door_u1)}


## Baut alle geplanten Läden unter [param parent] (ohne Kollision).
func build(shops: Array[Dictionary], parent: Node3D) -> void:
	var root := Node3D.new()
	root.name = "Laeden"
	parent.add_child(root)
	var batch := MeshBatcher.new()
	for s in shops:
		_shop(batch, root, s)
	batch.commit(root)


func _shop(batch: MeshBatcher, root: Node3D, s: Dictionary) -> void:
	var info: Dictionary = SHOPS[s["shop"]]
	var a: Vector3 = s["a"]
	var c: Vector3 = s["c"]
	var n: Vector3 = s["n"]
	var d := (c - a).normalized()
	var w := a.distance_to(c)
	var span := layout_span(w)
	var win: Vector2 = span["window"]
	var door: Vector2 = span["door"]
	var state: String = s["state"]
	var metal := _metal()
	var stone := _mats.get_mat(&"concrete")
	# Rahmen und Sockel
	_slab(batch, metal, a, d, n, 0.0, PILLAR, 0.0, SIGN_LO, 0.0, 0.12)
	_slab(batch, metal, a, d, n, w - PILLAR * 0.5, w, 0.0, SIGN_LO, 0.0, 0.12)
	_slab(batch, metal, a, d, n, win.y, door.x, 0.0, SIGN_LO, 0.0, 0.09)
	_slab(batch, stone, a, d, n, win.x, win.y, 0.0, SILL, 0.0, 0.14)
	_slab(batch, metal, a, d, n, win.x, win.y, SILL - 0.04, SILL + 0.02, 0.0, 0.1)
	_slab(batch, metal, a, d, n, win.x, door.y, GLASS_TOP, SIGN_LO, 0.0, 0.1)
	_slab(batch, metal, a, d, n, door.x, door.y, 0.0, 0.04, 0.0, 0.1)
	# Ladenschild
	_slab(batch, _sign_mat(), a, d, n, 0.0, w, SIGN_LO, SIGN_HI, 0.0, 0.16, info["sign"])
	var label := Label3D.new()
	label.text = info["name"]
	label.modulate = info["text"]
	label.outline_size = 0
	label.font_size = 96
	label.double_sided = false
	label.shaded = true
	var text_w := float(String(info["name"]).length()) * 0.55 * 96.0
	label.pixel_size = minf(0.0032, (w * 0.86) / text_w)
	root.add_child(label)
	label.global_position = a + d * (w * 0.5) + n * 0.165 + Vector3(0, (SIGN_LO + SIGN_HI) * 0.5, 0)
	label.rotation.y = atan2(n.x, n.z)
	# Glas mit Innenraum
	var dark := state == "broken" or state == "boarded"
	var mat := _interior(int(s["shop"]), dark)
	_glass(batch, mat, a, d, n, win.x, win.y, SILL + 0.02, GLASS_TOP, 0.05)
	_glass(batch, mat, a, d, n, door.x + 0.06, door.y - 0.06, 0.04, GLASS_TOP - 0.02, 0.05)
	_slab(batch, metal, a, d, n, door.x + 0.06, door.y - 0.06, 1.0, 1.04, 0.05, 0.09)
	match state:
		"shutter":
			var y := 1.1 + float(int(s["slot"]) % 3) * 0.25
			_slab(batch, _mats.get_mat(&"garage"), a, d, n, win.x, win.y, y, GLASS_TOP, 0.11, 0.13)
			_slab(batch, metal, a, d, n, win.x, win.y, GLASS_TOP - 0.02, SIGN_LO, 0.11, 0.2)
		"boarded":
			var k := int(s["slot"])
			var planks := _mats.get_mat(&"wood")
			var yy := SILL + 0.1
			while yy < GLASS_TOP - 0.2:
				var tilt := 0.03 * float((k + int(yy * 10.0)) % 3 - 1)
				_slab(batch, planks, a, d, n, win.x - 0.05, win.y + 0.05, yy + tilt, yy + 0.22 + tilt, 0.11, 0.14)
				yy += 0.34
			_slab(batch, planks, a, d, n, door.x, door.y, 0.3, 0.52, 0.11, 0.14)
			_slab(batch, planks, a, d, n, door.x, door.y, 1.2, 1.42, 0.11, 0.14)
	if s["awning"]:
		_awning(batch, a, d, n, win.x - 0.1, door.y, info["sign"])


## Quader entlang der Fassade: u entlang [param d], y nach oben, t nach außen (Richtung [param n]).
func _slab(batch: MeshBatcher, mat: Material, a: Vector3, d: Vector3, n: Vector3, u0: float, u1: float, y0: float, y1: float, t0: float, t1: float, color: Color = Color.WHITE) -> void:
	var p0 := a + d * u0 + n * t0 + Vector3(0, y0, 0)
	var p1 := a + d * u1 + n * t1 + Vector3(0, y1, 0)
	batch.box(mat, Vector3(minf(p0.x, p1.x), y0, minf(p0.z, p1.z)), Vector3(maxf(p0.x, p1.x), y1, maxf(p0.z, p1.z)), Vector2(1, 1), 63, color)


## Glasfläche mit Innenraum-Shader; Größe in Metern steckt in der Vertexfarbe.
func _glass(batch: MeshBatcher, mat: Material, a: Vector3, d: Vector3, n: Vector3, u0: float, u1: float, y0: float, y1: float, t: float) -> void:
	var q0 := a + d * u0 + n * t
	var q1 := a + d * u1 + n * t
	if (q1 - q0).cross(Vector3.UP).dot(n) < 0.0:
		var tmp := q0
		q0 = q1
		q1 = tmp
	var col := Color((u1 - u0) / 10.0, (y1 - y0) / 5.0, 0.0, 1.0)
	batch.quad(mat, q0 + Vector3(0, y0, 0), q1 + Vector3(0, y0, 0), q1 + Vector3(0, y1, 0), q0 + Vector3(0, y1, 0), n,
		Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0), col)


## Schräge Stoffmarkise mit Volant.
func _awning(batch: MeshBatcher, a: Vector3, d: Vector3, n: Vector3, u0: float, u1: float, accent: Color) -> void:
	var mat := _canvas(accent)
	var top := 2.42
	var low := 2.12
	var out := 1.15
	var q0 := a + d * u0
	var q1 := a + d * u1
	if (q1 - q0).cross(Vector3.UP).dot(n) < 0.0:
		var tmp := q0
		q0 = q1
		q1 = tmp
	var l := u1 - u0
	var r0 := q0 + Vector3(0, top, 0) + n * 0.12
	var r1 := q1 + Vector3(0, top, 0) + n * 0.12
	var f0 := q0 + Vector3(0, low, 0) + n * out
	var f1 := q1 + Vector3(0, low, 0) + n * out
	var up := (n * (top - low) + Vector3.UP * (out - 0.12)).normalized()
	batch.quad(mat, f0, f1, r1, r0, up, Vector2(0, 1), Vector2(l, 1), Vector2(l, 0), Vector2(0, 0))
	batch.quad(mat, f0 + Vector3(0, -0.2, 0), f1 + Vector3(0, -0.2, 0), f1, f0, n, Vector2(0, 1), Vector2(l, 1), Vector2(l, 0.8), Vector2(0, 0.8))


func _metal() -> StandardMaterial3D:
	if not _cache.has("metal"):
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(0.11, 0.115, 0.12)
		m.metallic = 0.7
		m.roughness = 0.45
		_cache["metal"] = m
	return _cache["metal"]


func _sign_mat() -> StandardMaterial3D:
	if not _cache.has("sign"):
		var m := StandardMaterial3D.new()
		m.vertex_color_use_as_albedo = true
		m.roughness = 0.55
		_cache["sign"] = m
	return _cache["sign"]


func _canvas(accent: Color) -> StandardMaterial3D:
	var key := "canvas_" + accent.to_html()
	if not _cache.has(key):
		var img := Image.create(64, 8, true, Image.FORMAT_RGBA8)
		var cream := Color(0.88, 0.85, 0.78)
		for x in 64:
			var c: Color = accent if (x / 8) % 2 == 0 else cream
			for y in 8:
				img.set_pixel(x, y, c.darkened(0.04 * float(y % 3)))
		img.generate_mipmaps()
		var m := StandardMaterial3D.new()
		m.albedo_texture = ImageTexture.create_from_image(img)
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.roughness = 0.9
		m.uv1_scale = Vector3(1.0 / 1.0, 1, 1)
		_cache[key] = m
	return _cache[key]


func _interior(shop: int, dark: bool) -> ShaderMaterial:
	var key := "int_%d_%s" % [shop, dark]
	if not _cache.has(key):
		var info: Dictionary = SHOPS[shop]
		var m := ShaderMaterial.new()
		m.shader = INTERIOR_SHADER
		m.set_shader_parameter("back_tex", _back_wall(shop))
		var front := _painted(INTERIOR_DIR + "%02df.png" % shop)
		if front:
			m.set_shader_parameter("front_tex", front)
			m.set_shader_parameter("has_front", 1.0)
		m.set_shader_parameter("wall_color", info["wall"])
		m.set_shader_parameter("floor_color", info["floor"])
		m.set_shader_parameter("light_color", info["light"])
		m.set_shader_parameter("lit", 0.12 if dark else 1.0)
		m.set_shader_parameter("glass_rough", 0.35 if dark else 0.06)
		m.set_shader_parameter("sill", SILL)
		_cache[key] = m
	return _cache[key]


## Gemaltes Ladenbild aus [constant INTERIOR_DIR] laden; null, wenn es fehlt.
static func _painted(path: String) -> Texture2D:
	if ResourceLoader.exists(path):
		return load(path) as Texture2D
	return null


## Rückwand des Ladens: das gemalte Bild aus [constant INTERIOR_DIR] („00.jpg“ … in der
## Reihenfolge von [constant SHOPS]); fehlt es, eine einfache erzeugte Rückwand.
func _back_wall(shop: int) -> Texture2D:
	var painted := _painted(INTERIOR_DIR + "%02d.jpg" % shop)
	if painted:
		return painted
	var info: Dictionary = SHOPS[shop]
	var rng := RandomNumberGenerator.new()
	rng.seed = 900 + shop
	var W := 256
	var H := 128
	var img := Image.create(W, H, false, Image.FORMAT_RGBA8)
	var wall: Color = info["wall"]
	img.fill(wall)
	var goods: Array = info["goods"]
	var style: String = info["style"]
	var floor_y := int(H * 0.86)
	img.fill_rect(Rect2i(0, floor_y, W, H - floor_y), (info["floor"] as Color).darkened(0.2))
	match style:
		"fridges":
			var x := 6
			while x < W - 40:
				img.fill_rect(Rect2i(x, 18, 36, floor_y - 18), Color(0.85, 0.88, 0.9))
				for r in 5:
					var y := 24 + r * 17
					img.fill_rect(Rect2i(x + 3, y + 12, 30, 2), Color(0.6, 0.62, 0.64))
					var bx := x + 4
					while bx < x + 32:
						img.fill_rect(Rect2i(bx, y + rng.randi_range(0, 3), 3, 12), goods[rng.randi() % goods.size()])
						bx += 4
				x += 42
		"mirrors":
			for i in 4:
				var x := 12 + i * 62
				img.fill_rect(Rect2i(x, 20, 40, 52), Color(0.62, 0.7, 0.76))
				img.fill_rect(Rect2i(x - 2, 74, 44, 6), Color(0.85, 0.85, 0.85))
				img.fill_rect(Rect2i(x + 10, 80, 20, floor_y - 80), goods[0])
		"plants":
			for i in 140:
				var cx := rng.randi_range(0, W)
				var cy := rng.randi_range(40, floor_y)
				var col: Color = goods[rng.randi() % goods.size()]
				var r := rng.randi_range(3, 9)
				img.fill_rect(Rect2i(cx - r, cy - r, r * 2, r * 2), col.darkened(rng.randf_range(0.0, 0.25)))
			img.fill_rect(Rect2i(0, 14, W, 4), Color(0.4, 0.3, 0.2))
		_:
			# Regale
			var rows := 5 if style == "shelves" else 4
			for r in rows:
				var y := 14 + r * int((floor_y - 30) / rows)
				img.fill_rect(Rect2i(0, y + 14, W, 3), Color(0.55, 0.5, 0.45) if style != "shelves" else Color(0.85, 0.85, 0.85))
				var x := 2
				while x < W - 4:
					var gw := rng.randi_range(3, 8)
					var gh := rng.randi_range(6, 13)
					if rng.randf() < 0.85:
						img.fill_rect(Rect2i(x, y + 14 - gh, gw, gh), (goods[rng.randi() % goods.size()] as Color).darkened(rng.randf_range(0.0, 0.2)))
					x += gw + 1
			if style == "menu" or style == "screens" or style == "posters":
				for i in 4:
					var col: Color = Color(0.08, 0.08, 0.09) if style != "posters" else goods[i % goods.size()]
					img.fill_rect(Rect2i(10 + i * 62, 8, 52, 30), col)
					if style == "screens":
						img.fill_rect(Rect2i(13 + i * 62, 11, 46, 24), Color(0.15, 0.4, 0.2).lerp(Color(0.2, 0.3, 0.6), float(i) / 3.0))
					elif style == "menu":
						for l in 5:
							img.fill_rect(Rect2i(14 + i * 62, 12 + l * 5, rng.randi_range(20, 42), 2), Color(0.9, 0.85, 0.7))
			if style in ["counter", "menu", "cafe", "magazines", "crates"]:
				var top := floor_y - 30
				img.fill_rect(Rect2i(20, top, W - 40, floor_y - top), (goods[0] as Color).darkened(0.45) if style != "menu" else Color(0.7, 0.72, 0.75))
				img.fill_rect(Rect2i(20, top, W - 40, 3), Color(0.9, 0.9, 0.9))
				if style == "crates":
					var x := 6
					while x < W - 20:
						img.fill_rect(Rect2i(x, floor_y - 14, 18, 14), goods[rng.randi() % goods.size()])
						x += 20
	img.generate_mipmaps()
	return ImageTexture.create_from_image(img)
