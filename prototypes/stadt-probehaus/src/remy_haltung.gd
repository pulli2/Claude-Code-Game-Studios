class_name RemyHaltung
extends SkeletonModifier3D
## Feinschliff nach der Bewegung: Füße stehen auf Stufen und Schrägen auf, Hände greifen, der Kopf schaut mit, der Körper legt sich in Kurven.

var figur: RemyFigur
var blick := Vector2.ZERO ## Kopf gegen den Körper: links/rechts, hoch/runter (rad)
var lehnen := 0.0
var buecken := 0.0 ## 0 = aufrecht, 1 = tief gebückt, um etwas vom Boden zu greifen
var hand: Array[Dictionary] = [{"ziel": Vector3.ZERO, "w": 0.0, "roh": Vector3.ZERO}, {"ziel": Vector3.ZERO, "w": 0.0, "roh": Vector3.ZERO}] ## links, rechts: Punkt in der Welt, Stärke, Ort laut Bewegung
var kopf_knochen := -1
var ohne_kopf := false ## Ich-Sicht im Fahrzeug: Kopf auf einen Punkt im Hals schrumpfen, sonst schaut man von innen dagegen
var letzte := {"LeftHand": Vector3.ZERO, "RightHand": Vector3.ZERO, "LeftToeBase": Vector3.ZERO, "RightToeBase": Vector3.ZERO} ## Knochen nach dem Feinschliff (Skelettraum), für Tests
var _k := {}
var _fuss: Array[Dictionary] = [{"h": 0.0, "n": Vector3.UP, "o": Vector3.ZERO, "b": Vector3.ZERO}, {"h": 0.0, "n": Vector3.UP, "o": Vector3.ZERO, "b": Vector3.ZERO}]
var _halt := 0.0 ## Stärke der Fußanpassung
var _becken := 0.0

const TIEF := 0.42 ## so weit darf ein Fuß unter die Figur greifen (m)


func _enter_tree() -> void:
	var s := get_skeleton()
	if s and _k.is_empty():
		for i in s.get_bone_count():
			_k[String(s.get_bone_name(i)).trim_prefix("mixamorig_")] = i
		kopf_knochen = _k.Head


## Augpunkt im Raum der Figur in der jetzigen Haltung.
func augen_lokal() -> Vector3:
	var s := get_skeleton()
	var m := (s.get_bone_global_pose(_k.LeftEye).origin + s.get_bone_global_pose(_k.RightEye).origin) / 2.0
	return figur.global_transform.affine_inverse() * (s.global_transform * m) + RemyFigur.AUGE


func huefte_lokal() -> Vector3:
	var s := get_skeleton()
	return figur.global_transform.affine_inverse() * (s.global_transform * s.get_bone_global_pose(_k.Hips).origin)


## Sucht unter beiden Füßen den Boden. Im Physikschritt aufrufen.
func taste_boden(an: bool, tempo: float, dt: float) -> void:
	_halt = move_toward(_halt, clampf(1.6 - tempo * 0.35, 0.0, 1.0) if an else 0.0, dt * 6.0)
	if _halt <= 0.0:
		return
	var raum := figur.p.get_world_3d().direct_space_state
	var y := figur.lage.y # der Körper läuft Stufen weich nach
	for f in _fuss:
		var h := -INF
		var n := Vector3.UP
		for a: Vector3 in [f.o, f.b]: # Knöchel und Ballen: der Fuß steht auf dem höheren Punkt
			var q := PhysicsRayQueryParameters3D.create(Vector3(a.x, y + 0.45, a.z), Vector3(a.x, y - TIEF, a.z), 1 | 2, [figur.p.get_rid()])
			var t := raum.intersect_ray(q)
			if t and t.normal.y > 0.7 and t.position.y - y > h:
				h = t.position.y - y
				n = t.normal
		if h == -INF:
			h = 0.0
		f.h = lerpf(f.h, h, 1.0 - exp(-dt * 16.0))
		f.n = (f.n as Vector3).lerp(n, 1.0 - exp(-dt * 12.0)).normalized()
	_becken = lerpf(_becken, minf(0.0, minf(_fuss[0].h, _fuss[1].h)), 1.0 - exp(-dt * 12.0))


