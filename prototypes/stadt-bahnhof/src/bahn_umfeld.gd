class_name BahnUmfeld
extends RefCounted
## Umgebung des Bahnhofs: Vorplatz mit Pflaster, Beeten und Brunnen, Straße mit Taxis und Verkehr, Häuserblöcke der Stadt,
## Wald auf den Hängen. Alles Feste steht in blender/vorplatz.py, hier kommen Boden, Pflanzen, Autos und Häuser dazu.

const LACKE := [Color(0.80, 0.81, 0.82), Color(0.80, 0.81, 0.82), Color(0.42, 0.44, 0.46), Color(0.42, 0.44, 0.46), Color(0.05, 0.05, 0.06), Color(0.05, 0.05, 0.06), Color(0.05, 0.12, 0.28), Color(0.12, 0.27, 0.44),
	Color(0.45, 0.05, 0.05), Color(0.08, 0.20, 0.13), Color(0.52, 0.46, 0.36)]
const TAXI := Color(0.86, 0.80, 0.62)
const TEMPO := 11.0 ## Stadtverkehr in m/s
const SPUR := {1: -56.6, -1: -52.4} ## Fahrspuren nach Fahrtrichtung

var ort: StadtBahnhof
var bau: BahnhofBau
var ziel: Node3D ## Knoten, an dem Boden, Brunnen und Beete hängen
var _netze := {} ## Autonetze mit einfärbbarem Lack
var _striche: Array[Rect2] = []
var _verkehr: Array[Dictionary] = []
var _schatten := {}


func _init(o: StadtBahnhof) -> void:
	ort = o
	ziel = o


func aufbauen() -> void:
	_brunnenplatz()
	ort.bauten.append(bau)
	_platz()
	_boden()
	_beete()
	_haeuser()
	_strichnetz()
	_parkplaetze()
	_wagen_unterwegs()
	_wald()


## Nur der Vorplatz bis zur Straße der Stadtkarte; Häuser, Straßen und Verkehr bringt dort die Stadt mit.
func vorplatz(an: Node3D) -> BahnhofBau:
	ziel = an
	_brunnenplatz()
	_platz()
	ort.box(-66, -58.9, -0.6, 66, -46.16, -0.012, "gehweg")
	_platte(-66, -58.9, 66, -46.16, 0.0, "platz_pflaster")
	_platte(-5.0, -58.9, 5.0, -46.16, 0.004, "platz_stein")
	ort.box(-66, -59.06, -0.6, 66, -58.9, 0.004, "granit", false)
	_beete()
	return bau


func _brunnenplatz() -> void:
	bau = BahnhofBau.new()
	ziel.add_child(bau)
	bau.load_from(ort, "bahnhof_vorplatz")
	for q: Array in [["fest_wasser_ruhe", 0.0], ["fest_wasser_strahl", 1.0]]:
		var m := bau.parts[q[0]] as MeshInstance3D
		var w := StadtMaterials.water(q[1])
		if q[1] == 0.0:
			w.set_shader_parameter("tint", Vector3(0.05, 0.10, 0.095))
			w.set_shader_parameter("cover", 0.62)
		m.material_override = w
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var ton := BahnKlang.loop_at(ziel, "wasser", 34.0, 5.0)
	ton.position = ort.v(0, -26, 1.2)
	ton.volume_db = -8.0
	ton.play()


# --- Boden ---------------------------------------------------------------------------------------------------------------
func _platte(x0: float, y0: float, x1: float, y1: float, z: float, mat: String) -> void:
	var m := MeshInstance3D.new()
	var p := PlaneMesh.new()
	p.size = Vector2(x1 - x0, y1 - y0)
	m.mesh = p
	m.position = ort.v((x0 + x1) / 2.0, (y0 + y1) / 2.0, z)
	m.material_override = BahnMaterial.get_mat(mat)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	ziel.add_child(m)


