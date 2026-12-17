class_name LevelMaterials
extends RefCounted
## Erzeugt die Materialien des Levels aus Code (wie die prozeduralen Texturen im Original):
## Asphalt, Gehweg, Bordstein, Fassaden mit Fensterraster, Läden, Garagentore, Beton, Metall …
## Platzhalter, bis echte PBR-Texturen (z. B. Poly Haven, CC0) eingesetzt werden.

var _cache: Dictionary = {}


## Ordner für echte Texturen: res://assets/textures/<id>/ (z. B. asphalt). Erkannt werden
## Poly-Haven-Namen (…_diff_…, …_nor_gl_…, …_rough_…) und ambientCG-Namen (…_Color, …_NormalGL, …_Roughness).
const TEXTURE_ROOT := "res://assets/textures"


## Materialien ohne eigenen Texturordner nehmen den eines verwandten Materials.
const ALIASES := {&"curb": &"concrete", &"parapet": &"concrete", &"roof": &"asphalt"}

## Gemalte Fassadenfenster, Fensterumrahmungen und wo sie im Fassadenfeld liegen (linke obere Ecke,
## in Pixeln des 2048er Feldes = 3 × 3 m).
const WINDOW_DIR := "res://assets/textures/facade_windows/"
const WINDOW_VARIANTS := 6
const WINDOW_ORIGIN := Vector2i(464, 280)
## Kantenlänge eines Fassadenfeldes in Pixeln (3 m), also rund 680 Pixel pro Meter.
const FIELD_PX := 2048

## Fassaden: Fototextur (Ordner), Farbton, Meter pro Foto (1, 1,5 oder 3, damit das Feld nahtlos
## kachelt) und Art der Fensterumrahmung (Putz: Stuckrahmen mit Verdachung, Ziegel: Ziegelsturz).
## Die Fotos sind Poly-Haven-Scans (CC0) in 2K aus 4K-Vorlagen.
const FACADES := {
	&"fBrick": [&"facade_brick_wall_001", Color(1, 1, 1), 1.0, &"brick"],
	&"fBrickL": [&"facade_brick_4", Color(1, 1, 1), 1.0, &"brick"],
	&"fPlaster": [&"facade_painted_plaster_wall", Color(1.06, 0.99, 0.88), 3.0, &"plaster"],
	&"fPlasterL": [&"facade_white_plaster_02", Color(1.02, 1.0, 0.97), 3.0, &"plaster"],
	&"fBlue": [&"facade_plaster_grey_04", Color(0.9, 0.97, 1.06), 3.0, &"plaster"],
	&"fGrey": [&"facade_beige_wall_002", Color(1, 1, 1), 3.0, &"plaster"],
}


func get_mat(id: StringName) -> StandardMaterial3D:
	if not _cache.has(id):
		var real: StandardMaterial3D = null
		if FACADES.has(id):
			real = _facade_photo(FACADES[id][0], FACADES[id][1], FACADES[id][2], FACADES[id][3])
		else:
			real = _from_files(id)
			if real == null and ALIASES.has(id):
				real = _from_files(ALIASES[id])
		_cache[id] = real if real else _make(id)
	return _cache[id]


## Sucht in res://assets/textures/<id>/ die Farb-, Normal- und Rauheitstextur.
func _find_maps(id: StringName) -> Dictionary:
	var out := {}
	var dir := DirAccess.open(TEXTURE_ROOT.path_join(String(id)))
	if dir == null:
		return out
	for f in dir.get_files():
		var l := f.to_lower()
		if l.ends_with(".import") or not (l.ends_with(".png") or l.ends_with(".jpg") or l.ends_with(".jpeg") or l.ends_with(".webp")):
			continue
		var path := TEXTURE_ROOT.path_join(String(id)).path_join(f)
		if not ResourceLoader.exists(path):
			continue
		if "_diff" in l or "_color" in l or "albedo" in l or "basecolor" in l:
			out["albedo"] = path
		elif "_nor_gl" in l or "normalgl" in l or ("normal" in l and not "_nor_dx" in l and not out.has("normal")):
			out["normal"] = path
		elif "rough" in l:
			out["rough"] = path
	return out


