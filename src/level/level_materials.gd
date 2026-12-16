class_name LevelMaterials
extends RefCounted
## Erzeugt die Materialien des Levels aus Code (wie die prozeduralen Texturen im Original):
## Asphalt, Gehweg, Bordstein, Fassaden mit Fensterraster, Läden, Garagentore, Beton, Metall …
## Platzhalter, bis echte PBR-Texturen (z. B. Poly Haven, CC0) eingesetzt werden.

var _cache: Dictionary = {}


## Ordner für echte Texturen: res://assets/textures/<id>/ (z. B. asphalt). Erkannt werden
## Poly-Haven-Namen (…_diff_…, …_nor_gl_…, …_rough_…) und ambientCG-Namen (…_Color, …_NormalGL, …_Roughness).
const TEXTURE_ROOT := "res://assets/textures"


func get_mat(id: StringName) -> StandardMaterial3D:
	if not _cache.has(id):
		var real := _from_files(id)
		_cache[id] = real if real else _make(id)
	return _cache[id]


## Baut ein PBR-Material aus Dateien im Texturordner, falls vorhanden.
func _from_files(id: StringName) -> StandardMaterial3D:
	var dir := DirAccess.open(TEXTURE_ROOT.path_join(String(id)))
	if dir == null:
		return null
	var albedo := ""
	var normal := ""
	var rough := ""
	for f in dir.get_files():
		var l := f.to_lower()
		if l.ends_with(".import") or not (l.ends_with(".png") or l.ends_with(".jpg") or l.ends_with(".jpeg") or l.ends_with(".webp")):
			continue
		var path := TEXTURE_ROOT.path_join(String(id)).path_join(f)
		if "_diff" in l or "_color" in l or "albedo" in l or "basecolor" in l:
			albedo = path
		elif "_nor_gl" in l or "normalgl" in l or ("normal" in l and not "_nor_dx" in l and normal == ""):
			normal = path
		elif "rough" in l:
			rough = path
	if albedo == "" or not ResourceLoader.exists(albedo):
		return null
	var m := StandardMaterial3D.new()
	m.albedo_texture = load(albedo)
	m.vertex_color_use_as_albedo = true
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if normal != "" and ResourceLoader.exists(normal):
		m.normal_enabled = true
		m.normal_texture = load(normal)
	if rough != "" and ResourceLoader.exists(rough):
		m.roughness_texture = load(rough)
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
			var p := _plain(Color(0.06, 0.07, 0.08), 0.02)
			p.metallic = 0.3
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
