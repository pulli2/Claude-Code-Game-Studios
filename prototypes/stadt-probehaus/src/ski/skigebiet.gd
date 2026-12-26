class_name Skigebiet
extends Node3D
## Skigebiet am Bergdorf: Lift, Pisten, Hütte, Verleih, Dorfplatz, Fahrzeuge, Schneekanonen, Fahrgäste.
## Aufstellung aus src/ski/plan.json (tools/ski_plan.py). Knoten steht im lokalen Raum des Bergdorfs (x Osten, -z bergauf).
## Skigebiet.neu(gelaende) liefert den Knoten fertig verschoben für die Weltkoordinaten der Szene zentrum.

const URSPRUNG := Vector3(2790, 0, -745)
const ZELLE := 90.0 ## Kantenlänge der Gruppen gleicher Teile, damit ferne Gruppen wegfallen
const WEIT := {"rand": 420.0, "netzzaun": 260.0, "holzzaun": 260.0, "lawinenzaun": 1500.0, "haufen": 500.0, "gipfelkreuz": 1800.0, "piste": 320.0, "zielbogen": 900.0, "stand": 700.0, "kasse": 700.0}
const OHNE_KOERPER := ["rand", "fahne", "schlitten", "netzzaun"]

var gelaende: Terrain3D
var plan := {}
var lift: SkiLift
var leute: SkiLeute
var raupe: SchneeFahrzeug
var _kette := PackedVector2Array()
var _kettenlaenge := 0.0
var _raupenweg: Curve3D
var _raupe_s := 0.0
var _raupe_vor := true
var _rohre: Array[Node3D] = []
var _nebel: Array[GPUParticles3D] = []


static func neu(t: Terrain3D) -> Skigebiet:
	var s := Skigebiet.new()
	s.name = "Skigebiet"
	s.gelaende = t
	s.position = URSPRUNG
	s.rotation.y = -PI / 2.0
	return s


## Geländehöhe an einem Punkt des lokalen Raums.
func hoehe(x: float, z: float) -> float:
	return Bergland.hoehe(gelaende, URSPRUNG.x - z, URSPRUNG.z + x)


func _ready() -> void:
	plan = JSON.parse_string(FileAccess.get_file_as_string("res://src/ski/plan.json"))
	gelaende.material.set_shader_param("t_piste", load("res://assets/ski/piste.res"))
	gelaende.material.set_shader_param("t_tritt", load("res://assets/ski/tex/tritt.png"))
	gelaende.material.set_shader_param("piste_an", 1.0)
	lift = SkiLift.new(plan)
	add_child(lift)
	for n: String in ["huette", "verleih"]:
		var h := SkiHaus.neu(n)
		h.position = Vector3(plan[n][0], plan[n][1], plan[n][2])
		h.rotation.y = deg_to_rad(plan[n][3])
		add_child(h)
	_teile()
	_dinge()
	_fahrzeuge()
	_kanonen()
	_feuer(Vector3(28, hoehe(28, 35.5) + 0.16, 35.5))
	leute = SkiLeute.new(self)
	add_child(leute)
	var fahrer := leute.person("wm_liftwart", "sitzen", Color.WHITE, 0.3) # sitzt links in der Kabine der Raupe
	fahrer.reparent(raupe, false)
	fahrer.position = Vector3(-0.42, 1.37, -1.22)
	fahrer.rotation.y = PI
	raupe.figur = fahrer


static func lage(t: Array) -> Transform3D:
	var b := Basis(Vector3.UP, deg_to_rad(t[3]))
	if t.size() > 5: # Zaunfeld folgt der Steigung, die Pfosten bleiben senkrecht
		b = b * Basis(Vector3(1, float(t[5]), 0), Vector3.UP, Vector3.BACK)
	return Transform3D(b, Vector3(t[1], t[4], t[2]))


