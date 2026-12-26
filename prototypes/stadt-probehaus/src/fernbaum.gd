class_name StadtFernbaum
extends RefCounted
## Bäume ab etwa 130 m: zwei gekreuzte Seitenansichten und eine Krone von oben (Bilder aus tools/baumbacken.gd), 6 Dreiecke je Baum.

const ARTEN := [["linde_strasse_a", 10.6], ["ahorn_strasse_a", 10.6], ["buche_park_a", 13.0], ["kokospalme_a", 12.6],
	["faecherpalme_a", 16.8], ["pinie_a", 11.6], ["fichte_a", 16.4], ["kiefer_a", 15.2]] ## [Art, Kantenlänge des Bildes in m]

static var _netze := {}


static func netz(nr: int) -> ArrayMesh:
	if _netze.has(nr):
		return _netze[nr]
	var b: float = ARTEN[nr][1]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var r := b / 2.0
	var z := b * 0.60
	var flaechen := [
		[Vector3(-r, 0, 0), Vector3(r, 0, 0), Vector3(r, b, 0), Vector3(-r, b, 0)],
		[Vector3(0, 0, r), Vector3(0, 0, -r), Vector3(0, b, -r), Vector3(0, b, r)],
		[Vector3(-r, z, r), Vector3(r, z, r), Vector3(r, z, -r), Vector3(-r, z, -r)],
	]
	for k in 3:
		for i: int in [0, 2, 1, 0, 3, 2]:
			var p: Vector3 = flaechen[k][i]
			st.set_normal(((p - Vector3(0, b * 0.45, 0)).normalized() + Vector3.UP * 0.6).normalized()) # Krone als Kugel beleuchtet
			st.set_uv(Vector2((k + [0.0, 1.0, 1.0, 0.0][i]) / 3.0, [1.0, 1.0, 0.0, 0.0][i]))
			st.add_vertex(p)
	var m := ShaderMaterial.new()
	m.shader = load("res://src/shaders/hofbaum.gdshader")
	m.set_shader_parameter("t_bild", load("res://assets/textures/fernhaus/baum_%d.png" % nr))
	st.set_material(m)
	_netze[nr] = st.commit()
	return _netze[nr]


## Ab dieser Entfernung zur Kamera steht statt des Bildes ein echter Baum (src/nahbereich.gd).
const NAH := 90.0


static func _echt(nr: int) -> Node3D:
	var art: String = ARTEN[nr][0]
	var n := StadtPflanzen.sparsam(StadtPflanzen.neu(art), art, 14.0, 42.0)
	var b := StaticBody3D.new()
	var s := CollisionShape3D.new()
	var c := CylinderShape3D.new()
	c.height = 3.0
	c.radius = 0.24
	s.shape = c
	s.position.y = 1.5
	b.add_child(s)
	n.add_child(b)
	return n


static func stapel(nr: int, orte: Array, rng: RandomNumberGenerator) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = netz(nr)
	mm.instance_count = orte.size()
	for i in orte.size():
		mm.set_instance_transform(i, orte[i])
		mm.set_instance_custom_data(i, Color(rng.randf(), rng.randf(), 0, 0))
		StadtNah.melde(mm, i, orte[i], NAH, "baum%d" % nr, _echt.bind(nr))
	var g := MultiMeshInstance3D.new()
	g.multimesh = mm
	g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	return g
