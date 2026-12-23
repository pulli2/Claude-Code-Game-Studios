extends SceneTree
## Klettern, Rutschen, Schaukeln, Karussell, Korbwurf aus Sicht der Spielfigur als Einzelbilder: -- <ordner> <breite> <fps> [nur Teil n]
var s: StadtSchule
var p: StadtPlayer
var folder: String
var every := 5
var ticks := 0
var shots := 0
var full: Vector2i
var pitch := 0.0
var yaw := 0.0
var dry := false

func _init() -> void: _go.call_deferred()

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	folder = a[0]
	every = 60 / int(a[2])
	full = Vector2i(int(a[1]), int(a[1]) * 9 / 16)
	dry = DisplayServer.get_name() == "headless"
	var part := int(a[3]) if a.size() > 3 else 0
	s = (load("res://src/schule.tscn") as PackedScene).instantiate()
	root.add_child(s)
	var e: Environment = s.env.environment
	e.sdfgi_enabled = false
	e.ssr_enabled = false
	e.ssil_enabled = false
	e.ambient_light_energy *= 1.3
	root.msaa_3d = Viewport.MSAA_2X
	p = s.player
	p.eye.attributes = null
	p.eye.make_current()
	p.eye.fov = 78
	RenderingServer.render_loop_enabled = false
	for i in 30: await physics_frame
	if part in [0, 1]:
		shots = 1000
		e.tonemap_exposure = 0.85
		await _turm()
	if part in [0, 2]:
		shots = 2000
		e.tonemap_exposure = 0.85
		await _fahren("spielschaukel_sitz_brett", 5.5, 40.0)
		await _fahren("karussell", 4.0, 0.0)
		await _fahren("wippe", 4.0, 14.0)
	if part in [0, 3]:
		shots = 3000
		e.tonemap_exposure = 1.1
		await _halle()
		e.tonemap_exposure = 1.25
		await _klasse()
	print("Bilder bis ", shots, " Stand ", s.score)
	OS.kill(OS.get_process_id())

func _turm() -> void:
	var f: Transform3D = s.frames.spielplatz
	_stell(f, [10.4, 11.4, 0.0], [10.4, 7.5, 1.6])
	await _settle()
	await _to(f, [10.4, 8.75], [10.4, 7.8, 1.4], 1.6)
	await _to(f, [10.4, 7.0], [10.4, 6.6, 3.2], 3.6)
	await _to(f, [10.05, 7.4], [10.9, 7.4, 2.4], 1.0)
	await _to(f, [11.3, 7.4], [11.4, 7.4, 3.6], 3.2)
	await _to(f, [10.95, 6.85], [10.4, 5.6, 3.6], 0.8)
	await _to(f, [10.4, 6.75], [10.4, 5.0, 3.3], 0.7)
	p.auto_dir = _flat(f, [0, -1])
	yaw = atan2(-p.auto_dir.x, -p.auto_dir.z)
	for i in 60 * 8:
		if p.sliding():
			p.auto_dir = Vector3.ZERO
			pitch = -0.12
		elif p.auto_dir == Vector3.ZERO:
			break
		await _tick(p.sliding())
	yaw = p.rotation.y
	await _wait(0.8)

func _fahren(n: String, sec: float, deg: float) -> void:
	for m: Movable in s.movables:
		var g := m as Spielgeraet
		if g == null or not String(g.target.name).contains(n):
			continue
		p.mount(g)
		if g.kind == "pendel": g.state = deg_to_rad(deg)
		elif g.kind == "kreisel": g.speed = 1.6
		yaw = p.rotation.y
		pitch = -0.08
		await _settle()
		for i in int(sec * 60):
			p.auto_dir = -p.global_basis.z
			await _tick(true)
		p.leave()
		p.auto_dir = Vector3.ZERO
		return

