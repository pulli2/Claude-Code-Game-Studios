class_name Effects
extends Node3D
## Kurzlebige Effekte: Mündungsfeuer (Licht + Blitz), Leuchtspuren, Einschläge mit Staub
## und Einschussloch, Blut, Explosionen. Alles aus Grundformen, ohne externe Dateien.

const FX_DIR := "res://assets/textures/fx"
var _fx_cache: Dictionary = {}
var _flash_mat: StandardMaterial3D
var _tracer_mat: StandardMaterial3D
var _decal_tex: Texture2D
var _decals: Array[Node3D] = []
const MAX_DECALS := 220
const BLOOD_DIR := "res://assets/textures/blood/"
## Blut anzeigen (Spritzer, Nebel, Flecken an Wand und Boden). Aus: nur Stoffstaub.
var blood_enabled: bool = true
## Wie weit hinter dem Treffer Blut an Wände/Boden spritzt (m).
var blood_reach: float = 2.6
var _splats: Dictionary = {}
var _blood_rng := RandomNumberGenerator.new()


func _ready() -> void:
	_flash_mat = StandardMaterial3D.new()
	_flash_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_flash_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_flash_mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	_flash_mat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	_flash_mat.albedo_texture = Props.soft_dot()
	_flash_mat.albedo_color = Color(1.0, 0.75, 0.35)
	_tracer_mat = StandardMaterial3D.new()
	_tracer_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_tracer_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_tracer_mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	_tracer_mat.albedo_color = Color(1.0, 0.85, 0.5, 0.8)
	var img := Image.create(32, 32, false, Image.FORMAT_RGBA8)
	for y in 32:
		for x in 32:
			var d := Vector2(x - 15.5, y - 15.5).length() / 16.0
			var a := clampf(1.0 - d * 1.3, 0.0, 1.0)
			img.set_pixel(x, y, Color(0.05, 0.05, 0.05, a * (0.95 if d < 0.25 else 0.6)))
	_decal_tex = ImageTexture.create_from_image(img)


## Mündungsfeuer an [param pos] mit Leuchtradius [param range_m].
func muzzle_flash(pos: Vector3, range_m: float) -> void:
	var l := OmniLight3D.new()
	l.light_color = Color(1.0, 0.72, 0.4)
	l.light_energy = 3.0
	l.omni_range = range_m
	l.shadow_enabled = false
	add_child(l)
	l.global_position = pos
	var q := MeshInstance3D.new()
	var qm := QuadMesh.new()
	qm.size = Vector2(0.45, 0.45)
	q.mesh = qm
	q.material_override = _flash_mat
	var shapes := _fx_textures("muzzle")
	if not shapes.is_empty():
		# echtes Mündungsfeuer (Kenney Particle Pack), zufällige Form und Drehung
		var fm := _flash_mat.duplicate() as StandardMaterial3D
		fm.albedo_texture = shapes[randi() % shapes.size()]
		fm.albedo_color = Color(1.0, 0.85, 0.6)
		q.material_override = fm
		qm.size = Vector2(0.55, 0.55)
		q.rotation.z = randf() * TAU
	q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(q)
	q.global_position = pos
	_expire(l, 0.06)
	_expire(q, 0.05)


## Leuchtspur von [param a] nach [param b].
func tracer(a: Vector3, b: Vector3) -> void:
	var len := a.distance_to(b)
	if len < 0.5:
		return
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(0.025, 0.025, minf(len, 6.0))
	mi.mesh = bm
	mi.material_override = _tracer_mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	mi.global_position = a
	mi.look_at_from_position(a, b, Vector3.UP if absf((b - a).normalized().y) < 0.99 else Vector3.RIGHT)
	var tw := create_tween()
	tw.tween_property(mi, "global_position", b, clampf(len / 300.0, 0.03, 0.2))
	tw.tween_callback(mi.queue_free)


