class_name StadtSchule
extends StadtZentrum
## Schulviertel: Grundschule mit Turnhalle und Schulhof, gegenüber Kindergarten und öffentlicher Spielplatz.
## Straße entlang x, Fahrbahn y -13,2 bis -7,2; Schule nach +y, Kindergarten und Spielplatz nach -y.

const G := -0.30 ## Geländehöhe
const KITA := Vector2(19.0, -21.0) ## Ursprung des Kindergartens, um 180 Grad gedreht
const PLATZ := Vector2(49.0, -15.35) ## Ursprung des Spielplatzes, um 180 Grad gedreht

var frames := {}
var score := [12, 9]
var board: Label3D
var bell: AudioStreamPlayer3D


func _ready() -> void:
	room_probes = false
	base()
	var src := load_houses("schule")
	add_child(src)
	frames = {"schule": Transform3D.IDENTITY, "schulhof": Transform3D.IDENTITY, "kindergarten": Transform3D(Basis(Vector3.UP, PI), v(KITA.x, KITA.y, 0)),
		"spielplatz": Transform3D(Basis(Vector3.UP, PI), v(PLATZ.x, PLATZ.y, G))}
	for n: String in frames:
		furnish(data[n], src.find_child(n, true, false), frames[n])
	_road()
	_yard()
	_kita_garden()
	_playground()
	_street_life()
	_town()
	row._flush()
	row._skyline()
	start(8.0, -6.3, G + 0.05, 25.0)
	player.eye.far = 1500.0
	for n: String in frames:
		_play(data[n], frames[n])
	_switches()
	_taps()
	_boards()
	_scoreboard()
	_bell()
	for n: String in ["schule", "kindergarten"]:
		_daylight(data[n], frames[n])
	_train()
	_fish_tank()


# --- Bedienung --------------------------------------------------------------------------------------
## Kletterflächen und Rutschen eines Ortes.
func _play(d: Dictionary, f: Transform3D) -> void:
	for k: Array in d.kletter:
		var shape: Shape3D
		var at := f
		var firm: bool = k[-1]
		if k[0] == "box":
			var q := BoxShape3D.new()
			q.size = Vector3(k[4] - k[1], k[6] - k[3], k[5] - k[2])
			at = f * Transform3D(Basis.IDENTITY, (v(k[1], k[2], k[3]) + v(k[4], k[5], k[6])) / 2.0)
			shape = q
		else:
			var q := ConvexPolygonShape3D.new()
			var pts := PackedVector3Array()
			for p: Array in k[1]:
				pts.append(v(p[0], p[1], p[2]))
			q.points = pts
			shape = q
		var b := StaticBody3D.new()
		b.name = "Kletterbar"
		b.collision_layer = StadtPlayer.CLIMB_LAYER | (1 if firm else 0)
		var c := CollisionShape3D.new()
		c.shape = shape
		b.add_child(c)
		b.transform = at
		add_child(b)
	for r: Array in d.rutschen:
		var line := PackedVector3Array()
		for p: Array in r:
			line.append(f * v(p[0], p[1], p[2]))
		player.slides.append(line)


## Raum (Rechteck in Weltkoordinaten) zu einem Namen aus der Hausdatei.
func _room(n: String) -> AABB:
	for h: String in ["schule", "kindergarten"]:
		var r: Dictionary = data[h].raeume
		if r.has(n):
			var q: Array = r[n]
			var a := AABB(frames[h] * v(q[0], q[1], q[4]), Vector3.ZERO).expand(frames[h] * v(q[2], q[3], q[5]))
			return a.grow(0.15)
	return AABB()


func _switches() -> void:
	for m: Movable in movables:
		var n := String(m.target.name)
		if not n.contains("lichtschalter_"):
			continue
		var room := _room(n.get_slice("lichtschalter_", 1))
		# Die Halle hat in Schule und Kindergarten denselben Namen: Haus über die Lage bestimmen
		if n.ends_with("lichtschalter_halle") and m.global_position.z > 10.0:
			var q: Array = data.kindergarten.raeume.halle
			room = AABB(frames.kindergarten * v(q[0], q[1], q[4]), Vector3.ZERO).expand(frames.kindergarten * v(q[2], q[3], q[5])).grow(0.15)
		var mine: Array[OmniLight3D] = []
		for l: OmniLight3D in lamps:
			if room.has_point(l.position):
				mine.append(l)
		if mine.is_empty():
			push_warning("Schalter ohne Lampen: " + n)
		m.used.connect(func(off: bool) -> void:
			for l in mine:
				if off:
					l.set_meta("aus", true)
				elif l.has_meta("aus"):
					l.remove_meta("aus")
				if l.has_meta("kugel"): # auch die Glaskugel erlischt
					var g: MeshInstance3D = l.get_meta("kugel")
					for i in g.mesh.get_surface_count():
						if g.mesh.surface_get_material(i) == StadtMaterials.get_mat("opalglas"):
							g.set_surface_override_material(i, StadtMaterials.get_mat("opalglas_aus") if off else null))


