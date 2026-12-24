class_name StadtStrassenWald
extends Node3D
## Alle Bäume und Sträucher des Straßennetzes. Im Umkreis NAH stehen echte Bäume aus StadtPflanzen, dahinter Bildtafeln
## (tools/fernbaumbild.gd). Der Umkreis wandert mit der Kamera.

const NAH := 90.0
const SCHRITT := 10.0 ## so weit darf die Kamera laufen, bevor der Umkreis nachrückt
const FELD := 30.0
const KACHEL := 260.0
## Kantenlänge der Bildtafel in m, Ausgabe von tools/fernbaumbild.gd
const MASS := {"linde_strasse_a": 9.69, "linde_strasse_b": 9.01, "ahorn_strasse_a": 10.06, "ahorn_strasse_b": 8.88, "buche_park_a": 11.79, "hasel": 3.54, "hartriegel": 2.90}

var _felder := {} ## Vector2i -> Array von [Art, Transform3D]
var _echt := {} ## Vector2i -> Array von Knoten
var _lager := {} ## Art -> freie Knoten
var _stoffe: Array[ShaderMaterial] = []
var _mitte := Vector3(1e9, 0, 0)


## Nimmt Einträge [Art, x, y, z, Drehung in Grad, Größe] auf.
func dazu(liste: Array, groesser := 1.0) -> void:
	for b: Array in liste:
		var p := Vector3(b[1], b[3], -b[2])
		var k := Vector2i(floori(p.x / FELD), floori(p.z / FELD))
		if not _felder.has(k):
			_felder[k] = []
		_felder[k].append([b[0], Transform3D(Basis(Vector3.UP, deg_to_rad(b[4])).scaled(Vector3.ONE * float(b[5]) * groesser), p)])


## Baut die Bildtafeln; danach folgt der Wald der Kamera.
func fertig() -> void:
	var stapel := {}
	for k: Vector2i in _felder:
		for b: Array in _felder[k]:
			var o: Vector3 = b[1].origin
			var s := [b[0], floori(o.x / KACHEL), floori(o.z / KACHEL)]
			if not stapel.has(s):
				stapel[s] = []
			stapel[s].append(b[1])
	var tafeln := {}
	for art: String in MASS:
		tafeln[art] = _tafel(art)
	for s: Array in stapel:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = tafeln[s[0]]
		mm.instance_count = stapel[s].size()
		var a := AABB(stapel[s][0].origin, Vector3.ZERO)
		for i in mm.instance_count:
			mm.set_instance_transform(i, stapel[s][i])
			a = a.expand(stapel[s][i].origin)
		var g := MultiMeshInstance3D.new()
		g.multimesh = mm
		g.custom_aabb = AABB(a.position - Vector3(9, 1, 9), a.size + Vector3(18, 22, 18))
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		if MASS[s[0]] < 5.0:
			g.visibility_range_end = 700.0
		add_child(g)


func _tafel(art: String) -> Mesh:
	var g: float = MASS[art]
	var q := QuadMesh.new()
	q.size = Vector2(g, g)
	q.center_offset = Vector3(0, g / 2.0, 0)
	var m := ShaderMaterial.new()
	m.shader = load("res://src/shaders/fernbaum.gdshader")
	m.set_shader_parameter("bild", load("res://assets/bilder/fernbaum/%s.png" % art))
	m.set_shader_parameter("nah", NAH)
	q.material = m
	_stoffe.append(m)
	return q


func _process(_dt: float) -> void:
	var c := get_viewport().get_camera_3d()
	if c and Vector2(c.global_position.x - _mitte.x, c.global_position.z - _mitte.z).length() > SCHRITT:
		folge(c.global_position)


## Stellt die echten Bäume rund um p auf und blendet dort die Tafeln aus.
func folge(p: Vector3) -> void:
	_mitte = p
	for m in _stoffe:
		m.set_shader_parameter("mitte", p)
	var n := ceili(NAH / FELD)
	var k0 := Vector2i(floori(p.x / FELD), floori(p.z / FELD))
	for k: Vector2i in _echt.keys():
		if absi(k.x - k0.x) > n or absi(k.y - k0.y) > n:
			for b: Node3D in _echt[k]:
				b.visible = false
				_lager[b.get_meta("art")].append(b)
			_echt.erase(k)
	for i in range(-n, n + 1):
		for j in range(-n, n + 1):
			var k := k0 + Vector2i(i, j)
			if not _felder.has(k):
				continue
			if not _echt.has(k):
				_echt[k] = []
				for b: Array in _felder[k]:
					var frei: Array = _lager.get_or_add(b[0], [])
					var baum: Node3D = frei.pop_back() if not frei.is_empty() else null
					if baum == null:
						baum = _neu(b[0])
						baum.set_meta("art", b[0])
						add_child(baum)
					baum.transform = b[1]
					_echt[k].append(baum)
			for baum: Node3D in _echt[k]: # gleiche Grenze wie im Schattierer der Tafeln
				baum.visible = Vector2(baum.position.x - p.x, baum.position.z - p.z).length() < NAH


## Baum aus StadtPflanzen mit kürzeren Sichtweiten: hier stehen Hunderte, in der Altbaustraße nur wenige. Das grobe Netz wirft den Schatten.
func _neu(art: String) -> Node3D:
	var n := StadtPflanzen.neu(art)
	var netze := StadtPflanzen.netze(art)
	var w: Array = [13.0, 42.0] if MASS[art] > 5.0 else [6.0, 20.0]
	for i in 3:
		var m := n.get_node("LOD%d" % i) as MeshInstance3D
		m.visibility_range_begin = 0.0 if i == 0 else w[i - 1]
		m.visibility_range_end = w[i] if i < 2 else 0.0
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var s := n.get_node("Schatten") as MeshInstance3D
	s.mesh = netze[2]
	s.visibility_range_end = 0.0
	return n
