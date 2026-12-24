class_name BahnhofBau
extends Node3D
## Stellt ein Modell aus blender/bahnhof.py, gleishalle.py oder gueterhof.py auf: Materialien, Kollision, bewegliche Teile,
## gestapelte Netze, Lampen, Einrichtung. Alles Ortsspezifische (Uhren, Anzeigen, Aktionen) macht bahnhof.gd.

const GRIFF := 32 ## Ebene der Knöpfe und Griffe: nur für den Blickstrahl, nicht im Weg
const GROSS := 1200.0 ## Sichtweite für Bauteile ("bau_…")

var ort: StadtOrt
var data := {}
var parts := {} ## Name -> Node3D
var meshes := {} ## Vorlagen
var teile := {} ## Name -> BahnTeil
var gruppen := {} ## Gruppe -> Array[BahnTeil]
var body: StaticBody3D
var lampen: Array[Light3D] = []


static func at(a: Array) -> Vector3:
	return Vector3(a[0], a[2], -a[1])


func load_from(place: StadtOrt, file: String) -> void:
	ort = place
	name = file
	data = JSON.parse_string(FileAccess.get_file_as_string("res://assets/haus/%s.json" % file))
	var root := (load("res://assets/haus/%s.glb" % file) as PackedScene).instantiate() as Node3D
	add_child(root)
	BahnMaterial.dress(root)
	for n: Node3D in root.find_children("*", "Node3D", true, false):
		var k := String(n.name)
		if k.begins_with("muster_"):
			meshes[k.substr(7)] = (n as MeshInstance3D).mesh
			n.queue_free()
			continue
		parts[k] = n
		if n is MeshInstance3D:
			_fest(n as MeshInstance3D, k)
	_solid()
	_stacks()
	for n: Dictionary in data.get("namen", []):
		_name(n)
	for t: Dictionary in data.teile:
		_part(t)
	for l: Array in data.lampen:
		_lamp(l)
	for q: Array in data.dinge:
		ort.row._item(q[0], q[1], q[2], q[3], q[4], q[5])


## Schatten und Lichtrechnung je nach Bereich.
func _fest(m: MeshInstance3D, k: String) -> void:
	if k.contains("glas") or k.begins_with("anz_") or k.begins_with("bild_") or k.contains("mark") or k.begins_with("uhr_"):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	if k.begins_with("bild_"):
		var s := StandardMaterial3D.new()
		s.albedo_texture = load("res://assets/bilder/%s.jpg" % k.get_slice("~", 1).trim_suffix("_001"))
		s.roughness = 0.62
		m.material_override = s
	elif k.begins_with("fest_bau") or k.begins_with("fest_halle_"):
		m.layers = 1


func _lamp(l: Array) -> void:
	var o: Dictionary = l[5]
	var p := ort.v(l[0], l[1], l[2])
	var q: Light3D
	if o.get("art", "") == "rund":
		var s := OmniLight3D.new()
		s.omni_range = float(l[4])
		s.omni_attenuation = 1.3
		s.light_energy = float(l[3]) * 0.9
		q = s
	else:
		var s := SpotLight3D.new()
		s.rotation.x = -PI / 2.0
		s.spot_range = float(l[4]) * 1.2
		s.spot_angle = 58.0
		s.spot_angle_attenuation = 0.7
		s.light_energy = float(l[3]) * 4.6
		s.shadow_enabled = float(l[3]) > 1.5
		s.shadow_bias = 0.04
		q = s
	q.position = p
	q.light_color = Color(1.0, 0.84, 0.62)
	q.light_specular = 0.35
	q.distance_fade_enabled = true
	q.distance_fade_begin = 60.0 if float(l[3]) > 1.5 else 34.0
	q.distance_fade_shadow = 16.0
	q.distance_fade_length = 10.0
	add_child(q)
	lampen.append(q)


# --- Kollision ----------------------------------------------------------------------------------------
func _solid() -> void:
	body = StaticBody3D.new()
	add_child(body)
	for k: Array in data.kasten:
		add_box(ort.v((k[0] + k[3]) / 2.0, (k[1] + k[4]) / 2.0, (k[2] + k[5]) / 2.0), Vector3(k[3] - k[0], k[5] - k[2], k[4] - k[1]))
	for s: Dictionary in data.get("schraegen", []): # schräge Wand über der Linie p bis q
		var a := at(s.p)
		var b := at(s.q)
		add_box((a + b) / 2.0 + Vector3.UP * float(s.h) / 2.0, Vector3(s.b, s.h, a.distance_to(b)), slope(a, b))
	for r: Dictionary in data.get("rampen", []):
		ramp(at(r.p), at(r.q), r.b)