## Fassade aus Fototextur: ein Feld = 3 × 3 m (2048 Pixel) mit einem Fenster; das Foto wird je nach
## [param photo_m] 1-, 2- oder 3-mal gekachelt. Darauf kommen Fensterumrahmung und gemaltes Fenster
## (Farbe, Normal, Rauheit). Die Bilder werden komprimiert, damit sie wenig Grafikspeicher brauchen.
## Fassade mit echten Fensteröffnungen ([param kind] = &"open": Stuckrahmen ohne gemaltes Fenster)
## oder ohne Fenster ([param kind] = &"plain", fürs Erdgeschoss). Andere Materialien: wie [method get_mat].
func facade(id: StringName, kind: StringName) -> StandardMaterial3D:
	if not FACADES.has(id):
		return get_mat(id)
	var key := StringName("%s_%s" % [id, kind])
	if not _cache.has(key):
		var f: Array = FACADES[id]
		var real := _facade_photo(f[0], f[1], f[2], f[3] if kind == &"open" else &"", false)
		_cache[key] = real if real else get_mat(id)
	return _cache[key]


func _facade_photo(folder: StringName, tint: Color, photo_m: float, surround: StringName, painted_window: bool = true) -> StandardMaterial3D:
	var maps := _find_maps(folder)
	if not maps.has("albedo"):
		return null
	const S := FIELD_PX
	var tile := ceili(float(S) * photo_m / 3.0)
	const K := FIELD_PX / 1024
	var win := Rect2i(304 * K, 208 * K, 416 * K, 528 * K)
	var frame := win.grow(24 * K)
	var reveal := frame.grow(14 * K)
	var sill := Rect2i(win.position.x - 48 * K, win.end.y + 24 * K, win.size.x + 96 * K, 32 * K)
	var albedo := _tile_photo(maps["albedo"], S, tile, Image.FORMAT_RGB8)
	var painted := _window_images(folder) if painted_window else {}
	var deco := _overlay_images(surround) if surround != &"" else {}
	if deco.has("albedo"):
		_stamp(albedo, deco["albedo"], Vector2i.ZERO)
	if painted.is_empty():
		if painted_window:
			_flat_window(albedo, win, frame, reveal, sill)
	else:
		_stamp(albedo, painted["albedo"], WINDOW_ORIGIN)
	albedo.generate_mipmaps()
	_compress(albedo, Image.COMPRESS_SOURCE_SRGB)
	var m := StandardMaterial3D.new()
	m.albedo_texture = ImageTexture.create_from_image(albedo)
	m.albedo_color = tint
	m.vertex_color_use_as_albedo = true
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if maps.has("normal"):
		var n := _tile_photo(maps["normal"], S, tile, Image.FORMAT_RGB8)
		if deco.has("normal"):
			_stamp(n, deco["normal"], Vector2i.ZERO)
		if painted.has("normal"):
			_stamp(n, painted["normal"], WINDOW_ORIGIN)
		elif painted_window:
			n.fill_rect(reveal, Color(0.5, 0.5, 1.0))
			n.fill_rect(sill, Color(0.5, 0.5, 1.0))
		n.generate_mipmaps()
		_compress(n, Image.COMPRESS_SOURCE_NORMAL)
		m.normal_enabled = true
		m.normal_texture = ImageTexture.create_from_image(n)
	if maps.has("rough"):
		var r := _tile_photo(maps["rough"], S, tile, Image.FORMAT_RGB8)
		if painted.has("rough"):
			_stamp(r, painted["rough"], WINDOW_ORIGIN)
		elif painted_window:
			r.fill_rect(frame, Color(0.5, 0.5, 0.5))
			r.fill_rect(win, Color(0.06, 0.06, 0.06))
		r.generate_mipmaps()
		_compress(r, Image.COMPRESS_SOURCE_GENERIC)
		m.roughness_texture = ImageTexture.create_from_image(r)
		m.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
		m.roughness = 1.0
	return m


## Grafikkarten-Kompression (BC/S3TC), wo die Plattform sie anbietet; sonst bleibt das Bild, wie es ist.
static func _compress(img: Image, source: Image.CompressSource) -> void:
	if OS.has_feature("pc") and not OS.has_feature("headless"):
		img.compress(Image.COMPRESS_S3TC, source)