## Himmelslicht: Flächenleuchte in jedem Fenster, damit Tageslicht gerichtet einfällt und weiche Schatten wirft.
func _daylight(d: Dictionary, f: Transform3D) -> void:
	for q: Array in d.fenster:
		var l := AreaLight3D.new()
		var into_room := v(q[5], q[6], 0)
		var at := v(q[0], q[1], q[2] + q[4] / 2.0) + into_room * 0.09
		l.transform = f * Transform3D(Basis.looking_at(into_room), at)
		l.area_size = Vector2(q[3] - 0.15, q[4] - 0.15)
		l.light_color = Color(0.86, 0.93, 1.0)
		l.light_energy = DAYLIGHT * q[3] * q[4]
		l.light_specular = 0.3
		l.area_range = 9.0
		l.shadow_bias = 0.04
		l.visible = false
		add_child(l)
		panes.append(l)


const DAYLIGHT := 1.0
var panes: Array[AreaLight3D] = []


func cull_lamps() -> void:
	super()
	var cam := get_viewport().get_camera_3d()
	if cam == null or panes.is_empty():
		return
	var c := cam.global_position
	panes.sort_custom(func(a: AreaLight3D, b: AreaLight3D) -> bool: return a.position.distance_squared_to(c) < b.position.distance_squared_to(c))
	for i in panes.size():
		var l := panes[i]
		var near := i < 8 and l.position.distance_to(c) < 13.0 and absf(l.position.y - c.y) < 2.4
		l.visible = near
		var shade := near and i < 6
		if l.shadow_enabled != shade:
			l.shadow_enabled = shade


## Holzeisenbahn im Kindergarten: Bedienen des Tisches startet und stoppt den Zug.
func _train() -> void:
	var q: Array = data.kindergarten.bahn
	var g := Node3D.new()
	g.name = "Holzeisenbahn"
	add_child(g)
	g.transform = frames.kindergarten * Transform3D(Basis.IDENTITY, v(q[0], q[1], q[2]))
	rail = [q[3], q[4]]
	for n: String in ["lok", "wagen_a", "wagen_b"]:
		var m := MeshInstance3D.new()
		m.mesh = _part("bahn_" + n)
		m.visibility_range_end = 14.0
		g.add_child(m)
		cars.append(m)
	var b := Movable.new()
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = Vector3(1.4, 0.10, 0.85)
	c.shape = s
	c.position.y = 0.05
	b.add_child(c)
	var hold := Node3D.new()
	g.add_child(hold)
	hold.add_child(b)
	b.setup(hold, 0.0, Vector3.ZERO)
	b.used.connect(func(on: bool) -> void: train_on = on)
	movables.append(b)
	_roll(0.0)


## Aquarium der Gruppe Fische: Bedienen füttert, dann kommen die Fische an die Oberfläche.
func _fish_tank() -> void:
	var q: Array = data.kindergarten.aquarium
	var g := Node3D.new()
	g.name = "Aquarium"
	add_child(g)
	g.transform = frames.kindergarten * Transform3D(Basis(Vector3.UP, PI), v(q[0], q[1], q[6]))
	tank = Vector3(q[3], q[5], q[4])
	for i in 9:
		var m := MeshInstance3D.new()
		m.mesh = _part("fisch_" + ("a" if i % 3 else "b"))
		m.scale = Vector3.ONE * (0.85 + 0.12 * (i % 4))
		m.visibility_range_end = 12.0
		g.add_child(m)
		fish.append(m)
	var l := OmniLight3D.new()
	l.position = Vector3(tank.x / 2.0, tank.y - 0.05, tank.z / 2.0)
	l.light_color = Color(0.85, 0.96, 1.0)
	l.light_energy = 0.5
	l.omni_range = 1.4
	l.distance_fade_enabled = true
	l.distance_fade_begin = 10.0
	g.add_child(l)
	var b := Movable.new()
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = tank + Vector3.ONE * 0.03
	c.shape = s
	c.position = tank / 2.0
	b.add_child(c)
	var hold := Node3D.new()
	g.add_child(hold)
	hold.add_child(b)
	b.setup(hold, 0.0, Vector3.ZERO)
	b.used.connect(func(on: bool) -> void:
		if on:
			_fed = 9.0
			create_tween().tween_callback(b.toggle.bind(0.1)).set_delay(9.0))
	movables.append(b)
	_swim(0.0)


var tank := Vector3.ONE
var fish: Array[MeshInstance3D] = []
var _fed := 0.0
var _hungry := 0.0
var _swum := 0.0


