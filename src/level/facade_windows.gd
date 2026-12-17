class_name FacadeWindows
extends RefCounted
## Echte Fenster in den Obergeschossen: Die Fassade bekommt an jedem Fenster eine Öffnung
## (StreetLevelBuilder lässt sie aus), dahinter sitzen Laibung, weißer Holzrahmen mit Flügeln,
## Kämpfer und Griff, Glas, ein Zimmer mit Vorhängen und außen eine Fensterbank aus Stein.
## Auf einem Teil der Fensterbänke stehen echte Topfpflanzen (Poly Haven, CC0).
##
## Die Fenster liegen genau dort, wo die Fassadentextur ihre Stuckrahmen hat: ein Fenster je
## 3-m-Feld, mittig, 0,77 bis 2,50 m über dem Geschossboden.

## Feldbreite und Geschosshöhe (Meter), wie in der Fassadentextur.
const FIELD := 3.0
## Öffnung im Feld (u von Feldanfang, y über Geschossboden).
const HOLE_U := Vector2(0.78, 2.22)
const HOLE_Y := Vector2(0.77, 2.50)
## Tiefe der Laibung bis zum Rahmen und Tiefe des Zimmers dahinter.
const REVEAL := 0.18
const ROOM := 1.6
## Anteil der Fenster mit Pflanze; nur bis zu dieser Entfernung vom Spielbereich (x).
const PLANT_SHARE := 0.45
## Anteil der Zimmer mit Möbeln an der Rückwand: [Fach, Höhe, Unterkante über Fensterbank oder -1 = Boden].
const FURNISH_SHARE := 0.7
const BACK_ITEMS := [
	["shop/painted_wooden_shelves", 1.7, -1.0], ["shop/steel_frame_shelves_02", 1.8, -1.0],
	["shop/ornate_mirror_01", 0.8, 0.35], ["shop/wall_clock", 0.32, 0.9], ["shop/television_02", 0.5, 0.05],
	["shop/potted_plant_02", 1.2, -1.0],
]
const PLANT_MIN_X := -70.0
const PLANTS := [["shop/potted_plant_04", 0.95], ["shop/anthurium_botany_01", 0.8], ["shop/ceramic_vase_03", 0.9]]

var _mats: LevelMaterials
var _cache: Dictionary = {}


func _init(mats: LevelMaterials) -> void:
	_mats = mats


## Öffnungen einer Fassade der Länge [param length] mit [param floors] Geschossen:
## je Eintrag [u0, u1, y0, y1] (Meter, u ab Fassadenanfang), ab Geschoss [param first]
## (1 = ohne Erdgeschoss, an der Vorderseite liegen dort die Läden).
static func holes(length: float, floors: int, first: int = 1) -> Array:
	var out := []
	for k in range(first, floors):
		var j := 0
		while j * FIELD + HOLE_U.y <= length + 0.001:
			out.append([j * FIELD + HOLE_U.x, j * FIELD + HOLE_U.y, k * FIELD + HOLE_Y.x, k * FIELD + HOLE_Y.y])
			j += 1
	return out


## Baut alle Fenster einer Fassade. [param p]: Fassadenanfang auf der Wandebene, [param d]: Richtung
## entlang der Fassade, [param n]: nach außen. [param seed_value] wählt Vorhänge, Licht und Pflanzen.
func build(batch: MeshBatcher, plant_root: Node3D, p: Vector3, d: Vector3, n: Vector3, hole_list: Array, seed_value: int) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	for h in hole_list:
		_window(batch, plant_root, p, d, n, h, rng)