## Einschlag an einer Wand: Staubwolke, Funken bei Metall und ein Einschussloch.
func impact(pos: Vector3, normal: Vector3, decal: bool = true) -> void:
	var smoke := _fx_textures("smoke")
	var dirt := _fx_textures("dirt")
	if smoke.is_empty():
		_burst(pos + normal * 0.02, normal, Color(0.55, 0.52, 0.48, 0.8), 10, 1.6, 0.5, 0.12)
	else:
		_burst(pos + normal * 0.02, normal, Color(0.6, 0.57, 0.52, 0.55), 5, 0.9, 0.9, 0.35, false, 0.3, smoke[randi() % smoke.size()])
		_burst(pos + normal * 0.02, normal, Color(0.42, 0.38, 0.33, 0.9), 8, 2.6, 0.45, 0.07, false, 9.0, dirt[randi() % dirt.size()] if not dirt.is_empty() else null)
		var sparks := _fx_textures("spark")
		if not sparks.is_empty() and randf() < 0.35:
			_burst(pos + normal * 0.03, normal, Color(1.0, 0.75, 0.4, 1.0), 6, 4.0, 0.18, 0.08, true, 9.0, sparks[randi() % sparks.size()])
	if decal:
		var d := Decal.new()
		d.texture_albedo = _decal_tex
		d.size = Vector3(0.14, 0.2, 0.14)
		add_child(d)
		d.global_position = pos
		var up := normal
		var side := up.cross(Vector3.FORWARD if absf(up.dot(Vector3.FORWARD)) < 0.9 else Vector3.RIGHT).normalized()
		d.global_basis = Basis(side, up, side.cross(up)).orthonormalized()
		_decals.append(d)
		if _decals.size() > MAX_DECALS:
			var old: Node3D = _decals.pop_front()
			if is_instance_valid(old):
				old.queue_free()


## Treffer an einem Körper. Mit Blut: feiner Nebel, Tropfen und Flecken an Wand und Boden
## hinter dem Getroffenen. Ohne Blut: nur ein kleiner grauer Stoffstaub.
func blood(pos: Vector3, dir: Vector3, strong: bool) -> void:
	var n := dir.normalized()
	if not blood_enabled:
		_burst(pos, n, Color(0.42, 0.4, 0.37, 0.6), 6, 1.2, 0.35, 0.07)
		return
	var dark := Color(0.32, 0.015, 0.02, 0.9)
	# dichter Sprühnebel, schwere Tropfen (fallen schnell) und eine rote Wolke
	_burst(pos, n, dark, 48 if strong else 30, 4.5, 0.45, 0.05)
	_burst(pos, n, Color(0.26, 0.01, 0.01, 0.95), 22 if strong else 14, 3.0, 0.8, 0.035, false, 14.0)
	_burst(pos, -n, dark, 10 if strong else 6, 1.6, 0.35, 0.04)
	_burst(pos, n, Color(0.4, 0.03, 0.03, 0.4), 12, 1.0, 0.8, 0.3)
	if not is_inside_tree():
		return
	var space := get_world_3d().direct_space_state
	# mehrere Spritzer hinter dem Getroffenen (Wand oder Boden), leicht gestreut
	for k in (4 if strong else 3):
		var jit := n + Vector3(_blood_rng.randf_range(-0.35, 0.35), _blood_rng.randf_range(-0.45, 0.2), _blood_rng.randf_range(-0.35, 0.35)) * (0.0 if k == 0 else 1.0)
		jit = jit.normalized()
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(pos + jit * 0.15, pos + jit * blood_reach, 1))
		if not hit.is_empty():
			var dist: float = pos.distance_to(hit["position"])
			var s := lerpf(0.9, 2.0, clampf(dist / blood_reach, 0.0, 1.0)) * (1.35 if strong else 1.0) * (1.0 if k == 0 else 0.7)
			_splat(hit["position"], hit["normal"], s)
	# Tropfen am Boden unter und hinter dem Getroffenen
	for k in (3 if strong else 2):
		var o := n * _blood_rng.randf_range(0.0, 1.2) + Vector3(_blood_rng.randf_range(-0.4, 0.4), 0, _blood_rng.randf_range(-0.4, 0.4))
		var below := space.intersect_ray(PhysicsRayQueryParameters3D.create(pos + o, pos + o + Vector3.DOWN * 3.0, 1))
		if not below.is_empty():
			_splat(below["position"], below["normal"], _blood_rng.randf_range(0.6, 1.3))


## Blutlache, die unter einem Toten langsam größer wird. [param body] ist ein Körperteil
## (z. B. der getroffene Knochen); nach [param delay] Sekunden liegt der Körper still.
func blood_pool(body: Node3D, delay: float = 1.2) -> void:
	if not blood_enabled or not is_inside_tree():
		return
	await get_tree().create_timer(delay).timeout
	if not is_instance_valid(body) or not body.is_inside_tree():
		return
	var p := body.global_position
	var below := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.3, p + Vector3.DOWN * 2.5, 1))
	if below.is_empty():
		return
	if _splats.is_empty():
		_splats = _load_splats()
	var pool: Array = _splats.get("pool", [])
	if pool.is_empty():
		pool = _splats.get("floor", [])
	if pool.is_empty():
		return
	var d := _decal(pool[_blood_rng.randi() % pool.size()], below["position"], below["normal"], 0.3)
	var final := _blood_rng.randf_range(1.6, 2.3)
	var tw := d.create_tween()
	tw.tween_property(d, "size", Vector3(final, 0.2, final), _blood_rng.randf_range(5.0, 8.0)).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)