func _teile() -> void:
	var gruppen := {}
	for t: Array in plan.teile:
		var k := "%s|%d|%d" % [t[0], floori(float(t[1]) / ZELLE), floori(float(t[2]) / ZELLE)]
		gruppen.get_or_add(k, []).append(lage(t))
	var koerper := StaticBody3D.new()
	add_child(koerper)
	var formen := {}
	for k: String in gruppen:
		var n := k.get_slice("|", 0)
		var netz := SkiStoff.netz("klein", n)
		var orte: Array = gruppen[k]
		var mitte := Vector3.ZERO
		for o: Transform3D in orte:
			mitte += o.origin / orte.size()
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = netz
		mm.instance_count = orte.size()
		for i in orte.size():
			mm.set_instance_transform(i, Transform3D(orte[i].basis, orte[i].origin - mitte))
		var m := MultiMeshInstance3D.new()
		m.multimesh = mm
		m.position = mitte
		m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		m.visibility_range_end = 380.0
		for w: String in WEIT:
			if n.begins_with(w):
				m.visibility_range_end = WEIT[w]
		add_child(m)
		if OHNE_KOERPER.any(func(a: String) -> bool: return n.begins_with(a)):
			if n != "netzzaun":
				continue
			var b := BoxShape3D.new()
			b.size = Vector3(3.0, 1.9, 0.08)
			formen[n] = b
		elif not formen.has(n):
			formen[n] = netz.create_trimesh_shape()
		for o: Transform3D in orte:
			var c := CollisionShape3D.new()
			c.shape = formen[n]
			c.transform = Transform3D(o.basis.orthonormalized(), o.origin + (Vector3.UP * 0.95 if n == "netzzaun" else Vector3.ZERO))
			koerper.add_child(c)


func _dinge() -> void:
	for d: Array in plan.dinge:
		var k := SkiHaus.ding(d[0], 160.0 if d[0] == "street_lamp_01" else 90.0)
		k.position = Vector3(d[1], d[5], d[2])
		k.rotation.y = deg_to_rad(d[3])
		k.scale = Vector3.ONE * float(d[4])
		add_child(k)
		koerper_box(k)


## Einfacher Körper in der Größe des Modells.
static func koerper_box(k: Node3D) -> void:
	var a := AABB()
	for m: MeshInstance3D in k.find_children("*", "MeshInstance3D", true, false):
		var t := m.transform
		var p := m.get_parent() as Node3D
		while p and p != k:
			t = p.transform * t
			p = p.get_parent() as Node3D
		a = (t * m.get_aabb()) if a.size == Vector3.ZERO else a.merge(t * m.get_aabb())
	var b := StaticBody3D.new()
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = a.size
	if a.size.y > 2.5: # Laterne: nur der Mast
		s.size = Vector3(0.3, a.size.y, 0.3)
		c.position = Vector3(0, a.size.y / 2.0, 0)
	else:
		c.position = a.get_center()
	c.shape = s
	b.add_child(c)
	k.add_child(b)


func _netz(teil: String, ziel: Node3D, tausch := {}) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = SkiStoff.netz("fahrzeuge", teil)
	m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	for i in m.mesh.get_surface_count():
		var n := m.mesh.surface_get_material(i).resource_name
		if tausch.has(n):
			m.set_surface_override_material(i, SkiStoff.stoff(tausch[n]))
	ziel.add_child(m)
	return m


func _koerper(ziel: Node3D, mass: Vector3, mitte: Vector3, bewegt := false) -> void:
	var b: PhysicsBody3D = AnimatableBody3D.new() if bewegt else StaticBody3D.new()
	if bewegt:
		(b as AnimatableBody3D).sync_to_physics = false
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = mass
	c.shape = s
	c.position = mitte
	b.add_child(c)
	ziel.add_child(b)


