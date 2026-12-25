class_name StadtWiesenring
extends Node3D
## Hohes Gras, Blumen und Sträucher rund um die Kamera auf der freien Ebene. Einige fertige Kacheln werden gedreht wiederverwendet;
## Kacheln, die eine Straße, ein Grundstück oder einen Bauplatz berühren, bleiben leer.

const MASS := 12.0
const REICH := 4 ## Kacheln in jede Richtung
const VORLAGEN := 4

var rand: StadtRand
var _vorlagen: Array[Node3D] = []
var _belegt := {} # Vector2i -> Node3D
var _frei: Array[Array] = [[], [], [], []]
var _mitte := Vector2i(9999, 9999)


func _init(stadtrand: StadtRand) -> void:
	rand = stadtrand
	name = "Wiesenring"


func _ready() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	for k in VORLAGEN:
		var hoehe := func(_x: float, _z: float) -> float: return 0.0
		var dichte := func(x: float, z: float) -> float: return clampf(0.55 + StadtKueste.rausch(x + k * 90.0, z, 2.4) * 0.9, 0.08, 1.0)
		var n := StadtWiese.neu(Rect2(-MASS / 2.0, -MASS / 2.0, MASS, MASS), hoehe, dichte, "wiese", 40 + k)
		for i in 26: # Blumen und Kräuter
			var art: String = ["loewenzahn_a", "loewenzahn_b", "ampfer", "scharbockskraut_a", "loewenzahn_b"][rng.randi() % 5]
			_pflanze(n, art, rng, rng.randf_range(0.7, 1.2), 6.0, 16.0, 46.0)
		for i in [1, 0, 2, 0][k] as int: # Sträucher
			_pflanze(n, ["hartriegel", "hasel", "lorbeer"][rng.randi() % 3], rng, rng.randf_range(0.55, 0.95), 8.0, 22.0, 0.0)
		_vorlagen.append(n)


func _exit_tree() -> void:
	for n in _vorlagen:
		n.free()
	_vorlagen.clear()


func _pflanze(n: Node3D, art: String, rng: RandomNumberGenerator, s: float, nah: float, mittel: float, ende: float) -> void:
	var p := StadtPflanzen.sparsam(StadtPflanzen.neu(art), art, nah, mittel, ende)
	p.position = Vector3(rng.randf_range(-5.6, 5.6), -0.02, rng.randf_range(-5.6, 5.6))
	p.rotation.y = rng.randf() * TAU
	p.scale = Vector3.ONE * s
	n.add_child(p)


func _process(_dt: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	var p := cam.global_position
	var mitte := Vector2i(roundi(p.x / MASS), roundi(p.z / MASS)) if p.y < 40.0 else Vector2i(9999, 0)
	if mitte == _mitte:
		return
	_mitte = mitte
	for k: Vector2i in _belegt.keys():
		if maxi(absi(k.x - mitte.x), absi(k.y - mitte.y)) > REICH:
			var n: Node3D = _belegt[k]
			if n:
				n.visible = false
				_frei[n.get_meta("nr")].append(n)
			_belegt.erase(k)
	if p.y >= 40.0:
		return
	for i in range(-REICH, REICH + 1):
		for j in range(-REICH, REICH + 1):
			var k := mitte + Vector2i(i, j)
			if _belegt.has(k):
				continue
			_belegt[k] = null
			var x := k.x * MASS
			var y := -k.y * MASS
			if not rand.wiese(x, y, MASS / 2.0):
				continue
			var nr := posmod(hash(k), VORLAGEN)
			var n: Node3D = _frei[nr].pop_back() if not _frei[nr].is_empty() else null
			if n == null:
				n = _vorlagen[nr].duplicate()
				n.set_meta("nr", nr)
				add_child(n)
			n.position = StadtKueste.v(x, y, StadtKueste.ebene(x, y))
			n.rotation.y = (posmod(hash(k) / 7, 4)) * PI / 2.0
			n.visible = true
			_belegt[k] = n
