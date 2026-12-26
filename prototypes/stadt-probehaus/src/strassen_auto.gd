class_name StadtStrassenAuto
extends Node3D
## Ein Auto für Verkehr und Parkstreifen: nah das ganze Modell mit drehenden Rädern, ab FERN Metern ein einziges Netz.
## Vorn ist -z, der Ursprung liegt mittig auf der Fahrbahn.

const FERN := 60.0
const GRUPPE := "autos" ## alle Autos, in die man einsteigen kann (FahrAuto)
## Material des Lacks je Modell
const LACK := {"bmw_e30": "BMW_E30_M3_PAINT", "skoda_octavia": "primary", "mercedes_sprinter": "Carrosserie"}
const FARBEN := [Color(0.80, 0.81, 0.82), Color(0.80, 0.81, 0.82), Color(0.42, 0.44, 0.46), Color(0.33, 0.35, 0.37), Color(0.05, 0.05, 0.06), Color(0.05, 0.05, 0.06), Color(0.05, 0.12, 0.28),
	Color(0.12, 0.27, 0.44), Color(0.45, 0.05, 0.05), Color(0.08, 0.20, 0.13), Color(0.52, 0.46, 0.36)]
const TRANSPORTER := [Color(1, 1, 1), Color(1, 1, 1), Color(0.75, 0.77, 0.80), Color(0.90, 0.80, 0.50), Color(0.45, 0.60, 0.80)]

static var _bau := {}
static var _lacke := {}

var laenge := 4.4
var breite := 1.7
var hoehe := 1.4
var _achsen: Array[Node3D] = []
var _radius := 0.31


func _init(modell: String, farbe: int, faehrt := false) -> void:
	var b := bauteile(modell)
	_modell = modell
	_farbe = farbe
	add_to_group(GRUPPE)
	laenge = b.masse.z
	breite = b.masse.x
	hoehe = b.masse.y
	_radius = b.radius
	var ton: Color = (TRANSPORTER if modell == "mercedes_sprinter" else FARBEN)[farbe % (TRANSPORTER if modell == "mercedes_sprinter" else FARBEN).size()]
	var nah := _teil(b.kasten, 0.0, FERN)
	nah.set_surface_override_material(b.lack, _lack(modell, b.kasten.surface_get_material(b.lack), ton))
	nah.lod_bias = 0.6
	for r: Array in b.raeder: # [Netz, Achsmitte]
		var m := _teil(r[0], 0.0, FERN)
		m.position = r[1]
		m.lod_bias = 0.6
		if faehrt:
			_achsen.append(m)
	var f := _teil(b.fern, FERN, 1600.0)
	var lin := ton.srgb_to_linear()
	f.set_instance_shader_parameter("lack", Vector3(lin.r, lin.g, lin.b))
	var s := _teil(b.fern, 0.0, FERN) # Schatten des nahen Wagens aus dem einfachen Netz
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	s.lod_bias = 0.5


func _teil(netz: Mesh, von: float, bis: float) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = netz
	m.visibility_range_begin = von
	m.visibility_range_end = bis
	m.custom_aabb = AABB(Vector3(-breite / 2, 0, -laenge / 2), Vector3(breite, hoehe, laenge)) if m.position == Vector3.ZERO else AABB()
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if von == 0.0 else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	add_child(m)
	return m


## Lage der Leuchten je Modell: vorn und hinten [halber Abstand, Höhe, Abstand von der Mitte], Vorderseite bei -z
const LEUCHTEN := {"bmw_e30": [[0.50, 0.60, 2.08], [0.55, 0.655, 2.11]], "skoda_octavia": [[0.56, 0.69, 2.30], [0.63, 0.88, 2.27]], "mercedes_sprinter": [[0.74, 0.97, 2.85], [0.86, 1.05, 2.81]]}
static var _schein := {}
var _modell := ""
var _farbe := 0
var _lichter: Node3D


