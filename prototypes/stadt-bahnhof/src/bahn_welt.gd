class_name BahnWelt
extends StadtZentrum
## Die Stadtkarte mit fahrender Bahn (src/bahn_welt.tscn): dieselbe Stadt wie zentrum.tscn, dazu Stationen, Strecke und Züge.
## Schneidet Tröge und Gleisfeld in den Stadtboden und legt das Berggelände an die Trasse.

const GELAENDE := "res://src/bahnlinie_gelaende.res" ## Höhen entlang der Bergbahn, aus tools/bahnlinie_plan.py
const BODEN := Rect2(-141, -3400, 2400, 6800) ## fester Stadtboden wie in StadtZentrum._ground_plan

@export var ab := "stadtmitte" ## Station, an der die Figur beginnt

var bahn: Bahnlinie
var _netz: Dictionary


func _ready() -> void:
	_netz = JSON.parse_string(FileAccess.get_file_as_string(Bahnlinie.DATEN))
	super()
	bahn.umgebung = self
	add_child(bahn)
	boden_schneiden()
	for n: String in ["strand_west", "strand_ost"]:
		_strandplatz(-float(_netz.stationen[n].p[-1]))
	if not "gruen" in StadtPlatz.ohne:
		_bahnhofspark()
	if ski:
		bahn.gelaende = ski.gelaende
		_berg(ski.gelaende)
	bahn.hinstellen(ab)


## Die Figur kann hier auch Züge bedienen.
func start(x: float, y: float, z := 0.05, deg := 0.0) -> void:
	bahn = Bahnlinie.new()
	bahn.name = "Bahnlinie"
	var p := BahnSpieler.new()
	p.ort = bahn
	bahn.spieler = p
	player = p
	add_child(p)
	p.position = v(x, y, z)
	p.rotation.y = deg_to_rad(deg)
	p.eye.attributes = _exposure()


func _ground_plan() -> void:
	box(-188, StadtKueste.SUED, -1.0, -141, StadtKueste.NORD, -0.19, "asphalt")
	var flaechen := [BODEN]
	for l: Array in _netz.bau.loecher:
		var neu := []
		for f: Rect2 in flaechen:
			neu.append_array(Bahnlinie.ohne_loch(f, Rect2(l[0], l[1], l[2] - l[0], l[3] - l[1])))
		flaechen = neu
	for f: Rect2 in flaechen:
		var s := BoxShape3D.new()
		s.size = Vector3(f.size.x, 2.0, f.size.y)
		_static(s, Vector3(f.get_center().x, -1.15, f.get_center().y))


# --- Trasse freihalten ----------------------------------------------------------------------------------------------------
func pflanze(art: String, x: float, y: float, z: float, deg: float, size := 1.0) -> Node3D:
	var n := super(art, x, y, z, deg, size)
	var hoch: float = StadtPflanzen.netze(art)[0].get_aabb().size.y * size
	if z < 5.0 and BahnTrasse.abstand(x, -y) < (7.5 if hoch > 5.0 else 2.6 if hoch < 1.6 else 4.5):
		n.visible = false
	return n


func _fernbaum(nr: int, x: float, y: float, fake: Dictionary, size := 1.0) -> void:
	if BahnTrasse.abstand(x, -y) > 8.5:
		super(nr, x, y, fake, size)


## Offener Platz zwischen Uferstraße und Strandstation: Wellenmosaik, Palmen in Beeten, Bänke und Laternen. y in Stadtmetern.
func _strandplatz(y: float) -> void:
	for q: Array in [[Vector2(48.0, 8.0), -166.0, "halt_welle"], [Vector2(48.0, 9.4), -157.2, "platz_stein"]]:
		var m := MeshInstance3D.new()
		var f := PlaneMesh.new()
		f.size = q[0]
		m.mesh = f
		m.transform = Transform3D(Basis(Vector3.UP, PI / 2.0), v(q[1], y, -0.045))
		m.material_override = BahnMaterial.get_mat(q[2])
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(m)
	for i in 5:
		var py := y - 20.0 + i * 10.0
		if absf(py - y) < 1.0: # Mittelachse bleibt frei als Weg zur Treppe
			continue
		var x := -159.4
		box(x - 1.3, py - 1.3, -0.3, x + 1.3, py + 1.3, 0.36, "granit")
		box(x - 1.12, py - 1.12, 0.3, x + 1.12, py + 1.12, 0.365, "erde", false)
		super.pflanze(["dattelpalme", "kokospalme_a"][i % 2], x, py, 0.33, i * 77.0, 0.95 + 0.04 * i)
		for k in 4:
			var a := k * PI / 2.0 + 0.78
			super.pflanze(["agave_blau", "zwergpalme", "agave_bunt"][(i + k) % 3], x + cos(a) * 0.85, py + sin(a) * 0.85, 0.34, k * 90.0, 0.42)
		put("modular_street_seating", x + 3.4, py, -0.045, 90)
		put("street_lamp_01", x - 5.8 + 11.0 * (i % 2), py + 5.0, -0.045, 0, {"scale": 1.35, "far": true})


