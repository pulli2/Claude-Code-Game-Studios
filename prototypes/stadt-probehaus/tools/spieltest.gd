extends SceneTree
## Klettern, Rutschen, Mitfahren und Schalter ohne Bild: godot --headless --fixed-fps 60 -s tools/spieltest.gd
var s: StadtSchule
var p: StadtPlayer
var bad := 0

func _init() -> void: _go.call_deferred()

func _go() -> void:
	s = (load("res://src/schule.tscn") as PackedScene).instantiate()
	root.add_child(s)
	p = s.player
	for i in 30: await physics_frame
	var here := Transform3D.IDENTITY
	var pl: Transform3D = s.frames.spielplatz
	var ki: Transform3D = s.frames.kindergarten
	# Name, Rahmen, Start (Hauskoordinaten), Laufrichtung, Sekunden, erwartete Mindesthöhe über dem Start
	for t: Array in [["Sprossenwand", here, [45.7, 20.0, 0.0], [1, 0], 4.0, 1.0],
			["Klettertau", here, [43.4, 17.0, 0.0], [0, 1], 6.0, 2.5],
			["Boulderwand", here, [35.0, 23.6, 0.0], [0, 1], 6.0, 2.5],
			["Turm: Rampe oder Netz", pl, [10.4, 8.9, 0.0], [0, -1], 5.0, 1.3],
			["Turm: Leiter im Haus", pl, [10.05, 7.4, 1.54], [1, 0], 5.0, 1.9],
			["Kuppel", pl, [4.6, 20.2, 0.0], [0, -1], 7.0, 1.4],
			["Seilpyramide", pl, [12.6, 22.2, 0.0], [0, -1], 8.0, 1.8]]:
		await _put(t[1], t[2])
		var y0 := p.global_position.y
		var top := y0
		_walk(t[1], t[3])
		var was_on := false
		for i in int(t[4] * 60):
			await physics_frame
			top = maxf(top, p.global_position.y)
			was_on = was_on or p.climbing
		_say(was_on and top - y0 >= t[5], "Klettern %-22s Höhe %.2f m, Ende %.1v" % [t[0], top - y0, (t[1] as Transform3D).affine_inverse() * p.global_position])
	for i in p.slides.size():
		var r := p.slides[i]
		var way := ((r[1] - r[0]) * Vector3(1, 0, 1)).normalized()
		await _put(Transform3D.IDENTITY, [r[0].x - way.x * 0.35, -(r[0].z - way.z * 0.35), r[0].y])
		p.rotation.y = atan2(-way.x, -way.z)
		p.auto_dir = way
		var began := -1
		var fast := 0.0
		var ended := -1
		for k in 600:
			await physics_frame
			if p.sliding():
				if began < 0: began = k
				fast = maxf(fast, p._pace)
				p.auto_dir = Vector3.ZERO
			elif began >= 0:
				ended = k
				break
		for k in 40: await physics_frame
		_say(ended > 0 and p.is_on_floor() and p.global_position.distance_to(r[-1]) < 2.5, "Rutsche %d: %.1f s, höchstens %.1f m/s, steht danach %s bei %.2v (Ende %.2v)" % [i, (ended - began) / 60.0, fast, p.is_on_floor(), p.global_position, r[-1]])
	for m: Movable in s.movables:
		var g := m as Spielgeraet
		if g == null or not g.rideable(): continue
		var before := p.global_position
		p.mount(g)
		var way := g.facing()
		p.rotation.y = atan2(-way.x, -way.z)
		var a := INF
		var b := -INF
		var low := INF
		var high := -INF
		for i in 60 * 14:
			p.auto_dir = -p.global_basis.z
			await physics_frame
			a = minf(a, g.state); b = maxf(b, g.state)
			low = minf(low, p.global_position.y); high = maxf(high, p.global_position.y)
		p.leave()
		_say(b - a > 0.15 and low > g.target.global_position.y - 4.0, "Mitfahren %-34s Ausschlag %.0f bis %.0f Grad, Höhe %.2f bis %.2f" % [g.target.name, rad_to_deg(a), rad_to_deg(b), low, high])
		_say(p.global_position.distance_to(before) < 0.1, "  abgestiegen")
	p.auto_dir = Vector3.ZERO
	for m: Movable in s.movables:
		if String(m.target.name).contains("lichtschalter"):
			m.toggle()
			var n := s.lamps.filter(func(l: OmniLight3D) -> bool: return l.has_meta("aus")).size()
			_say(n > 0, "%s schaltet %d Lampen" % [m.target.name, n])
			m.toggle()
	# Kindergarten und Schule: Vorhänge, Spielkästen, Holzeisenbahn
	var shawls := 0
	var trays := 0
	for m: Movable in s.movables:
		var n := String(m.target.name)
		if n.contains("schal_"):
			var a := (m.target as MeshInstance3D).get_aabb().size.x
			m.set_amount(1.0)
			if a * m.target.transform.basis.get_scale().x > 0.7: shawls += 1
			else: _say(false, "%s zieht nicht auf" % n)
			m.set_amount(0.0)
		elif n.contains("kitalade"):
			var at := m.target.position
			m.set_amount(1.0)
			if absf(m.target.position.distance_to(at) - 0.27) < 0.01: trays += 1
			else: _say(false, "%s klemmt" % n)
			m.set_amount(0.0)
	_say(shawls > 20 and trays > 10, "%d Vorhangschals, %d Spielkästen beweglich" % [shawls, trays])
	var engine := s.cars[0]
	var was_at := engine.position
	for m: Movable in s.movables:
		if m.get_parent().get_parent().name == "Holzeisenbahn": m.toggle()
	for i in 240: await physics_frame
	_say(s.train_on and engine.position.distance_to(was_at) > 0.2 and absf(engine.position.y) < 0.001, "Holzeisenbahn fährt, Lok jetzt bei %.2v" % engine.position)
	# Korbwurf: Ball fällt durch den Ring
	var ball: RigidBody3D
	for b: RigidBody3D in s.loose:
		var c := b.get_child(0) as CollisionShape3D
		if c and c.shape is SphereShape3D and is_equal_approx((c.shape as SphereShape3D).radius, 0.121): ball = b
	for y: float in [5.41, 5.6, 5.77, 23.23, 23.4, 23.6]:
		var was: Array = s.score.duplicate()
		ball.sleeping = false
		ball.global_position = Vector3(39.5, 4.0, -y)
		ball.linear_velocity = Vector3.ZERO
		for i in 60: await physics_frame
		print("Ball bei y %.2f: %s -> %s" % [y, was, s.score])
	print("FEHLER ", bad)
	quit(1 if bad else 0)

func _say(good: bool, text: String) -> void:
	if not good: bad += 1
	print("ok     " if good else "FEHLER ", text)

func _put(f: Transform3D, q: Array) -> void:
	p.auto_dir = Vector3.ZERO
	p.global_position = f * Vector3(q[0], q[2] + 0.03, -q[1])
	p.velocity = Vector3.ZERO
	p.climbing = false
	p._rest = 0.0
	for i in 20: await physics_frame

func _walk(f: Transform3D, d: Array) -> void:
	var w := f.basis * Vector3(d[0], 0, -d[1])
	p.rotation.y = atan2(-w.x, -w.z)
	p.auto_dir = w