## Fensterumrahmung und Geschossband (surround_<art>.png und _n.png) für das ganze Feld.
func _overlay_images(kind: StringName) -> Dictionary:
	var out := {}
	for pair in [["albedo", ".png"], ["normal", "_n.png"]]:
		var img := _load_rgba(WINDOW_DIR + "surround_%s%s" % [kind, pair[1]])
		if img:
			out[pair[0]] = img
	return out


static func _load_rgba(path: String) -> Image:
	if not ResourceLoader.exists(path):
		return null
	var img := (load(path) as Texture2D).get_image()
	if img.is_compressed():
		img.decompress()
	img.clear_mipmaps()
	img.convert(Image.FORMAT_RGBA8)
	return img


## Einfaches gemaltes Fenster (Ersatz, falls die gemalten Fensterbilder fehlen).
func _flat_window(albedo: Image, win: Rect2i, frame: Rect2i, reveal: Rect2i, sill: Rect2i) -> void:
	albedo.fill_rect(reveal, Color(0.16, 0.15, 0.14))
	albedo.fill_rect(frame, Color(0.86, 0.86, 0.83))
	for y in win.size.y:
		var t := float(y) / float(win.size.y)
		albedo.fill_rect(Rect2i(win.position.x, win.position.y + y, win.size.x, 1), Color(0.1, 0.12, 0.15).lerp(Color(0.34, 0.4, 0.48), (1.0 - t) * 0.8))
	albedo.fill_rect(Rect2i(win.position.x + win.size.x / 2 - 8, win.position.y, 16, win.size.y), Color(0.86, 0.86, 0.83))
	albedo.fill_rect(Rect2i(win.position.x, win.position.y + 176, win.size.x, 16), Color(0.86, 0.86, 0.83))
	albedo.fill_rect(sill, Color(0.62, 0.61, 0.58))


## Gemalte Fenster (Laibung, Rahmen, Vorhänge, Spiegelung) aus [constant WINDOW_DIR]:
## win_<n>.png, win_<n>_n.png (Normal), win_<n>_r.png (Rauheit). Die Variante n hängt von der
## Fassade ab, damit nebeneinanderstehende Häuser verschiedene Vorhänge haben.
func _window_images(folder: StringName) -> Dictionary:
	var out := {}
	var keys: Array = FACADES.keys()
	var variant := 0
	for i in keys.size():
		if FACADES[keys[i]][0] == folder:
			variant = i
			break
	variant = absi(variant + hash(folder)) % WINDOW_VARIANTS
	var base := WINDOW_DIR + "win_%d" % variant
	for pair in [["albedo", ".png"], ["normal", "_n.png"], ["rough", "_r.png"]]:
		var img := _load_rgba(base + pair[1])
		if img:
			out[pair[0]] = img
	if not out.has("albedo"):
		return {}
	return out


## Setzt ein gemaltes Bild (mit Transparenz) bei [param at] ins Fassadenfeld.
func _stamp(dst: Image, src: Image, at: Vector2i) -> void:
	var tmp := dst.duplicate() as Image
	tmp.convert(Image.FORMAT_RGBA8)
	tmp.blend_rect(src, Rect2i(Vector2i.ZERO, src.get_size()), at)
	tmp.convert(dst.get_format())
	dst.copy_from(tmp)


func _tile_photo(path: String, size: int, tile: int, fmt: Image.Format) -> Image:
	var src := (load(path) as Texture2D).get_image()
	if src.is_compressed():
		src.decompress()
	src.clear_mipmaps()
	src.convert(fmt)
	src.resize(tile, tile, Image.INTERPOLATE_BILINEAR)
	var img := Image.create(size, size, false, fmt)
	var n := ceili(float(size) / float(tile))
	for ty in n:
		for tx in n:
			img.blit_rect(src, Rect2i(0, 0, tile, tile), Vector2i(tx * tile, ty * tile))
	return img


## Baut ein PBR-Material aus Dateien im Texturordner, falls vorhanden.
func _from_files(id: StringName) -> StandardMaterial3D:
	var maps := _find_maps(id)
	if not maps.has("albedo"):
		return null
	var m := StandardMaterial3D.new()
	m.albedo_texture = load(maps["albedo"])
	m.vertex_color_use_as_albedo = true
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if maps.has("normal"):
		m.normal_enabled = true
		m.normal_texture = load(maps["normal"])
	if maps.has("rough"):
		m.roughness_texture = load(maps["rough"])
		m.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
		m.roughness = 1.0
	else:
		m.roughness = 0.85
	return m