func _process_modification_with_delta(_dt: float) -> void:
	var s := get_skeleton()
	if s == null or figur == null:
		return
	var welt := s.global_transform
	var mass := welt.basis.get_scale().y
	var lokal := welt.affine_inverse()
	if absf(lehnen) > 0.002: # um die Füße kippen
		var h := s.get_bone_global_pose(_k.Hips)
		var d := Basis(Vector3.BACK, lehnen)
		s.set_bone_global_pose(_k.Hips, Transform3D(d * h.basis, d * h.origin))
	# Füße
	var seiten := ["Left", "Right"]
	for i in 2:
		_fuss[i].o = welt * s.get_bone_global_pose(_k[seiten[i] + "Foot"]).origin
		_fuss[i].b = welt * s.get_bone_global_pose(_k[seiten[i] + "ToeBase"]).origin
	if buecken > 0.001:
		_halt = maxf(_halt, buecken)
	if _halt > 0.0:
		var sohlen := [s.get_bone_global_pose(_k.LeftFoot), s.get_bone_global_pose(_k.RightFoot)]
		var h := s.get_bone_global_pose(_k.Hips)
		h.origin.y += (_becken * _halt - buecken * 0.42) / mass
		h.origin.z -= buecken * 0.16 / mass
		h.basis = Basis(Vector3.RIGHT, buecken * 0.7) * h.basis
		s.set_bone_global_pose(_k.Hips, h)
		for i in 2:
			var n: String = seiten[i]
			var f: Transform3D = sohlen[i]
			f.origin.y += float(_fuss[i].h) * _halt / mass
			_glied(s, _k[n + "UpLeg"], _k[n + "Leg"], _k[n + "Foot"], f.origin, Vector3.BACK, 0.0)
			var kipp := Basis(Quaternion(Vector3.UP, (lokal.basis * (_fuss[i].n as Vector3)).normalized()).slerp(Quaternion.IDENTITY, 1.0 - _halt))
			s.set_bone_global_pose(_k[n + "Foot"], Transform3D(kipp * f.basis, s.get_bone_global_pose(_k[n + "Foot"]).origin))
	if buecken > 0.001:
		for n: String in ["Spine", "Spine1"]:
			var g := s.get_bone_global_pose(_k[n])
			g.basis = Basis(Vector3.RIGHT, buecken * 0.22) * g.basis
			s.set_bone_global_pose(_k[n], g)
	# Kopf
	if blick.length() > 0.005:
		for q: Array in [["Spine2", 0.12], ["Neck", 0.33], ["Head", 0.55]]:
			var g := s.get_bone_global_pose(_k[q[0]])
			g.basis = Basis(Vector3.UP, blick.x * q[1]) * Basis(Basis(Vector3.UP, blick.x) * Vector3.RIGHT, -blick.y * q[1]) * g.basis
			s.set_bone_global_pose(_k[q[0]], g)
	# Hände
	for i in 2:
		var w: float = hand[i].w
		hand[i].roh = welt * s.get_bone_global_pose(_k[seiten[i] + "Hand"]).origin
		if w > 0.001:
			var n: String = seiten[i]
			var c := s.get_bone_global_pose(_k[n + "Hand"])
			var schulter := s.get_bone_global_pose(_k[n + "Arm"]).origin
			var z: Vector3 = lokal * (hand[i].ziel as Vector3)
			z -= (z - schulter).normalized() * 0.11 / mass # Handgelenk sitzt vor dem Griff
			_glied(s, _k[n + "Arm"], _k[n + "ForeArm"], _k[n + "Hand"], c.origin.lerp(z, w), Vector3(0.5 if i == 0 else -0.5, -1.0, -0.35).normalized(), w)
	if ohne_kopf:
		var g := s.get_bone_global_pose(_k.Neck)
		s.set_bone_global_pose(_k.Head, Transform3D(g.basis.scaled(Vector3.ONE * 0.001), g.origin))
	for n: String in letzte:
		letzte[n] = s.get_bone_global_pose(_k[n]).origin


## Beugt ein Glied aus zwei Knochen so, dass sein Ende auf ziel liegt. knick: Richtung von Knie oder Ellbogen, wk: wie stark sie gilt.
func _glied(s: Skeleton3D, a: int, b: int, c: int, ziel: Vector3, knick: Vector3, wk: float) -> void:
	var A := s.get_bone_global_pose(a)
	var B := s.get_bone_global_pose(b)
	var C := s.get_bone_global_pose(c)
	var ab := A.origin.distance_to(B.origin)
	var bc := B.origin.distance_to(C.origin)
	var d := ziel - A.origin
	var l := clampf(d.length(), absf(ab - bc) * 1.05, (ab + bc) * 0.998)
	d = d.normalized()
	var jetzt := B.origin - A.origin
	jetzt -= d * jetzt.dot(d)
	var pol := jetzt.normalized() if jetzt.length() > 0.01 * ab else knick
	pol = pol.lerp(knick, wk)
	pol = (pol - d * pol.dot(d)).normalized()
	var x := (ab * ab - bc * bc + l * l) / (2.0 * l)
	var m := A.origin + d * x + pol * sqrt(maxf(0.0, ab * ab - x * x))
	var ende := A.origin + d * l
	var q := Basis(Quaternion((B.origin - A.origin).normalized(), (m - A.origin).normalized()))
	s.set_bone_global_pose(a, Transform3D(q * A.basis, A.origin))
	var q2 := Basis(Quaternion((C.origin - B.origin).normalized(), (ende - m).normalized()))
	s.set_bone_global_pose(b, Transform3D(q2 * B.basis, m))
	var hand_basis := C.basis.orthonormalized().slerp((q2 * C.basis).orthonormalized(), wk)
	s.set_bone_global_pose(c, Transform3D(hand_basis.scaled(C.basis.get_scale()) if wk > 0.0 else C.basis, ende))
