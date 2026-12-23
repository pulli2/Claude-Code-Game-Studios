class_name StadtOrt
extends "res://src/street.gd"
## Gemeinsame Grundlage der weiteren Orte (Wohnviertel, Zentrum): Licht, Straße, Häuser aus JSON, Hecken, Rasen, Aufzüge.

var data := {} ## Hausname -> Eintrag aus der JSON-Datei
var sprigs: Array[Mesh] = []
var blades: Array[Mesh] = []
var rng := RandomNumberGenerator.new()


## Lädt eine Hausdatei; liefert die Wurzel mit einem Knoten je Haus.
## Spiegelsonde je Raum. Im Schulviertel aus: dort liefen einzelne Sonden über (weiße Flecke), GI und SSR reichen.
var room_probes := true


func load_houses(file: String) -> Node3D:
	for d: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://assets/haus/%s.json" % file)):
		data[d.name] = d
	return (load("res://assets/haus/%s.glb" % file) as PackedScene).instantiate() as Node3D


## Stellt ein begehbares Haus samt Einrichtung auf.
func furnish(d: Dictionary, node: Node3D, frame: Transform3D) -> void:
	node.get_parent().remove_child(node)
	node.owner = null
	add_child(node)
	node.transform = frame
	_dress(node, true)
	house_frame = frame
	into = Node3D.new()
	node.add_child(into)
	for p: Array in d.dinge:
		row._item(p[0], p[1], p[2], p[3], p[4], p[5])
	row._flush()
	for l: Array in d.lampen:
		pendant(l[0], l[1], l[2], l[3], l[4], l[5], l[6])
	for r: Array in d.teppiche:
		box(r[0], r[1], r[5], r[2], r[3], r[5] + 0.012, r[4], false)
	for t: Dictionary in d.get("treppen", []):
		flight(t.x0, t.x1, t.z0, t.z1, t.y0, t.D1)
	for k: String in d.get("raeume", {}) if room_probes else {}:
		var q: Array = d.raeume[k]
		probe(q[0], q[1], q[4], q[2], q[3], q[5])
	for a: Dictionary in d.get("aufzuege", []):
		if String(a.name).ends_with("_u"):
			for b: Dictionary in d.aufzuege:
				if b.name == String(a.name).replace("_u", "_o"):
					add_child(StadtAufzug.new(self, node, a, b))
	into = self
	house_frame = Transform3D.IDENTITY


## Kopie eines Hauses nur als Kulisse, auf Wunsch gespiegelt und in anderen Materialien.
func copy_house(src: Node3D, frame: Transform3D, colors := {}, parts: Array = []) -> Node3D:
	var h := src.duplicate(0) as Node3D
	for c in h.get_children():
		if not c is MeshInstance3D:
			h.remove_child(c)
			c.free()
			continue
		var m := c as MeshInstance3D
		for q in m.get_children():
			m.remove_child(q)
			q.free()
		if not parts.is_empty():
			var keep := false
			for k: String in parts:
				keep = keep or String(m.name).contains(k)
			m.visible = keep
		for i in m.mesh.get_surface_count():
			var mat := m.mesh.surface_get_material(i)
			for k: String in colors:
				if mat == StadtMaterials.get_mat(k):
					m.set_surface_override_material(i, StadtMaterials.get_mat(colors[k]))
	add_child(h)
	h.transform = frame
	return h


func _process(_dt: float) -> void:
	cull_lamps()


func cull_lamps() -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	for l in lamps:
		var d := l.position - cam.global_position
		l.visible = d.length() < 22.0 and absf(d.y - 1.0) < 9.0 and not l.has_meta("aus")
		var shade: bool = l.get_meta("shadow") and d.length() < 7.5
		if l.shadow_enabled != shade:
			l.shadow_enabled = shade


func base() -> void:
	add_child(street_side)
	add_child(yard_side)
	into = self
	rng.seed = 5
	_light()
	row = StadtHaeuser.new(self, false)


func start(x: float, y: float, z := 0.05, deg := 0.0) -> void:
	player = StadtPlayer.new()
	add_child(player)
	player.position = v(x, y, z)
	player.rotation.y = deg_to_rad(deg)
	player.eye.attributes = _exposure()