## Stellt einen Knoten auf den Hang: Ausrichtung nach dem Gelände unter Bug, Heck und Seiten.
func auf_hang(k: Node3D, x: float, z: float, dreh: float, lang := 1.2, breit := 0.6, tief := 0.0) -> void:
	var b := Basis(Vector3.UP, dreh)
	var h := func(v: Vector3) -> Vector3: return Vector3(x + v.x, hoehe(x + v.x, z + v.z), z + v.z)
	var l: Vector3 = h.call(b.z * lang) - h.call(-b.z * lang)
	var q: Vector3 = h.call(b.x * breit) - h.call(-b.x * breit)
	var oben := l.cross(q).normalized()
	var zz := l.normalized()
	k.basis = Basis(oben.cross(zz).normalized(), oben, zz)
	k.position = Vector3(x, ((h.call(b.z * lang) as Vector3).y + (h.call(-b.z * lang) as Vector3).y) / 2.0 - tief, z)


func _fahrzeuge() -> void:
	for f: Array in plan.fahrzeuge:
		var k := SchneeFahrzeug.new(f[0])
		add_child(k)
		if f[0] == "schneemobil":
			_netz("schneemobil", k, {"lack": f[1]}).visibility_range_end = 400.0
			auf_hang(k, f[2], f[3], deg_to_rad(f[4]), 1.2, 0.5, 0.02)
			k.strecke = _rundkurs()
		else:
			_raupe_bauen(k)
			auf_hang(k, f[2], f[3], deg_to_rad(f[4]), 1.8, 1.2, 0.04)
			var stege := _stegesatz(k)
			k.ketten = _stegstand.bind(stege)
			_stegstand(0.0, stege)
	raupe = SchneeFahrzeug.new("pistenraupe") # zweite Raupe walzt den unteren Teil der blauen Piste
	add_child(raupe)
	_raupe_bauen(raupe)
	raupe.ketten = _stegstand.bind(_stegesatz(raupe))
	_raupenweg = Curve3D.new()
	var p: Array = plan.pisten.blau.punkte
	for i in range(int(p.size() * 0.60), int(p.size() * 0.86)):
		var r := Vector3(float(p[i + 1][0]) - float(p[i - 1][0]), 0, float(p[i + 1][2]) - float(p[i - 1][2])).normalized()
		var o := Vector3(p[i][0], 0, p[i][2]) + Vector3(-r.z, 0, r.x) * (float(plan.pisten.blau.halb) - 4.5)
		_raupenweg.add_point(o)
	var hin := _raupenweg.get_baked_points()
	for i in range(0, hin.size(), 20): # Alleinfahrt mit Fahrgast: Bahn hinunter, daneben wieder hinauf
		raupe.strecke.append(to_global(hin[i]))
	for i in range(hin.size() - 1, 0, -20):
		var d := (hin[i] - hin[i - 1]).normalized()
		raupe.strecke.append(to_global(hin[i] + Vector3(d.z, 0, -d.x) * 9.0))
	for k: SchneeFahrzeug in find_children("*", "SchneeFahrzeug", false, false):
		k.hoehe_bei = func(x: float, z: float) -> float: return Bergland.hoehe(gelaende, x, z)
		if k.strecke.is_empty():
			k.strecke = raupe.strecke


## Alleinfahrt der Schneemobile: blaue Piste hinunter, rote hinauf (Weltpunkte).
func _rundkurs() -> PackedVector3Array:
	var aus := PackedVector3Array()
	for name_: String in ["blau", "rot"]:
		var p: Array = plan.pisten[name_].punkte
		for i in range(0, p.size(), 3):
			var q: Array = p[i if name_ == "blau" else p.size() - 1 - i]
			aus.append(to_global(Vector3(q[0], q[1], q[2])))
	return aus


func _raupe_bauen(k: Node3D) -> void:
	_netz("pistenraupe", k).lod_bias = 2.0
	for x: float in [-0.7, 0.7]:
		var l := SpotLight3D.new()
		l.position = Vector3(x, 2.75, -1.9)
		l.rotation.x = deg_to_rad(-16)
		l.spot_range = 24.0
		l.spot_angle = 32.0
		l.light_energy = 2.0
		l.light_color = Color(1.0, 0.94, 0.82)
		l.distance_fade_enabled = true
		l.distance_fade_begin = 90.0
		k.add_child(l)