func _platz() -> void:
	ort.box(-66, -46, -0.6, 66, 0.0, -0.012, "gehweg")
	for q: Array in [[-66.0, -45.05], [53.55, 66.0]]: # neben dem Gebäude bis zum Hausbahnsteig
		ort.box(q[0], 0.0, -1.3, q[1], 20.0, -0.012, "gehweg")
		_platte(q[0], 0.0, q[1], 20.0, 0.0, "platz_pflaster")
	_platte(-66, -46, 66, 0, 0.0, "platz_pflaster")
	# helle Plattenbahnen: vor der Fassade, Mittelachse, rings um den Brunnen
	_platte(-66, -5.2, 66, 0.0, 0.004, "platz_stein")
	_platte(-5.0, -46, 5.0, -5.2, 0.004, "platz_stein")
	for e: float in [-1.0, 1.0]:
		_platte(minf(e * 5.0, e * 66.0), -27.4, maxf(e * 5.0, e * 66.0), -24.6, 0.004, "platz_stein")
	_ring(0, -26, 8.4, 0.006, "platz_stein")
	ort.box(-66, -46.16, -0.6, 66, -46.0, 0.004, "granit", false)


func _boden() -> void: # Stadtboden und Straßen
	ort.box(-1330, -1720, -1.4, 1330, -46.16, -0.15, "asphalt")
	for e: float in [-1.0, 1.0]:
		ort.box(minf(e * 66.0, e * 89.0), -46.16, -1.4, maxf(e * 66.0, e * 89.0), 17.0, -0.15, "asphalt")
		ort.box(minf(e * 89.0, e * 330.0), -46.16, -1.4, maxf(e * 89.0, e * 330.0), 4.0, -0.15, "asphalt")
		ort.box(minf(e * 66.0, e * 89.0), 16.7, -1.3, maxf(e * 66.0, e * 89.0), 17.0, 0.12, "granit")
		var lagen := []
		for i in 8:
			lagen.append(Transform3D(Basis.IDENTITY, ort.v((66.0 if e > 0.0 else -90.0) + i * 3.0, 16.85, 0.0)))
		ort.add_child(BahnhofBau.stapel(ort.bauten[2].meshes.zaunfeld, lagen))
		var c := BoxShape3D.new()
		c.size = Vector3(23, 2.4, 0.1)
		ort._static(c, ort.v(e * 77.5, 16.85, 1.1))
	# Mittelstreifen, Haltelinien, Zebrastreifen in der Platzachse
	for i in 110:
		var x := -330.0 + i * 6.0
		if absf(x + 1.5) > 6.0:
			_striche.append(Rect2(x, -54.56, 3.0, 0.12))
	for i in 9:
		_striche.append(Rect2(-2.2, -59.4 + i * 1.02, 4.4, 0.5))
	for q: Array in [[-3.4, -54.4], [2.95, -59.4]]:
		_striche.append(Rect2(q[0], q[1], 0.4, 4.6))
	for i in 46:
		_striche.append(Rect2(-0.06, -66.0 - i * 6.0, 0.12, 3.0))


func _ring(x: float, y: float, r: float, z: float, mat: String) -> void:
	var c := CylinderMesh.new()
	c.top_radius = r
	c.bottom_radius = r
	c.height = 0.02
	c.radial_segments = 96
	var m := MeshInstance3D.new()
	m.mesh = c
	m.position = ort.v(x, y, z - 0.01)
	m.material_override = BahnMaterial.get_mat(mat)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	ziel.add_child(m)


## Alle Fahrbahnmarkierungen in einem Netz.
func _strichnetz() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_normal(Vector3.UP)
	st.set_tangent(Plane(1, 0, 0, 1))
	for r in _striche:
		var q := [ort.v(r.position.x, r.position.y, -0.143), ort.v(r.end.x, r.position.y, -0.143), ort.v(r.end.x, r.end.y, -0.143), ort.v(r.position.x, r.end.y, -0.143)]
		for k: int in [0, 2, 1, 0, 3, 2]:
			st.add_vertex(q[k])
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	m.material_override = BahnMaterial.get_mat("strich_weiss")
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	ort.add_child(m)