func _swim(dt: float) -> void:
	_fed = maxf(0.0, _fed - dt)
	_hungry = move_toward(_hungry, 1.0 if _fed > 0.0 else 0.0, dt * 0.5)
	_swum += dt * (1.0 + _hungry * 0.8)
	for i in fish.size():
		var here := _fish_at(i, _swum)
		var way := _fish_at(i, _swum + 0.12) - here
		fish[i].position = here
		if way.length_squared() > 1e-8:
			var size := fish[i].scale
			fish[i].basis = Basis.looking_at(-way.normalized()).rotated(Vector3.UP, 0.10 * sin(_swum * 9.0 + i)).scaled_local(size)


## Schwimmbahn: langgezogene Schleifen in eigener Höhe; beim Füttern steigen alle nach oben.
func _fish_at(i: int, t: float) -> Vector3:
	var w := 0.23 + 0.035 * (i % 4)
	var a := t * w * (1.0 if i % 2 else -1.0) + i * 2.4
	var y := 0.15 + 0.030 * i + 0.022 * sin(t * 0.5 + i * 1.7)
	y = lerpf(y, tank.y - 0.085 - 0.012 * (i % 3), _hungry)
	return Vector3(tank.x * (0.5 + (0.40 - 0.02 * (i % 3)) * sin(a)), y, tank.z * 0.60 + tank.z * (0.13 + 0.03 * (i % 3)) * cos(a * (1.0 + (i % 2))))


var rail: Array = []
var cars: Array[MeshInstance3D] = []
var train_on := false
var _way := 0.9
var _speed := 0.0


func _process(dt: float) -> void:
	super(dt)
	if not fish.is_empty() and player.global_position.distance_to(fish[0].global_position) < 12.0:
		_swim(dt)
	_speed = move_toward(_speed, 0.32 if train_on else 0.0, dt * 0.25)
	if _speed > 0.0:
		_roll(_speed * dt)


func _roll(step: float) -> void:
	_way += step
	for i in cars.size():
		var a := _rail_at(_way - i * 0.083 - 0.026)
		var b := _rail_at(_way - i * 0.083 + 0.026)
		cars[i].position = (a + b) / 2.0
		cars[i].basis = Basis.looking_at(a - b) # Vorderseite der Teile zeigt nach +z


## Punkt auf dem Schienenoval nach s Metern.
func _rail_at(s: float) -> Vector3:
	var a: float = rail[0]
	var r: float = rail[1]
	s = fposmod(s, 4.0 * a + TAU * r)
	if s < 2.0 * a:
		return v(-a + s, -r, 0)
	s -= 2.0 * a
	if s < PI * r:
		return v(a + r * sin(s / r), -r * cos(s / r), 0)
	s -= PI * r
	if s < 2.0 * a:
		return v(a - s, r, 0)
	s -= 2.0 * a
	return v(-a - r * sin(s / r), r * cos(s / r), 0)


## Wasserstrahl unter jedem Hahn, solange der Hebel offen steht.
func _taps() -> void:
	for m: Movable in movables:
		if not String(m.target.name).contains("wasserhahn"):
			continue
		var jet := MeshInstance3D.new()
		var c := CylinderMesh.new()
		c.top_radius = 0.006
		c.bottom_radius = 0.008
		c.height = 0.19
		c.radial_segments = 10
		c.rings = 1
		c.material = StadtMaterials.water(1.0)
		jet.mesh = c
		jet.position = m.closed * Vector3(0, -0.18, 0.138)
		jet.visible = false
		jet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.target.get_parent().add_child(jet)
		m.used.connect(func(on: bool) -> void: jet.visible = on)


## Schultafeln: Bedienen wischt und zeigt das nächste Tafelbild.
func _boards() -> void:
	var pics: Array[Texture2D] = [load("res://assets/bilder/tafel_1.jpg"), load("res://assets/bilder/tafel_2.jpg"), null]
	for p: Array in data.schule.dinge:
		if not String(p[0]).begins_with("bild:tafel"):
			continue
		var g := Node3D.new()
		g.name = "Tafelbild"
		var f := Transform3D(Basis(Vector3.UP, deg_to_rad(p[4])), v(p[1], p[2], p[3]))
		add_child(g)
		g.transform = f * Transform3D(Basis.IDENTITY, Vector3(0, 0, 0.034))
		var q := MeshInstance3D.new()
		var qm := QuadMesh.new()
		qm.size = Vector2(p[5].w, p[5].h)
		var mt := StandardMaterial3D.new()
		mt.roughness = 0.9
		qm.material = mt
		q.mesh = qm
		g.add_child(q)
		var b := Movable.new()
		var c := CollisionShape3D.new()
		var s := BoxShape3D.new()
		s.size = Vector3(p[5].w, p[5].h, 0.03)
		c.shape = s
		b.add_child(c)
		g.add_child(b)
		b.setup(g, 0.0, Vector3.ZERO)
		var at := [0 if p[0] == "bild:tafel_1" else 1]
		var show := func() -> void:
			var t: Texture2D = pics[at[0]]
			mt.albedo_texture = t
			mt.albedo_color = Color.WHITE if t else Color(0.118, 0.227, 0.180)
		show.call()
		b.used.connect(func(_on: bool) -> void:
			at[0] = (at[0] + 1) % pics.size()
			show.call())
		movables.append(b)


