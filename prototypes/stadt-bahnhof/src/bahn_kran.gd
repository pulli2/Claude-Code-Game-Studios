class_name BahnKran
extends Node3D
## Portalkran am Containerplatz: holt auf Knopfdruck einen Container vom Stellplatz, setzt ihn auf den Tragwagen und zurück.

const ZK := 11.2 + 1.19 ## Höhe der Katze über der Kranschiene
const BODEN := BahnGleis.ERDE + 0.06

var ort: StadtBahnhof
var kran: Node3D
var katze: Node3D
var greifer: Node3D
var last: MeshInstance3D
var laeuft := false
var auf_wagen := false
var _seile: Array[MeshInstance3D] = []
var _ton: AudioStreamPlayer3D
var _x := -20.0
var _y := 79.5
var _z := 7.0
var _stelle := [Vector3(-29.7 - 2.0, 88.8, BODEN + 2.59), Vector3(-29.0, 79.5, 1.16 + BahnGleis.SOK + 2.59)]


func aufstellen(o: StadtBahnhof, b: BahnhofBau) -> void:
	ort = o
	kran = b.parts.kran
	katze = b.parts.katze
	greifer = b.parts.greifer
	b.parts.kranseil.visible = false
	for i in 4:
		var s := MeshInstance3D.new()
		var c := CylinderMesh.new()
		c.top_radius = 0.014
		c.bottom_radius = 0.014
		c.height = 1.0
		c.radial_segments = 6
		s.mesh = c
		s.material_override = BahnMaterial.get_mat("zug_schwarz")
		add_child(s)
		_seile.append(s)
	last = MeshInstance3D.new()
	last.mesh = b.meshes.get("cont12_orange")
	add_child(last)
	_ton = BahnKlang.loop_at(katze, "bruecke", 90.0, 10.0)
	last.rotation.y = PI / 2.0
	_x = -20.0
	stellen()
	_ablegen(_stelle[0])


func _ablegen(p: Vector3) -> void:
	last.position = Vector3(p.x, p.z - 2.59, -p.y)


func stellen() -> void:
	var s := BahnGleis.ERDE + 0.20
	kran.position = Vector3(_x, s, 0)
	katze.position = Vector3(_x, s + ZK, -_y)
	greifer.position = Vector3(_x, _z, -_y)
	for i in 4:
		var a := Vector3(_x + (0.75 if i % 2 else -0.75), 0, -_y + (0.5 if i < 2 else -0.5))
		var oben := s + ZK + 0.9
		var unten := _z + 1.0
		_seile[i].position = a + Vector3.UP * (oben + unten) / 2.0
		_seile[i].scale = Vector3(1, oben - unten, 1)
	if laeuft and last.has_meta("haengt"):
		last.position = Vector3(_x, _z - 2.59, -_y)


func start() -> void:
	if laeuft:
		ort.say("Der Kran arbeitet noch", 2)
		return
	laeuft = true
	_ton.volume_db = -6.0
	_ton.play()
	BahnKlang.play(katze, "warnung", -4.0, 80.0)
	ort.say("Der Kran holt den Container. Nicht unter die Last treten.", 5)
	var von: Vector3 = _stelle[1 if auf_wagen else 0]
	var nach: Vector3 = _stelle[0 if auf_wagen else 1]
	var w := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_weg(w, von)
	w.tween_callback(func() -> void:
		last.set_meta("haengt", true)
		BahnKlang.play(greifer, "puffer", -4.0, 70.0))
	w.tween_interval(0.8)
	_weg(w, nach)
	w.tween_callback(func() -> void:
		last.remove_meta("haengt")
		_ablegen(nach)
		BahnKlang.play(greifer, "puffer", 0.0, 80.0))
	w.tween_interval(0.8)
	w.tween_method(func(z: float) -> void: _z = z; stellen(), nach.z, 7.0, 4.0)
	w.tween_callback(func() -> void:
		laeuft = false
		auf_wagen = not auf_wagen
		_ton.stop())


## Heben, fahren, senken.
func _weg(w: Tween, p: Vector3) -> void:
	w.tween_method(func(u: float) -> void: _z = maxf(_z, lerpf(_z, 7.0, u)); stellen(), 0.0, 1.0, 3.5)
	w.tween_callback(func() -> void:
		set_meta("x", _x)
		set_meta("y", _y))
	w.tween_method(func(u: float) -> void:
		_x = lerpf(float(get_meta("x", _x)), p.x, u)
		_y = lerpf(float(get_meta("y", _y)), p.y, u)
		stellen(), 0.0, 1.0, 7.0)
	w.tween_method(func(z: float) -> void: _z = z; stellen(), 7.0, p.z, 4.0)