# --- Pflanzen --------------------------------------------------------------------------------------------------------------
func _beete() -> void:
	var i := 0
	for b: Array in bau.data.beete:
		var h: float = b[4]
		ort.box(b[0], b[1], 0.1, b[2], b[3], h - 0.06, "erde", false)
		var m := (float(b[0]) + float(b[2])) / 2.0
		var y := (float(b[1]) + float(b[3])) / 2.0
		ort.pflanze(["linde_strasse_a", "linde_strasse_b"][i % 2], m, y, h - 0.09, i * 77.0, 0.80 + 0.05 * (i % 3))
		var s := CylinderShape3D.new()
		s.height = 3.0
		s.radius = 0.22
		ort._static(s, ort.v(m, y, h + 1.4))
		for k in 10:
			var x := lerpf(b[0] + 0.45, b[2] - 0.45, k / 9.0)
			if absf(x - m) < 0.5:
				continue
			for f: float in [-1.0, 1.0]:
				ort.pflanze("lorbeer", x, y + f * 0.62, h - 0.10, k * 50.0 + i + f * 20.0, 0.36 + 0.05 * ((k + i) % 4))
		i += 1


## Fernfassung einer Laubart: wenige, dafür größere Laubbilder und ein schlichter Stamm.
func _fernbaum(art: String, jedes: int, gross: float) -> ArrayMesh:
	var src: ArrayMesh = StadtPflanzen.netze(art)[2]
	var out := ArrayMesh.new()
	for i in src.get_surface_count():
		if src.surface_get_material(i).resource_name.begins_with("rinde") or src.surface_get_primitive_type(i) != Mesh.PRIMITIVE_TRIANGLES:
			continue
		var a := src.surface_get_arrays(i)
		var vs: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		if vs.size() < 4000:
			continue
		var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		var keep := PackedInt32Array()
		for q in range(0, idx.size() / 6, jedes):
			var c := Vector3.ZERO
			var own := {}
			for k in 6:
				own[idx[q * 6 + k]] = true
			for k: int in own:
				c += vs[k] / own.size()
			for k: int in own:
				vs[k] = c + (vs[k] - c) * gross
			keep.append_array(idx.slice(q * 6, q * 6 + 6))
		a[Mesh.ARRAY_VERTEX] = vs
		a[Mesh.ARRAY_INDEX] = keep
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, src.surface_get_format(i) & (Mesh.ARRAY_FLAG_USE_2D_VERTICES | (0xFFF << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)))
		out.surface_set_material(out.get_surface_count() - 1, src.surface_get_material(i))
	var t := CylinderMesh.new()
	t.top_radius = 0.07
	t.bottom_radius = 0.17
	t.height = 5.0
	t.radial_segments = 5
	t.rings = 1
	var st := SurfaceTool.new()
	st.append_from(t, 0, Transform3D(Basis.IDENTITY, Vector3(0, 2.3, 0)))
	st.commit(out)
	var rinde := StandardMaterial3D.new()
	rinde.albedo_color = Color(0.17, 0.14, 0.11)
	rinde.roughness = 0.95
	out.surface_set_material(out.get_surface_count() - 1, rinde)
	return out


## Mischwald auf den Hängen, in Stapeln von rund 60 m; vorn dichter Saum aus Sträuchern.
func _wald() -> void:
	var arten := []
	for a: String in ["linde_strasse_a", "ahorn_strasse_a", "buche_park_a"]:
		arten.append([_fernbaum(a, 5, 2.1), _fernbaum(a, 26, 4.6)])
	var g := ort.gleis
	var r := RandomNumberGenerator.new()
	r.seed = 12
	var sp := g.mund(48.8)
	var kacheln := {}
	for i in 5200:
		var u := r.randf_range(-sp - 210.0, sp + 210.0)
		var y := r.randf_range(-40.0, 420.0)
		var t := absf(u)
		var frei := y > 128.0 if t < 230.0 else (y > 98.0 or (t > sp - 45.0 and y < 4.0))
		if t > sp + 9.0:
			frei = true
		if not frei or (t < 200.0 and y < 170.0 and r.randf() < 0.5):
			continue
		var p := g.punkt(u, y, g.hoehe(u, y, t > sp))
		var k := Vector3i(floori(p.x / 110.0), floori(p.z / 110.0), r.randi() % 3)
		if not kacheln.has(k):
			kacheln[k] = []
		kacheln[k].append(Transform3D(Basis(Vector3.UP, r.randf() * TAU).scaled(Vector3(1, r.randf_range(0.9, 1.2), 1) * r.randf_range(1.0, 1.7)), p - Vector3.UP * 0.15))
	for k: Vector3i in kacheln:
		for s in 2:
			var m := BahnhofBau.stapel(arten[k.z][s], kacheln[k])
			m.visibility_range_begin = 0.0 if s == 0 else 130.0
			m.visibility_range_end = 130.0 if s == 0 else 0.0
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			ort.add_child(m)