## Anzeigetafel zählt Bälle, die von oben durch einen Korb fallen.
func _scoreboard() -> void:
	board = Label3D.new()
	board.font = load("res://assets/schrift/BebasNeue.ttf")
	board.font_size = 160
	board.pixel_size = 0.0024
	board.modulate = Color(1.0, 0.16, 0.08)
	board.outline_size = 0
	board.shaded = false
	var p: Array = data.schule.anzeige
	board.position = v(p[0], p[1], p[2])
	add_child(board)
	_show_score()
	var side := 0
	for m: Array in [[39.5, 5.77, 0], [39.5, 23.23, 1]]:
		var a := Area3D.new()
		var c := CollisionShape3D.new()
		var s := CylinderShape3D.new()
		s.radius = 0.16
		s.height = 0.08
		c.shape = s
		a.add_child(c)
		a.collision_mask = 4
		a.position = v(m[0], m[1], 2.92)
		add_child(a)
		var who: int = m[2]
		a.body_entered.connect(func(b: Node3D) -> void:
			if b is RigidBody3D and (b as RigidBody3D).linear_velocity.y < -0.2:
				score[who] += 2
				_show_score())
		side += 1


func _show_score() -> void:
	board.text = "%02d : %02d" % score


func _bell() -> void:
	bell = AudioStreamPlayer3D.new()
	bell.stream = load("res://assets/klang/schulglocke.wav")
	bell.unit_size = 12.0
	add_child(bell)
	for m: Movable in movables:
		if String(m.target.name).contains("schulglocke"):
			bell.position = m.global_position
			m.used.connect(func(on: bool) -> void:
				if on:
					bell.play()
					create_tween().tween_callback(m.toggle.bind(0.3)).set_delay(0.5))


## Gegenstände, die es nur hier gibt: Globus (drehbar) und Basketball.
func special(n: String, x: float, y: float, z: float, deg: float, o: Dictionary) -> void:
	if n.begins_with("teil:"):
		_loose(n.substr(5), x, y, z, deg, o)
	elif n == "globus":
		_globe(x, y, z, deg)
	else:
		_basketball(x, y, z, deg, o)


## Schulleuchten: Opalglaskugeln am Messingrohr, etwas neutraleres Licht als in den Wohnungen.
func pendant(n: String, x: float, y: float, ceiling: float, energy: float, reach: float, down: float) -> void:
	if n != "hanging_industrial_lamp":
		# Lichtpunkt unter die Leuchte setzen: Flächen dicht am Punkt werden unendlich hell und verderben die Spiegelsonden
		super(n, x, y, ceiling, energy, reach, down + 0.3)
		lamps[-1].light_color = Color(1.0, 0.92, 0.82)
		return
	if _opal == null:
		_opal = _part("opallampe")
	var m := MeshInstance3D.new()
	m.mesh = _opal
	m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	m.position = v(x, y, ceiling)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.visibility_range_end = 45.0
	into.add_child(m)
	lamp(x, y, ceiling - 1.12, energy * 1.35, reach + 1.0)
	lamps[-1].light_color = Color(1.0, 0.93, 0.84)
	lamps[-1].set_meta("kugel", m)


var _parts := {}


## Eigene Kleinteile (Stühle, Spielzeug): mit Masse greifbar, sonst fest.
func _loose(n: String, x: float, y: float, z: float, deg: float, o: Dictionary) -> void:
	if _parts.is_empty():
		var src := (load("res://assets/haus/schulteile.glb") as PackedScene).instantiate() as Node3D
		_dress(src, false)
		for c: MeshInstance3D in src.find_children("*", "MeshInstance3D", true, false):
			_parts[String(c.name)] = [c.mesh, c.mesh.create_convex_shape(true, true)]
		src.free()
	var m := MeshInstance3D.new()
	m.mesh = _parts[n][0]
	var size := m.mesh.get_aabb().size.length()
	m.visibility_range_end = clampf(size * 45.0, 14.0, 40.0)
	var h: Node3D = m
	if o.has("mass"):
		var b := RigidBody3D.new()
		b.mass = o.mass
		b.collision_layer = 4
		b.collision_mask = 1 | 2 | 4
		b.sleeping = true
		var c := CollisionShape3D.new()
		c.shape = _parts[n][1]
		b.add_child(c)
		b.add_child(m)
		loose.append(b)
		h = b
	h.position = v(x, y, z)
	h.rotation.y = deg_to_rad(deg)
	into.add_child(h)


var _opal: Mesh
var _ball: Mesh
var _stand: Mesh


