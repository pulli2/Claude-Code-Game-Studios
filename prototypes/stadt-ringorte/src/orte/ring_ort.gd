class_name RingOrt
extends Node3D
## Ein Ort an der Ringstraße. Alles, was dort steht, kommt aus src/orte/plan.json (tools/orte_plan.py), Lage in Weltmetern.
## Gleiche Teile liegen als Stapel in Zellen, Häuser haben Innenräume mit Licht und Spiegelsonde.

const ORDNER := "res://assets/orte/"
const ZELLE := 48.0
const FELDZELLE := 16.0 ## Feldpflanzen in kleinen Stapeln, damit nur die nächsten gezeichnet werden
const INNEN_WEIT := 55.0
const NACHT := 3.5 ## Laternen im Dunkeln gegenüber der Angabe im Plan
const KLEIN := 0.34 ## Dinge unter dieser Höhe bekommen keinen Körper

var zeit: StadtTageszeit ## schaltet die Laternen, fehlt in Szenen ohne Tag-Nacht-Wechsel
var ort := ""
var plan := {}
var leute: StadtPassanten
var _boden: Callable ## Höhe außerhalb des Rasters (Bergland)
var _stapel := {} ## "Quelle|Name|Zelle" -> [Transform3D]
var _fest := {} ## Zelle -> StaticBody3D

static var _netze := {} ## "datei/teil" oder "foto/name" -> [[Netz, Lage]]
static var _formen := {}
static var _haeuser := {}


func _init(n: String, p: Dictionary, boden: Callable) -> void:
	ort = n
	name = n
	plan = p
	_boden = boden


func hoehe(x: float, z: float) -> float:
	var h := RingBoden.hoehe(ort, x, z)
	return h if not is_nan(h) else float(_boden.call(x, z))


func _ready() -> void:
	for h: Array in plan.get("haeuser", []):
		_haus(h)
	for t: Array in plan.get("teile", []):
		_setze(t[0], _lage(t[1], t[2], t[3], t[4], t[5], t[6] if t.size() > 6 else 0.0))
	for d: Array in plan.get("dinge", []):
		_setze("foto/" + d[0], _lage(d[1], d[2], d[3], d[4], d[5]))
	_stapel_leeren()
	_autos()
	_pflanzen()
	_lampen(plan.get("lampen", []))
	for k: Array in plan.get("spiegel", []): # [x, z, Breite, Tiefe, Höhe]: Umgebung für Fenster, Lack und Pfützen
		var r := ReflectionProbe.new()
		r.size = Vector3(k[2], k[4], k[3])
		r.position = Vector3(k[0], hoehe(k[0], k[1]) + float(k[4]) * 0.5 - 1.0, k[1])
		r.origin_offset = Vector3(0, 3.2 - float(k[4]) * 0.5, 0)
		r.max_distance = 900.0
		r.blend_distance = 6.0
		r.ambient_mode = ReflectionProbe.AMBIENT_DISABLED
		r.enable_shadows = false
		r.cull_mask = 1
		add_child(r)
	if plan.has("teich"): # [x, z, Halbmesser, Hub]
		var t: Array = plan.teich
		var w := MeshInstance3D.new()
		var q := PlaneMesh.new()
		q.size = Vector2.ONE * float(t[2]) * 2.0
		q.material = RingStoff.stoff("wasser_teich")
		w.mesh = q
		w.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		w.position = Vector3(t[0], hoehe(float(t[0]) + float(t[2]) + 2.0, t[1]) + float(t[3]), t[1])
		add_child(w)


## Lage auf dem Boden; hang neigt das Teil mit dem Gelände (Zäune, Mauern): Höhenunterschied je Meter entlang seiner x-Achse.
func _lage(x: float, z: float, deg: float, gross: float, dy: float, hang := 0.0) -> Transform3D:
	var b := Basis(Vector3.UP, deg_to_rad(deg))
	if hang != 0.0:
		b = b * Basis(Vector3(1, hang, 0), Vector3.UP, Vector3.BACK)
	return Transform3D(b.scaled(Vector3.ONE * gross), Vector3(x, hoehe(x, z) + dy, z))