# --- Häuser ---------------------------------------------------------------------------------------------------------------------
## Baufelder 72 x 50 m. Zum Platz hin die ausgearbeiteten Altbaufassaden, dahinter Baukörper mit gemalten Vorderseiten.
func _haeuser() -> void:
	var src := (load("res://assets/haus/fern.glb") as PackedScene).instantiate() as Node3D
	ort._dress(src, false)
	var info := {}
	for d: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://assets/haus/strasse.json")):
		info[d.name] = d
	var names := info.keys()
	var real := {}
	var fake := {}
	for n: String in names:
		real[n] = []
		fake[n] = []
	var platten := [[], []]
	var r := RandomNumberGenerator.new()
	r.seed = 31
	var felder: Array[Vector2] = []
	for i in 16:
		for e: float in [-1.0, 1.0]:
			for j in 25:
				felder.append(Vector2(e * (45.0 + i * 80.0), -85.0 - j * 60.0))
			if i in [1, 2, 3]:
				felder.append(Vector2(e * (45.0 + i * 80.0), -21.0))
	for c in felder:
		var vorn := c.y > -90.0 and absf(c.x) < 130.0
		if vorn:
			ort.box(c.x - 36, c.y - 25, -0.4, c.x + 36, c.y + 25, -0.012, "gehweg")
			ort.box(c.x - 36.14, c.y - 25.14, -0.4, c.x + 36.14, c.y + 25.14, -0.03, "granit", false)
		else:
			platten[0].append(Transform3D(Basis.IDENTITY, ort.v(c.x, c.y, 0)))
		platten[1].append(Transform3D(Basis.IDENTITY, ort.v(c.x, c.y, 0)))
		if not vorn and r.randf() < 0.07 and c.y < -100.0 and absf(c.x) > 50.0: # Park
			for i in 9 if c.length() < 420.0 else 0:
				ort.pflanze("buche_park_a" if i % 3 else "linde_strasse_b", c.x + r.randf_range(-30, 30), c.y + r.randf_range(-19, 19), 0.0, r.randf() * 360, r.randf_range(0.8, 1.15))
			continue
		for side: float in [1.0, -1.0]: # +1 zeigt nach Süden
			var x := -34.0
			while x < 28.0:
				var n: String = names[r.randi() % names.size()]
				var w: float = info[n].W
				if x + w > 35.0:
					break
				var f := Transform3D(Basis.IDENTITY, ort.v(c.x + x, c.y - 22, 0)) if side > 0 else Transform3D(Basis(Vector3.UP, PI), ort.v(c.x + x + w, c.y + 22, 0))
				if vorn and (side > 0) == (c.y > -40.0):
					real[n].append([f, c])
				else:
					fake[n].append(f)
				x += w
		if absf(c.x) < 50.0 and not vorn: # Lücke zum Hof an der Allee schließen
			var n: String = names[r.randi() % names.size()]
			var w: float = info[n].W
			var e := -signf(c.x)
			fake[n].append(Transform3D(Basis(Vector3.UP, e * PI / 2.0), ort.v(c.x + e * 34.5, c.y - e * w / 2.0, 0)))
		if vorn: # Stirnseiten als Eckhäuser: die Fassade steht eine Handbreit vor den Brandwänden
			for e: float in [-1.0, 1.0]:
				var x := -22.0
				while x < 21.9:
					var rest := 44.0 - (x + 22.0)
					var n := ""
					for versuch in 60:
						n = names[r.randi() % names.size()]
						if rest - info[n].W < 0.01 or rest - info[n].W > 6.4:
							break
					var w: float = info[n].W
					var f := minf(w, rest) / w # letztes Haus auf Restbreite
					real[n].append([Transform3D(Basis(Vector3.UP, e * PI / 2.0).scaled_local(Vector3(f, 1, 1)), ort.v(c.x + 0.5 + e * 34.75, c.y + e * x, 0)), c])
					x += w * f
		if vorn: # feste Baukörper für die Kollision
			var s := BoxShape3D.new()
			s.size = Vector3(69.6, 16, 44)
			ort._static(s, ort.v(c.x + 0.5, c.y, 8))
			var o := OccluderInstance3D.new()
			var k := BoxOccluder3D.new()
			k.size = Vector3(64, 8, 38)
			o.occluder = k
			o.position = ort.v(c.x + 0.5, c.y, 4)
			ort.add_child(o)
	var bloecke := {} ## Blockmitte -> [Netz, Lage] der schlichten Baukörper
	for n: String in names:
		var schlicht: Mesh = haeusernetz(n, info[n].W, info[n].top)
		var k := BoxMesh.new()
		k.size = Vector3(info[n].W, float(info[n].top) + 1.0, 11.5)
		for q: Array in real[n]:
			var f: Transform3D = q[0]
			var mitte := ort.v(q[1].x, q[1].y, 8.0)
			if not bloecke.has(mitte):
				bloecke[mitte] = [[], []]
			bloecke[mitte][0].append([schlicht, f.translated(-mitte)])
			bloecke[mitte][1].append([k, f.translated_local(Vector3(k.size.x / 2.0, k.size.y / 2.0, -6.2)).translated(-mitte)])
			for m: MeshInstance3D in src.find_child("fern_" + n, true, false).get_children():
				var g := MeshInstance3D.new()
				g.mesh = m.mesh
				g.transform = f * m.transform
				g.lod_bias = 0.35
				g.visibility_range_end = 125.0
				g.custom_aabb = _um(g.transform.affine_inverse() * mitte)
				g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				ort.add_child(g)
		_hausreihe(haeusernetz(n, info[n].W, info[n].top), fake[n], Transform3D.IDENTITY, 1.0, false)
	for mitte: Vector3 in bloecke:
		for i in 2:
			var g := MeshInstance3D.new()
			g.mesh = BahnLast.verbinden(bloecke[mitte][i])
			g.position = mitte
			g.custom_aabb = _um(Vector3.ZERO)
			if i == 0:
				g.visibility_range_begin = 125.0
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if i else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			ort.add_child(g)
	src.free()
	var war := ort.into
	ort.into = Node3D.new()
	ort.box(-36, -25, -0.4, 36, 25, -0.06, "gehweg", false)
	ort.box(-22.5, -9.9, -0.3, 22.5, 9.9, 0.02, "rasen", false)
	for i in 2:
		var m := ort.into.get_child(i) as MeshInstance3D
		m.mesh.surface_set_material(0, m.material_override)
		_hausreihe(m.mesh, platten[i], Transform3D.IDENTITY, 1.0, false)
	ort.into.free()
	ort.into = war
	for i in 9: # Bäume auf dem Gehweg gegenüber und in der Allee
		for e: float in [-1.0, 1.0]:
			ort.tree(e * (13.0 + i * 13.0), -61.6, i * 47.0, -0.02, 0.40)
			if i < 7:
				ort.tree(e * 10.6, -72.0 - i * 17.0, i * 71.0, -0.02, 0.40)
		if i < 8:
			ort.put("street_lamp_01", -98.0 + i * 28.0, -60.7, -0.02, 0, {"scale": 1.35, "far": true})
	var hoch := ort.load_houses("hochhaus") # Hochhäuser der Innenstadt am Horizont, je Turm ein Netz
	ort.add_child(hoch)
	ort._dress(hoch, false)
	var tuerme := {}
	for t: Array in [["glas", -205, -445], ["deco", 125, -505], ["kontor", 285, -385], ["wohnturm", -365, -565], ["deco", -125, -745], ["glas", 365, -685], ["wohnturm", 45, -985]]:
		if not tuerme.has(t[0]):
			var h := hoch.find_child(t[0], true, false) as Node3D
			var liste := []
			for m: MeshInstance3D in h.find_children("*", "MeshInstance3D", true, false):
				for k: String in ["_schale", "_sockel", "_halle", "_portal"]:
					if m.mesh and String(m.name).contains(k):
						liste.append([m.mesh, h.global_transform.affine_inverse() * m.global_transform])
						break
			tuerme[t[0]] = BahnLast.verbinden(liste)
		_hausreihe(tuerme[t[0]], [Transform3D(Basis(Vector3.UP, PI), ort.v(t[1], t[2] + 18.0, 0))], Transform3D.IDENTITY, 0.5, false)
	ort.remove_child(hoch)
	hoch.queue_free()