# --- Garten -----------------------------------------------------------------------------------------
## Geschnittene Hecke: einzelne Blätter in Büscheln auf leicht unebener Oberfläche, dunkler Kern dahinter, mit Kollision.
func hedge(x0: float, y0: float, x1: float, y1: float, h := 1.1, ground := -0.3, thick := 0.55) -> void:
	if sprigs.is_empty():
		_sprigs()
	var mat := StadtHof.leaf_material(Color(0.050, 0.110, 0.022), Color(0.21, 0.34, 0.075), 0.004, 0.06)
	var a := Vector2(minf(x0, x1), minf(y0, y1)) - Vector2.ONE * thick / 2.0
	var b := Vector2(maxf(x0, x1), maxf(y0, y1)) + Vector2.ONE * thick / 2.0
	# Flächen: Ecke, Laufrichtung, Breite, Normale; die Oberseite steht getrennt
	var along := b.x - a.x > b.y - a.y
	var length := maxf(b.x - a.x, b.y - a.y)
	var tiles := ceili(length / 2.0)
	for i in tiles:
		var u0 := length * i / tiles
		var u1 := length * (i + 1) / tiles
		var pts: Array[Transform3D] = []
		for side in 3:
			var area := (u1 - u0) * (thick if side == 2 else h)
			for q in int(area * 130.0):
				pts.append(_leaf_spot(a, along, thick, h, ground, side, rng.randf_range(u0, u1), rng.randf()))
		for end in 2: # Stirnseiten
			if i == (0 if end == 0 else tiles - 1):
				for q in int(thick * h * 130.0):
					pts.append(_leaf_spot(a, along, thick, h, ground, 3 + end, length * end, rng.randf()))
		for k in range(pts.size() - 1, 0, -1): # mischen, damit die ferne Auswahl alle Seiten bedeckt
			var m := rng.randi() % (k + 1)
			var was := pts[k]
			pts[k] = pts[m]
			pts[m] = was
		var cut := pts.size() / 4
		for part: Array in [[pts.slice(0, cut), 70.0, 2.1], [pts.slice(cut), 16.0, 1.0]]:
			var at: Array = part[0]
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = sprigs[i % 3]
			mm.instance_count = at.size()
			for k in at.size():
				mm.set_instance_transform(k, at[k].scaled_local(Vector3.ONE * float(part[2])))
			var g := MultiMeshInstance3D.new()
			g.multimesh = mm
			g.material_override = mat
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			g.visibility_range_end = part[1]
			into.add_child(g)
	box(a.x + 0.03, a.y + 0.03, ground, b.x - 0.03, b.y - 0.03, ground + h - 0.03, "heckenkern")


## Lage eines Büschels: Seite 0/1 lang, 2 oben, 3/4 Stirn. Blätter zeigen nach außen.
func _leaf_spot(a: Vector2, along: bool, thick: float, h: float, ground: float, side: int, u: float, t: float) -> Transform3D:
	var bulge := 0.022 * sin(u * 3.1) + 0.018 * sin(u * 7.7 + t * 5.0) + rng.randf_range(-0.02, 0.025)
	var p: Vector3 # u längs, quer, Höhe
	var n: Vector3
	match side:
		0, 1:
			p = Vector3(u, -bulge if side == 0 else thick + bulge, t * h)
			n = Vector3(0, -1 if side == 0 else 1, 0.25)
		2:
			p = Vector3(u, t * thick, h + bulge)
			n = Vector3(0, 0, 1)
		_:
			p = Vector3(u + (-bulge if side == 3 else bulge), rng.randf() * thick, t * h)
			n = Vector3(-1 if side == 3 else 1, 0, 0.25)
	if not along:
		p = Vector3(p.y, p.x, p.z)
		n = Vector3(n.y, n.x, n.z)
	var out := v(n.x, n.y, n.z).normalized()
	var turn := Basis(Quaternion(Vector3.UP, out)) * Basis(Vector3.UP, rng.randf() * TAU)
	return Transform3D(turn.scaled(Vector3.ONE * rng.randf_range(0.8, 1.25)), v(a.x + p.x, a.y + p.y, ground + p.z))


## Drei Büschel aus je acht gefalteten Blättern, Blattspitzen nach oben und außen.
func _sprigs() -> void:
	for k in 3:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in 8:
			var turn := Basis(Vector3.UP, i * TAU / 8.0 + rng.randf_range(-0.3, 0.3)) * Basis(Vector3.RIGHT, rng.randf_range(0.25, 1.25))
			var o := Vector3(rng.randf_range(-0.045, 0.045), rng.randf_range(-0.015, 0.02), rng.randf_range(-0.045, 0.045))
			var l := rng.randf_range(0.042, 0.062)
			var w := l * 0.30
			var base := o
			var tip := o + turn * Vector3(0, -0.004, l)
			var mid := o + turn * Vector3(0, -0.003, l * 0.45)
			for sx: float in [-1.0, 1.0]:
				var edge := o + turn * Vector3(sx * w, 0.006, l * 0.42)
				var tri := [base, mid, edge, mid, tip, edge] if sx < 0 else [base, edge, mid, mid, edge, tip]
				var n := (turn * Vector3(-sx * 0.35, 1, 0)).normalized()
				for q: Vector3 in tri:
					st.set_normal(n)
					st.set_uv(Vector2(0.5, clampf((q - o).length() / l, 0.0, 1.0)))
					st.add_vertex(q)
		sprigs.append(st.commit())


