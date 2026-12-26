class_name StadtStrandleute
extends Node3D
## Badegäste am Strand: liegen, sitzen, schwimmen, stehen im Wasser und spielen Ball. Figuren aus tools/strandleute.py.
## Wer am Wasser entlang läuft, gehört zu StadtPassanten (geht), damit alle einander ausweichen.

const GAESTE := ["sf_marine", "sm_blau", "sf_koralle", "sm_rot", "sf_gruen", "sm_gelb", "sf_alt", "sm_alt"]
const SCHWIMMER := ["sm_blau", "sf_marine", "sf_koralle", "sm_gelb", "sm_rot", "sf_gruen"] ## ohne Hut
const LEBENDIG := 110.0 ## bis zu dieser Entfernung bewegt sich das Skelett
const FLUG := 1.45 ## Flugzeit des Balls in s
const TREFFER := 0.55 ## Ballberührung nach Beginn von ball_schlag in s

var p: StadtPassanten
var rng := RandomNumberGenerator.new()
var _alle: Array[Array] = [] ## [Figur, Spieler]
var _bahnen: Array[Dictionary] = []
var _runde: Array[Dictionary] = []
var _ball: Node3D
var _spaziergaenger: Array[Node3D] = []
var _t := 0.0
var _von := 0
var _nach := 1
var _danach := 2
var _takt := 0
var _nr := 0


func _init(passanten: StadtPassanten) -> void:
	p = passanten
	name = "Strandleute"
	rng.seed = 77


## Spaziergänger am Wasser gehören zu StadtPassanten, verlassen den Strand aber mit den anderen.
func spaziert(s: Node3D) -> void:
	_spaziergaenger.append(s)


## Wenn die Straßenlampen angehen, ist der Strand leer; morgens kommen die Gäste zurück. Nur die Bar bleibt besucht.
func feierabend(lampen: bool) -> void:
	set_process(not lampen)
	if _ball:
		_ball.visible = not lampen
	var gaeste: Array[Node3D] = _spaziergaenger.duplicate()
	for q in _alle:
		gaeste.append(q[0])
	for s in gaeste:
		s.visible = not lampen
		s.process_mode = Node.PROCESS_MODE_DISABLED if lampen else Node.PROCESS_MODE_INHERIT # nimmt auch die Körper aus der Physik


func _gast(clip: String, art := "") -> Node3D:
	if art == "":
		art = GAESTE[_nr % GAESTE.size()]
		_nr += 1
	var s := p.person(art, clip, Color.WHITE, rng.randf())
	_alle.append([s, s.find_children("*", "AnimationPlayer", true, false)[0]])
	return s


func _fest(s: Node3D, mass: Vector3, mitte: Vector3) -> void:
	var b := StaticBody3D.new()
	var c := CollisionShape3D.new()
	var q := BoxShape3D.new()
	q.size = mass
	c.shape = q
	c.position = mitte
	b.add_child(c)
	s.add_child(b)


## Auf einer Liege; lage ist die Lage des Möbels, Kopf bei -z.
func liegt(lage: Transform3D) -> void:
	_gast("liegen_liege").transform = lage * Transform3D(Basis(), Vector3(0, 0.375, -0.13))


## Auf einem Handtuch, Kopf bei -z. art: 0 Rücken, 1 Bauch, 2 sitzt.
func auf_tuch(lage: Transform3D, art: int) -> void:
	var s := _gast(["liegen_ruecken", "liegen_bauch", "sitzen_sand"][art])
	s.transform = lage * Transform3D(Basis(), Vector3(0, 0.02, [0.02, 0.10, -0.25][art]))
	_fest(s, Vector3(0.6, 0.3 if art < 2 else 0.8, 1.6 if art < 2 else 0.9), Vector3(0, 0.15 if art < 2 else 0.4, 0))


## Steht am Strand oder im Wasser, blickt in Richtung ziel.
func steht(clip: String, x: float, y: float, ziel: Vector2, art := "") -> Node3D:
	var s := _gast(clip, art)
	s.position = StadtKueste.v(x, y, StadtKueste.land(x, y))
	s.rotation.y = atan2(ziel.x - x, -(ziel.y - y))
	p._koerper(s, 0.26, 1.7)
	return s


