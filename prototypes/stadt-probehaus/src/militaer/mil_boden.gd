class_name MilBoden
extends Node3D
## Gelände des Stützpunkts aus dem Lageplan (tools/militaer_plan.py): Netz mit 1 m Maschen, Kollision, Fahrbahnmarkierung, Halme.

const ORDNER := "res://assets/militaer/"
const STUECK := 32 ## Kantenlänge eines Geländestücks in m

var feld := PackedFloat32Array() ## x0, z0, x1, z1
var nx := 0
var nz := 0
var h := PackedFloat32Array()
var _halme: Array[ShaderMaterial] = []


func bauen(plan: Dictionary) -> void:
	for f: float in plan.feld:
		feld.append(f)
	nx = int(feld[2] - feld[0]) + 1
	nz = int(feld[3] - feld[1]) + 1
	h = FileAccess.get_file_as_bytes(ORDNER + "boden_h.raw").to_float32_array()
	var m := _material()
	for j in range(0, nz - 1, STUECK):
		for i in range(0, nx - 1, STUECK):
			_stueck(i, j, m)
	_kollision()
	_striche(plan.striche)
	_gras(0.0, 22.0, 34.0, 7, 0.0)
	_gras(9.0, 84.0, 5.0, 5, 2.4)


## Höhe des Bodens in m an einem Punkt der Szene.
func hoehe(x: float, z: float) -> float:
	var u := clampf(x - feld[0], 0.0, nx - 1.001)
	var w := clampf(z - feld[1], 0.0, nz - 1.001)
	var i := int(u)
	var j := int(w)
	return lerpf(lerpf(h[j * nx + i], h[j * nx + i + 1], u - i), lerpf(h[(j + 1) * nx + i], h[(j + 1) * nx + i + 1], u - i), w - j)


func _karte(m: ShaderMaterial) -> void:
	m.set_shader_parameter("feld", Vector4(feld[0], feld[1], nx - 1, nz - 1))
	m.set_shader_parameter("karte_b", load(ORDNER + "boden_b.png"))


func _material() -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://src/shaders/militaer_boden.gdshader")
	_karte(m)
	m.set_shader_parameter("karte_a", load(ORDNER + "boden_a.png"))
	m.set_shader_parameter("spur", load(ORDNER + "abnutzung.png"))
	for k: Array in [["asphalt", "clean_asphalt"], ["beton", "scan_beton"], ["schotter", "gravel_road"], ["matsch", "brown_mud_02"], ["gras", "leafy_grass"]]:
		m.set_shader_parameter(k[0], StadtMaterials.tex(k[1], "diff"))
		m.set_shader_parameter(k[0] + "_n", StadtMaterials.tex(k[1], "nor"))
	return m


func _hoehe(i: int, j: int) -> float:
	return h[clampi(j, 0, nz - 1) * nx + clampi(i, 0, nx - 1)]


func _stueck(i0: int, j0: int, m: Material) -> void:
	var bx := mini(STUECK, nx - 1 - i0)
	var bz := mini(STUECK, nz - 1 - j0)
	var p := PackedVector3Array()
	var n := PackedVector3Array()
	var ix := PackedInt32Array()
	var eben := true
	for j in bz + 1:
		for i in bx + 1:
			eben = eben and absf(_hoehe(i0 + i, j0 + j)) < 0.0005
	var sx := bx if eben else 1
	var sz := bz if eben else 1
	var b := bx / sx + 1
	for j in range(0, bz + 1, sz):
		for i in range(0, bx + 1, sx):
			p.append(Vector3(feld[0] + i0 + i, _hoehe(i0 + i, j0 + j), feld[1] + j0 + j))
			n.append(Vector3(_hoehe(i0 + i - 1, j0 + j) - _hoehe(i0 + i + 1, j0 + j), 2.0, _hoehe(i0 + i, j0 + j - 1) - _hoehe(i0 + i, j0 + j + 1)).normalized())
	for j in bz / sz:
		for i in bx / sx:
			var a := j * b + i
			ix.append_array([a, a + 1, a + b, a + 1, a + b + 1, a + b])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = p
	arr[Mesh.ARRAY_NORMAL] = n
	arr[Mesh.ARRAY_INDEX] = ix
	var netz := ArrayMesh.new()
	netz.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var g := MeshInstance3D.new()
	g.mesh = netz
	g.material_override = m
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(g)


