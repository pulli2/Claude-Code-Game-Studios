class_name Effects
extends Node3D
## Kurzlebige Effekte: Mündungsfeuer (Licht + Blitz), Leuchtspuren, Einschläge mit Staub
## und Einschussloch, Blut, Explosionen. Alles aus Grundformen, ohne externe Dateien.

var _flash_mat: StandardMaterial3D
var _tracer_mat: StandardMaterial3D
var _decal_tex: Texture2D
var _decals: Array[Node3D] = []
const MAX_DECALS := 80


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


## Blutspritzer in Schussrichtung.
func blood(pos: Vector3, dir: Vector3, strong: bool) -> void:
	_burst(pos, dir.normalized(), Color(0.45, 0.02, 0.02, 0.9), 18 if strong else 10, 2.4, 0.5, 0.08)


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
