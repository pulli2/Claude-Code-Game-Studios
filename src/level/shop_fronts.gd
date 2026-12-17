class_name ShopFronts
extends RefCounted
## Ladenfronten im Erdgeschoss: Schaufenster aus echtem Glas mit eingerichtetem Ladenraum
## dahinter (ShopInteriors), Ladentür, Rahmen, Sockel, Ladenschild mit Namen und teils Markise.
## Ein Teil der Läden ist im Kampfgebiet verrammelt, halb zugerollt oder zerstört.
## Auswahl deterministisch per Seed.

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
## Läden mit x größer als dieser Wert liegen im Spielbereich und bekommen eine echte Lampe
## (dahinter nur leuchtende Deckenfelder, spart Rechenzeit).
const LIGHT_MIN_X := -25.0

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
	var rooms := ShopInteriors.new(_mats)
	for s in shops:
		_shop(batch, root, s, rooms)
	batch.commit(root)


## Heruntergelassener Rollladen (Modell aus props/rollershutter_window) vor dem Schaufenster,
## Kasten oben auf der Fassade. Gibt false zurück, wenn kein Modell da ist.
func _shutter_model(root: Node3D, a: Vector3, d: Vector3, n: Vector3, win: Vector2, pick: int) -> bool:
	var w := win.y - win.x + 0.16
	var m := ModelSlots.instance_box("props/rollershutter_window", w, GLASS_TOP - SILL + 0.3, pick)
	if m == null:
		return false
	var holder := Node3D.new()
	holder.name = "Rollladen"
	root.add_child(holder)
	holder.position = a + d * ((win.x + win.y) * 0.5) + n * 0.12 + Vector3(0, SILL - 0.04, 0)
	holder.rotation.y = atan2(n.x, n.z)
	holder.add_child(m)
	return true


func _shop(batch: MeshBatcher, root: Node3D, s: Dictionary, rooms: ShopInteriors) -> void:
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
	# Ladenraum hinter der Fassadenöffnung, davor echtes Glas
	var dark := state == "broken" or state == "boarded"
	var lit := not dark
	rooms.build(batch, root, a, d, n, w, win, door, info, lit, int(s["slot"]) * 131 + int(s["shop"]), lit and a.x > LIGHT_MIN_X)
	var glass := _glass_mat(state == "broken")
	_glass(batch, glass, a, d, n, win.x, win.y, SILL + 0.02, GLASS_TOP, 0.05)
	_glass(batch, glass, a, d, n, door.x + 0.06, door.y - 0.06, 0.04, GLASS_TOP - 0.02, 0.05)
	_slab(batch, metal, a, d, n, door.x + 0.06, door.y - 0.06, 1.0, 1.04, 0.05, 0.09)
	# Türrahmen
	_slab(batch, metal, a, d, n, door.x, door.x + 0.06, 0.0, GLASS_TOP, 0.0, 0.09)
	_slab(batch, metal, a, d, n, door.y - 0.06, door.y, 0.0, GLASS_TOP, 0.0, 0.09)
	match state:
		"shutter":
			if not _shutter_model(root, a, d, n, win, int(s["slot"])):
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


## Glasfläche (zur Straße ausgerichtet).
func _glass(batch: MeshBatcher, mat: Material, a: Vector3, d: Vector3, n: Vector3, u0: float, u1: float, y0: float, y1: float, t: float) -> void:
	var q0 := a + d * u0 + n * t
	var q1 := a + d * u1 + n * t
	if (q1 - q0).cross(Vector3.UP).dot(n) < 0.0:
		var tmp := q0
		q0 = q1
		q1 = tmp
	batch.quad(mat, q0 + Vector3(0, y0, 0), q1 + Vector3(0, y0, 0), q1 + Vector3(0, y1, 0), q0 + Vector3(0, y1, 0), n,
		Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0))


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


## Schaufensterglas: klar und spiegelnd; zerstörte Läden mit trübem, verschmutztem Glas.
func _glass_mat(broken: bool) -> StandardMaterial3D:
	var key := "glass_%s" % broken
	if not _cache.has(key):
		var m := ShopInteriors.glass_material(0.4 if broken else 0.1)
		if broken:
			m.albedo_color = Color(0.35, 0.36, 0.34, 0.55)
			m.roughness = 0.5
		_cache[key] = m
	return _cache[key]