## Schwimmt eine Ellipse um x, y (Halbachsen a quer zum Ufer, b längs).
func schwimmt(art: String, x: float, y: float, a: float, b: float, kraul: bool, anfang: float, rueck := false) -> void:
	var c := Curve3D.new()
	c.bake_interval = 0.5
	for i in 25:
		var w := TAU * i / 24.0 * (-1.0 if rueck else 1.0)
		var t := Vector3(-sin(w) * a, 0, -cos(w) * b) * (TAU / 24.0 / 3.0) * (-1.0 if rueck else 1.0)
		c.add_point(StadtKueste.v(x + cos(w) * a, y + sin(w) * b, 0.0), -t, t)
	_bahnen.append({"node": _gast("kraulen" if kraul else "schwimmen", art), "weg": c, "s": anfang * c.get_baked_length(), "v": 1.05 if kraul else 0.62})


## Vier Leute im Kreis spielen sich den Ball zu.
func ballspiel(x: float, y: float, r: float) -> void:
	for i in 4:
		var w := TAU * (i + 0.35) / 4.0
		var s := steht("ball_bereit", x + cos(w) * r, y + sin(w) * r, Vector2(x, y), ["sm_rot", "sf_koralle", "sm_gelb", "sf_marine"][i])
		_runde.append({"node": s, "spieler": _alle[-1][1], "h": 1.98 if i % 2 == 0 else 1.90, "schlag": false})
		(_alle[-1][1] as AnimationPlayer).get_animation("ball_schlag").loop_mode = Animation.LOOP_NONE
	_ball = Node3D.new()
	var m := MeshInstance3D.new()
	var k := SphereMesh.new()
	k.radius = 0.105
	k.height = 0.21
	k.radial_segments = 32
	k.rings = 16
	m.mesh = k
	var st := ShaderMaterial.new()
	st.shader = load("res://src/shaders/strandball.gdshader")
	m.material_override = st
	m.visibility_range_end = 190.0
	_ball.add_child(m)
	add_child(_ball)


func _hand(i: int) -> Vector3:
	var s := _runde[i].node as Node3D
	return s.position + s.basis.z * 0.24 + Vector3(0, _runde[i].h, 0)


func _process(dt: float) -> void:
	_takt += 1
	var cam := get_viewport().get_camera_3d()
	var auge := cam.global_position if cam else Vector3.ZERO
	for i in range(_takt % 12, _alle.size(), 12):
		(_alle[i][1] as AnimationPlayer).active = auge.distance_squared_to((_alle[i][0] as Node3D).position) < LEBENDIG * LEBENDIG
	for b in _bahnen:
		var c := b.weg as Curve3D
		b.s = fposmod(b.s + b.v * dt, c.get_baked_length())
		var a := c.sample_baked(b.s, true)
		var d := c.sample_baked(fposmod(b.s + 0.5, c.get_baked_length()), true) - a
		var n := b.node as Node3D
		n.position = a + Vector3(0, StadtKueste.WASSER + 0.02 * sin(b.s * 1.7), 0)
		n.rotation.y = atan2(d.x, d.z)
	if _ball:
		_spiel(dt)


func _spiel(dt: float) -> void:
	_t += dt
	if _t >= FLUG:
		_t = fmod(_t, FLUG)
		_von = _nach
		_nach = _danach
		_danach = (_nach + 1 + rng.randi() % 3) % 4
	var a := _hand(_von)
	var b := _hand(_nach)
	var u := _t / FLUG
	_ball.position = a.lerp(b, u) + Vector3(0, 0.5 * 9.81 * FLUG * FLUG * u * (1.0 - u), 0)
	var quer := (b - a).cross(Vector3.UP).normalized()
	_ball.rotate(quer, -dt * 4.0)
	for i in 4:
		var q := _runde[i]
		var s := q.spieler as AnimationPlayer
		if i == _nach and _t >= FLUG - TREFFER and not q.schlag:
			s.play("ball_schlag", 0.12)
			q.schlag = true
		elif q.schlag and i != _nach and not s.is_playing():
			s.play("ball_bereit", 0.25)
			q.schlag = false
		var hin := (_hand(_von) if i == _nach else _ball.position) - (q.node as Node3D).position # wer dran ist, sieht zum Absender, sonst dem Ball nach
		(q.node as Node3D).rotation.y = lerp_angle((q.node as Node3D).rotation.y, atan2(hin.x, hin.z), minf(1.0, dt * 2.5)) if hin.length() > 2.0 else (q.node as Node3D).rotation.y
