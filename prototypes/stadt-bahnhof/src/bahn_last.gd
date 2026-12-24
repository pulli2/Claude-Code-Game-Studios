class_name BahnLast
extends RefCounted
## Senkt die Zeichenlast des Bahnhofs, ohne dass man es sieht: Wagen haben eine Fernfassung aus wenigen Flächen, Sitze stehen
## in einem Stapel, Schatten wirft je Gegenstand ein einziges grobes Netz, Innenausbau endet in der Entfernung.

const NAH := 62.0 ## bis hierhin zeigt ein Wagen alle Einzelteile
const INNEN := 48.0

static var _schatten := {}
static var _fern := {}
static var _dunkel: StandardMaterial3D


static func sparen(ort: StadtBahnhof) -> void:
	for w: Node in ort.find_children("*", "BahnWagen", true, false):
		_wagen(w as BahnWagen)
	_buendeln(ort.gleis)
	for b in ort.bauten:
		_bau(b)
	for m: Node in ort.get_tree().get_nodes_in_group("muster_leitstreifen"):
		(m as GeometryInstance3D).visibility_range_end = 46.0
		(m as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_schattendiaet(ort)


## Alle Flächen einer Liste [Netz, Lage] nach Material zusammengefasst, mit Detailstufen.
## Die Kleinteile aus der Stadt liegen je Modell in einem Stapel über das ganze Gelände. Ausgeblendet wird nach dem Abstand zur Mitte
## des Stapels, deshalb verschwänden Topfpflanzen und Waren direkt vor der Figur. Hier wird jeder Stapel in Felder geteilt.
static func oertlich(ort: Node, feld := 11.0) -> void:
	for g: MultiMeshInstance3D in ort.find_children("*", "MultiMeshInstance3D", true, false):
		var mm := g.multimesh
		if mm == null or mm.use_colors or mm.instance_count < 2 or g.visibility_range_end <= 0.0 or g.visibility_range_end > 40.0 or g.get_aabb().size.length() < feld * 1.6:
			continue
		var bins := {}
		for i in mm.instance_count:
			var t := mm.get_instance_transform(i)
			var k := Vector3i((t.origin / Vector3(feld, 6.0, feld)).floor())
			if not bins.has(k):
				bins[k] = []
			bins[k].append(t)
		for k: Vector3i in bins:
			var n := BahnhofBau.stapel(mm.mesh, bins[k])
			n.transform = g.transform
			n.visibility_range_end = maxf(g.visibility_range_end, 26.0)
			n.lod_bias = g.lod_bias
			n.cast_shadow = g.cast_shadow
			n.layers = g.layers
			g.get_parent().add_child(n)
		g.queue_free()


static func verbinden(liste: Array) -> ArrayMesh:
	var by := {}
	for q: Array in liste:
		var m := q[0] as Mesh
		for i in m.get_surface_count():
			var mat := m.surface_get_material(i)
			if not by.has(mat):
				by[mat] = SurfaceTool.new()
			(by[mat] as SurfaceTool).append_from(m, i, q[1])
	var out := ImporterMesh.new()
	for mat: Material in by:
		var st := by[mat] as SurfaceTool
		st.index()
		var a := st.commit_to_arrays()
		for k: int in [Mesh.ARRAY_CUSTOM0, Mesh.ARRAY_CUSTOM1, Mesh.ARRAY_CUSTOM2, Mesh.ARRAY_CUSTOM3]:
			a[k] = null
		out.add_surface(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, mat)
	out.generate_lods(60.0, -1.0, [])
	return out.get_mesh()


## Grobes Netz aus einer Fläche nur für den Schatten; Durchsichtiges bleibt weg.
static func schattennetz(m: Mesh) -> Mesh:
	if _schatten.has(m):
		return _schatten[m]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in m.get_surface_count():
		var mat := m.surface_get_material(i)
		if mat and mat.resource_name.contains("glas") or mat is BaseMaterial3D and (mat as BaseMaterial3D).transparency == BaseMaterial3D.TRANSPARENCY_ALPHA:
			continue
		if m is ArrayMesh and (m as ArrayMesh).surface_get_primitive_type(i) != Mesh.PRIMITIVE_TRIANGLES:
			continue
		var raw := m.surface_get_arrays(i)
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		for k: int in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_INDEX]:
			a[k] = raw[k]
		var one := ArrayMesh.new()
		one.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		st.append_from(one, 0, Transform3D.IDENTITY)
	var arr := st.commit_to_arrays()
	var out: Mesh = null
	if arr[Mesh.ARRAY_VERTEX] != null and not (arr[Mesh.ARRAY_VERTEX] as PackedVector3Array).is_empty():
		var im := ImporterMesh.new()
		im.add_surface(Mesh.PRIMITIVE_TRIANGLES, arr)
		im.generate_lods(60, 25, [])
		out = im.get_mesh()
		out.surface_set_material(0, _schwarz())
	_schatten[m] = out
	return out