func _part(name_: String) -> Mesh:
	var src := (load("res://assets/haus/schulteile.glb") as PackedScene).instantiate() as Node3D
	_dress(src, false)
	var m := (src.find_child(name_, true, false) as MeshInstance3D).mesh
	src.free()
	return m


func _basketball(x: float, y: float, z: float, deg: float, o: Dictionary) -> void:
	if _ball == null:
		_ball = _part("basketball")
	var m := MeshInstance3D.new()
	m.mesh = _ball
	m.position.y = -0.12
	m.visibility_range_end = 40.0
	var h: Node3D
	if o.has("mass"):
		var b := RigidBody3D.new()
		b.mass = o.mass
		b.collision_layer = 4
		b.collision_mask = 1 | 2 | 4
		b.sleeping = true
		b.physics_material_override = PhysicsMaterial.new()
		b.physics_material_override.bounce = 0.72
		b.angular_damp = 0.8
		b.linear_damp = 0.15
		var c := CollisionShape3D.new()
		var s := SphereShape3D.new()
		s.radius = 0.121
		c.shape = s
		b.add_child(c)
		loose.append(b)
		h = b
	else:
		h = Node3D.new()
	h.add_child(m)
	h.position = v(x, y, z + 0.122)
	h.rotation = Vector3(0.6, deg_to_rad(deg), 0.3)
	into.add_child(h)


func _globe(x: float, y: float, z: float, deg: float) -> void:
	if _stand == null:
		_stand = _part("globusfuss")
	var g := Node3D.new()
	g.position = v(x, y, z)
	g.rotation.y = deg_to_rad(deg)
	into.add_child(g)
	var foot := MeshInstance3D.new()
	foot.mesh = _stand
	g.add_child(foot)
	var ball := MeshInstance3D.new()
	var s := SphereMesh.new()
	s.radius = 0.145
	s.height = 0.29
	var mt := StandardMaterial3D.new()
	mt.albedo_texture = load("res://assets/bilder/globus.jpg")
	mt.roughness = 0.35
	s.material = mt
	ball.mesh = s
	ball.name = "kreisel_p360_globus"
	ball.position.y = 0.265
	ball.rotation.z = deg_to_rad(-23.4)
	g.add_child(ball)
	var b := Spielgeraet.new()
	var c := CollisionShape3D.new()
	var q := SphereShape3D.new()
	q.radius = 0.15
	c.shape = q
	b.add_child(c)
	ball.add_child(b)
	b.setup(ball, 360.0, Vector3.ZERO)
	b.kind = "kreisel"
	movables.append(b)


# --- Gelände ----------------------------------------------------------------------------------------
func _road() -> void:
	box(-95, -13.2, G - 0.4, 125, -7.2, G - 0.12, "asphalt")
	for y: Array in [[-7.2, -5.0], [-15.35, -13.2]]:
		box(-95, y[0], G - 0.4, 125, y[1], G, "gehweg")
	for y: float in [-7.2, -13.34]:
		box(-95, y, G - 0.4, 125, y + 0.14, G + 0.004, "granit")
	for i in 11: # Zebrastreifen vor dem Schultor
		box(11.6, -12.9 + i * 0.52, G - 0.2, 14.8, -12.64 + i * 0.52, G - 0.115, "lack_weiss", false)
	box(-700, -700, G - 1.0, 700, 700, G - 0.45, "asphalt")
	# Höfe zwischen den Häusern liegen fast auf Gehweghöhe, sonst steht das Schulgelände wie ein Podest
	box(-95, -5.0, G - 0.5, 125, 40.2, G - 0.06, "asphalt")
	box(-95, -47.5, G - 0.5, 125, -15.35, G - 0.06, "asphalt")
	# Grundstücke
	box(-3.0, -5.0, G - 0.4, 50.0, -4.0, G - 0.01, "gehweg")
	box(0.0, 13.0, G - 0.4, 32.0, 25.0, G, "hofbelag")
	box(0.0, 25.0, G - 0.4, 47.0, 38.0, G, "hofbelag")
	box(-3.0, -4.0, G - 0.4, 0.0, 40.0, G - 0.02, "kies")
	box(47.0, -4.0, G - 0.4, 50.0, 40.0, G - 0.02, "kies")
	box(0.0, 38.0, G - 0.4, 47.0, 40.0, G - 0.02, "kies")


