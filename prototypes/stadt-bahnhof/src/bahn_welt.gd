class_name BahnWelt
extends StadtZentrum
## Die Stadtkarte mit fahrender Bahn (src/bahn_welt.tscn): dieselbe Stadt wie zentrum.tscn, dazu Stationen, Strecke und Züge.
## Schneidet Tröge und Gleisfeld in den Stadtboden und legt das Berggelände an die Trasse.

const GELAENDE := "res://src/bahnlinie_gelaende.res" ## Höhen entlang der Bergbahn, aus tools/bahnlinie_plan.py
const BODEN := Rect2(-141, -3400, 2400, 6800) ## fester Stadtboden wie in StadtZentrum._ground_plan

## Fußwege von den Flughafenstationen zu den Vorplätzen der Terminals, Welt x, z; dazu die Pflanzen am Rand
const FLUGWEGE := [
	[[Vector2(148, 1851), Vector2(138, 1852), Vector2(130, 1858), Vector2(125.5, 1868), Vector2(125, 1880)], ["dattelpalme", "kokospalme_a", "zwergpalme", "agave_blau"]],
	[[Vector2(1662, -1356), Vector2(1676, -1358), Vector2(1696, -1371), Vector2(1715, -1391), Vector2(1726, -1410)], ["ahorn_strasse_a", "linde_strasse_a", "hartriegel", "hasel"]],
]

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
	for w: Array in FLUGWEGE:
		_flugweg(w[0], w[1])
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


## Fünf Meter breiter Plattenweg auf Höhe 0 mit Bordsteinen, Laternen, Bänken und Bäumen. arten: zwei Bäume, zwei Sträucher.
func _flugweg(ecken: Array, arten: Array) -> void:
	var kurve := Curve3D.new()
	for i in ecken.size():
		var e: Vector2 = ecken[i]
		var zug: Vector2 = (ecken[mini(i + 1, ecken.size() - 1)] - ecken[maxi(i - 1, 0)]) / 6.0
		kurve.add_point(Vector3(e.x, 0, e.y), -Vector3(zug.x, 0, zug.y), Vector3(zug.x, 0, zug.y))
	var lang := kurve.get_baked_length()
	var n := ceili(lang)
	var p: Array[Vector3] = []
	var q: Array[Vector3] = [] # nach rechts zeigend
	for i in n + 1:
		p.append(kurve.sample_baked(lang * i / n, true))
	for i in n + 1:
		q.append((p[mini(i + 1, n)] - p[maxi(i - 1, 0)]).normalized().cross(Vector3.UP))
	# Streifen: von, bis (quer), Höhe, Stoff; die Bordsteine bekommen dazu ihre Außenseite
	for t: Array in [[-2.5, 2.5, 0.0, "platz_stein"], [-2.68, -2.5, 0.05, "granit"], [2.5, 2.68, 0.05, "granit"]]:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var rand: bool = t[3] == "granit"
		var profil := [Vector2(t[0], t[2]), Vector2(t[1], t[2])]
		if rand:
			profil = [Vector2(t[0], -0.5), Vector2(t[0], t[2]), Vector2(t[1], t[2]), Vector2(t[1], -0.5)]
		for k in profil.size() - 1:
			var a: Vector2 = profil[k]
			var b: Vector2 = profil[k + 1]
			var breit := a.distance_to(b)
			for i in n:
				var normale := (q[i] * (a.y - b.y) + Vector3.UP * (b.x - a.x)).normalized()
				for z: Array in [[i, 0], [i + 1, 1], [i, 1], [i, 0], [i + 1, 0], [i + 1, 1]]:
					var m: Vector2 = b if z[1] else a
					st.set_normal(normale)
					st.set_uv(Vector2(lang * z[0] / n, breit * z[1]))
					st.add_vertex(p[z[0]] + q[z[0]] * m.x + Vector3.UP * m.y)
		st.generate_tangents()
		var netz := MeshInstance3D.new()
		netz.mesh = st.commit()
		netz.material_override = BahnMaterial.get_mat(t[3]) if not rand else StadtMaterials.get_mat("granit")
		add_child(netz)
		if not rand:
			_static(netz.mesh.create_trimesh_shape(), Vector3.ZERO)
	for i in range(4, n - 2, 4):
		var seite := 1.0 if (i / 4) % 2 else -1.0
		var ort_ := func(weit: float) -> Vector3: return p[i] + q[i] * seite * weit
		var grad := rad_to_deg(atan2(-q[i].z * seite, q[i].x * seite))
		var l: Vector3 = ort_.call(3.1)
		if BahnTrasse.abstand(l.x, l.z) < 8.0:
			continue
		if (i / 4) % 3 == 0:
			put("street_lamp_01", l.x, -l.z, -0.2, 0, {"scale": 1.35, "far": true})
		elif (i / 4) % 3 == 1:
			var b: Vector3 = ort_.call(1.9)
			put("modular_street_seating", b.x, -b.z, 0.0, grad)
		if not "gruen" in StadtPlatz.ohne:
			var b: Vector3 = ort_.call(-5.4)
			pflanze(arten[(i / 4) % 2], b.x, -b.z, -0.2, i * 61.0, 1.0)
			for k in 5:
				var s: Vector3 = ort_.call(3.9 + 0.9 * (k % 2)) + (p[i + 1] - p[i]).normalized() * (k - 2.0) * 1.1
				pflanze(arten[2 + k % 2], s.x, -s.z, -0.2, k * 70.0, 0.9)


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