## Scheinwerfer und Rücklichter; licht(true) schaltet sie ein.
func beleuchten() -> void:
	_lichter = Node3D.new()
	_lichter.visible = false
	add_child(_lichter)
	var l: Array = LEUCHTEN[_modell]
	for s: float in [-1.0, 1.0]:
		_fleck(Vector3(s * l[0][0], l[0][1], -l[0][2] - 0.02), 0.52, "weiss")
		_fleck(Vector3(s * l[1][0], l[1][1], l[1][2] + 0.02), 0.34, "rot")
	var k := SpotLight3D.new() # ein Kegel für beide Scheinwerfer
	k.position = Vector3(0, l[0][1], -l[0][2] - 0.15)
	k.rotation.x = deg_to_rad(-4.5)
	k.spot_angle = 34.0
	k.spot_angle_attenuation = 1.6
	k.spot_range = 30.0
	k.light_energy = 9.0
	k.light_color = Color(1.0, 0.93, 0.80)
	k.light_size = 0.15
	k.distance_fade_enabled = true
	k.distance_fade_begin = 75.0
	k.distance_fade_length = 25.0
	_lichter.add_child(k)
	var r := OmniLight3D.new()
	r.position = Vector3(0, 0.6, l[1][2] + 0.35)
	r.light_color = Color(1.0, 0.06, 0.03)
	r.light_energy = 0.8
	r.omni_range = 3.2
	r.distance_fade_enabled = true
	r.distance_fade_begin = 50.0
	_lichter.add_child(r)


func licht(an: bool) -> void:
	if _lichter:
		_lichter.visible = an


## Heller Lichtpunkt, der immer zur Kamera zeigt.
func _fleck(ort: Vector3, groesse: float, art: String) -> void:
	if not _schein.has(art):
		var g := GradientTexture2D.new()
		g.width = 64
		g.height = 64
		g.fill = GradientTexture2D.FILL_RADIAL
		g.fill_from = Vector2(0.5, 0.5)
		g.fill_to = Vector2(0.5, 0.0)
		g.gradient = Gradient.new()
		g.gradient.offsets = PackedFloat32Array([0.0, 0.16, 0.36, 1.0])
		g.gradient.colors = PackedColorArray([Color.WHITE, Color.WHITE, Color(0.12, 0.12, 0.12), Color.BLACK])
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
		m.albedo_texture = g
		m.albedo_color = Color(5.0, 4.6, 3.9) if art == "weiss" else Color(3.2, 0.12, 0.06)
		m.disable_receive_shadows = true
		_schein[art] = m
	var f := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2.ONE * groesse
	f.mesh = q
	f.material_override = _schein[art]
	f.position = ort
	f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	f.visibility_range_end = 700.0
	_lichter.add_child(f)


func modell() -> String:
	return _modell


## Dreht die Räder um den gefahrenen Weg.
func rollen(weg: float) -> void:
	for a in _achsen:
		a.rotate_object_local(Vector3.RIGHT, -weg / _radius)


static func _lack(modell: String, vorlage: Material, ton: Color) -> Material:
	var k := modell + ton.to_html()
	if not _lacke.has(k):
		var m := vorlage.duplicate() as BaseMaterial3D
		m.albedo_color = ton
		if modell != "mercedes_sprinter":
			m.metallic = 0.25
			m.roughness = 0.24
			m.clearcoat_enabled = true
			m.clearcoat = 0.8
			m.clearcoat_roughness = 0.06
		_lacke[k] = m
	return _lacke[k]