func _yard() -> void:
	# Vorgarten der Schule: Rasen, Wege, Beete
	lawn(0.3, -4.9, 11.0, 0.0, [[0, -0.7, 11, 0]])
	lawn(15.4, -4.9, 46.9, 0.0, [[15.4, -0.7, 32, 0]])
	lawn(32.0, 0.0, 46.9, 4.0, [])
	box(11.0, -5.0, G - 0.4, 15.4, 0.0, G, "pflaster")
	for q: Array in [[0.3, 10.9], [15.5, 31.8]]:
		_border(q[0], q[1], -0.62, -0.08)
	hedge(16.2, -4.4, 46.4, -4.4, 0.8)
	hedge(0.8, -4.4, 10.4, -4.4, 0.8)
	tree(3.6, -2.6, 40, G, 0.48)
	tree(24.0, -2.7, 190, G, 0.48)
	tree(39.5, -0.6, 90, G, 0.55)
	# Schulhof
	tree(14.5, 22.5, 20, G + 0.30, 0.62)
	tree(23.5, 28.5, 210, G + 0.30, 0.62)
	for q: Array in [[8.4, 36.6, 0], [20.0, 36.8, 0]]:
		put("painted_wooden_bench", q[0], q[1], G, q[2])
	put("metal_trash_can", 12.2, 14.0, G, 0, {"only": ["trash_can", "handle_left", "handle_right", "_lid"]})
	put("metal_trash_can", 29.0, 26.4, G, 40, {"only": ["trash_can", "handle_left", "handle_right", "_lid"]})
	put("football", 34.6, 30.2, G, 0, {"only": ["inflated"], "mass": 0.43})
	put("dirty_football", 16.8, 26.0, G, 0, {"mass": 0.43})
	for q: Array in [[36.0, 35.0], [39.6, 34.2]]:
		_basketball(q[0], q[1], G, 30, {"mass": 0.6})
	hedge(1.0, 37.3, 27.0, 37.3, 1.1)
	for i in 4:
		put("planter_box_0%d" % (i % 3 + 1), 22.8 + i * 1.7, 13.75, G, 0)
	put("standing_chalkboard_01", 9.4, -5.75, G, 170)


func _border(x0: float, x1: float, y0: float, y1: float) -> void:
	box(x0, y0, G - 0.1, x1, y1, G + 0.03, "erde", false)
	var u := x0 + 0.25
	while u < x1 - 0.15:
		var plant: Array = StadtVorort.BEET[rng.randi() % StadtVorort.BEET.size()]
		if plant[1] == "":
			pflanze(plant[0], u, (y0 + y1) / 2.0 + rng.randf_range(-0.1, 0.1), G + 0.02, rng.randf() * 360, plant[2] * rng.randf_range(0.85, 1.15))
		else:
			row._many(plant[0], u, (y0 + y1) / 2.0 + rng.randf_range(-0.1, 0.1), G + 0.02, rng.randf() * 360, {"only": [plant[1]], "scale": plant[2] * rng.randf_range(0.85, 1.15), "fern": true})
		u += 0.46


## Angaben in Gartenkoordinaten des Kindergartens, umgerechnet auf die Welt.
func _k(x: float, y: float) -> Vector2:
	return Vector2(KITA.x - x, KITA.y - y)


func _klawn(x0: float, y0: float, x1: float, y1: float, holes: Array = []) -> void:
	var a := _k(x1, y1)
	var b := _k(x0, y0)
	var hs := []
	for h: Array in holes:
		var p := _k(h[2], h[3])
		var q := _k(h[0], h[1])
		hs.append([p.x, p.y, q.x, q.y])
	lawn(a.x, a.y, b.x, b.y, hs)


func _kput(n: String, x: float, y: float, z: float, deg := 0.0, o := {}) -> void:
	var p := _k(x, y)
	put(n, p.x, p.y, z, deg + 180.0, o)


func _kita_garden() -> void:
	# Vorplatz
	_klawn(-1.5, -5.5, 10.0, 0.0, [[0, -0.7, 9.5, 0]])
	_klawn(14.2, -5.5, 25.5, 0.0, [[14.4, -0.7, 24, 0]])
	var a := _k(14.2, 0.0)
	var b := _k(10.0, -5.65)
	box(a.x, a.y, G - 0.4, b.x, b.y, G, "pflaster")
	var f0 := _k(25.5, -5.5)
	fence(f0.x, -15.55, _k(14.2, 0).x, -15.55, "lack_weiss", G, 0.8)
	fence(_k(10.0, 0).x, -15.55, _k(-1.5, 0).x, -15.55, "lack_weiss", G, 0.8)
	for q: Array in [[0.4, 9.3], [14.6, 23.6]]:
		_border(_k(q[1], 0).x, _k(q[0], 0).x, KITA.y + 0.1, KITA.y + 0.62)
	# Garten
	_klawn(-1.5, 0.0, 0.0, 26.0)
	_klawn(24.0, 0.0, 25.5, 26.0)
	_klawn(0.0, 11.0, 10.4, 26.0, [[2.0, 14.4, 6.4, 18.4]])
	_klawn(10.4, 14.3, 24.0, 26.0)
	_klawn(23.4, 11.0, 24.0, 14.3)
	for q: Array in [[-1.2, 0.5, -1.2, 25.6], [25.2, 0.5, 25.2, 25.6], [-0.6, 25.7, 24.6, 25.7]]:
		var p := _k(q[0], q[1])
		var r := _k(q[2], q[3])
		hedge(p.x, p.y, r.x, r.y, 1.4)
	_kput("wooden_picnic_table", 13.4, 18.4, G, 10)
	_kput("wooden_bucket_01", 3.2, 15.6, G + 0.13, 0, {"scale": 0.55, "mass": 0.6})
	_kput("wooden_bucket_02", 5.0, 17.0, G + 0.13, 0, {"scale": 0.5, "mass": 0.6})
	_kput("trowel_01", 4.0, 16.2, G + 0.14, 40, {"solid": false})
	_kput("rubber_duck_toy", 4.6, 15.4, G + 0.13, 70, {"mass": 0.1, "scale": 1.3})
	_kput("watering_can_metal_01", 21.6, 15.0, G, 30, {"mass": 1.0})
	_kput("tree_stump_01", 18.4, 21.0, G - 0.04, 0, {"scale": 0.8})
	_kput("football", 9.0, 20.0, G, 0, {"only": ["inflated"], "mass": 0.43})
	for i in 3:
		_kput("planter_box_0%d" % (i + 1), 11.4 + i * 1.6, 13.55, -0.05, 0)
	_kput("outdoor_table_chair_set_01", 20.6, 12.7, -0.05, 20)
	for q: Array in [[21.0, 21.4, 0.55], [8.2, 23.2, 0.5]]:
		var p := _k(q[0], q[1])
		tree(p.x, p.y, q[0] * 31.0, G, q[2])
	var t := _k(1.2, -3.2)
	tree(t.x, t.y, 70, G, 0.42)


