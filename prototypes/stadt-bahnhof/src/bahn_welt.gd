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
	for l: Array in _netz.bau.loecher:
		_ausschneiden(Rect2(l[0], l[1], l[2] - l[0], l[3] - l[1]))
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