func _window(batch: MeshBatcher, plant_root: Node3D, p: Vector3, d: Vector3, n: Vector3, h: Array, rng: RandomNumberGenerator) -> void:
	var u0: float = h[0]
	var u1: float = h[1]
	var y0: float = h[2]
	var y1: float = h[3]
	var at := func(u: float, y: float, t: float) -> Vector3: return p + d * u + Vector3.UP * y + n * t
	var reveal := _mat("reveal")
	var frame := _mat("frame")
	# Laibung (Innenseiten der Öffnung)
	_face(batch, reveal, at.call(u0, y0, 0), at.call(u0, y0, -REVEAL), at.call(u0, y1, -REVEAL), at.call(u0, y1, 0), d, n)
	_face(batch, reveal, at.call(u1, y0, -REVEAL), at.call(u1, y0, 0), at.call(u1, y1, 0), at.call(u1, y1, -REVEAL), -d, n)
	_face(batch, reveal, at.call(u0, y1, 0), at.call(u1, y1, 0), at.call(u1, y1, -REVEAL), at.call(u0, y1, -REVEAL), Vector3.DOWN, n)
	_face(batch, reveal, at.call(u0, y0, -REVEAL), at.call(u1, y0, -REVEAL), at.call(u1, y0, 0), at.call(u0, y0, 0), Vector3.UP, n)
	# Fensterbank außen
	_box(batch, _mat("sill"), at, u0 - 0.06, u1 + 0.06, y0 - 0.07, y0 + 0.005, -0.04, 0.07)
	# Rahmen: Blendrahmen, Kämpfer, Pfosten unten, Flügelrahmen
	var t0 := -REVEAL - 0.07
	var t1 := -REVEAL
	var fw := 0.065
	var trans := y1 - 0.5
	var mid := (u0 + u1) * 0.5
	_box(batch, frame, at, u0, u1, y0, y0 + fw, t0, t1)
	_box(batch, frame, at, u0, u1, y1 - fw, y1, t0, t1)
	_box(batch, frame, at, u0, u0 + fw, y0, y1, t0, t1)
	_box(batch, frame, at, u1 - fw, u1, y0, y1, t0, t1)
	_box(batch, frame, at, u0, u1, trans - 0.04, trans + 0.04, t0, t1 + 0.01)
	_box(batch, frame, at, mid - 0.035, mid + 0.035, y0, trans, t0, t1 + 0.01)
	# Flügelrahmen (etwas vorstehend) der beiden unteren Flügel
	for side in [[u0 + fw, mid - 0.035], [mid + 0.035, u1 - fw]]:
		var a: float = side[0]
		var b: float = side[1]
		_box(batch, frame, at, a, b, y0 + fw, y0 + fw + 0.05, t0 + 0.01, t1 + 0.012)
		_box(batch, frame, at, a, b, trans - 0.09, trans - 0.04, t0 + 0.01, t1 + 0.012)
		_box(batch, frame, at, a, a + 0.05, y0 + fw, trans - 0.04, t0 + 0.01, t1 + 0.012)
		_box(batch, frame, at, b - 0.05, b, y0 + fw, trans - 0.04, t0 + 0.01, t1 + 0.012)
	# Griff am rechten Flügel
	_box(batch, _mat("handle"), at, mid + 0.09, mid + 0.11, trans - 0.55, trans - 0.4, t1 + 0.012, t1 + 0.04)
	# Glas
	var gt := t0 + 0.035
	_face(batch, _glass(), at.call(u0, y0, gt), at.call(u1, y0, gt), at.call(u1, y1, gt), at.call(u0, y1, gt), n, n)
	# Zimmer: Rückwand, Seiten, Decke, Boden (dunkel, teils mit warmem Licht)
	var lit := rng.randf() < 0.22
	var wall := _mat("room_lit" if lit else "room")
	var r0 := t0 - 0.01
	var r1 := t0 - ROOM
	var ru0 := u0 - 0.6
	var ru1 := u1 + 0.6
	var fy := y0 - 0.75
	var cy := y1 + 0.35
	_face(batch, wall, at.call(ru0, fy, r1), at.call(ru1, fy, r1), at.call(ru1, cy, r1), at.call(ru0, cy, r1), n, n)
	_face(batch, wall, at.call(ru0, fy, r0), at.call(ru0, fy, r1), at.call(ru0, cy, r1), at.call(ru0, cy, r0), d, n)
	_face(batch, wall, at.call(ru1, fy, r1), at.call(ru1, fy, r0), at.call(ru1, cy, r0), at.call(ru1, cy, r1), -d, n)
	_face(batch, _mat("ceiling_lit" if lit else "ceiling"), at.call(ru0, cy, r0), at.call(ru1, cy, r0), at.call(ru1, cy, r1), at.call(ru0, cy, r1), Vector3.DOWN, n)
	_face(batch, _mat("room_floor"), at.call(ru0, fy, r1), at.call(ru1, fy, r1), at.call(ru1, fy, r0), at.call(ru0, fy, r0), Vector3.UP, n)
	# Einrichtung: echte Modelle (Regal, Spiegel, Uhr, Fernseher, Deckenlampe) nahe am Spielbereich,
	# weiter weg ein gerahmtes Bild an der Rückwand
	var near := plant_root != null and p.x > PLANT_MIN_X
	var placed := false
	if near and rng.randf() < FURNISH_SHARE:
		var spec: Array = BACK_ITEMS[rng.randi_range(0, BACK_ITEMS.size() - 1)]
		var m := ModelSlots.instance_fitted(spec[0], float(spec[1]), rng.randi_range(0, 3), true)
		if m:
			_no_shadow(m)
			plant_root.add_child(m)
			var bu := lerpf(u0 + 0.2, u1 - 0.2, rng.randf())
			var model_y := fy if float(spec[2]) < 0.0 else y0 + float(spec[2])
			m.position = at.call(bu, model_y, r1 + 0.22)
			m.look_at(m.position + n, Vector3.UP)
			m.rotate_object_local(Vector3.UP, PI)
			placed = true
		if rng.randf() < 0.5:
			var lamp := ModelSlots.instance_fitted("shop/modern_ceiling_lamp_01", 0.45, 0, true)
			if lamp:
				_no_shadow(lamp)
				plant_root.add_child(lamp)
				lamp.position = at.call(mid, cy - 0.45, (r0 + r1) * 0.5)
	if not placed and rng.randf() < 0.6:
		var px := lerpf(u0 + 0.1, u1 - 0.6, rng.randf())
		_box(batch, _mat("picture_frame"), at, px, px + 0.5, y0 + 0.55, y0 + 0.92, r1 + 0.001, r1 + 0.025)
		_face(batch, _mat("picture_%d" % rng.randi_range(0, 3)), at.call(px + 0.04, y0 + 0.59, r1 + 0.03), at.call(px + 0.46, y0 + 0.59, r1 + 0.03), at.call(px + 0.46, y0 + 0.88, r1 + 0.03), at.call(px + 0.04, y0 + 0.88, r1 + 0.03), n, n, true)
	# Vorhänge (Stoff mit Falten) links und rechts, teils zugezogen
	var cur := "curtain_%d" % rng.randi_range(0, 4)
	var ct := t0 - 0.08
	var cw := lerpf(0.3, 0.55, rng.randf())
	_curtain(batch, _mat(cur), at, u0 - 0.15, u0 + cw, y0 - 0.3, y1 + 0.1, ct, n)
	cw = lerpf(0.3, 0.55, rng.randf())
	_curtain(batch, _mat(cur), at, u1 - cw, u1 + 0.15, y0 - 0.3, y1 + 0.1, ct, n)
	# Gardinenstange
	_box(batch, _mat("handle"), at, u0 - 0.25, u1 + 0.25, y1 + 0.1, y1 + 0.13, ct - 0.02, ct + 0.01)
	if rng.randf() < 0.3:
		# Rollo halb unten
		var ry := lerpf(trans - 0.1, y1 - 0.2, rng.randf())
		_face(batch, _mat("blind"), at.call(u0 + fw, ry, t0 - 0.02), at.call(u1 - fw, ry, t0 - 0.02), at.call(u1 - fw, y1 - fw, t0 - 0.02), at.call(u0 + fw, y1 - fw, t0 - 0.02), n, n)
	# Pflanze auf der inneren Fensterbank
	_box(batch, _mat("frame"), at, u0 - 0.05, u1 + 0.05, y0 - 0.02, y0 + 0.01, t0 - 0.22, t0)
	if plant_root and rng.randf() < PLANT_SHARE and p.x > PLANT_MIN_X:
		var spec: Array = PLANTS[rng.randi_range(0, PLANTS.size() - 1)]
		var m := ModelSlots.instance_fitted(spec[0], 0.42 * float(spec[1]), rng.randi_range(3, 5), true)
		if m:
			_no_shadow(m)
			plant_root.add_child(m)
			m.position = at.call(lerpf(u0 + 0.3, u1 - 0.3, rng.randf()), y0 + 0.01, t0 - 0.11)
			m.rotation.y = rng.randf() * TAU