## Netze eines Modells: kasten (ohne Räder), raeder [[Netz, Mitte]], fern (ein Netz), lack (Fläche des Lacks), masse, radius.
static func bauteile(modell: String) -> Dictionary:
	if _bau.has(modell):
		return _bau[modell]
	var s := (load("res://assets/models/%s.glb" % modell) as PackedScene).instantiate() as Node3D
	var a := (load("res://src/street.gd") as GDScript).call("bounds", s) as AABB
	var null_ := Transform3D(Basis.IDENTITY, -Vector3(a.get_center().x, a.position.y, a.get_center().z))
	null_ = Transform3D(Basis(Vector3.UP, PI), Vector3.ZERO) * null_ # die Vorlagen schauen nach +z
	var kasten := []
	var raeder := [[], []]
	var alle := []
	var netze := [] # [Netz, Lage]
	var maass := AABB()
	for m: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
		if m.mesh == null or m.mesh.get_faces().size() < 12:
			continue
		var t := m.transform
		var p := m.get_parent()
		while p != s and p is Node3D:
			t = (p as Node3D).transform * t
			p = p.get_parent()
		t = null_ * s.transform * t
		if modell == "mercedes_sprinter": # in der Vorlage schwebt ein loses Teil einen Meter hinter dem Heck
			m.mesh = _ohne_loses(m.mesh, t, 2.6)
		var h := t * m.mesh.get_aabb()
		maass = h if netze.is_empty() else maass.merge(h)
		netze.append([m.mesh, t])
	var mitten := Transform3D(Basis.IDENTITY, Vector3(0, 0, -maass.get_center().z)) # ohne das lose Teil neu mittig setzen
	for n: Array in netze:
		var t: Transform3D = mitten * (n[1] as Transform3D)
		var q := t * (n[0] as Mesh).get_aabb()
		var rund := q.size.y > 0.15 and q.size.y < 0.95 and q.size.z < 0.95 and q.end.y < 0.95 and q.get_center().y < 0.5 and absf(q.get_center().z) > 1.0 and (q.size.x < 0.55 or q.size.x > 1.85)
		(raeder[0 if q.get_center().z < 0 else 1] if rund else kasten).append([n[0], t])
	if modell == "bmw_e30": # dieses Modell steht mit eingeschlagener Vorderachse da: gerade Hinterräder nach vorn übernehmen
		var weg := Transform3D(Basis.IDENTITY, Vector3(0, 0, -1.415 - 1.18))
		raeder[0] = raeder[1].map(func(q: Array) -> Array: return [q[0], weg * (q[1] as Transform3D)])
	var out := {"masse": maass.size, "raeder": [], "radius": 0.31}
	out.kasten = _vereint(kasten, true)
	out.lack = 0
	for i in (out.kasten as Mesh).get_surface_count():
		var stoff := (out.kasten as Mesh).surface_get_material(i) as BaseMaterial3D
		if stoff and stoff.emission_enabled: # Im Modell strahlt der Rückleuchtenspiegel zehnfach weiß, auch bei Tag
			stoff.emission_enabled = false
		if stoff and stoff.resource_name == "BMW_E30_M3_BLACKOUT": # ganz schwarzes Metall schluckt innen jedes Licht
			stoff.albedo_color = Color(0.11, 0.11, 0.115)
			stoff.metallic = 0.0
			stoff.roughness = 0.7
		elif stoff and stoff.resource_name == "Interrieur":
			stoff.metallic = 0.0
		if (out.kasten as Mesh).surface_get_material(i).resource_name == LACK[modell]:
			out.lack = i
	for r: Array in raeder:
		if r.is_empty():
			continue
		var box: AABB = r[0][1] * (r[0][0] as Mesh).get_aabb()
		for q: Array in r:
			var c: AABB = q[1] * (q[0] as Mesh).get_aabb()
			if c.size.y > box.size.y:
				box = c
		var mitte := Vector3(0, box.get_center().y, box.get_center().z)
		var rad := []
		for q: Array in r:
			rad.append([q[0], Transform3D(Basis.IDENTITY, -mitte) * (q[1] as Transform3D)])
		out.radius = box.size.y / 2.0
		out.raeder.append([_vereint(rad, true), mitte])
	out.masse.x = minf(out.masse.x, 2.05)
	alle = kasten + raeder[0] + raeder[1]
	out.fern = _fernnetz(alle, LACK[modell])
	s.free()
	_bau[modell] = out
	return out