## Baumgruppen und Sträucher neben Bahnhof und Gleisfeld. Rechtecke in Weltkoordinaten x, z.
func _bahnhofspark() -> void:
	var r := RandomNumberGenerator.new()
	r.seed = 9
	var da: Array[Vector2] = []
	for f: Array in [[Rect2(962, 96, 58, 130), 20, 34], [Rect2(962, -182, 58, 130), 20, 34], [Rect2(1097, -190, 26, 420), 34, 60]]:
		var q: Rect2 = f[0]
		for i in int(f[1]) * 6:
			var p := Vector2(r.randf_range(q.position.x, q.end.x), r.randf_range(q.position.y, q.end.y))
			if da.size() < 400 and not da.any(func(a: Vector2) -> bool: return a.distance_to(p) < 9.0):
				da.append(p)
				pflanze(["linde_strasse_a", "ahorn_strasse_a", "buche_park_a", "linde_strasse_b"][r.randi() % 4], p.x, -p.y, -0.22, r.randf() * 360.0, r.randf_range(0.75, 1.25))
		for i in int(f[2]): # Strauchgruppen, dichter an der Mauer des Gleisfelds
			var p := Vector2(r.randf_range(q.position.x, q.end.x), r.randf_range(q.position.y, q.end.y))
			for k in 3:
				var e := p + Vector2.from_angle(r.randf() * TAU) * r.randf_range(0.5, 1.6)
				pflanze(["hartriegel", "hasel", "lorbeer"][r.randi() % 3], e.x, -e.y, -0.22, r.randf() * 360.0, r.randf_range(0.8, 1.35))


func boden_schneiden() -> void:
	for l: Array in _netz.bau.loecher:
		_ausschneiden(Rect2(l[0], l[1], l[2] - l[0], l[3] - l[1]))


# --- Boden ------------------------------------------------------------------------------------------------------------------
## Nimmt ein Rechteck (Welt x, z) aus allen flachen Bodennetzen der Stadt heraus.
func _ausschneiden(loch: Rect2) -> void:
	for m: MeshInstance3D in find_children("*", "MeshInstance3D", true, false):
		if bahn.is_ancestor_of(m) or not m.mesh is ArrayMesh or m.skeleton != NodePath("") and m.skin:
			continue
		var b := m.global_transform * m.get_aabb()
		if b.size.x < 60.0 or b.size.z < 60.0 or b.position.y > 0.5 or b.end.y < -0.9 or not Rect2(b.position.x, b.position.z, b.size.x, b.size.z).intersects(loch):
			continue
		m.mesh = ohne_rechteck(m.mesh, m.global_transform, loch)