static func slope(a: Vector3, b: Vector3) -> Basis:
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
	var t := slope(a, b)
	add_box((a + b) / 2.0 - t.y * 0.1, Vector3(width, 0.2, a.distance_to(b) + 0.02), t)


## Schriftzug mit dem Stadtnamen (src/stadt.json); wird bei langen Namen verkleinert, damit er auf das Schild passt.
func _name(n: Dictionary) -> void:
	const PX := 72
	var f := FontVariation.new()
	f.base_font = load("res://assets/schrift/%s.ttf" % n.font)
	f.spacing_glyph = roundi(float(n.space) / float(n.size) * PX)
	var t := TextMesh.new()
	t.text = String(n.t).replace("{NAME}", StadtBahnhof.stadt.to_upper())
	t.font = f
	t.font_size = PX
	t.pixel_size = float(n.size) / PX
	t.depth = float(n.tief)
	t.material = BahnMaterial.get_mat(n.mat)
	var a := t.get_aabb()
	var k := minf(1.0, float(n.breite) / maxf(a.size.x, 0.01))
	var x := -a.position.x * k if n.align == "l" else -a.get_center().x * k
	var m := MeshInstance3D.new()
	m.name = "stadtname"
	m.mesh = t
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.visibility_range_end = clampf(float(n.size) * 400.0, 60.0, 400.0)
	m.transform = lage(n.m) * Transform3D(Basis.from_scale(Vector3(k, k, 1.0)), Vector3(x, -a.position.y * k + float(n.size) * 0.35 * (1.0 - k), float(n.tief) / 2.0 + 0.001))
	add_child(m)


# --- Gestapelte Netze ------------------------------------------------------------------------------------
static func lage(a: Array) -> Transform3D:
	return Transform3D(Basis(Vector3(a[0], a[2], -a[1]), Vector3(a[6], a[8], -a[7]), -Vector3(a[3], a[5], -a[4])), Vector3(a[9], a[11], -a[10]))


func _stacks() -> void:
	for n: String in data.muster:
		var m: Mesh = meshes[n]
		var size := m.get_aabb().size.length()
		var bau := n.begins_with("bau_")
		var cell := 40.0 if bau else 11.0
		var bins := {}
		for a: Array in data.muster[n]:
			var t := lage(a)
			var key := Vector3i(floori(t.origin.x / cell), floori((t.origin.y + 0.5) / 6.0), floori(t.origin.z / cell))
			if not bins.has(key):
				bins[key] = []
			bins[key].append(t)
		for key: Vector3i in bins:
			var g := stapel(m, bins[key])
			g.name = "%s_%d_%d_%d" % [n, key.x, key.y, key.z]
			g.visibility_range_end = GROSS if bau else clampf(size * 55.0, 24.0, 160.0)
			g.visibility_range_end_margin = 4.0
			if size < 0.7 or n.contains("scheibe"):
				g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			g.add_to_group("muster_" + n)
			add_child(g)


static func stapel(m: Mesh, lagen: Array) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = m
	mm.instance_count = lagen.size()
	for i in lagen.size():
		mm.set_instance_transform(i, lagen[i])
	var g := MultiMeshInstance3D.new()
	g.multimesh = mm
	g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	return g


# --- Bewegliche Teile ---------------------------------------------------------------------------------------
func _part(t: Dictionary) -> void:
	var b := teil_bauen(parts[t.n] as MeshInstance3D, t)
	teile[t.n] = b
	if t.has("gruppe"):
		if not gruppen.has(t.gruppe):
			gruppen[t.gruppe] = []
		gruppen[t.gruppe].append(b)
	ort.movables.append(b)


static func teil_bauen(m: MeshInstance3D, t: Dictionary) -> BahnTeil:
	var b := BahnTeil.new()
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
	if t.has("falten"):
		b.folded = Vector3(t.falten[0], t.falten[2], t.falten[1])
	if t.art in ["knopf", "hahn", "taste"]:
		b.collision_layer = GRIFF
	b.set_meta("teil", t)
	return b


## Knopf kurz eindrücken.
func press(b: BahnTeil, seconds := 0.08) -> void:
	var w := create_tween()
	w.tween_method(b.set_amount, 0.0, 1.0, seconds)
	w.tween_method(b.set_amount, 1.0, 0.0, seconds * 2.5)