## Netze eines Teils mit Oberflächen. quelle: "<datei>/<teil>" aus assets/orte oder "foto/<modell>" aus Poly Haven.
static func netze(quelle: String) -> Array:
	if _netze.has(quelle):
		return _netze[quelle]
	var datei := quelle.get_slice("/", 0)
	var n := quelle.get_slice("/", 1)
	if datei == "foto":
		var pfad := "res://assets/models/%s/%s.gltf" % [n, n]
		for o: String in ["res://assets/ski/modelle/", "res://assets/orte/modelle/"]:
			if not ResourceLoader.exists(pfad):
				pfad = o + "%s/%s.gltf" % [n, n]
		var liste := []
		if not ResourceLoader.exists(pfad):
			push_error("Modell fehlt: " + n)
			_netze[quelle] = liste
			return liste
		var w := (load(pfad) as PackedScene).instantiate() as Node3D
		for m: MeshInstance3D in w.find_children("*", "MeshInstance3D", true, false):
			var t := m.transform
			var p := m.get_parent()
			while p and p != w:
				t = (p as Node3D).transform * t
				p = p.get_parent()
			liste.append([m.mesh, t])
		w.free()
		_netze[quelle] = liste
		return liste
	var s := (load(ORDNER + datei + ".glb") as PackedScene).instantiate() as Node3D
	for m: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			m.mesh.surface_set_material(i, RingStoff.stoff(m.mesh.surface_get_material(i).resource_name))
		_netze[datei + "/" + String(m.name)] = [[m.mesh, Transform3D.IDENTITY]]
	s.free()
	if not _netze.has(quelle):
		push_error("Teil fehlt: " + quelle)
		_netze[quelle] = []
	return _netze[quelle]


func _setze(quelle: String, t: Transform3D, innen := false) -> void:
	var l := FELDZELLE if quelle.contains("/feld_") else ZELLE
	_stapel.get_or_add("%s|%d|%d|%d" % [quelle, floori(t.origin.x / l), floori(t.origin.z / l), int(innen)], []).append(t)
	_koerper(quelle, t)


func _zelle(p: Vector3) -> StaticBody3D:
	var k := Vector2i(floori(p.x / ZELLE), floori(p.z / ZELLE))
	if not _fest.has(k):
		_fest[k] = StaticBody3D.new()
		add_child(_fest[k])
	return _fest[k]


func _koerper(quelle: String, t: Transform3D) -> void:
	var n := quelle.get_slice("/", 1)
	if n.begins_with("lose_") or n.begins_with("feld_"):
		return
	if not _formen.has(quelle):
		var a := AABB()
		var liste := netze(quelle)
		for m: Array in liste:
			var k := (m[1] as Transform3D) * (m[0] as Mesh).get_aabb()
			a = k if a.size == Vector3.ZERO else a.merge(k)
		if liste.is_empty() or a.size.y * t.basis.get_scale().y < KLEIN:
			_formen[quelle] = []
		elif quelle.begins_with("foto/"):
			var b := BoxShape3D.new()
			b.size = a.size
			if a.size.y > 2.6 and a.size.y > 2.0 * maxf(a.size.x, a.size.z): # Laternen: nur der Mast
				b.size = Vector3(0.24, a.size.y, 0.24)
				a = AABB(Vector3(-0.12, a.position.y, -0.12), b.size)
			_formen[quelle] = [b, Transform3D(Basis.IDENTITY, a.get_center())]
		else:
			_formen[quelle] = [(liste[0][0] as Mesh).create_trimesh_shape(), Transform3D.IDENTITY]
	if _formen[quelle].is_empty():
		return
	var c := CollisionShape3D.new()
	c.shape = _formen[quelle][0]
	c.transform = t * (_formen[quelle][1] as Transform3D)
	_zelle(t.origin).add_child(c)