func _halle() -> void:
	var f := Transform3D.IDENTITY
	_stell(f, [38.6, 18.4, 0.0], [39.5, 23.2, 2.9])
	await _settle()
	var ball: RigidBody3D
	for b: RigidBody3D in s.loose:
		var c := b.get_child(0) as CollisionShape3D
		if c and c.shape is SphereShape3D and is_equal_approx((c.shape as SphereShape3D).radius, 0.121):
			ball = b
			break
	for k in 2:
		var from := Vector3(39.0, 1.7, -18.9)
		var goal := Vector3(39.5, 3.12, -23.23)
		var t := 1.15
		ball.sleeping = false
		ball.linear_damp = 0.0
		ball.linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
		ball.angular_velocity = Vector3.ZERO
		ball.global_position = from
		ball.linear_velocity = (goal - from) / t + Vector3.UP * 4.9 * t
		await _wait(1.9)

func _klasse() -> void:
	var f := Transform3D.IDENTITY
	_stell(f, [4.2, 5.2, 0.0], [8.8, 4.3, 1.45])
	await _settle()
	await _wait(0.6)
	for k in 2:
		for m: Movable in s.movables:
			if m.target.name == "Tafelbild" and m.global_position.distance_to(p.global_position) < 6.5:
				m.toggle()
		await _wait(0.8)
	for m: Movable in s.movables:
		if String(m.target.name).ends_with("lichtschalter_klasse_a"): m.toggle()
	await _wait(0.9)
	for m: Movable in s.movables:
		if String(m.target.name).ends_with("lichtschalter_klasse_a"): m.toggle()
	await _wait(0.9)

func _flat(f: Transform3D, d: Array) -> Vector3:
	return f.basis * Vector3(d[0], 0, -d[1])

func _look(at: Vector3) -> void:
	var d := at - (p.global_position + Vector3.UP * 1.68)
	yaw = atan2(-d.x, -d.z)
	pitch = clampf(atan2(d.y, Vector2(d.x, d.z).length()), -1.0, 0.9)

func _stell(f: Transform3D, q: Array, look: Array) -> void:
	p.auto_dir = Vector3.ZERO
	p.global_position = f * s.v(q[0], q[1], q[2] + 0.03)
	p.velocity = Vector3.ZERO
	_look(f * s.v(look[0], look[1], look[2]))
	p.rotation.y = yaw
	p.eye.rotation.x = pitch

## Läuft höchstens sec Sekunden auf den Punkt zu und schaut dabei auf look.
func _to(f: Transform3D, q: Array, look: Array, sec: float) -> void:
	for i in int(sec * 60):
		var d := (f * s.v(q[0], q[1], 0) - p.global_position) * Vector3(1, 0, 1)
		_look(f * s.v(look[0], look[1], look[2]))
		if d.length() < 0.07 and not p.climbing:
			p.auto_dir = Vector3.ZERO
			p.rotation.y = lerp_angle(p.rotation.y, yaw, 0.12)
			if absf(angle_difference(p.rotation.y, yaw)) < 0.08: return
		else:
			p.auto_dir = d.normalized()
			yaw = atan2(-d.x, -d.z)
		await _tick(false)

func _wait(sec: float) -> void:
	for i in int(sec * 60): await _tick(false)

func _settle() -> void:
	for i in 20: await physics_frame
	if dry: return
	await process_frame
	root.size = Vector2i(192, 108)
	for k in 8: RenderingServer.force_draw(false)
	root.size = full
	RenderingServer.force_draw(false)

func _tick(free_yaw: bool) -> void:
	if not free_yaw:
		p.rotation.y = lerp_angle(p.rotation.y, yaw, 0.10)
	p.eye.rotation.x = lerpf(p.eye.rotation.x, pitch, 0.07)
	await physics_frame
	ticks += 1
	if ticks % every: return
	shots += 1
	if dry:
		if shots % 6 == 0: print(shots, " %.2v" % (s.frames.spielplatz.affine_inverse() * p.global_position), " klettert " if p.climbing else "", " rutscht" if p.sliding() else "")
		return
	await process_frame
	RenderingServer.force_draw(false, every / 60.0)
	root.get_texture().get_image().save_jpg("%s/spiel_%05d.jpg" % [folder, shots], 0.92)
