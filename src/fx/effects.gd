class_name Effects
extends Node3D
## Kurzlebige Effekte: Mündungsfeuer (Licht + Blitz), Leuchtspuren, Einschläge mit Staub
## und Einschussloch, Blut, Explosionen. Alles aus Grundformen, ohne externe Dateien.

var _flash_mat: StandardMaterial3D
var _tracer_mat: StandardMaterial3D
var _decal_tex: Texture2D
var _decals: Array[Node3D] = []
const MAX_DECALS := 80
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
	_burst(pos + normal * 0.02, normal, Color(0.55, 0.52, 0.48, 0.8), 10, 1.6, 0.5, 0.12)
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
	var dark := Color(0.32, 0.015, 0.02, 0.85)
	_burst(pos, n, dark, 26 if strong else 14, 3.2, 0.35, 0.05)
	_burst(pos, n, Color(0.38, 0.03, 0.03, 0.35), 8, 0.9, 0.6, 0.22)
	if not is_inside_tree():
		return
	var space := get_world_3d().direct_space_state
	var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(pos + n * 0.15, pos + n * blood_reach, 1))
	if not hit.is_empty():
		var dist: float = pos.distance_to(hit["position"])
		var s := lerpf(0.8, 1.8, clampf(dist / blood_reach, 0.0, 1.0)) * (1.3 if strong else 1.0)
		_splat(hit["position"], hit["normal"], s)
	if strong or _blood_rng.randf() < 0.5:
		var below := space.intersect_ray(PhysicsRayQueryParameters3D.create(pos + n * 0.4, pos + n * 0.4 + Vector3.DOWN * 3.0, 1))
		if not below.is_empty():
			_splat(below["position"], below["normal"], _blood_rng.randf_range(0.6, 1.0))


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
	var tex: Array = pool[_blood_rng.randi() % pool.size()]
	var d := Decal.new()
	d.texture_albedo = tex[0]
	if tex[1] != null:
		d.texture_normal = tex[1]
	if tex[2] != null:
		d.texture_orm = tex[2]
	d.albedo_mix = 1.0
	d.size = Vector3(size, 0.16, size)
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


## Blutflecken aus assets/textures/blood/: blood_<wall|floor>_NN_albedo.png mit _normal und _orm.
## Fehlen sie, werden vier einfache Flecken aus Rauschen erzeugt.
func _load_splats() -> Dictionary:
	var out := {"wall": [], "floor": [], "any": []}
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
			var kind := "floor" if fname.begins_with("blood_floor") else "wall"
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
	_burst(pos, Vector3.UP, Color(1.0, 0.6, 0.2, 1.0), 40, 8.0, 0.5, 0.5, true)
	_burst(pos, Vector3.UP, Color(0.15, 0.14, 0.13, 0.7), 30, 3.0, 2.2, 0.9)
	var l := OmniLight3D.new()
	l.light_color = Color(1.0, 0.6, 0.3)
	l.light_energy = 8.0
	l.omni_range = 14.0
	add_child(l)
	l.global_position = pos + Vector3(0, 0.6, 0)
	var tw := create_tween()
	tw.tween_property(l, "light_energy", 0.0, 0.5)
	tw.tween_callback(l.queue_free)


func _burst(pos: Vector3, dir: Vector3, color: Color, amount: int, speed: float, life: float, size: float, additive: bool = false) -> void:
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
	p.gravity = Vector3(0, -6.0 if not additive else 1.0, 0)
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
	m.albedo_texture = Props.soft_dot()
	qm.material = m
	p.mesh = qm
	add_child(p)
	p.global_position = pos
	p.emitting = true
	_expire(p, life + 0.2)


func _expire(n: Node, t: float) -> void:
	get_tree().create_timer(t).timeout.connect(n.queue_free)