## Hülle mit festem Mittelpunkt, damit alle Häuser eines Blocks gemeinsam umschalten.
static func _um(m: Vector3) -> AABB:
	return AABB(m - Vector3(40, 30, 40), Vector3(80, 60, 80))


# --- Autos ------------------------------------------------------------------------------------------------------------------------
## Ein Auto als ein Netz; der Lack nimmt die Farbe des einzelnen Wagens an.
func _auto(n: String) -> ArrayMesh:
	if not _netze.has(n):
		var st := {}
		for q: Array in ort.row._parts(n, {}):
			var m := q[0] as Mesh
			for i in m.get_surface_count():
				var mat := m.surface_get_material(i)
				if not st.has(mat):
					st[mat] = SurfaceTool.new()
				(st[mat] as SurfaceTool).append_from(m, i, q[1])
		var im := ImporterMesh.new()
		for mat: Material in st:
			var k := mat
			if mat is StandardMaterial3D and mat.resource_name in ["primary", "BMW_E30_M3_PAINT"]:
				var l := mat.duplicate() as StandardMaterial3D
				l.albedo_color = Color.WHITE
				l.vertex_color_use_as_albedo = true
				l.clearcoat_enabled = true
				l.clearcoat = 0.6
				k = l
			(st[mat] as SurfaceTool).index()
			var a := (st[mat] as SurfaceTool).commit_to_arrays()
			for z: int in [Mesh.ARRAY_CUSTOM0, Mesh.ARRAY_CUSTOM1, Mesh.ARRAY_CUSTOM2, Mesh.ARRAY_CUSTOM3, Mesh.ARRAY_COLOR]:
				a[z] = null
			im.add_surface(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, k)
		im.generate_lods(60.0, -1.0, [])
		_netze[n] = im.get_mesh()
	return _netze[n]