func _playground() -> void:
	var a := PLATZ.x - 27.0
	# Rasen zwischen den Fallschutzflächen (Angaben in Platzkoordinaten)
	var w := func(x0: float, y0: float, x1: float, y1: float) -> void:
		lawn(PLATZ.x - x1, PLATZ.y - y1, PLATZ.x - x0, PLATZ.y - y0)
	var way := func(x0: float, y0: float, x1: float, y1: float) -> void:
		box(PLATZ.x - x1, PLATZ.y - y1, G - 0.3, PLATZ.x - x0, PLATZ.y - y0, G + 0.004, "kies")
	way.call(12.4, 0.0, 14.6, 2.26)
	way.call(15.14, 2.26, 17.46, 22.34)
	way.call(1.46, 11.74, 15.14, 14.26)
	way.call(14.6, 0.9, 17.46, 2.26)
	w.call(0.0, 0.0, 12.4, 2.26)
	w.call(14.6, 0.0, 27.0, 0.9)
	w.call(17.46, 0.9, 27.0, 2.26)
	w.call(0.0, 2.26, 1.46, 26.0)
	w.call(25.54, 2.26, 27.0, 26.0)
	w.call(17.46, 8.74, 25.54, 11.26)
	w.call(17.46, 17.74, 25.54, 26.0)
	w.call(1.46, 20.54, 9.06, 26.0)
	w.call(7.74, 14.26, 9.06, 20.54)
	w.call(9.06, 22.34, 17.46, 26.0)
	w.call(9.06, 14.26, 15.14, 15.26)
	var y1 := PLATZ.y - 25.7
	hedge(a + 0.3, y1, PLATZ.x - 0.3, y1, 1.6)
	hedge(a + 0.35, PLATZ.y - 0.6, a + 0.35, y1 + 0.6, 1.3)
	hedge(PLATZ.x - 0.35, PLATZ.y - 0.6, PLATZ.x - 0.35, y1 + 0.6, 1.3)
	var p := func(n: String, x: float, y: float, z: float, deg: float, o: Dictionary) -> void:
		put(n, PLATZ.x - x, PLATZ.y - y, G + z, deg + 180.0, o)
	for q: Array in [[9.0, 13.0, 0], [4.0, 13.0, 0], [16.9, 9.8, 90], [16.9, 19.4, 90]]:
		p.call("painted_wooden_bench", q[0], q[1], 0.0, q[2] + 180.0, {})
	p.call("metal_trash_can", 6.6, 13.2, 0.0, 0.0, {"only": ["trash_can", "handle_left", "handle_right", "_lid"]})
	p.call("wooden_picnic_table", 5.2, 23.2, 0.0, 90.0, {})
	for q: Array in [[17.7, 8.2], [24.8, 8.1]]:
		p.call("wooden_bucket_01", q[0], q[1] - 0.2, 0.02, 0.0, {"scale": 0.55, "mass": 0.6})
	p.call("dirty_football", 12.4, 13.0, 0.0, 0.0, {"mass": 0.43})
	for i in 4:
		p.call("tree_stump_01", 10.2 + i * 1.1, 24.4 + 0.3 * (i % 2), -0.03 - 0.05 * (i % 3), i * 70.0, {"scale": 0.42})
	for x: float in [14.9, 26.2]:
		p.call("street_lamp_02", x, 1.3 if x < 20 else 10.0, 0.0, 0.0, {"far": true})
	for q: Array in [[0.95, 5.0, 0.6], [16.3, 24.2, 0.62], [26.1, 20.0, 0.55], [8.4, 21.6, 0.5], [26.0, 1.6, 0.5]]:
		tree(PLATZ.x - q[0], PLATZ.y - q[1], q[0] * 47.0, G, q[2])