## Ein Netz aus allen Teilen, die Farben der Texturen stecken in den Ecken.
static func _fernnetz(teile: Array, lack: String) -> Mesh:
	var vs := PackedVector3Array()
	var ns := PackedVector3Array()
	var cs := PackedColorArray()
	var ix := PackedInt32Array()
	for q: Array in teile:
		var netz: Mesh = q[0]
		var t: Transform3D = q[1]
		var nb := t.basis.inverse().transposed()
		for i in netz.get_surface_count():
			var mat := netz.surface_get_material(i) as BaseMaterial3D
			var ton := mat.albedo_color.srgb_to_linear()
			var bild: Image = null
			if mat.albedo_texture:
				bild = mat.albedo_texture.get_image()
				if bild.is_compressed():
					bild.decompress()
				bild.resize(128, 128, Image.INTERPOLATE_BILINEAR)
			if mat.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED and mat.albedo_color.a < 0.95:
				ton = Color(0.012, 0.014, 0.016) # Scheiben
				bild = null
			var arr := netz.surface_get_arrays(i)
			var v0: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			var n0: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]
			var uv: PackedVector2Array = arr[Mesh.ARRAY_TEX_UV] if arr[Mesh.ARRAY_TEX_UV] != null else PackedVector2Array()
			var ab := vs.size()
			var anteil := 0.0 if mat.resource_name == lack else 1.0
			for k in v0.size():
				vs.append(t * v0[k])
				ns.append((nb * n0[k]).normalized())
				var c := Color(1, 1, 1) if anteil == 0.0 and bild == null else ton
				if bild and uv.size() > k:
					var b := bild.get_pixel(clampi(int(fposmod(uv[k].x, 1.0) * 128), 0, 127), clampi(int(fposmod(uv[k].y, 1.0) * 128), 0, 127)).srgb_to_linear()
					c = Color(c.r * b.r, c.g * b.g, c.b * b.b)
				c.a = anteil
				cs.append(c)
			for k: int in arr[Mesh.ARRAY_INDEX]:
				ix.append(ab + k)
	var arr2 := []
	arr2.resize(Mesh.ARRAY_MAX)
	arr2[Mesh.ARRAY_VERTEX] = vs
	arr2[Mesh.ARRAY_NORMAL] = ns
	arr2[Mesh.ARRAY_COLOR] = cs
	arr2[Mesh.ARRAY_INDEX] = ix
	var im := ImporterMesh.new()
	var m := ShaderMaterial.new()
	m.shader = load("res://src/shaders/fernauto.gdshader")
	im.add_surface(Mesh.PRIMITIVE_TRIANGLES, arr2, [], {}, m)
	im.generate_lods(60.0, 25.0, [])
	return im.get_mesh()


## Dasselbe Netz ohne Dreiecke, die ganz hinter z liegen.
static func _ohne_loses(netz: Mesh, t: Transform3D, z: float) -> Mesh:
	if (t * netz.get_aabb()).end.z <= z:
		return netz
	var out := ArrayMesh.new()
	for i in netz.get_surface_count():
		var a := netz.surface_get_arrays(i)
		var p: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		var neu_ix := PackedInt32Array()
		for k in range(0, ix.size(), 3):
			if minf((t * p[ix[k]]).z, minf((t * p[ix[k + 1]]).z, (t * p[ix[k + 2]]).z)) <= z:
				neu_ix.append_array([ix[k], ix[k + 1], ix[k + 2]])
		var nutzt := PackedInt32Array() # lose Punkte auf einen benutzten legen, sonst bleibt die Hülle zu lang
		nutzt.resize(p.size())
		for k in neu_ix: nutzt[k] = 1
		for k in p.size():
			if nutzt[k] == 0: p[k] = p[neu_ix[0]]
		a[Mesh.ARRAY_VERTEX] = p
		a[Mesh.ARRAY_INDEX] = neu_ix
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		out.surface_set_material(i, netz.surface_get_material(i))
	return out


## Fasst [Netz, Lage] zu einem Netz mit einer Fläche je Material zusammen, auf Wunsch mit Detailstufen.
static func _vereint(list: Array, lods: bool) -> ArrayMesh:
	var by := {}
	for q: Array in list:
		var m := q[0] as Mesh
		for i in m.get_surface_count():
			var mat := m.surface_get_material(i)
			if not by.has(mat):
				by[mat] = SurfaceTool.new()
			(by[mat] as SurfaceTool).append_from(m, i, q[1])
	if not lods:
		var plain := ArrayMesh.new()
		for mat: Material in by:
			(by[mat] as SurfaceTool).commit(plain)
			plain.surface_set_material(plain.get_surface_count() - 1, mat)
		return plain
	var out := ImporterMesh.new()
	for mat: Material in by:
		var st := by[mat] as SurfaceTool
		st.index()
		var a := st.commit_to_arrays()
		for k in [Mesh.ARRAY_CUSTOM0, Mesh.ARRAY_CUSTOM1, Mesh.ARRAY_CUSTOM2, Mesh.ARRAY_CUSTOM3]:
			a[k] = null
		out.add_surface(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, mat)
	out.generate_lods(60.0, -1.0, [])
	return out.get_mesh()