## Grobes Netz nur für den Schattenwurf.
func _schattennetz(n: String) -> Mesh:
	if not _schatten.has(n):
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var mesh := _auto(n)
		for i in mesh.get_surface_count():
			var raw := mesh.surface_get_arrays(i)
			var a := []
			a.resize(Mesh.ARRAY_MAX)
			for k: int in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_INDEX]:
				a[k] = raw[k]
			var one := ArrayMesh.new()
			one.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
			st.append_from(one, 0, Transform3D.IDENTITY)
		var im := ImporterMesh.new()
		im.add_surface(Mesh.PRIMITIVE_TRIANGLES, st.commit_to_arrays())
		im.generate_lods(60, 25, [])
		var m := im.get_mesh()
		var mat := StandardMaterial3D.new()
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.surface_set_material(0, mat)
		_schatten[n] = m
	return _schatten[n]


func _reihe(n: String, lagen: Array, farben: Array) -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = _auto(n)
	mm.instance_count = lagen.size()
	for i in lagen.size():
		mm.set_instance_transform(i, lagen[i])
		mm.set_instance_color(i, (farben[i] as Color).srgb_to_linear())
	var g := MultiMeshInstance3D.new()
	g.multimesh = mm
	g.lod_bias = 0.5
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	ort.add_child(g)
	var h := BahnhofBau.stapel(_schattennetz(n), lagen)
	h.lod_bias = 0.12
	h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	ort.add_child(h)
	for t: Transform3D in lagen:
		var a := mm.mesh.get_aabb()
		var s := BoxShape3D.new()
		s.size = a.size * Vector3(0.94, 1, 0.98)
		ort._static(s, t * a.get_center(), t.basis)