func _street_life() -> void:
	for q: Array in [["skoda_octavia", -6.0, -8.2, 90], ["mercedes_sprinter", 27.0, -8.3, 90], ["bmw_e30", 1.0, -12.2, -90], ["skoda_octavia", 24.0, -12.2, -90], ["bmw_e30", 40.0, -8.2, 90], ["skoda_octavia", 52.0, -12.2, -90], ["mercedes_sprinter", -24.0, -12.1, -90], ["bmw_e30", -36.0, -8.2, 90], ["skoda_octavia", 66.0, -8.2, 90]]:
		put(q[0], q[1], q[2], G - 0.12, q[3], {"far": true})
	for x: float in [-40.0, -20.0, 0.0, 20.0, 44.0, 64.0, 84.0]:
		put("street_lamp_01", x, -6.85, G, 0, {"far": true, "scale": 1.2})
	for x: float in [-30.0, -10.0, 34.0, 74.0]:
		tree(x, -14.6, x * 17.0, G, 0.5)
	put("fire_hydrant", 18.4, -5.7, G, 0)
	put("utility_box_01", -4.4, -5.45, G, 0)
	for x: float in [10.9, 15.5]: # Schilder am Überweg
		box(x - 0.025, -6.95, G, x + 0.025, -6.90, G + 2.5, "zink")
		box(x - 0.26, -6.99, G + 1.95, x + 0.26, -6.95, G + 2.47, "lack_blau", false)
		box(x - 0.17, -7.0, G + 2.02, x + 0.17, -6.985, G + 2.36, "lack_weiss", false)


# --- Umgebung ---------------------------------------------------------------------------------------
## Häuserzeilen beiderseits der Straße und um das Viertel, dahinter einfache Baukörper bis zum Horizont.
func _town() -> void:
	var src := (load("res://assets/haus/fern.glb") as PackedScene).instantiate() as Node3D
	_dress(src, false)
	var info := {}
	for d: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://assets/haus/strasse.json")):
		info[d.name] = d
	var names := info.keys()
	var fake := {}
	# [Anfang x, Ende x, Fassadenlinie y, blickt nach -y?, echt?]
	var lines := [[-92.0, -3.2, -5.0, true, true], [50.2, 122.0, -5.0, true, true], [-92.0, -6.8, -15.35, false, true], [49.2, 122.0, -15.35, false, true],
		[-30.0, 76.0, 40.2, true, true], [-32.0, 80.0, -47.5, false, true]]
	for i in range(1, 9):
		lines.append([-330.0, 380.0, 40.2 + i * 34.0 - (6.0 if i % 2 else 0.0), i % 2 == 0, false])
		lines.append([-330.0, 380.0, -47.5 - i * 34.0 + (6.0 if i % 2 else 0.0), i % 2 == 1, false])
	for i in 2:
		for e: Array in [[-330.0, -94.0], [124.0, 380.0]]:
			lines.append([e[0], e[1], -5.0 if i == 0 else -15.35, i == 0, false])
			lines.append([e[0], e[1], 40.2 if i == 0 else -47.5, i == 0, false])
	for l: Array in lines:
		var x: float = l[0]
		var last := ""
		while x < float(l[1]) - 7.0:
			var q := StadtFernhaus.wahl(rng, last)
			var n: String = names[rng.randi() % names.size()] if l[4] else q[0]
			if n == last:
				continue
			var w: float = info[n].W if l[4] else StadtFernhaus.HAUS[n].W
			if x + w > float(l[1]) + 0.1:
				break
			last = n
			var f := Transform3D(Basis.IDENTITY, v(x, l[2], G)) if l[3] else Transform3D(Basis(Vector3.UP, PI), v(x + w, l[2], G))
			x += w
			if not l[4]:
				var key := "%s|%d|%d" % [n, q[1], floori(x / 180.0)]
				if not fake.has(key):
					fake[key] = []
				fake[key].append(f)
				continue
			add_child(StadtFernhaus.rueckwand(n, [f], rng))
			for m: MeshInstance3D in src.find_child("fern_" + n, true, false).get_children():
				var g := MeshInstance3D.new()
				g.mesh = m.mesh
				g.transform = f * m.transform
				g.lod_bias = 0.35
				g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if m.name.ends_with("_zier") else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
				add_child(g)
			var s := BoxShape3D.new()
			s.size = Vector3(w, 12, 11)
			_static(s, f * v(w / 2.0, 5.6, 6.0))
	for key: String in fake:
		add_child(StadtFernhaus.stapel(key.get_slice("|", 0), int(key.get_slice("|", 1)), true, fake[key], rng, true))
	src.free()
