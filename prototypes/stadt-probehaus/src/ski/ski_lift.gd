class_name SkiLift
extends Node3D
## Kuppelbarer Vierer-Sessellift. Fährt auf der Strecke 4,5 m/s und in den Stationen 1 m/s; die Sessel haben gleichen Zeitabstand.
## Ein- und Aussteigen: SkiLeute nutzt naechster(), frei(), setze(), platz(); die Spielfigur steigt mit E ein (SkiLiftSitz).

const SCHNELL := 4.5
const LANGSAM := 1.0
const SPUR := 2.8
const SEIL_H := 4.15
const TAKT := 6.0 ## Sekunden zwischen zwei Sesseln
const SCHRITT := 0.1 ## Auflösung der Fahrtabelle in s
const SITZ := Vector3(0, -3.55, -0.10) ## Hüfte einer sitzenden Person, relativ zur Klemme (Fahrtrichtung -z)
const PLATZ := [-0.765, -0.255, 0.255, 0.765]
const EINSTIEG := 5.5 ## m hinter der Talscheibe
const AUSSTIEG := 5.0 ## m vor der Bergscheibe
const BUEGEL_AUF := 1.75

var plan := {}
var sessel: Array[Node3D] = []
var buegel: Array[Node3D] = []
var besetzt: Array[PackedByteArray] = [] ## je Sessel und Platz
var orte := PackedVector3Array() ## Klemme je Zeitschritt
var fahrt := PackedVector3Array() ## Fahrtrichtung (waagerecht)
var strecke := PackedFloat32Array() ## Weg bergauf in m, bergab negativ
var umlauf := 0.0 ## Dauer einer Runde in s
var zeit := 0.0
var laeuft := true
var sitze: Array[SkiLiftSitz] = []
var _scheiben: Array[Node3D] = []


func _init(p: Dictionary) -> void:
	plan = p
	name = "Lift"


func u() -> Vector3:
	return Vector3(plan.richtung[0], 0, plan.richtung[1])


func q() -> Vector3:
	return Vector3(plan.quer[0], 0, plan.quer[1])


## Punkt neben der Liftachse: s bergauf, r nach rechts (bergauf gesehen), y absolute Höhe.
func ort(s: float, r: float, y: float) -> Vector3:
	return Vector3(plan.anfang[0], y, plan.anfang[1]) + u() * s + q() * r


func _hoehe(s: float) -> float:
	var z: Array = plan.seil
	for i in range(1, z.size()):
		if s <= float(z[i][0]):
			return lerpf(z[i - 1][1], z[i][1], (s - float(z[i - 1][0])) / maxf(float(z[i][0]) - float(z[i - 1][0]), 0.001))
	return z[-1][1]


func _tempo(s: float) -> float: # langsam in den Stationen, dazwischen weich
	var rand := minf(s, float(plan.laenge) - s)
	return lerpf(LANGSAM, SCHNELL, smoothstep(8.5, 15.0, rand))


func _ready() -> void:
	_fahrplan()
	_seil()
	for t: float in [0.0, 1.0]: # Stationen, die obere schaut zurück ins Tal
		var s := Node3D.new()
		s.position = ort(t * float(plan.laenge), 0, plan.boden_berg if t > 0 else plan.boden_tal)
		s.rotation.y = deg_to_rad(float(plan.grad) + 180.0 * t)
		add_child(s)
		var g := _netz("station", s)
		g.lod_bias = 2.0
		_fest(g)
		var d := _netz("dreh_scheibe", s)
		_scheiben.append(d)
		var k := _netz("kabine", s)
		k.position = Vector3(6.3 if t == 0.0 else -6.3, 0, 1.6 if t == 0.0 else -4.0)
		k.rotation.y = PI if t == 0.0 else 0.0
		_fest(k)
	for p: Dictionary in plan.stuetzen:
		var s := Node3D.new()
		s.position = ort(p.s, 0, p.kopf)
		s.rotation.y = deg_to_rad(plan.grad)
		add_child(s)
		var k := _netz("stuetze_kopf", s)
		k.rotation.x = atan2(_hoehe(float(p.s) + 3.0) - _hoehe(float(p.s) - 3.0), 6.0) # Rollen liegen am Seil an
		k.lod_bias = 2.0
		var m := _netz("stuetze_schaft_%d" % int(p.schaft), s)
		m.position.y = -0.02
		m.lod_bias = 2.0
		var b := StaticBody3D.new()
		var c := CollisionShape3D.new()
		var z := CylinderShape3D.new()
		z.radius = 0.76
		z.height = float(p.schaft)
		c.shape = z
		c.position.y = -z.height / 2.0
		b.add_child(c)
		s.add_child(b)
	var n := roundi(umlauf / TAKT)
	for i in n:
		var k := Node3D.new()
		add_child(k)
		_netz("sessel", k).visibility_range_end = 1500.0
		var b := _netz("buegel", k)
		b.position = Vector3(0, -2.98, 0.22)
		b.visibility_range_end = 500.0
		sessel.append(k)
		buegel.append(b)
		besetzt.append(PackedByteArray([0, 0, 0, 0]))
	for i in 4: # Körper nur an den Sesseln neben der Figur
		var s := SkiLiftSitz.new(self)
		add_child(s)
		sitze.append(s)
	_stelle()


func _netz(n: String, ziel: Node3D) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = SkiStoff.netz("lift", n)
	m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	ziel.add_child(m)
	return m


func _fest(m: MeshInstance3D) -> void:
	var b := StaticBody3D.new()
	var c := CollisionShape3D.new()
	c.shape = m.mesh.create_trimesh_shape()
	b.add_child(c)
	m.add_child(b)