func _parkplaetze() -> void:
	var r := RandomNumberGenerator.new()
	r.seed = 9
	var autos := {"skoda_octavia": [[], []], "bmw_e30": [[], []], "mercedes_sprinter": [[], []]}
	var stelle := func(n: String, x: float, y: float, deg: float, f: Color) -> void:
		autos[n][0].append(Transform3D(Basis(Vector3.UP, deg_to_rad(deg + r.randf_range(-1.0, 1.0))), ort.v(x, y, -0.15)))
		autos[n][1].append(f)
	var namen := ["skoda_octavia", "bmw_e30", "skoda_octavia", "bmw_e30", "mercedes_sprinter"]
	for i in 6: # Taxistand
		stelle.call("skoda_octavia", 13.0 + i * 5.9, -47.5, 90.0, TAXI)
	for i in 16: # gegenüber am Rand der Straße
		var x := -92.0 + i * 11.8
		if absf(x) > 11.0 and r.randf() < 0.8:
			stelle.call(namen[r.randi() % 5], x, -58.7, -90.0, LACKE[r.randi() % LACKE.size()])
	for e: float in [-1.0, 1.0]: # Parkplätze neben dem Bahnhof
		for i in 17:
			var y := -40.0 + i * 2.9
			_striche.append(Rect2(e * 69.5 - 2.5, y - 1.5, 5.0, 0.1))
			if i < 16 and r.randf() < 0.72:
				stelle.call(namen[r.randi() % 5], e * 69.6 + r.randf_range(-0.15, 0.15), y, 90.0 if r.randf() < 0.5 else -90.0, LACKE[r.randi() % LACKE.size()])
	for n: String in autos:
		_reihe(n, autos[n][0], autos[n][1])
	var dach := []
	var a := _auto("skoda_octavia").get_aabb()
	for i in 6:
		dach.append((autos.skoda_octavia[0][i] as Transform3D).translated_local(Vector3(0, a.end.y - 0.02, 0.1)))
	ort.add_child(BahnhofBau.stapel(bau.meshes.taxischild, dach))


## Fließender Verkehr auf der Bahnhofstraße: hält vor dem Zebrastreifen, wenn die Spielfigur dort steht.
func _wagen_unterwegs() -> void:
	for i in 7:
		var n: String = ["skoda_octavia", "bmw_e30", "mercedes_sprinter"][i % 3]
		var e := 1 if i % 2 else -1
		var k := AnimatableBody3D.new()
		k.sync_to_physics = false
		var g := MeshInstance3D.new()
		var m := _auto(n)
		g.mesh = _gefaerbt(m, TAXI if i == 3 else LACKE[(i * 4 + 2) % LACKE.size()])
		g.lod_bias = 0.6
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		k.add_child(g)
		var h := MeshInstance3D.new()
		h.mesh = _schattennetz(n)
		h.lod_bias = 0.12
		h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		k.add_child(h)
		var a := m.get_aabb()
		var c := CollisionShape3D.new()
		var s := BoxShape3D.new()
		s.size = a.size * Vector3(0.94, 1, 0.98)
		c.shape = s
		c.position = a.get_center()
		k.add_child(c)
		if i == 3:
			var d := MeshInstance3D.new()
			d.mesh = bau.meshes.taxischild
			d.position = Vector3(0, a.end.y - 0.02, 0.1)
			k.add_child(d)
		var ton := BahnKlang.loop_at(k, "diesel", 40.0, 4.0)
		ton.volume_db = -20.0
		ton.pitch_scale = 1.5 + 0.1 * (i % 3)
		ort.add_child(k)
		ton.play()
		_verkehr.append({"k": k, "e": e, "x": -300.0 + i * 92.0, "v": TEMPO, "ton": ton, "l": a.size.z / 2.0})


func _gefaerbt(m: ArrayMesh, f: Color) -> Mesh:
	var out := m.duplicate() as ArrayMesh
	for i in out.get_surface_count():
		var mat := out.surface_get_material(i)
		if mat is StandardMaterial3D and (mat as StandardMaterial3D).vertex_color_use_as_albedo:
			mat = mat.duplicate()
			(mat as StandardMaterial3D).vertex_color_use_as_albedo = false
			(mat as StandardMaterial3D).albedo_color = f
			out.surface_set_material(i, mat)
	return out