func _make(id: StringName) -> StandardMaterial3D:
	match id:
		&"asphalt":
			return _noise_mat(Color(0.2, 0.205, 0.21), Color(0.3, 0.3, 0.31), 0.92, 7, 0.06)
		&"walk":
			return _tex_mat(_tiles(Color(0.6, 0.58, 0.55), Color(0.42, 0.41, 0.4), 4, 2), 0.85)
		&"curb", &"concrete":
			return _noise_mat(Color(0.56, 0.55, 0.52), Color(0.68, 0.67, 0.64), 0.9, 3, 0.03)
		&"parapet":
			return _noise_mat(Color(0.48, 0.47, 0.45), Color(0.6, 0.59, 0.56), 0.9, 3, 0.03)
		&"roof":
			return _noise_mat(Color(0.3, 0.3, 0.31), Color(0.4, 0.4, 0.4), 0.95, 5, 0.04)
		&"fBrick":
			return _tex_mat(_facade(Color(0.55, 0.27, 0.2), true), 0.85)
		&"fBrickL":
			return _tex_mat(_facade(Color(0.66, 0.42, 0.32), true), 0.85)
		&"fPlaster":
			return _tex_mat(_facade(Color(0.82, 0.76, 0.62), false), 0.9)
		&"fPlasterL":
			return _tex_mat(_facade(Color(0.88, 0.86, 0.8), false), 0.9)
		&"fBlue":
			return _tex_mat(_facade(Color(0.5, 0.6, 0.68), false), 0.9)
		&"fGrey":
			return _tex_mat(_facade(Color(0.56, 0.56, 0.55), false), 0.9)
		&"shop":
			return _tex_mat(_shop(Color(0.15, 0.32, 0.45)), 0.25, 0.3)
		&"shop2":
			return _tex_mat(_shop(Color(0.5, 0.15, 0.12)), 0.25, 0.3)
		&"garage":
			return _tex_mat(_garage(), 0.6, 0.4)
		&"metal":
			var m := _plain(Color(0.34, 0.36, 0.4), 0.45)
			m.metallic = 0.7
			return m
		&"white":
			return _plain(Color(0.92, 0.9, 0.8), 0.7)
		&"wood":
			return _tex_mat(_planks(), 0.85)
		&"glass":
			var g := _plain(Color(0.1, 0.13, 0.16), 0.05)
			g.metallic = 0.6
			return g
		&"puddle":
			var p := _plain(Color(0.05, 0.06, 0.07, 0.6), 0.02)
			p.metallic = 0.3
			p.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			return p
		&"leaves":
			return _noise_mat(Color(0.2, 0.33, 0.14), Color(0.32, 0.45, 0.2), 0.9, 9, 0.25)
		&"bark":
			return _plain(Color(0.28, 0.21, 0.15), 0.95)
		&"rubber":
			return _plain(Color(0.06, 0.06, 0.06), 0.8)
		&"sand":
			return _noise_mat(Color(0.5, 0.45, 0.33), Color(0.6, 0.55, 0.4), 0.95, 9, 0.2)
		&"lamp_green":
			var l := _plain(Color(0.3, 1.0, 0.45), 0.5)
			l.emission_enabled = true
			l.emission = Color(0.3, 1.0, 0.45)
			l.emission_energy_multiplier = 3.0
			return l
		&"skyline":
			return _plain(Color(0.5, 0.55, 0.62), 1.0)
		_:
			return _plain(Color(0.6, 0.6, 0.6), 0.8)


