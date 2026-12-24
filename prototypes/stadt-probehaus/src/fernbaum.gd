class_name StadtFernbaum
extends RefCounted
## Bäume ab etwa 130 m: zwei gekreuzte Seitenansichten und eine Krone von oben (Bilder aus tools/baumbacken.gd), 6 Dreiecke je Baum.

const ARTEN := [["linde_strasse_a", 10.6], ["ahorn_strasse_a", 10.6], ["buche_park_a", 13.0]] ## [Art, Kantenlänge des Bildes in m]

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
	m.shader = load("res://src/shaders/fernbaum.gdshader")
	m.set_shader_parameter("t_bild", load("res://assets/textures/fernhaus/baum_%d.png" % nr))
	st.set_material(m)
	_netze[nr] = st.commit()
	return _netze[nr]


static func stapel(nr: int, orte: Array, rng: RandomNumberGenerator) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = netz(nr)
	mm.instance_count = orte.size()
	for i in orte.size():
		mm.set_instance_transform(i, orte[i])
		mm.set_instance_custom_data(i, Color(rng.randf(), rng.randf(), 0, 0))
	var g := MultiMeshInstance3D.new()
	g.multimesh = mm
	g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	return g
