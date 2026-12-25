class_name FlughafenBau
extends Node3D
## Stellt ein Modell aus blender/flughafen.py auf: Materialien, Kollision, bewegliche Teile, gestapelte Waren, Lampen, Einrichtung.

const GRIFF := 32 ## Ebene der Knöpfe und Hebel: nur für den Blickstrahl, nicht im Weg

var ort: StadtOrt
var data := {}
var parts := {} ## Name -> Node3D
var meshes := {} ## Vorlagen ohne Lage
var teile := {} ## Name -> FlugTeil
var gruppen := {} ## Gruppe -> Array[FlugTeil]
var body: StaticBody3D


static func at(a: Array) -> Vector3:
	return Vector3(a[0], a[2], -a[1])


func load_from(place: StadtOrt, file: String) -> void:
	ort = place
	name = file
	data = JSON.parse_string(FileAccess.get_file_as_string("res://assets/haus/%s.json" % file))
	var root := (load("res://assets/haus/%s.glb" % file) as PackedScene).instantiate() as Node3D
	add_child(root)
	ort._dress(root, false)
	FlugMaterial.dress(root, true)
	for n: Node3D in root.find_children("*", "Node3D", true, false):
		var k := String(n.name)
		if k.begins_with("vorlage_") or k.begins_with("muster_"):
			meshes[k.get_slice("_", 0) + "_" + k.substr(k.find("_") + 1)] = (n as MeshInstance3D).mesh
			n.queue_free()
			continue
		parts[k] = n
	_solid()
	_stacks()
	for t: Dictionary in data.teile:
		_part(t)
	for l: Array in data.lampen:
		_downlight(l)
	for q: Array in data.dinge:
		var o: Dictionary = q[5]
		if q[0] in ["wine_bottles_01", "brass_goblets", "ceramic_vase_03", "tea_set_01", "croissant", "carrot_cake", "strawberry_chocolate_cake", "calathea_orbifolia_01", "anthurium_botany_01"]:
			o["solid"] = false
		if q[0] == "calathea_orbifolia_01":
			o["only"] = ["_b"]
		elif q[0] == "anthurium_botany_01":
			o["only"] = ["_c"]
		ort.row._item(q[0], q[1], q[2], q[3], q[4], o)


## Einbaustrahler: Lichtkegel nach unten, damit Lichtinseln entstehen und die Decke nicht fleckig wird.
func _downlight(l: Array) -> void:
	var s := SpotLight3D.new()
	s.position = ort.v(l[0], l[1], l[2])
	s.rotation.x = -PI / 2.0
	s.light_color = Color(1.0, 0.86, 0.68)
	s.light_energy = float(l[3]) * 5.0
	s.spot_range = float(l[4]) * 1.15
	s.spot_angle = 52.0
	s.spot_angle_attenuation = 0.8
	s.light_specular = 0.4
	s.shadow_enabled = float(l[3]) > 1.0
	s.shadow_bias = 0.04
	s.shadow_caster_mask = 1 # Dach, Fassade und Paneele liegen auf Ebene 2: sie kosten in jeder Lampe und schatten dort nichts ab
	s.distance_fade_enabled = true
	s.distance_fade_begin = 34.0
	s.distance_fade_shadow = 11.0
	s.distance_fade_length = 8.0
	add_child(s)


func mesh(n: String) -> Mesh:
	return meshes["vorlage_" + n]


# --- Kollision ----------------------------------------------------------------------------------------
func _solid() -> void:
	body = StaticBody3D.new()
	add_child(body)
	for k: Array in data.kasten:
		add_box(ort.v((k[0] + k[3]) / 2.0, (k[1] + k[4]) / 2.0, (k[2] + k[5]) / 2.0), Vector3(k[3] - k[0], k[5] - k[2], k[4] - k[1]))
	for z: Array in data.get("zylinder", []):
		var c := CollisionShape3D.new()
		var s := CylinderShape3D.new()
		s.radius = z[3]
		s.height = z[4]
		c.shape = s
		c.position = ort.v(z[0], z[1], z[2] + z[4] / 2.0)
		body.add_child(c)
	for p: Array in data.get("platten", []):
		add_box(ort.v(p[0], p[1], p[2] + p[5] / 2.0), Vector3(p[3], p[5], p[4]), Basis(Vector3.UP, p[6]))
	for s: Array in data.get("schraegen", []): # schräge Wand über der Linie (y0, z0) bis (y1, z1)
		var a := ort.v((s[0] + s[3]) / 2.0, s[1], s[2])
		var b := ort.v((s[0] + s[3]) / 2.0, s[4], s[5])
		add_box((a + b) / 2.0 + Vector3.UP * s[6] / 2.0, Vector3(s[3] - s[0], s[6], a.distance_to(b)), _slope(a, b))
	for r: Array in data.get("rampen", []):
		ramp(ort.v((r[0] + r[1]) / 2.0, r[2], r[3]), ort.v((r[0] + r[1]) / 2.0, r[4], r[5]), r[1] - r[0])