## Blutfleck als Decal, liegt flach auf der getroffenen Fläche. Waagerechte Flächen bekommen
## Tropfenflecken, Wände gerichtete Spritzer; feuchter Glanz über Normal- und ORM-Karte.
func _splat(at: Vector3, normal: Vector3, size: float) -> void:
	if _splats.is_empty():
		_splats = _load_splats()
	var on_floor := absf(normal.y) > 0.7
	var pool: Array = _splats.get("floor" if on_floor else "wall", [])
	if pool.is_empty():
		pool = _splats.get("any", [])
	if pool.is_empty():
		return
	_decal(pool[_blood_rng.randi() % pool.size()], at, normal, size)


## Legt einen Blut-Decal ([Albedo, Normal, ORM]) flach auf die Fläche und begrenzt die Anzahl.
func _decal(tex: Array, at: Vector3, normal: Vector3, size: float) -> Decal:
	var d := Decal.new()
	d.texture_albedo = tex[0]
	if tex[1] != null:
		d.texture_normal = tex[1]
	if tex[2] != null:
		d.texture_orm = tex[2]
	d.albedo_mix = 1.0
	d.size = Vector3(size, 0.2, size)
	d.normal_fade = 0.3
	add_child(d)
	d.global_position = at
	var up := normal.normalized()
	var side := up.cross(Vector3.FORWARD if absf(up.dot(Vector3.FORWARD)) < 0.9 else Vector3.RIGHT).normalized()
	d.global_basis = Basis(side, up, side.cross(up)).orthonormalized() * Basis(Vector3.UP, _blood_rng.randf() * TAU)
	_decals.append(d)
	if _decals.size() > MAX_DECALS:
		var old: Node3D = _decals.pop_front()
		if is_instance_valid(old):
			old.queue_free()
	return d


## Blutflecken aus assets/textures/blood/: blood_<wall|floor>_NN_albedo.png mit _normal und _orm.
## Fehlen sie, werden vier einfache Flecken aus Rauschen erzeugt.
func _load_splats() -> Dictionary:
	var out := {"wall": [], "floor": [], "pool": [], "any": []}
	var dir := DirAccess.open(BLOOD_DIR)
	if dir != null:
		var seen := {}
		for f in dir.get_files():
			var fname := f.trim_suffix(".import").trim_suffix(".remap")
			if not fname.ends_with("_albedo.png") or seen.has(fname):
				continue
			seen[fname] = true
			var base := BLOOD_DIR + fname.trim_suffix("_albedo.png")
			var alb := load(base + "_albedo.png") as Texture2D
			if alb == null:
				continue
			var nrm: Texture2D = load(base + "_normal.png") if ResourceLoader.exists(base + "_normal.png") else null
			var orm: Texture2D = load(base + "_orm.png") if ResourceLoader.exists(base + "_orm.png") else null
			var kind := "pool" if fname.begins_with("blood_pool") else ("floor" if fname.begins_with("blood_floor") else "wall")
			out[kind].append([alb, nrm, orm])
	if out["wall"].is_empty() and out["floor"].is_empty():
		for i in 4:
			var t := ImageTexture.create_from_image(_make_splat(i))
			out["any"].append([t, null, null])
	return out


## Unregelmäßiger Fleck mit ausgefranstem Rand und einzelnen Tropfen (weiß, Alpha-Maske).
static func _make_splat(seed_value: int) -> Image:
	const S := 128
	var noise := FastNoiseLite.new()
	noise.seed = 7 + seed_value * 31
	noise.frequency = 0.045
	noise.fractal_octaves = 4
	var rng := RandomNumberGenerator.new()
	rng.seed = 100 + seed_value
	var drops: Array[Vector3] = []
	for k in 14:
		var ang := rng.randf() * TAU
		var r := rng.randf_range(0.28, 0.48) * S
		drops.append(Vector3(S * 0.5 + cos(ang) * r, S * 0.5 + sin(ang) * r, rng.randf_range(1.2, 3.8)))
	var img := Image.create(S, S, false, Image.FORMAT_RGBA8)
	for y in S:
		for x in S:
			var p := Vector2(x - S * 0.5, y - S * 0.5)
			var edge := 0.22 * S + noise.get_noise_2d(x, y) * 0.16 * S
			var a := clampf((edge - p.length()) / 3.0, 0.0, 1.0)
			for dp in drops:
				a = maxf(a, clampf(dp.z - Vector2(x - dp.x, y - dp.y).length(), 0.0, 1.0))
			var shade := 0.75 + 0.25 * noise.get_noise_2d(x * 3.0, y * 3.0)
			img.set_pixel(x, y, Color(0.36 * shade, 0.02, 0.02, a * 0.92))
	return img