static func _schwarz() -> StandardMaterial3D:
	if _dunkel == null:
		_dunkel = StandardMaterial3D.new()
		_dunkel.cull_mode = BaseMaterial3D.CULL_DISABLED
	return _dunkel


static func _nur_schatten(m: Mesh) -> MeshInstance3D:
	var s := MeshInstance3D.new()
	s.name = "schatten"
	s.mesh = m
	s.lod_bias = 0.35
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	return s


# --- Wagen ----------------------------------------------------------------------------------------------------------------
static func _wagen(w: BahnWagen) -> void:
	var sitze := {}
	var aussen := []
	var modell := w.modell
	for m: MeshInstance3D in modell.find_children("*", "MeshInstance3D", true, false):
		if m.mesh == null:
			continue
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var n := String(m.name)
		var t := m.transform
		var p := m.get_parent()
		while p != modell:
			t = (p as Node3D).transform * t
			p = p.get_parent()
		if n.begins_with("sitz_"):
			var k := _gleich(sitze, m.mesh)
			sitze[k].append(t)
			m.queue_free()
			continue
		if n.begins_with("strom_"):
			continue
		var innen := n.contains("innen") or n.begins_with("anz_") or n.begins_with("hebel") or n.begins_with("taste") or n.begins_with("licht_innen")
		var klein := m.mesh.get_aabb().size.length() < 0.5
		m.visibility_range_end = 26.0 if klein else (INNEN if innen else NAH)
		if not innen and not klein:
			aussen.append([m.mesh, t])
	for k: Mesh in sitze:
		var g := BahnhofBau.stapel(k, sitze[k])
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		g.visibility_range_end = INNEN
		modell.add_child(g)
	if not _fern.has(w.art):
		_fern[w.art] = verbinden(aussen)
	var f := MeshInstance3D.new()
	f.name = "fern"
	f.mesh = _fern[w.art]
	f.visibility_range_begin = NAH
	f.lod_bias = 0.7
	f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	modell.add_child(f)
	var s := schattennetz(_fern[w.art])
	if s:
		modell.add_child(_nur_schatten(s))


## Gleiche Netze liegen im Modell als getrennte Kopien: Vergleich über Flächenzahl und Maße.
static func _gleich(d: Dictionary, m: Mesh) -> Mesh:
	for k: Mesh in d:
		if k.get_surface_count() == m.get_surface_count() and k.get_aabb().is_equal_approx(m.get_aabb()) and k.surface_get_material(0) == m.surface_get_material(0):
			return k
	d[m] = []
	return m


## Schienen, Fahrdraht, Schotter und Tunnelwände liegen je Gleis in kurzen Stücken: benachbarte zu einem Netz verbinden.
static func _buendeln(g: BahnGleis) -> void:
	var felder := {}
	for m: Node in g.get_children():
		if not m is MeshInstance3D:
			continue
		var i := m as MeshInstance3D
		if i.mesh == null or i.mesh.get_surface_count() != 1 or i.material_override == null or not i.visible:
			continue
		var n := i.material_override.resource_name
		if not n in ["schiene_rost", "schiene_lauf", "fahrdraht", "schotter", "tunnel_wand"]:
			continue
		var c := i.transform * i.mesh.get_aabb().get_center()
		var k := [n, floori(c.x / 95.0), floori(c.z / 95.0), i.visibility_range_end, i.cast_shadow]
		if not felder.has(k):
			felder[k] = []
		felder[k].append(i)
	for k: Array in felder:
		var l: Array = felder[k]
		if l.size() < 2:
			continue
		var mitte := (l[0] as MeshInstance3D).transform * (l[0] as MeshInstance3D).mesh.get_aabb().get_center()
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i: MeshInstance3D in l:
			st.append_from(i.mesh, 0, i.transform.translated(-mitte))
		var m := MeshInstance3D.new()
		m.mesh = st.commit()
		m.position = mitte
		m.material_override = (l[0] as MeshInstance3D).material_override
		m.visibility_range_end = 260.0 if k[0] == "schiene_rost" else float(k[3])
		m.cast_shadow = k[4]
		m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		g.add_child(m)
		for i: MeshInstance3D in l:
			i.queue_free()