# ---------------------------------------------------------------- Geometrie

## Vorhang mit echten Falten: senkrechte Bahnen im Zickzack (Faltentiefe 4–5 cm, etwa alle 9 cm).
func _curtain(batch: MeshBatcher, mat: Material, at: Callable, ua: float, ub: float, ya: float, yb: float, t: float, n: Vector3) -> void:
	var count := maxi(4, int((ub - ua) / 0.11))
	var prev_u := ua
	var prev_t := t
	for i in range(1, count + 1):
		var u := lerpf(ua, ub, float(i) / float(count))
		var tt := t + (0.07 if i % 2 == 1 else 0.0)
		var a: Vector3 = at.call(prev_u, ya, prev_t)
		var b: Vector3 = at.call(u, ya, tt)
		var normal := (b - a).cross(Vector3.UP).normalized()
		if normal.dot(n) < 0.0:
			normal = -normal
		var c: Vector3 = at.call(u, yb, tt)
		var e: Vector3 = at.call(prev_u, yb, prev_t)
		var u_a := (prev_u - ua)
		var u_b := (u - ua)
		if (b - a).cross(c - b).dot(normal) < 0.0:
			batch.quad(mat, a, e, c, b, normal, Vector2(u_a, yb - ya), Vector2(u_a, 0), Vector2(u_b, 0), Vector2(u_b, yb - ya))
		else:
			batch.quad(mat, a, b, c, e, normal, Vector2(u_a, yb - ya), Vector2(u_b, yb - ya), Vector2(u_b, 0), Vector2(u_a, 0))
		prev_u = u
		prev_t = tt