func _stapel_leeren() -> void:
	for z: String in _stapel:
		var f := z.split("|")
		var orte: Array = _stapel[z]
		var mitte := Vector3.ZERO
		var gross := 0.0
		for t: Transform3D in orte:
			mitte += t.origin / orte.size()
			gross = maxf(gross, t.basis.get_scale().x)
		for v: Array in netze(f[0]):
			var netz := v[0] as Mesh
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = netz
			mm.instance_count = orte.size()
			for i in orte.size():
				var t := orte[i] as Transform3D
				mm.set_instance_transform(i, Transform3D(t.basis, t.origin - mitte) * (v[1] as Transform3D))
			var g := MultiMeshInstance3D.new()
			g.multimesh = mm
			g.position = mitte
			g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			var mass := netz.get_aabb().size.length() * gross
			var weit := clampf(mass * 85.0, 45.0, 1400.0)
			if f[0].contains("/feld_"):
				weit = 34.0 if f[0].contains("oben") else 48.0 if f[0].contains("grob") else 62.0
				g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			elif f[0].contains("/lose_decke"):
				weit = 1300.0
			if f[3] == "1":
				weit = minf(weit, INNEN_WEIT)
				g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			g.visibility_range_end = weit + ZELLE * 0.5
			g.lod_bias = 1.5
			add_child(g)
	_stapel.clear()


# --- Häuser --------------------------------------------------------------------------------------------------------------
## h: [Datei, Name, x, z, Grad, Hub]. Je Haus gibt es <name>, wahlweise <name>_innen und <name>_fein; Beschreibung in <datei>.json.
func _haus(h: Array) -> void:
	var datei: String = h[0]
	var n: String = h[1]
	if not _haeuser.has(datei):
		_haeuser[datei] = JSON.parse_string(FileAccess.get_file_as_string(ORDNER + datei + ".json"))
	var info: Dictionary = _haeuser[datei].get(n, {})
	var k := Node3D.new()
	k.name = n
	add_child(k, true)
	k.transform = _lage(h[2], h[3], h[4], 1.0, h[5])
	for endung: String in ["", "_innen", "_fein"]:
		if endung != "" and not info.get("teile", []).has(endung):
			continue
		var m := MeshInstance3D.new()
		m.mesh = netze(datei + "/" + n + endung)[0][0]
		m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		m.lod_bias = 2.0
		k.add_child(m)
		if endung == "_innen":
			m.visibility_range_end = INNEN_WEIT + 15.0
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		elif endung == "_fein":
			m.visibility_range_end = 90.0
			continue
		var q := datei + "/" + n + endung
		if not _formen.has(q):
			_formen[q] = m.mesh.create_trimesh_shape()
			(_formen[q] as ConcavePolygonShape3D).backface_collision = true
		var b := StaticBody3D.new()
		var c := CollisionShape3D.new()
		c.shape = _formen[q]
		b.add_child(c)
		k.add_child(b)
	for d: Array in info.get("dinge", []): # im Bauplan [Modell, x, y nach hinten, Höhe, Grad, Größe]
		_setze(("foto/" if not String(d[0]).contains("/") else "") + d[0], k.transform * Transform3D(Basis(Vector3.UP, deg_to_rad(d[4])).scaled(Vector3.ONE * float(d[5])), Vector3(d[1], d[3], -float(d[2]))), true)
	for l: Array in info.get("lampen", []):
		_lampe(k.transform * Vector3(l[0], l[2], -float(l[1])), l[3], l[4], l[5] if l.size() > 5 else 0.5, 42.0)
	for r: Array in info.get("raeume", []): # [x0, y0, z0, x1, y1, z1, Helligkeit]
		var s := ReflectionProbe.new()
		s.size = Vector3(float(r[3]) - float(r[0]), float(r[5]) - float(r[2]), float(r[4]) - float(r[1])) + Vector3.ONE * 0.12
		s.transform = k.transform * Transform3D(Basis.IDENTITY, Vector3((float(r[0]) + float(r[3])) / 2.0, (float(r[2]) + float(r[5])) / 2.0, -(float(r[1]) + float(r[4])) / 2.0))
		s.origin_offset = Vector3(0, minf(1.6, s.size.y * 0.5) - s.size.y * 0.5, 0)
		s.interior = true
		s.box_projection = true
		s.ambient_mode = ReflectionProbe.AMBIENT_COLOR
		s.ambient_color = Color(1.0, 0.93, 0.82)
		s.ambient_color_energy = float(r[6]) if r.size() > 6 else 0.45
		s.max_distance = 40.0
		s.blend_distance = 0.1
		add_child(s)
	for p: Array in info.get("leute", []): # [Arten, Bewegung, x, y, z, Grad]
		_person(p[0], p[1], k.transform * Vector3(p[2], p[4], -float(p[3])), h[4] + p[5])