## Lattenzaun aus Kiefer.
func fence(x0: float, y0: float, x1: float, y1: float, mat := "lack_weiss", ground := -0.3, h := 0.95) -> void:
	var a := Vector2(x0, y0)
	var b := Vector2(x1, y1)
	var n := roundi(a.distance_to(b) / 0.13)
	var rot := Basis(Vector3.UP, atan2(y1 - y0, x1 - x0))
	var pick := PrismMesh.new()
	pick.size = Vector3(0.075, 0.06, 0.022)
	pick.material = StadtMaterials.get_mat(mat)
	var lath := BoxMesh.new()
	lath.size = Vector3(0.075, h, 0.022)
	lath.material = pick.material
	for part: Array in [[lath, h / 2.0], [pick, h + 0.03]]:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = part[0]
		mm.instance_count = n + 1
		for i in n + 1:
			var p := a.lerp(b, i / float(n))
			mm.set_instance_transform(i, Transform3D(rot, v(p.x, p.y, ground + 0.06 + part[1])))
		var g := MultiMeshInstance3D.new()
		g.multimesh = mm
		into.add_child(g)
	var dx := 0.03 if x0 != x1 else 0.02
	for z: float in [0.28, 0.75]:
		box(minf(x0, x1) - 0.02, minf(y0, y1) + 0.015, ground + z, maxf(x0, x1) + 0.02, maxf(y0, y1) + 0.015 + dx, ground + z + 0.07, mat, false)
	var s := BoxShape3D.new()
	s.size = Vector3(absf(x1 - x0) + 0.05, h, absf(y1 - y0) + 0.05)
	_static(s, v((x0 + x1) / 2.0, (y0 + y1) / 2.0, ground + h / 2.0))


## Rasenfläche mit echten Halmen in der Nähe. holes: Rechtecke ohne Halme.
func lawn(x0: float, y0: float, x1: float, y1: float, holes: Array = [], ground := -0.3, density := 150.0) -> void:
	box(x0, y0, ground - 0.3, x1, y1, ground, "rasen")
	if blades.is_empty():
		_blades()
	var mat: Material = StadtHof.leaf_material(Color(0.045, 0.095, 0.022), Color(0.21, 0.30, 0.075), 0.006, 0.07)
	var nx := ceili((x1 - x0) / 3.0)
	var ny := ceili((y1 - y0) / 3.0)
	for i in nx:
		for j in ny:
			var pts: Array[Transform3D] = []
			for q in int((x1 - x0) / nx * (y1 - y0) / ny * density):
				var x := lerpf(x0, x1, (i + rng.randf()) / nx)
				var y := lerpf(y0, y1, (j + rng.randf()) / ny)
				var free := true
				for r: Array in holes:
					free = free and not (x > r[0] and x < r[2] and y > r[1] and y < r[3])
				if free:
					pts.append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(1.1, rng.randf_range(0.7, 1.35), 1.1)), v(x, y, ground)))
			if pts.is_empty():
				continue
			# Ein Viertel der Halme bleibt bis 24 m stehen, der Rest nur um den Spieler herum
			var cut := pts.size() / 4
			for part: Array in [[pts.slice(0, cut), 24.0], [pts.slice(cut), 9.0]]:
				var at: Array = part[0]
				var mm := MultiMesh.new()
				mm.transform_format = MultiMesh.TRANSFORM_3D
				mm.mesh = blades[(i + j) % 3]
				mm.instance_count = at.size()
				for k in at.size():
					mm.set_instance_transform(k, at[k])
				var g := MultiMeshInstance3D.new()
				g.multimesh = mm
				g.material_override = mat
				g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				g.visibility_range_end = part[1]
				into.add_child(g)


func _blades() -> void:
	for k in 3:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in 15:
			var a := rng.randf() * TAU
			var o := Vector3(rng.randf_range(-0.075, 0.075), 0, rng.randf_range(-0.075, 0.075))
			var h := rng.randf_range(0.035, 0.075)
			var side := Vector3(cos(a), 0, sin(a)) * rng.randf_range(0.0016, 0.0028)
			var bend := Vector3(-sin(a), 0, cos(a)) * rng.randf_range(0.008, 0.035)
			var mid := o + bend * 0.35 + Vector3.UP * h * 0.6
			var n := (Vector3.UP + Vector3(-sin(a), 0, cos(a)) * 0.4).normalized()
			for q: Vector3 in [o - side, o + side, mid + side * 0.8, o - side, mid + side * 0.8, mid - side * 0.8, mid - side * 0.8, mid + side * 0.8, o + bend + Vector3.UP * h]:
				st.set_normal(n)
				st.add_vertex(q)
		blades.append(st.commit())