## Viereck mit Normale [param normal]; UV in Metern (bei [param whole] das Bild genau einmal).
func _face(batch: MeshBatcher, mat: Material, a: Vector3, b: Vector3, c: Vector3, e: Vector3, normal: Vector3, _n: Vector3, whole: bool = false) -> void:
	var lx := 1.0 if whole else (b - a).length()
	var ly := 1.0 if whole else (e - a).length()
	var ua := Vector2(0, ly)
	var ub := Vector2(lx, ly)
	var uc := Vector2(lx, 0)
	var ud := Vector2(0, 0)
	if (b - a).cross(c - b).dot(normal) < 0.0:
		batch.quad(mat, a, e, c, b, normal, ua, ud, uc, ub)
	else:
		batch.quad(mat, a, b, c, e, normal, ua, ub, uc, ud)


## Quader im Fensterraum (u, y, t-Bereiche).
func _box(batch: MeshBatcher, mat: Material, at: Callable, u0: float, u1: float, y0: float, y1: float, t0: float, t1: float) -> void:
	var p := func(u: float, y: float, t: float) -> Vector3: return at.call(u, y, t)
	var dd: Vector3 = (p.call(1.0, 0.0, 0.0) - p.call(0.0, 0.0, 0.0)).normalized()
	var nn: Vector3 = (p.call(0.0, 0.0, 1.0) - p.call(0.0, 0.0, 0.0)).normalized()
	_face(batch, mat, p.call(u0, y0, t1), p.call(u1, y0, t1), p.call(u1, y1, t1), p.call(u0, y1, t1), nn, nn)
	_face(batch, mat, p.call(u0, y1, t1), p.call(u1, y1, t1), p.call(u1, y1, t0), p.call(u0, y1, t0), Vector3.UP, nn)
	_face(batch, mat, p.call(u0, y0, t0), p.call(u1, y0, t0), p.call(u1, y0, t1), p.call(u0, y0, t1), Vector3.DOWN, nn)
	_face(batch, mat, p.call(u1, y0, t1), p.call(u1, y0, t0), p.call(u1, y1, t0), p.call(u1, y1, t1), dd, nn)
	_face(batch, mat, p.call(u0, y0, t0), p.call(u0, y0, t1), p.call(u0, y1, t1), p.call(u0, y1, t0), -dd, nn)