func _plain(c: Color, rough: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = rough
	m.vertex_color_use_as_albedo = true
	return m


func _tex_mat(img: Image, rough: float, metallic: float = 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	img.generate_mipmaps()
	m.albedo_texture = ImageTexture.create_from_image(img)
	m.roughness = rough
	m.metallic = metallic
	m.vertex_color_use_as_albedo = true
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return m


func _noise_mat(a: Color, b: Color, rough: float, seed_value: int, freq: float) -> StandardMaterial3D:
	var n := FastNoiseLite.new()
	n.seed = seed_value
	n.frequency = freq
	n.fractal_octaves = 4
	var ramp := Gradient.new()
	ramp.set_color(0, a)
	ramp.set_color(1, b)
	var tex := NoiseTexture2D.new()
	tex.width = 256
	tex.height = 256
	tex.seamless = true
	tex.noise = n
	tex.color_ramp = ramp
	tex.generate_mipmaps = true
	var m := StandardMaterial3D.new()
	m.albedo_texture = tex
	m.roughness = rough
	m.vertex_color_use_as_albedo = true
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	var nm := NoiseTexture2D.new()
	nm.width = 256
	nm.height = 256
	nm.seamless = true
	nm.as_normal_map = true
	nm.bump_strength = 2.0
	nm.noise = n
	m.normal_enabled = true
	m.normal_texture = nm
	m.normal_scale = 0.4
	return m


## Ein Fassadenfeld = 3 m breit × 3 m hoch (ein Fenster pro Stockwerk und Achse).
func _facade(wall: Color, brick: bool) -> Image:
	var s := 128
	var img := Image.create(s, s, false, Image.FORMAT_RGBA8)
	var rng := RandomNumberGenerator.new()
	rng.seed = int(wall.r * 1000 + wall.g * 100)
	for y in s:
		for x in s:
			var c := wall
			if brick:
				var row := y / 5
				var off := 6 if row % 2 == 0 else 0
				if y % 5 == 0 or (x + off) % 12 == 0:
					c = wall.lightened(0.25)
				else:
					c = wall.darkened(rng.randf_range(-0.05, 0.12))
			else:
				c = wall.darkened(rng.randf_range(-0.03, 0.06))
			img.set_pixel(x, y, c)
	# Fenster (Glas, Rahmen, Sims)
	var x0 := 38; var x1 := 90; var y0 := 26; var y1 := 92
	for y in range(y0 - 3, y1 + 3):
		for x in range(x0 - 3, x1 + 3):
			img.set_pixel(x, y, Color(0.9, 0.9, 0.88))
	for y in range(y0, y1):
		for x in range(x0, x1):
			var t := float(y - y0) / float(y1 - y0)
			var glass := Color(0.16, 0.2, 0.26).lerp(Color(0.32, 0.38, 0.46), 1.0 - t)
			if x == (x0 + x1) / 2 or x == (x0 + x1) / 2 + 1 or y == y0 + 22:
				glass = Color(0.88, 0.88, 0.86)
			img.set_pixel(x, y, glass)
	for y in range(y1 + 3, y1 + 7):
		for x in range(x0 - 6, x1 + 6):
			img.set_pixel(x, y, Color(0.72, 0.71, 0.68))
	return img


func _shop(accent: Color) -> Image:
	var s := 128
	var img := Image.create(s, s, false, Image.FORMAT_RGBA8)
	for y in s:
		for x in s:
			var c := Color(0.08, 0.1, 0.12).lerp(Color(0.25, 0.3, 0.35), float(y) / s * 0.6)
			if y < 22:
				c = accent
			elif x < 4 or x > s - 5 or y > s - 8 or (x > 62 and x < 66):
				c = Color(0.2, 0.2, 0.22)
			img.set_pixel(x, y, c)
	return img


func _garage() -> Image:
	var s := 128
	var img := Image.create(s, s, false, Image.FORMAT_RGBA8)
	for y in s:
		for x in s:
			var c := Color(0.55, 0.56, 0.55)
			if y % 10 < 2:
				c = Color(0.4, 0.41, 0.4)
			if x < 4 or x > s - 5:
				c = Color(0.3, 0.3, 0.3)
			img.set_pixel(x, y, c)
	return img


func _tiles(a: Color, gap: Color, nx: int, ny: int) -> Image:
	var s := 128
	var img := Image.create(s, s, false, Image.FORMAT_RGBA8)
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	for y in s:
		for x in s:
			var on_gap := (x % (s / nx)) < 2 or (y % (s / ny)) < 2
			img.set_pixel(x, y, gap if on_gap else a.darkened(rng.randf_range(0.0, 0.08)))
	return img


func _planks() -> Image:
	var s := 64
	var img := Image.create(s, s, false, Image.FORMAT_RGBA8)
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	for y in s:
		for x in s:
			var c := Color(0.55, 0.42, 0.26).darkened(rng.randf_range(0.0, 0.1) + 0.05 * sin(x * 0.7))
			if y % 16 == 0:
				c = Color(0.25, 0.18, 0.1)
			img.set_pixel(x, y, c)
	return img