func _lampen(liste: Array) -> void:
	var birne := SphereMesh.new() # Leuchtmittel im Laternenkopf
	birne.radius = 0.075
	birne.height = 0.19
	birne.radial_segments = 16
	birne.rings = 8
	var glut := StandardMaterial3D.new()
	glut.albedo_color = Color(0.95, 0.90, 0.80)
	glut.emission_enabled = true
	glut.emission = Color(1.0, 0.74, 0.42)
	glut.emission_energy_multiplier = 0.0
	birne.material = glut
	if zeit:
		zeit.gluehen(glut, 0.0, 9.0)
	for l: Array in liste: # [x, z, Höhe, Reichweite, Stärke]
		var o := _lampe(Vector3(l[0], hoehe(l[0], l[1]) + l[2], l[1]), l[3], l[4], 0.5, 90.0)
		if zeit:
			o.omni_range = l[3] * 1.5
			zeit.lampe(o, l[4] * NACHT)
		else:
			o.visible = false # ohne Tageszeit ist immer Nachmittag
		var b := MeshInstance3D.new()
		b.mesh = birne
		b.position = o.position
		b.visibility_range_end = 160.0
		b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if l.size() < 6: # Lichterketten bringen eigene Birnen mit
			add_child(b)
		else:
			b.free()


func _lampe(p: Vector3, weit: float, kraft: float, warm: float, sicht: float) -> OmniLight3D:
	var o := OmniLight3D.new()
	o.position = p
	o.omni_range = weit
	o.light_energy = kraft
	o.light_color = Color(1.0, 0.95, 0.88).lerp(Color(1.0, 0.72, 0.42), warm)
	o.omni_attenuation = 1.3
	o.light_specular = 0.4
	o.distance_fade_enabled = true
	o.distance_fade_begin = sicht
	o.distance_fade_length = 15.0
	add_child(o)
	return o


# --- Autos, Pflanzen, Menschen -----------------------------------------------------------------------------------------------
func _autos() -> void:
	for a: Array in plan.get("autos", []): # [Modell, Farbe, x, z, Grad]
		var c := StadtStrassenAuto.new(a[0], int(a[1]))
		var t := _lage(a[2], a[3], a[4], 1.0, 0.0)
		var v := t.basis.z * 1.3
		var q := t.basis.x * 0.7
		var l := Vector3(v.x * 2.0, hoehe(a[2] + v.x, a[3] + v.z) - hoehe(a[2] - v.x, a[3] - v.z), v.z * 2.0) # steht mit der Neigung des Platzes
		var w := Vector3(q.x * 2.0, hoehe(a[2] + q.x, a[3] + q.z) - hoehe(a[2] - q.x, a[3] - q.z), q.z * 2.0)
		var oben := l.cross(w).normalized()
		t.basis = Basis(oben.cross(l.normalized()), oben, l.normalized())
		c.transform = t
		add_child(c)
		var s := BoxShape3D.new()
		s.size = Vector3(c.breite, c.hoehe - 0.1, c.laenge)
		var f := CollisionShape3D.new()
		f.shape = s
		f.transform = t * Transform3D(Basis.IDENTITY, Vector3(0, c.hoehe * 0.5 + 0.05, 0))
		_zelle(t.origin).add_child(f)