static func _no_shadow(n: Node) -> void:
	if n is GeometryInstance3D:
		(n as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for c in n.get_children():
		_no_shadow(c)


# ---------------------------------------------------------------- Materialien

func _glass() -> Material:
	if not _cache.has("glass"):
		var m := ShopInteriors.glass_material(0.22)
		m.albedo_color = Color(0.62, 0.7, 0.76, 0.22)
		m.roughness = 0.02
		_cache["glass"] = m
	return _cache["glass"]


func _mat(key: String) -> Material:
	if _cache.has(key):
		return _cache[key]
	var m := StandardMaterial3D.new()
	match key:
		"frame":
			m.albedo_color = Color(0.9, 0.9, 0.87)
			m.roughness = 0.35
		"handle":
			m.albedo_color = Color(0.75, 0.75, 0.73)
			m.metallic = 0.8
			m.roughness = 0.3
		"reveal":
			var r := _mats._from_files(&"facade_white_plaster_02")
			if r:
				m = r
				m.uv1_scale = Vector3(0.5, 0.5, 1)
			m.albedo_color = Color(0.82, 0.8, 0.76)
		"sill":
			var s := _mats.get_mat(&"concrete")
			m = s.duplicate() as StandardMaterial3D
			m.albedo_color = Color(0.85, 0.83, 0.8)
		"room":
			var w := _mats._from_files(&"facade_white_plaster_02")
			if w:
				m = w.duplicate() as StandardMaterial3D
				m.uv1_scale = Vector3(0.5, 0.5, 1)
			m.albedo_color = Color(0.5, 0.47, 0.43)
			m.roughness = 0.9
		"room_lit":
			m.albedo_color = Color(0.45, 0.37, 0.28)
			m.emission_enabled = true
			m.emission = Color(1.0, 0.78, 0.5)
			m.emission_energy_multiplier = 0.35
			m.roughness = 0.9
		"ceiling":
			m.albedo_color = Color(0.3, 0.29, 0.28)
		"ceiling_lit":
			m.albedo_color = Color(0.6, 0.55, 0.48)
			m.emission_enabled = true
			m.emission = Color(1.0, 0.85, 0.62)
			m.emission_energy_multiplier = 0.6
		"room_floor":
			var f := _mats._from_files(&"floor_diagonal_parquet")
			if f:
				m = f
			m.albedo_color = Color(0.45, 0.42, 0.4)
		"picture_frame":
			m.albedo_color = Color(0.12, 0.1, 0.08)
		"blind":
			m.albedo_color = Color(0.86, 0.84, 0.78)
			m.roughness = 0.8
			m.albedo_texture = _blind_tex()
		_:
			if key.begins_with("curtain_"):
				var cols := [Color(0.92, 0.88, 0.8), Color(0.62, 0.2, 0.18), Color(0.45, 0.55, 0.62), Color(0.96, 0.96, 0.94), Color(0.5, 0.56, 0.4)]
				m.albedo_texture = _curtain_tex()
				m.uv1_scale = Vector3(0.35, 1, 1)
				m.albedo_color = cols[int(key.substr(8)) % cols.size()]
				m.roughness = 0.95
				m.cull_mode = BaseMaterial3D.CULL_DISABLED
			elif key.begins_with("picture_"):
				var pc := [Color(0.35, 0.5, 0.62), Color(0.62, 0.45, 0.3), Color(0.4, 0.55, 0.35), Color(0.7, 0.62, 0.45)]
				m.albedo_color = pc[int(key.substr(8)) % pc.size()]
				m.albedo_texture = _picture_tex()
	_cache[key] = m
	return m


## Stofffalten: senkrechte Helligkeitswellen mit leichter Unregelmäßigkeit.
func _curtain_tex() -> Texture2D:
	if _cache.has("curtain_tex"):
		return _cache["curtain_tex"]
	var w := 256
	var img := Image.create(w, 8, false, Image.FORMAT_RGB8)
	for x in w:
		var t := float(x) / float(w)
		var k := 0.72 + 0.2 * sin(t * TAU * 6.0) + 0.08 * sin(t * TAU * 17.0 + 1.3)
		for y in 8:
			img.set_pixel(x, y, Color(k, k, k))
	img.generate_mipmaps()
	var tex := ImageTexture.create_from_image(img)
	_cache["curtain_tex"] = tex
	return tex


func _blind_tex() -> Texture2D:
	if _cache.has("blind_tex"):
		return _cache["blind_tex"]
	var img := Image.create(8, 64, false, Image.FORMAT_RGB8)
	for y in 64:
		var k := 0.82 + 0.18 * float((y / 4) % 2)
		for x in 8:
			img.set_pixel(x, y, Color(k, k, k))
	img.generate_mipmaps()
	var tex := ImageTexture.create_from_image(img)
	_cache["blind_tex"] = tex
	return tex


## Einfaches Landschaftsbild (Himmel, Hügel) für Bilder an der Zimmerwand.
func _picture_tex() -> Texture2D:
	if _cache.has("picture_tex"):
		return _cache["picture_tex"]
	var img := Image.create(64, 48, false, Image.FORMAT_RGB8)
	for y in 48:
		for x in 64:
			var hill := 30.0 + 6.0 * sin(float(x) * 0.12)
			var c := Color(0.95, 0.95, 0.95) if float(y) < hill else Color(0.55, 0.55, 0.5)
			img.set_pixel(x, y, c.darkened(float(y) / 120.0))
	img.generate_mipmaps()
	var tex := ImageTexture.create_from_image(img)
	_cache["picture_tex"] = tex
	return tex