static func _slope(a: Vector3, b: Vector3) -> Basis:
	return Basis.looking_at((b - a).normalized(), Vector3.UP)


func add_box(p: Vector3, size: Vector3, b := Basis.IDENTITY) -> void:
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = size.abs().max(Vector3.ONE * 0.02)
	c.shape = s
	c.transform = Transform3D(b, p)
	body.add_child(c)


## Schräge Ebene zum Hinaufgehen; a und b liegen auf der Oberfläche.
func ramp(a: Vector3, b: Vector3, width: float) -> void:
	var t := _slope(a, b)
	add_box((a + b) / 2.0 - t.y * 0.1, Vector3(width, 0.2, a.distance_to(b)), t)


# --- Gestapelte Netze ------------------------------------------------------------------------------------
func _stacks() -> void:
	for n: String in data.muster:
		var m: Mesh = meshes["muster_" + n]
		var size := m.get_aabb().size.length()
		var far := n.begins_with("licht_") or n == "zaunpfosten"
		var cell := 400.0 if far else 9.0
		var bins := {}
		for a: Array in data.muster[n]:
			var x := Vector3(a[0], a[2], -a[1])
			var y := Vector3(a[3], a[5], -a[4])
			var z := Vector3(a[6], a[8], -a[7])
			var t := Transform3D(Basis(x, z, -y), Vector3(a[9], a[11], -a[10]))
			var key := Vector3i(floori(t.origin.x / cell), roundi(t.origin.y / 5.0) if not far else 0, floori(t.origin.z / cell))
			if not bins.has(key):
				bins[key] = []
			bins[key].append(t)
		for key: Vector3i in bins:
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = m
			mm.instance_count = bins[key].size()
			for i in mm.instance_count:
				mm.set_instance_transform(i, bins[key][i])
			var g := MultiMeshInstance3D.new()
			g.multimesh = mm
			g.name = "%s_%d_%d" % [n, key.x, key.z]
			g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			g.lod_bias = 0.5
			if not far:
				g.visibility_range_end = clampf(size * 60.0, 26.0, 90.0)
			if far or size < 0.6:
				g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			g.add_to_group("muster_" + n)
			add_child(g)


# --- Bewegliche Teile ---------------------------------------------------------------------------------------
func _part(t: Dictionary) -> void:
	var m := parts[t.n] as MeshInstance3D
	var b := FlugTeil.new()
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	var a := m.mesh.get_aabb()
	s.size = a.size.max(Vector3.ONE * 0.03)
	c.position = a.get_center()
	if t.has("griff"):
		s.size = Vector3(t.griff[0], t.griff[2], t.griff[1])
		c.position.y += float(t.get("griff_z", 0.0))
	c.shape = s
	b.add_child(c)
	m.add_child(b)
	b.setup(m, float(t.get("grad", 0.0)), at(t.weg) if t.has("weg") else Vector3.ZERO)
	b.axis = {"x": Vector3.RIGHT, "y": Vector3.FORWARD, "z": Vector3.UP}[t.get("achse", "z")]
	b.hint = t.get("text", "")
	if t.art in ["knopf", "hahn", "fernrohr"] or (t.has("griff") and t.art == "dreh"):
		b.collision_layer = GRIFF
	b.set_meta("teil", t)
	teile[t.n] = b
	if t.has("gruppe"):
		if not gruppen.has(t.gruppe):
			gruppen[t.gruppe] = []
		gruppen[t.gruppe].append(b)
	ort.movables.append(b)


## Knopf kurz eindrücken.
func press(b: FlugTeil) -> void:
	var w := create_tween()
	w.tween_method(b.set_amount, 0.0, 1.0, 0.08)
	w.tween_method(b.set_amount, 1.0, 0.0, 0.22)


## Verschmilzt Netze [[Mesh, Transform3D], …] zu einem Netz mit einer Fläche je Material, auf Wunsch mit neuen Detailstufen.
static func merged(list: Array, lods: bool) -> ArrayMesh:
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