# --- Gebäude --------------------------------------------------------------------------------------------------------------------
static func _bau(b: BahnhofBau) -> void:
	for n: String in b.parts:
		var m := b.parts[n] as MeshInstance3D
		if m == null or m.mesh == null or m.visibility_range_end > 0.0:
			continue
		var gross := m.mesh.get_aabb().size.length()
		if n.begins_with("fest_bau") or n in ["fest_uhren", "fest_fahnen", "fest_wasserturm", "fest_vordach", "fest_vordach_glas", "fest_tueren", "fest_tueren_glas"] or n.begins_with("uhr_fassade") or n.begins_with("uhr_giebel") \
				or n.begins_with("fest_schuppen") or n.begins_with("fest_stellwerk") and not n.contains("innen") or n in ["kran", "katze", "greifer", "fest_bekohlung", "fest_platz"]:
			continue
		if n.begins_with("fest_"):
			m.visibility_range_end = clampf(gross * 1.2 + 55.0, 60.0, 190.0)
		else:
			m.visibility_range_end = clampf(gross * 32.0, 14.0, 70.0)


## Was Schatten wirft, wirft ihn mit einem einzigen groben Netz; Kleinteile und Einbauten in den Flügeln gar nicht.
static func _schattendiaet(ort: StadtBahnhof) -> void:
	for l: MeshInstance3D in ort.find_children("Schatten", "MeshInstance3D", true, false): # Pflanzen: das einfachste Netz genügt
		var g := l.get_parent()
		l.mesh = (g.get_node("LOD2") as MeshInstance3D).mesh
		l.visibility_range_end = 0.0
		(g.get_node("LOD1") as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for g: GeometryInstance3D in ort.find_children("*", "GeometryInstance3D", true, false):
		if g.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_ON or g is GPUParticles3D or String(g.name).begins_with("LOD") or g.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
			continue
		var netz: Mesh = null
		if g is MultiMeshInstance3D and (g as MultiMeshInstance3D).multimesh:
			netz = (g as MultiMeshInstance3D).multimesh.mesh
		elif g is MeshInstance3D:
			netz = (g as MeshInstance3D).mesh
		if netz == null:
			continue
		var a := netz.get_aabb().size
		var im_fluegel := false
		if g.get_parent() == ort.haus.get_child(0) or g.get_parent() == ort.haus:
			var c := g.global_transform * netz.get_aabb().get_center()
			im_fluegel = absf(c.x) > 18.2 and -c.z > 0.4 and not String(g.name).begins_with("fest_bau") and c.y < 6.0
		if maxf(a.x, maxf(a.y, a.z)) < 0.5 or im_fluegel:
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			continue
		if not netz is ArrayMesh or netz.get_surface_count() < 2:
			g.lod_bias = minf(g.lod_bias, 1.0)
			continue
		var s := schattennetz(netz)
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if s == null:
			continue
		var h: GeometryInstance3D
		if g is MultiMeshInstance3D:
			var q := (g as MultiMeshInstance3D).multimesh
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = s
			mm.instance_count = q.instance_count
			for i in q.instance_count:
				mm.set_instance_transform(i, q.get_instance_transform(i))
			h = MultiMeshInstance3D.new()
			(h as MultiMeshInstance3D).multimesh = mm
			h.name = "schatten"
			h.lod_bias = 0.35
			h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		else:
			h = _nur_schatten(s)
		h.layers = g.layers
		h.visibility_range_end = g.visibility_range_end
		g.add_child(h)