## Öffnet das Gelände hinter einem Tunnelportal: Loch in der Röhre, dahinter Erde über der Decke, Betonplatte über der Naht.
func _tunnelmund(t: Terrain3D, tor: Vector3, rein: Vector3) -> void:
	var quer := rein.cross(Vector3.UP)
	var r := t.vertex_spacing
	for i in range(-16, 17):
		for k in range(-16, 17):
			var p := Vector3(roundf(tor.x / r) + i, 0, roundf(tor.z / r) + k) * r
			var tief := (p - tor).dot(rein)
			var seite := absf((p - tor).dot(quer))
			if seite > 7.0 or tief < -0.6:
				continue
			if tief < 1.5:
				if seite < 5.2:
					t.data.set_control_hole(p, true)
			elif tief < 26.0:
				p.y = t.data.get_height(p)
				t.data.set_height(p, maxf(p.y, tor.y + 7.4 + 0.05 * tief))
	var b := Basis(quer, Vector3.UP, -rein)
	var oben := "halt_plattenschnee" if tor.y > 40.0 else "hof_beton" # nur oben am Berg liegt Schnee
	# Decke und zwei Wangen: Mitte quer, Mitte hoch, Größe
	for q: Array in [[0.0, 7.1, Vector3(17.6, 0.5, 5.0), oben], [-7.0, 3.0, Vector3(3.6, 8.2, 4.6), "hof_beton"], [7.0, 3.0, Vector3(3.6, 8.2, 4.6), "hof_beton"]]:
		var m := MeshInstance3D.new()
		var f := BoxMesh.new()
		f.size = q[2]
		m.mesh = f
		m.transform = Transform3D(b, tor + rein * 3.1 + quer * float(q[0]) + Vector3.UP * float(q[1]))
		m.material_override = BahnMaterial.get_mat(q[3])
		add_child(m)
		var s := BoxShape3D.new()
		s.size = f.size
		_static(s, m.position, b)
	# Schotterboden, wo das Loch bis vor das Portal reicht
	var g := MeshInstance3D.new()
	var e := PlaneMesh.new()
	e.size = Vector2(10.4, 6.0)
	g.mesh = e
	g.transform = Transform3D(b, tor + rein * 0.5 + Vector3.DOWN * 0.60)
	g.material_override = BahnMaterial.get_mat("schotter")
	add_child(g)
	var u := BoxShape3D.new()
	u.size = Vector3(10.4, 0.4, 6.0)
	_static(u, g.position + Vector3.DOWN * 0.2, b)


# --- Berge -------------------------------------------------------------------------------------------------------------------
## Einschnitt und Damm der Bergbahn: Höhen setzen, Bäume auf der Trasse entfernen.
func _berg(t: Terrain3D) -> void:
	if ResourceLoader.exists(GELAENDE):
		for p: Vector3 in load(GELAENDE).get_meta("punkte"):
			t.data.set_height(p, p.y)
	for q: Array in _netz.bau.portale:
		if q[0] > 2200.0:
			_tunnelmund(t, Vector3(q[0], q[1], q[2]), Vector3(q[3], 0, q[4]).normalized())
	t.data.update_maps(Terrain3DRegion.TYPE_MAX, true, false)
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