func _stegesatz(k: Node3D) -> MultiMesh:
	if _kette.is_empty():
		for q: Array in JSON.parse_string(FileAccess.get_file_as_string("res://assets/ski/kette.json")):
			_kette.append(Vector2(q[0], q[1]))
		for i in _kette.size():
			_kettenlaenge += _kette[i].distance_to(_kette[(i + 1) % _kette.size()])
	var stege := MultiMesh.new()
	stege.transform_format = MultiMesh.TRANSFORM_3D
	stege.mesh = SkiStoff.netz("fahrzeuge", "kettensteg")
	stege.instance_count = roundi(_kettenlaenge / 0.17) * 2
	var m := MultiMeshInstance3D.new()
	m.multimesh = stege
	m.visibility_range_end = 160.0
	m.extra_cull_margin = 1.0
	k.add_child(m)
	return stege


func _stegstand(weg: float, stege: MultiMesh) -> void:
	var n := stege.instance_count / 2
	for i in n:
		var s := fposmod(i * _kettenlaenge / n - weg, _kettenlaenge)
		var j := 0
		while true:
			var l := _kette[j].distance_to(_kette[(j + 1) % _kette.size()])
			if s <= l or j == _kette.size() - 1:
				break
			s -= l
			j += 1
		var a := _kette[j]
		var b := _kette[(j + 1) % _kette.size()]
		var d := (b - a).normalized()
		var p := a + d * s
		var y := Vector3(0, d.y, -d.x) # Blender (y vor, z hoch) nach Godot
		var aussen := Vector3(0, -d.x, -d.y)
		for x in 2:
			stege.set_instance_transform(i + x * n, Transform3D(Basis((-y).cross(-aussen).normalized() * -1.0, aussen, (aussen.cross((-y).cross(-aussen) * -1.0)) * -1.0).orthonormalized(), Vector3(-1.22 if x == 0 else 1.22, p.y, -p.x)))


func _kanonen() -> void:
	var stoff := _nebelstoff()
	for f: Array in plan.kanonen:
		var k := Node3D.new()
		k.position = Vector3(f[1], f[5], f[2])
		k.rotation.y = deg_to_rad(f[3])
		add_child(k)
		var art: String = f[0]
		_netz(art, k).visibility_range_end = 600.0
		var quelle := k
		if art == "kanone":
			var r := Node3D.new()
			r.position.y = 1.92
			r.rotation.x = deg_to_rad(18)
			k.add_child(r)
			_netz("kanone_rohr", r).visibility_range_end = 600.0
			quelle = r
			if f[4] == 1.0:
				_rohre.append(r)
			_koerper(k, Vector3(1.3, 2.4, 1.5), Vector3(0, 1.2, 0))
		else:
			_koerper(k, Vector3(0.4, 4.0, 0.4), Vector3(0, 2.0, 0))
		if f[4] == 1.0:
			_nebel.append(_schneestrahl(quelle, stoff, art == "kanone"))


func _nebelstoff() -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	var g := GradientTexture2D.new()
	g.fill = GradientTexture2D.FILL_RADIAL
	g.fill_from = Vector2(0.5, 0.5)
	g.fill_to = Vector2(0.98, 0.5)
	g.gradient = Gradient.new()
	g.gradient.set_color(0, Color(1, 1, 1, 0.75))
	g.gradient.set_color(1, Color(1, 1, 1, 0))
	m.albedo_texture = g
	m.albedo_color = Color(0.93, 0.96, 1.0, 1.0)
	m.vertex_color_use_as_albedo = true
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.proximity_fade_enabled = true
	m.proximity_fade_distance = 1.2
	return m