static func ohne_rechteck(mesh: ArrayMesh, lage: Transform3D, loch: Rect2) -> ArrayMesh:
	var aus := ArrayMesh.new()
	var ecken := PackedVector2Array([loch.position, Vector2(loch.end.x, loch.position.y), loch.end, Vector2(loch.position.x, loch.end.y)])
	for s in mesh.get_surface_count():
		var f := mesh.surface_get_arrays(s)
		var pos: PackedVector3Array = f[Mesh.ARRAY_VERTEX]
		var ix := PackedInt32Array(f[Mesh.ARRAY_INDEX]) if f[Mesh.ARRAY_INDEX] else PackedInt32Array(range(pos.size()))
		var welt := PackedVector2Array()
		for p in pos:
			var q := lage * p
			welt.append(Vector2(q.x, q.z))
		var neu := PackedInt32Array()
		for i in range(0, ix.size(), 3):
			var t := [ix[i], ix[i + 1], ix[i + 2]]
			var d := PackedVector2Array([welt[t[0]], welt[t[1]], welt[t[2]]])
			var r := Rect2(d[0], Vector2.ZERO).expand(d[1]).expand(d[2])
			if not r.intersects(loch) or absf((d[1] - d[0]).cross(d[2] - d[0])) < 0.0001:
				neu.append_array(t)
				continue
			var links := (d[1] - d[0]).cross(d[2] - d[0]) > 0.0
			for q in Geometry2D.clip_polygons(d, ecken):
				var ersatz := Geometry2D.triangulate_polygon(q)
				var basis_: int = (f[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
				for p in q:
					_zwischen(f, t, _anteile(p, d))
				for k in range(0, ersatz.size(), 3):
					var a := q[ersatz[k]]
					var gleich := ((q[ersatz[k + 1]] - a).cross(q[ersatz[k + 2]] - a) > 0.0) == links
					neu.append_array([basis_ + ersatz[k], basis_ + ersatz[k + (1 if gleich else 2)], basis_ + ersatz[k + (2 if gleich else 1)]])
		if neu.is_empty():
			continue
		f[Mesh.ARRAY_INDEX] = neu
		aus.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, f)
		aus.surface_set_material(aus.get_surface_count() - 1, mesh.surface_get_material(s))
	return aus


static func _anteile(p: Vector2, d: PackedVector2Array) -> Vector3:
	var ganz := (d[1] - d[0]).cross(d[2] - d[0])
	var v_ := (p - d[0]).cross(d[2] - d[0]) / ganz
	var w := (d[1] - d[0]).cross(p - d[0]) / ganz
	return Vector3(1.0 - v_ - w, v_, w)


## Hängt an alle Felder des Netzes einen gemittelten Punkt der drei Ecken t an.
static func _zwischen(f: Array, t: Array, g: Vector3) -> void:
	for k in Mesh.ARRAY_INDEX:
		if f[k] == null:
			continue
		var a: Variant = f[k]
		if k == Mesh.ARRAY_TANGENT or typeof(a) == TYPE_PACKED_FLOAT32_ARRAY and a.size() == (f[0] as PackedVector3Array).size() * 4:
			for i in 4:
				a.append(a[t[0] * 4 + i])
		elif k != Mesh.ARRAY_VERTEX:
			a.append(a[t[0]] * g.x + a[t[1]] * g.y + a[t[2]] * g.z)
		f[k] = a
	var p: PackedVector3Array = f[0]
	p.append(p[t[0]] * g.x + p[t[1]] * g.y + p[t[2]] * g.z)
	f[0] = p


# --- Berge -------------------------------------------------------------------------------------------------------------------
## Einschnitt und Damm der Bergbahn: Höhen setzen, Bäume auf der Trasse entfernen.
func _berg(t: Terrain3D) -> void:
	if ResourceLoader.exists(GELAENDE):
		for p: Vector3 in load(GELAENDE).get_meta("punkte"):
			t.data.set_height(p, p.y)
		t.data.update_maps(0, true, false)
	var weite := float(t.region_size) * t.vertex_spacing
	var bahnhof := Vector2(_netz.stationen.berg.p[0], _netz.stationen.berg.p[-1])
	for ort_: Vector2i in t.data.get_region_locations():
		var r := t.data.get_region(ort_)
		var ecke := Vector3(ort_.x * weite, 0, ort_.y * weite)
		var anders := false
		for art: Variant in r.instances:
			for zelle: Variant in r.instances[art]:
				var l: Array = r.instances[art][zelle]
				var lagen: Array = []
				var farben := PackedColorArray()
				for i in (l[0] as Array).size():
					var p: Vector3 = (l[0][i] as Transform3D).origin + ecke
					if BahnTrasse.abstand(p.x, p.z, 11.0) < 10.5 or absf(p.x - bahnhof.x) < 25.0 and absf(p.z - bahnhof.y) < 62.0:
						continue
					lagen.append(l[0][i])
					farben.append(l[1][i])
				if lagen.size() != (l[0] as Array).size():
					(l[0] as Array).assign(lagen)
					l[1] = farben
					anders = true
		if anders:
			t.instancer.update_mmis(-1, ort_, true)