## Lage und Fahrtrichtung je Zeitschritt: bergauf rechts, um die Bergscheibe, bergab links, um die Talscheibe.
func _fahrplan() -> void:
	var l: float = plan.laenge
	var s := 0.0
	var seite := 0 # 0 bergauf, 1 oben herum, 2 bergab, 3 unten herum
	var w := 0.0
	var roh := []
	while seite < 4:
		match seite:
			0:
				roh.append([ort(s, SPUR, _hoehe(s)), u(), s])
				s += _tempo(s) * SCHRITT * 0.25
				if s >= l:
					seite = 1
					w = 0.0
			1:
				roh.append([ort(l + SPUR * sin(w), SPUR * cos(w), _hoehe(l)), u() * cos(w) - q() * sin(w), l])
				w += LANGSAM * SCHRITT * 0.25 / SPUR
				if w >= PI:
					seite = 2
					s = l
			2:
				roh.append([ort(s, -SPUR, _hoehe(s)), -u(), -s])
				s -= _tempo(s) * SCHRITT * 0.25
				if s <= 0.0:
					seite = 3
					w = 0.0
			3:
				roh.append([ort(-SPUR * sin(w), -SPUR * cos(w), _hoehe(0)), -u() * cos(w) + q() * sin(w), -0.01])
				w += LANGSAM * SCHRITT * 0.25 / SPUR
				if w >= PI:
					seite = 4
	for i in range(0, roh.size(), 4):
		orte.append(roh[i][0])
		fahrt.append(roh[i][1])
		strecke.append(roh[i][2])
	umlauf = roh.size() * SCHRITT * 0.25


func _seil() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 6
	var p := PackedVector3Array()
	for s: float in [1.0, -1.0]:
		var z: Array = plan.seil
		for i in z.size():
			var a: Array = z[i if s > 0 else z.size() - 1 - i]
			p.append(ort(a[0], SPUR * s, a[1]))
		var m: float = plan.laenge if s > 0 else 0.0
		for i in range(1, 12):
			var w := PI * i / 12.0
			p.append(ort(m + s * SPUR * sin(w), s * SPUR * cos(w), _hoehe(m)))
	var c := p.size()
	for i in c + 1:
		var t := (p[(i + 1) % c] - p[(i - 1 + c) % c]).normalized()
		var x := t.cross(Vector3.UP).normalized()
		var y := x.cross(t)
		for k in n:
			var w := TAU * k / n
			st.set_normal(x * cos(w) + y * sin(w))
			st.set_uv(Vector2(k / float(n), i))
			st.add_vertex(p[i % c] + (x * cos(w) + y * sin(w)) * 0.024)
	for i in c:
		for k in n:
			var a := i * n + k
			var b := i * n + (k + 1) % n
			for v in [a, b, a + n, b, b + n, a + n]:
				st.add_index(v)
	var m2 := MeshInstance3D.new()
	m2.mesh = st.commit()
	m2.material_override = SkiStoff.stoff("stahl_dunkel")
	m2.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m2.lod_bias = 128.0
	add_child(m2)


func _wo(i: int) -> float:
	return fposmod(zeit + i * umlauf / sessel.size(), umlauf) / SCHRITT


## Lage der Klemme von Sessel i; -z ist die Fahrtrichtung.
func lage(i: int) -> Transform3D:
	var f := _wo(i)
	var a := int(f) % orte.size()
	var b := (a + 1) % orte.size()
	var t := f - floorf(f)
	var d := fahrt[a].lerp(fahrt[b], t).normalized()
	var k := Basis.looking_at(d)
	k = k * Basis(Vector3.RIGHT, 0.022 * sin(zeit * 1.1 + i * 2.3)) # leichtes Pendeln
	return Transform3D(k, orte[a].lerp(orte[b], t))


func weg(i: int) -> float:
	return strecke[int(_wo(i)) % strecke.size()]


## Sitzplatz p auf Sessel i (Hüfte).
func platz(i: int, p: int) -> Transform3D:
	return sessel[i].transform * Transform3D(Basis.IDENTITY, SITZ + Vector3(PLATZ[p], 0, 0))


## Sessel, der gerade am Einstieg ist, sonst -1.
func am_einstieg() -> int:
	for i in sessel.size():
		var s := weg(i)
		if s > EINSTIEG - 0.5 and s < EINSTIEG - 0.2:
			return i
	return -1


func _process(dt: float) -> void:
	if laeuft:
		zeit = fmod(zeit + dt, umlauf)
	_stelle()
	for i in 2:
		_scheiben[i].rotate_y(dt * LANGSAM / SPUR * (1.0 if laeuft else 0.0) * (1.0 if i == 0 else 1.0))


func _stelle() -> void:
	var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
	var auge := global_transform.affine_inverse() * cam.global_position if cam else Vector3.ZERO
	var nah := []
	for i in sessel.size():
		sessel[i].transform = lage(i)
		var s := weg(i)
		var auf := s > 14.0 and s < float(plan.laenge) - 16.0 and besetzt[i].count(0) < 4
		buegel[i].rotation.x = move_toward(buegel[i].rotation.x, 0.0 if auf else BUEGEL_AUF, get_process_delta_time() * 1.2) if is_inside_tree() else BUEGEL_AUF
		var d := sessel[i].position.distance_squared_to(auge)
		if d < 900.0:
			nah.append([d, i])
	nah.sort()
	for k in sitze.size():
		sitze[k].folge(nah[k][1] if k < nah.size() else -1)