func _pflanzen() -> void:
	for p: Array in plan.get("pflanzen", []): # [Art, x, z, Grad, Größe, Hub]
		var n := StadtPflanzen.neu(p[0])
		n.transform = _lage(p[1], p[2], p[3], p[4], p[5])
		add_child(n)
		if String(p[0]).begins_with("fels"):
			StadtPflanzen.sparsam(n, p[0], 14.0, 55.0, 900.0)
		elif StadtPflanzen.netze(p[0])[0].get_aabb().size.y > 3.2:
			StadtPflanzen.sparsam(n, p[0], 14.0, 45.0, 1100.0)
			_stamm(n.position, 0.18 * float(p[4]))
		else:
			StadtPflanzen.sparsam(n, p[0], 6.0, 20.0, 240.0)
		if String(p[0]).begins_with("hecke") or String(p[0]).begins_with("fels"):
			var a := (StadtPflanzen.netze(p[0])[2] as Mesh).get_aabb()
			var b := BoxShape3D.new()
			b.size = a.size * float(p[4]) * (0.72 if String(p[0]).begins_with("fels") else 0.9)
			var c := CollisionShape3D.new()
			c.shape = b
			c.transform = n.transform.orthonormalized() * Transform3D(Basis.IDENTITY, a.get_center() * float(p[4]))
			_zelle(n.position).add_child(c)


func _stamm(p: Vector3, r: float) -> void:
	var s := CylinderShape3D.new()
	s.radius = r
	s.height = 3.0
	var c := CollisionShape3D.new()
	c.shape = s
	c.position = p + Vector3.UP * 1.4
	_zelle(p).add_child(c)


## Bäume mit Fernbild, für StadtStrassenWald: [Art, x, y, z, Grad, Größe] in Metern der Straßenszene.
func baeume(ursprung: Vector2) -> Array:
	var aus := []
	for b: Array in plan.get("baeume", []):
		aus.append([b[0], float(b[1]) - ursprung.x, ursprung.y - float(b[2]), hoehe(b[1], b[2]) - 0.08, b[3], b[4]])
	return aus


static func _art(arten: Array, k: int) -> String:
	for i in arten.size():
		var a: String = arten[(i + k) % arten.size()]
		if ResourceLoader.exists(StadtPassanten.ORDNER + a + ".glb"):
			return a
	return ""


func _person(arten: Array, bewegung: String, p: Vector3, deg: float) -> void:
	var a := _art(arten, int(absf(p.x * 3.1 + p.z * 1.7)))
	if a != "":
		leute.steht(a, bewegung, p, deg, int(absf(p.x + p.z)))


func beleben(verkehr: StadtStrassenVerkehr) -> void:
	leute.verkehr = verkehr
	for p: Array in plan.get("leute", []): # [Arten, Bewegung, x, z, Grad, Hub]
		_person(p[0], p[1], Vector3(p[2], hoehe(p[2], p[3]) + p[5], p[3]), p[4])
	for w: Array in plan.get("wege", []): # [Arten, Punkte, Rundweg, Versatz, Handy]
		var weg := PackedVector3Array()
		var q: Array = w[1]
		for i in q.size() - int(not w[2]): # alle 3 m ein Punkt, damit der Weg dem Boden folgt
			var a := Vector2(q[i][0], q[i][1])
			var b := Vector2(q[(i + 1) % q.size()][0], q[(i + 1) % q.size()][1])
			var zahl := maxi(1, ceili(a.distance_to(b) / 3.0))
			for k in zahl:
				var c := a.lerp(b, float(k) / zahl)
				weg.append(Vector3(c.x, hoehe(c.x, c.y), c.y))
		if not w[2]:
			var e: Array = q[-1]
			weg.append(Vector3(e[0], hoehe(e[0], e[1]), e[1]))
		var art := _art(w[0], int(absf(float(q[0][0]))))
		if art != "":
			leute.geht(art, weg, fposmod(float(q[0][0]) * 0.137 + float(q[0][1]) * 0.071, 1.0), w[2], w[3], int(absf(float(q[0][1]))), w[4])