func laufen(dt: float) -> void:
	var p := ort.spieler.global_position
	var y := -p.z
	for w in _verkehr:
		var e: int = w.e
		var platz := 200.0
		for o in _verkehr: # Abstand zum Vordermann
			if o != w and o.e == e:
				var d := fposmod((float(o.x) - float(w.x)) * e, 700.0) - float(o.l) - float(w.l)
				platz = minf(platz, d - 2.5)
		var auf := y < -45.8 and y > -60.2 and p.y < 2.0
		if auf and absf(y - float(SPUR[e])) < 4.6: # Mensch auf der Fahrbahn
			var d := (p.x - float(w.x)) * e - float(w.l)
			if d > -0.5:
				platz = minf(platz, d - 2.0)
		if auf and absf(p.x) < 3.0:
			var d := (-3.6 * e - float(w.x)) * e - float(w.l)
			if d > -0.5:
				platz = minf(platz, d)
		var soll := minf(TEMPO, sqrt(maxf(0.0, 2.0 * 3.2 * platz)))
		w.v = move_toward(w.v, soll, (6.0 if soll < float(w.v) else 2.2) * dt)
		w.x = wrapf(float(w.x) + float(w.v) * e * dt, -350.0, 350.0)
		var k := w.k as Node3D
		k.transform = Transform3D(Basis(Vector3.UP, PI / 2.0 * e), ort.v(w.x, SPUR[e], -0.15))
		(w.ton as AudioStreamPlayer3D).pitch_scale = 1.1 + float(w.v) * 0.045


## Schlichter Baukörper mit gemalter Fassade für die Ferne.
func haeusernetz(n: String, w: float, top: float) -> ArrayMesh:
	var d := 12.0
	var r := top + 3.0
	var out := ArrayMesh.new()
	var face := StandardMaterial3D.new()
	face.albedo_texture = load("res://assets/bilder/fern_%s.jpg" % n)
	face.roughness = 0.8
	var parts := [
		[face, [[Vector3(0, 0, 0), Vector3(w, 0, 0), Vector3(w, top, 0), Vector3(0, top, 0)], [Vector3(w, 0, -d), Vector3(0, 0, -d), Vector3(0, top, -d), Vector3(w, top, -d)]]],
		[StadtMaterials.get_mat("ziegel"), [[Vector3(w, 0, 0), Vector3(w, 0, -d), Vector3(w, top, -d), Vector3(w, top, 0)], [Vector3(0, 0, -d), Vector3(0, 0, 0), Vector3(0, top, 0), Vector3(0, top, -d)],
			[Vector3(w, top, 0), Vector3(w, top, -d), Vector3(w, r, -d / 2)], [Vector3(0, top, -d), Vector3(0, top, 0), Vector3(0, r, -d / 2)]]],
		[StadtMaterials.get_mat("dachziegel" if n.length() % 2 else "schiefer_grau"), [[Vector3(0, top, 0.3), Vector3(w, top, 0.3), Vector3(w, r, -d / 2), Vector3(0, r, -d / 2)], [Vector3(w, top, -d - 0.3), Vector3(0, top, -d - 0.3), Vector3(0, r, -d / 2), Vector3(w, r, -d / 2)]]]]
	for p: Array in parts:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for q: Array in p[1]:
			var nn: Vector3 = (q[1] - q[0]).cross(q[2] - q[0]).normalized()
			var uv := [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]
			for i: int in [0, 2, 1, 0, 3, 2].slice(0, 6 if q.size() == 4 else 3):
				st.set_normal(nn)
				st.set_uv(uv[i] if p[0] == face else Vector2(q[i].x + q[i].z, -q[i].y))
				st.add_vertex(q[i])
		st.generate_tangents()
		st.set_material(p[0])
		st.commit(out)
	return out


func _hausreihe(mesh: Mesh, at: Array, local: Transform3D, lod: float, shadow: bool) -> void:
	if at.is_empty():
		return
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	mm.instance_count = at.size()
	for i in at.size():
		mm.set_instance_transform(i, at[i] * local)
	var g := MultiMeshInstance3D.new()
	g.multimesh = mm
	g.lod_bias = lod
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	ort.add_child(g)