func _kollision() -> void:
	# quadratisches Höhenfeld: nur so nutzt Jolt sein schnelles Verfahren
	var n := maxi(nx, nz)
	var d := PackedFloat32Array()
	d.resize(n * n)
	for j in n:
		for i in n:
			d[j * n + i] = _hoehe(i, j)
	var f := HeightMapShape3D.new()
	f.map_width = n
	f.map_depth = n
	f.map_data = d
	var c := CollisionShape3D.new()
	c.shape = f
	c.position = Vector3(feld[0] + (n - 1) / 2.0, 0, feld[1] + (n - 1) / 2.0)
	var b := StaticBody3D.new()
	b.name = "Boden"
	b.add_child(c)
	add_child(b)


func _striche(liste: Array) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for s: Array in liste:
		var a := Vector3(s[0], hoehe(s[0], s[1]) + 0.006, s[1])
		var b := Vector3(s[2], hoehe(s[2], s[3]) + 0.006, s[3])
		var q := (b - a).normalized().cross(Vector3.UP) * float(s[4]) / 2.0
		st.set_color(Color(float(s[5]), 0, 0))
		st.set_normal(Vector3.UP)
		for e: Vector3 in [a - q, b - q, a + q, b - q, b + q, a + q]:
			st.add_vertex(e)
	var m := MeshInstance3D.new()
	m.name = "Striche"
	m.mesh = st.commit()
	var k := ShaderMaterial.new()
	k.shader = load("res://src/shaders/militaer_strich.gdshader")
	k.set_shader_parameter("spur", load(ORDNER + "abnutzung.png"))
	m.material_override = k
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)


## Büschel mit Einheitshöhe; der Shader gibt ihnen Höhe und hält sie um die Kamera.
func _gras(innen: float, umfang: float, dichte: float, halme: int, breit: float) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = int(umfang)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var streu := 0.09 if innen == 0.0 else 0.26
	for i in halme:
		var w := rng.randf() * TAU
		var o := Vector3(rng.randf_range(-streu, streu), 0, rng.randf_range(-streu, streu))
		var hh := rng.randf_range(0.6, 1.0)
		var s := Vector3(cos(w), 0, sin(w)) * rng.randf_range(0.0028, 0.0045) * (1.0 + breit)
		var neig := Vector3(-sin(w), 0, cos(w)) * rng.randf_range(0.03, 0.11)
		var mitte := o + neig * 0.35 + Vector3.UP * hh * 0.6
		var n := (Vector3.UP + Vector3(-sin(w), 0, cos(w)) * 0.4).normalized()
		var e: Array = [o - s, o + s, mitte + s * 0.8, o - s, mitte + s * 0.8, mitte - s * 0.8, mitte - s * 0.8, mitte + s * 0.8, o + neig + Vector3.UP * hh]
		if innen > 0.0:
			e = [o - s, o + s, o + neig + Vector3.UP * hh]
		for q: Vector3 in e:
			st.set_normal(n)
			st.set_uv(Vector2(0, q.y))
			st.add_vertex(q)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = st.commit()
	mm.instance_count = int(umfang * umfang * dichte)
	for i in mm.instance_count:
		mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, rng.randf() * TAU), Vector3(rng.randf() * umfang, 0, rng.randf() * umfang)))
	mm.custom_aabb = AABB(Vector3(-2000, -50, -2000), Vector3(4000, 100, 4000))
	var m := ShaderMaterial.new()
	m.shader = load("res://src/shaders/militaer_gras.gdshader")
	_karte(m)
	m.set_shader_parameter("hoehen", ImageTexture.create_from_image(Image.create_from_data(nx, nz, false, Image.FORMAT_RF, h.to_byte_array())))
	m.set_shader_parameter("umfang", umfang)
	m.set_shader_parameter("innen", innen)
	_halme.append(m)
	var g := MultiMeshInstance3D.new()
	g.name = "Halme"
	g.multimesh = mm
	g.material_override = m
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	add_child(g)


func _process(_dt: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	var q := to_local(cam.global_position)
	var nah := q.x > feld[0] - 45.0 and q.x < feld[2] + 45.0 and q.z > feld[1] - 45.0 and q.z < feld[3] + 45.0 and q.y < 40.0
	for g: Node in get_children():
		if g is MultiMeshInstance3D:
			(g as MultiMeshInstance3D).visible = nah
	for m in _halme:
		m.set_shader_parameter("welt", global_transform)
		m.set_shader_parameter("lokal", global_transform.affine_inverse())