func _schneestrahl(k: Node3D, stoff: Material, gross: bool) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.amount = 110 if gross else 60
	p.lifetime = 4.2
	p.preprocess = 4.0
	p.position = Vector3(0, 0, -0.75) if gross else Vector3(0, 6.6, -0.6)
	p.visibility_aabb = AABB(Vector3(-14, -14, -36), Vector3(28, 28, 40))
	p.visibility_range_end = 380.0
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var v := ParticleProcessMaterial.new()
	v.direction = Vector3(0, 0.12, -1)
	v.spread = 6.0
	v.initial_velocity_min = 8.5
	v.initial_velocity_max = 11.5
	v.damping_min = 1.5
	v.damping_max = 2.2
	v.gravity = Vector3(0.3, -1.5, 0)
	v.scale_min = 0.9
	v.scale_max = 1.5
	var c := Curve.new()
	c.max_value = 6.0
	c.add_point(Vector2(0, 0.35))
	c.add_point(Vector2(1, 5.0))
	var ct := CurveTexture.new()
	ct.curve = c
	v.scale_curve = ct
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 0.55))
	g.set_color(1, Color(1, 1, 1, 0.0))
	g.add_point(0.4, Color(1, 1, 1, 0.17))
	var gt := GradientTexture1D.new()
	gt.gradient = g
	v.color_ramp = gt
	p.process_material = v
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	q.material = stoff
	p.draw_pass_1 = q
	k.add_child(p)
	return p


func _feuer(o: Vector3) -> void:
	var mat := ShaderMaterial.new()
	mat.shader = load("res://src/shaders/flamme.gdshader")
	var t := NoiseTexture2D.new()
	var n := FastNoiseLite.new()
	n.frequency = 0.018
	t.noise = n
	t.seamless = true
	mat.set_shader_parameter("noise", t)
	for q: Array in [[0.0, 0.0, 0.60, 0.95], [-0.14, 0.09, 0.40, 0.62], [0.14, 0.06, 0.42, 0.68], [0.02, -0.14, 0.40, 0.56]]:
		var f := MeshInstance3D.new()
		var m := QuadMesh.new()
		m.size = Vector2.ONE
		m.center_offset = Vector3(0, 0.5, 0)
		f.mesh = m
		f.material_override = mat
		f.extra_cull_margin = 1.0
		f.position = o + Vector3(q[0], 0, q[1])
		f.scale = Vector3(q[2], q[3], q[2])
		f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		f.visibility_range_end = 120.0
		add_child(f)
	var l := OmniLight3D.new()
	l.position = o + Vector3.UP * 0.6
	l.light_color = Color(1.0, 0.58, 0.28)
	l.light_energy = 2.2
	l.omni_range = 7.0
	l.distance_fade_enabled = true
	add_child(l)


func _process(dt: float) -> void:
	for i in _rohre.size(): # Kanonen schwenken langsam
		_rohre[i].rotation.y = deg_to_rad(22.0) * sin(Time.get_ticks_msec() * 0.00018 + i * 1.7)
	if raupe.selbst or raupe.frei: # jemand fährt sie selbst
		if raupe.spieler or raupe.spieler_nah():
			return
		raupe.frei = false
		raupe.tempo = Vector3.ZERO
	var v := 2.4 * dt
	_raupe_s += v if _raupe_vor else -v
	var l := _raupenweg.get_baked_length()
	if _raupe_s > l - 1.0 or _raupe_s < 1.0:
		_raupe_vor = _raupe_s < 1.0
	_raupe_s = clampf(_raupe_s, 0.0, l)
	raupe_stellen()


## Bergab vorwärts, bergauf rückwärts: Raupen wenden auf der Piste nicht.
func raupe_stellen() -> void:
	var o := _raupenweg.sample_baked(_raupe_s, true)
	var l := _raupenweg.get_baked_length()
	var d := _raupenweg.sample_baked(minf(_raupe_s + 2.0, l), true) - _raupenweg.sample_baked(maxf(_raupe_s - 2.0, 0.0), true)
	auf_hang(raupe, o.x, o.z, atan2(-d.x, -d.z), 1.8, 1.2, 0.04)
	raupe.ketten.call(_raupe_s)