## Explosion: Feuerball, Rauch, Licht.
func explosion(pos: Vector3) -> void:
	var fire := _fx_textures("fire") + _fx_textures("flame")
	var smoke := _fx_textures("smoke")
	if fire.is_empty():
		_burst(pos, Vector3.UP, Color(1.0, 0.6, 0.2, 1.0), 40, 8.0, 0.5, 0.5, true)
	else:
		for t in fire:
			_burst(pos, Vector3.UP, Color(1.0, 0.5, 0.15, 1.0), 14, 6.0, 0.6, 1.4, true, 6.0, t)
	if smoke.is_empty():
		_burst(pos, Vector3.UP, Color(0.15, 0.14, 0.13, 0.7), 30, 3.0, 2.2, 0.9)
	else:
		for t in smoke:
			_burst(pos, Vector3.UP, Color(0.16, 0.15, 0.14, 0.75), 10, 3.0, 2.6, 1.8, false, -0.6, t)
	var scorch := _fx_textures("scorch")
	if not scorch.is_empty():
		var hit := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(pos + Vector3.UP * 0.5, pos + Vector3.DOWN * 2.0))
		if not hit.is_empty():
			var d := Decal.new()
			d.texture_albedo = scorch[randi() % scorch.size()]
			d.modulate = Color(0.08, 0.07, 0.06)
			d.size = Vector3(3.2, 1.0, 3.2)
			add_child(d)
			d.global_position = hit["position"]
			d.rotation.y = randf() * TAU
			_decals.append(d)
	var l := OmniLight3D.new()
	l.light_color = Color(1.0, 0.6, 0.3)
	l.light_energy = 8.0
	l.omni_range = 14.0
	add_child(l)
	l.global_position = pos + Vector3(0, 0.6, 0)
	var tw := create_tween()
	tw.tween_property(l, "light_energy", 0.0, 0.5)
	tw.tween_callback(l.queue_free)


func _burst(pos: Vector3, dir: Vector3, color: Color, amount: int, speed: float, life: float, size: float, additive: bool = false, fall: float = 6.0, tex: Texture2D = null) -> void:
	var p := CPUParticles3D.new()
	p.one_shot = true
	p.emitting = false
	p.amount = amount
	p.lifetime = life
	p.explosiveness = 0.95
	p.direction = dir
	p.spread = 45.0
	p.initial_velocity_min = speed * 0.4
	p.initial_velocity_max = speed
	p.gravity = Vector3(0, -fall if not additive else 1.0, 0)
	p.scale_amount_min = 0.6
	p.scale_amount_max = 1.4
	var curve := Curve.new()
	curve.add_point(Vector2(0, 1))
	curve.add_point(Vector2(1, 0.2 if not additive else 1.6))
	p.scale_amount_curve = curve
	var g := Gradient.new()
	g.set_color(0, color)
	g.set_color(1, Color(color.r, color.g, color.b, 0.0))
	p.color_ramp = g
	var qm := QuadMesh.new()
	qm.size = Vector2(size, size)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD if additive else BaseMaterial3D.BLEND_MODE_MIX
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.vertex_color_use_as_albedo = true
	m.albedo_texture = tex if tex else Props.soft_dot()
	if tex:
		p.angle_min = 0.0
		p.angle_max = 360.0
	qm.material = m
	p.mesh = qm
	add_child(p)
	p.global_position = pos
	p.emitting = true
	_expire(p, life + 0.2)


## Bilder aus res://assets/textures/fx/ (Kenney Particle Pack), deren Name mit [param prefix] beginnt.
func _fx_textures(prefix: String) -> Array:
	if _fx_cache.has(prefix):
		return _fx_cache[prefix]
	var out := []
	var dir := DirAccess.open(FX_DIR)
	if dir:
		var names := PackedStringArray()
		for f in dir.get_files():
			f = f.trim_suffix(".import")
			if f.begins_with(prefix) and f.get_extension() == "png" and not f in names:
				names.append(f)
		names.sort()
		for f in names:
			var path := FX_DIR.path_join(f)
			var t: Texture2D = load(path) as Texture2D if ResourceLoader.exists(path) else null
			if t == null:
				var img := Image.load_from_file(path)
				if img:
					t = ImageTexture.create_from_image(img)
			if t:
				out.append(t)
	_fx_cache[prefix] = out
	return out


func _expire(n: Node, t: float) -> void:
	get_tree().create_timer(t).timeout.connect(n.queue_free)
