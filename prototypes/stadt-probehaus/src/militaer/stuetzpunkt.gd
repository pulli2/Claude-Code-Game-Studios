class_name MilStuetzpunkt
extends Node3D
## Der Militärstützpunkt von Sunrock City. Alles, was steht, kommt aus src/militaer/plan.json (tools/militaer_plan.py).
## Aufstellen: var s := MilStuetzpunkt.new(); s.position = MilStuetzpunkt.ORT; add_child(s); s.bauen(zeit)

const ORT := Vector3(410, 0, -1770) ## Lage in der Karte, Tor zur Weststraße (x = 785)
const FELD := Rect2(234, -2026, 548, 512) ## Fläche in Weltmetern, auf der keine anderen Bäume und Wiesen liegen dürfen
const ORDNER := "res://assets/militaer/"
const ZELLE := 48.0
## Gegenstände, durch die man laufen darf oder die zu klein für eine Kollision sind
const LOSE := ["kegel", "rucksack", "stiefel", "kanister4", "tafel", "loescher", "windsack", "lagekarte", "oelwanne", "bock", "hocker"]
const FORM := ["wand", "kriech", "leiter", "balance", "huerden", "hangel", "reifen", "stand", "sandbogen", "container", "seecontainer"] ## genaue Kollision
const SAETZE := ["moebel", "geraet", "waffen", "sperren", "hindernisse", "leuchten", "zaun"]

var plan := {}
var boden: MilBoden
var soldaten: MilSoldaten
var fahrzeuge: Array[MilFahrzeug] = []
var zeit: StadtTageszeit
var _vorlagen := {} ## Name -> [[Netz, Lage, fein]]
var _haeuser := {}
var _formen := {}
var _stapel := {} ## "Name|Zelle|innen" -> Array[Transform3D]


func bauen(uhr: StadtTageszeit = null) -> void:
	zeit = uhr
	plan = JSON.parse_string(FileAccess.get_file_as_string("res://src/militaer/plan.json"))
	boden = MilBoden.new()
	add_child(boden)
	boden.bauen(plan)
	for s: String in SAETZE:
		_satz(s)
	for g: Array in plan.gebaeude:
		_gebaeude(g)
	for d: Array in plan.dinge:
		_ding(d[0], Transform3D(Basis(Vector3.UP, deg_to_rad(d[4])), Vector3(d[1], float(d[2]) + boden.hoehe(d[1], d[3]), d[3])), false)
	_zaun()
	_leuchten()
	_stapel_leeren()
	_baeume()
	_fahrzeuge()
	_soldaten()


## Nimmt Bäume, Sträucher und Leitpfosten des Straßennetzes von der Fläche des Stützpunkts und der Einmündung.
## netz ist assets/haus/strassen.json, ursprung die Lage der Straßenszene in der Karte (x, z).
static func freihalten(netz: Dictionary, ursprung: Vector2) -> void:
	for k: String in ["wald", "baeume", "straeucher"]:
		netz[k] = (netz[k] as Array).filter(func(b: Array) -> bool: return not FELD.has_point(ursprung + Vector2(b[1], -float(b[2]))))
	netz.muster.leitpfosten = (netz.muster.leitpfosten as Array).filter(func(b: Array) -> bool:
		var p := ursprung + Vector2(b[0], -float(b[1]))
		return not (absf(p.x - 782.0) < 5.0 and absf(p.y - ORT.z) < 18.0))


## Löscht auf der Halmkarte des Straßennetzes den Bewuchs unter dem Stützpunkt (Blau = Dichte).
static func halme_frei(bild: Image, h: Dictionary, ursprung: Vector2) -> void:
	var m := float(h.mass)
	for j in range(int((float(h.y1) - (ursprung.y - FELD.position.y)) / m), int((float(h.y1) - (ursprung.y - FELD.end.y)) / m) + 1):
		for i in range(int((FELD.position.x - ursprung.x - float(h.x0)) / m), int((FELD.end.x - ursprung.x - float(h.x0)) / m) + 1):
			if i >= 0 and j >= 0 and i < bild.get_width() and j < bild.get_height():
				var c := bild.get_pixel(i, j)
				bild.set_pixel(i, j, Color(c.r, c.g, 0.0))


static func ao(n: String) -> String:
	var p := ORDNER + n + "_ao.jpg"
	return p if ResourceLoader.exists(p) else ""


func _satz(n: String) -> void:
	var g := (load(ORDNER + n + ".glb") as PackedScene).instantiate() as Node3D
	MilMaterial.anlegen(g, ao(n))
	for m: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		var k := String(m.name)
		var fein := k.ends_with("_fein")
		k = k.trim_suffix("_fein")
		if not _vorlagen.has(k):
			_vorlagen[k] = []
		var netz := m.mesh.duplicate() as Mesh
		for i in netz.get_surface_count():
			netz.surface_set_material(i, m.get_surface_override_material(i))
		_vorlagen[k].append([netz, Transform3D.IDENTITY, fein])
	g.free()


func _ding(n: String, t: Transform3D, innen: bool, kollision := true) -> void:
	var z := "%s|%d|%d|%d" % [n, floori(t.origin.x / ZELLE), floori(t.origin.z / ZELLE), int(innen)]
	if not _stapel.has(z):
		_stapel[z] = []
	_stapel[z].append(t)
	if not kollision or n in LOSE:
		return
	var b := _koerper(t.origin)
	var c := CollisionShape3D.new()
	if n in FORM:
		c.shape = _form(n, _vorlagen[n][0][0])
		c.transform = t
	else:
		if not _formen.has(n):
			var k := (_vorlagen[n][0][0] as Mesh).get_aabb()
			var s := BoxShape3D.new()
			s.size = k.size
			_formen[n] = [s, k.get_center()]
		c.shape = _formen[n][0]
		c.transform = t * Transform3D(Basis.IDENTITY, _formen[n][1])
	b.add_child(c)


func _form(n: String, netz: Mesh) -> Shape3D:
	if not _formen.has(n):
		_formen[n] = netz.create_trimesh_shape()
		(_formen[n] as ConcavePolygonShape3D).backface_collision = true
	return _formen[n]


## Ein fester Körper je Planquadrat, damit nicht Hunderte einzelne entstehen.
func _koerper(p: Vector3) -> StaticBody3D:
	var n := "Fest_%d_%d" % [floori(p.x / ZELLE), floori(p.z / ZELLE)]
	if has_node(n):
		return get_node(n)
	var b := StaticBody3D.new()
	b.name = n
	add_child(b)
	return b


func _stapel_leeren() -> void:
	for z: String in _stapel:
		var teile := z.split("|")
		var orte: Array = _stapel[z]
		for v: Array in _vorlagen[teile[0]]:
			var netz := v[0] as Mesh
			var mitte := Vector3.ZERO
			for t: Transform3D in orte:
				mitte += t.origin / orte.size()
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = netz
			mm.instance_count = orte.size()
			for i in orte.size():
				mm.set_instance_transform(i, Transform3D((orte[i] as Transform3D).basis, (orte[i] as Transform3D).origin - mitte))
			var g := MultiMeshInstance3D.new()
			g.multimesh = mm
			g.position = mitte
			var gross := netz.get_aabb().size.length()
			var weit := clampf(gross * 75.0, 60.0, 700.0)
			if teile[3] == "1":
				weit = 42.0
			elif v[2]:
				weit = 55.0
			g.visibility_range_end = weit + ZELLE * 0.5
			if v[2] or teile[3] == "1":
				g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			g.set_instance_shader_parameter("versatz", fposmod(mitte.x * 0.13 + mitte.z * 0.07, 1.0))
			add_child(g)
	_stapel.clear()


func _gebaeude(g: Array) -> void:
	var n: String = g[0]
	var mehr: Dictionary = g[4] if g.size() > 4 else {}
	if not _haeuser.has(n):
		var h := (load(ORDNER + n + ".glb") as PackedScene).instantiate() as Node3D
		MilMaterial.anlegen(h, ao(n))
		_haeuser[n] = [h, JSON.parse_string(FileAccess.get_file_as_string(ORDNER + n + ".json"))]
	var k := (_haeuser[n][0] as Node3D).duplicate() as Node3D
	k.name = n
	add_child(k, true)
	k.position = Vector3(g[1], boden.hoehe(g[1], g[2]) if n in ["turm", "zelt"] else 0.0, g[2])
	k.rotation.y = deg_to_rad(g[3])
	var info: Dictionary = _haeuser[n][1]
	for m: MeshInstance3D in k.find_children("*", "MeshInstance3D", true, false):
		var nm := String(m.name)
		if nm.ends_with("_fein"):
			m.visibility_range_end = 75.0
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			continue
		var b := StaticBody3D.new()
		var c := CollisionShape3D.new()
		c.shape = _form(n + "/" + nm, m.mesh)
		b.add_child(c)
		m.add_child(b)
		m.set_instance_shader_parameter("versatz", fposmod(k.position.x * 0.31 + k.position.z * 0.17, 1.0))
	if mehr.has("tor"):
		for s: Array in [["tor_l", -1.0], ["tor_r", 1.0]]:
			var t := k.find_child(s[0], true, false) as Node3D
			if t:
				t.position.x += float(s[1]) * 5.4 * float(mehr.tor)
	if mehr.has("offen"):
		(k.find_child("tor", true, false) as Node3D).position.x += 9.3
	if mehr.has("flagge"):
		_flagge(k, int(mehr.flagge))
	if n == "schranke" and g[1] > 150.0: # Einfahrt steht offen
		(k.find_child("baum", true, false) as Node3D).rotate_object_local(Vector3.BACK, deg_to_rad(74.0))
	for d: Array in info.get("dinge", []):
		var t := k.transform * Transform3D(Basis(Vector3.UP, deg_to_rad(d[4])), Vector3(d[1], d[3], -float(d[2])))
		_ding(d[0], t, true)
		if d[0] == "lagekarte":
			_lagekarte(t)
	for l: Array in info.get("licht", []):
		_lampe(k.transform * Vector3(l[0], float(l[2]) - 0.25, -float(l[1])), 1.5, 6.5, 30.0, true)
	if info.has("kiste"):
		var q: Array = info.kiste
		var s := ReflectionProbe.new()
		s.size = Vector3(q[3] - q[0], q[5] - q[2], q[4] - q[1]) + Vector3.ONE * 0.1
		s.position = k.transform * Vector3((q[0] + q[3]) / 2.0, (q[2] + q[5]) / 2.0, -(q[1] + q[4]) / 2.0)
		s.rotation = k.rotation
		s.interior = true
		s.box_projection = false
		s.ambient_mode = ReflectionProbe.AMBIENT_COLOR
		s.ambient_color = Color(1.0, 0.95, 0.86)
		s.ambient_color_energy = 0.30
		s.intensity = 0.5
		s.max_distance = 60.0
		s.cull_mask = 1
		add_child(s)
	if n == "halle":
		for z in [-7.0, -21.0, -35.0]:
			for x in [-7.0, 7.0]:
				_lampe(k.transform * Vector3(x, 7.6, z), 5.0, 14.0, 90.0, true)
	elif n == "wache":
		_lampe(k.transform * Vector3(0, 2.6, -2.2), 1.2, 5.0, 40.0, true)
	elif n == "carport":
		for x in [-12.0, 0.0, 12.0]:
			_lampe(k.transform * Vector3(x, 4.0, -5.0), 2.5, 9.0, 80.0, false)
	elif n == "tanklager":
		_lampe(k.transform * Vector3(0, 4.2, 1.0), 3.0, 11.0, 90.0, false)
	elif n == "zelt":
		_lampe(k.transform * Vector3(0, 2.2, -4.0), 0.8, 5.0, 40.0, false)


func _lampe(p: Vector3, watt: float, weit: float, sicht: float, immer: bool) -> void:
	var l := OmniLight3D.new()
	l.position = p
	l.light_color = Color(1.0, 0.92, 0.79)
	l.omni_range = weit
	l.light_energy = watt
	l.distance_fade_enabled = true
	l.distance_fade_begin = sicht
	l.distance_fade_length = 10.0
	l.light_specular = 0.4
	add_child(l)
	if not immer and zeit:
		zeit.lampe(l, watt)
	elif not immer:
		l.visible = false


func _leuchten() -> void:
	for l: Array in plan.leuchten:
		var t := Transform3D(Basis(Vector3.UP, deg_to_rad(l[3])), Vector3(l[1], boden.hoehe(l[1], l[2]), l[2]))
		_ding(l[0], t, false, false)
		var c := CollisionShape3D.new()
		var z := CylinderShape3D.new()
		z.radius = 0.16
		z.height = 7.0
		c.shape = z
		c.position = t.origin + Vector3.UP * 3.5
		_koerper(t.origin).add_child(c)
		var s := SpotLight3D.new()
		var mast: bool = l[0] == "mast"
		add_child(s)
		s.position = t * (Vector3(0, 15.3, 0.6) if mast else Vector3(0, 7.4, 1.8))
		var ziel := t * (Vector3(0, 0, 13.0) if mast else Vector3(0, 0, 2.2))
		s.look_at_from_position(s.position, ziel, Vector3.UP if mast else t.basis.x) if not is_inside_tree() else s.look_at(to_global(ziel), Vector3.UP if mast else t.basis.x)
		s.light_color = Color(1.0, 0.94, 0.82) if mast else Color(1.0, 0.82, 0.58)
		s.spot_range = 48.0 if mast else 16.0
		s.spot_angle = 58.0 if mast else 64.0
		s.spot_attenuation = 0.7
		s.shadow_enabled = mast
		s.distance_fade_enabled = true
		s.distance_fade_begin = 480.0 if mast else 260.0
		s.distance_fade_shadow = 70.0
		s.distance_fade_length = 30.0
		if zeit:
			zeit.lampe(s, 26.0 if mast else 9.0)
		else:
			s.visible = false
	if zeit:
		zeit.gluehen(MilMaterial.hole("licht_flut", ao("leuchten")) as BaseMaterial3D, 0.0, 9.0)


func _zaun() -> void:
	var geflecht := SurfaceTool.new()
	geflecht.begin(Mesh.PRIMITIVE_TRIANGLES)
	var i := 0
	for f: Array in plan.zaun:
		var t := Transform3D(Basis(Vector3.UP, deg_to_rad(f[2])), Vector3(f[0], 0, f[1]))
		_ding("feld", t, false, false)
		if i % 8 == 0:
			_ding("strebe", t * Transform3D(Basis.IDENTITY, Vector3(-1.5, 0, 0)), false, false)
		i += 1
		geflecht.set_normal(t.basis.z)
		for q: Vector2 in [Vector2(-1.5, 0.16), Vector2(1.5, 2.55), Vector2(1.5, 0.16), Vector2(-1.5, 0.16), Vector2(-1.5, 2.55), Vector2(1.5, 2.55)]:
			geflecht.set_uv(q / 0.085)
			geflecht.add_vertex(t * Vector3(q.x, q.y, -0.036))
		var c := CollisionShape3D.new()
		if not _formen.has("feld"):
			_formen["feld"] = BoxShape3D.new()
			(_formen["feld"] as BoxShape3D).size = Vector3(3.0, 3.3, 0.2)
		c.shape = _formen["feld"]
		c.transform = t * Transform3D(Basis.IDENTITY, Vector3(0, 1.65, 0))
		_koerper(t.origin).add_child(c)
	geflecht.generate_tangents()
	var m := MeshInstance3D.new()
	m.name = "Geflecht"
	m.mesh = geflecht.commit()
	m.material_override = _draht()
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)


## Maschendraht: eine Raute je Kachel, nach fern löst er sich über die Mipmaps in einen Schleier auf.
func _draht() -> StandardMaterial3D:
	var n := 128
	var b := Image.create(n, n, false, Image.FORMAT_RGBA8)
	var r := Image.create(n, n, false, Image.FORMAT_RGBA8)
	for y in n:
		for x in n:
			var u := (x + 0.5) / n
			var v := (y + 0.5) / n
			var d := INF
			var s := 0.0
			for k: Array in [[u - v, 1.0], [u + v, -1.0]]:
				var e := fposmod(k[0] + 0.5, 1.0) - 0.5
				if absf(e) < absf(d):
					d = e
					s = k[1]
			var a := clampf((0.047 - absf(d)) * 46.0, 0.0, 1.0)
			b.set_pixel(x, y, Color(0.62, 0.63, 0.63, a))
			var q := clampf(d / 0.05, -1.0, 1.0) * 0.6
			r.set_pixel(x, y, Color(0.5 + q * 0.5, 0.5 - q * s * 0.5, 1.0))
	b.generate_mipmaps()
	r.generate_mipmaps()
	var m := StandardMaterial3D.new()
	m.albedo_texture = ImageTexture.create_from_image(b)
	m.normal_enabled = true
	m.normal_texture = ImageTexture.create_from_image(r)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.metallic = 0.6
	m.roughness = 0.5
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return m


func _flagge(mast: Node3D, art: int) -> void:
	var f := PlaneMesh.new()
	f.orientation = PlaneMesh.FACE_Z
	f.size = Vector2(3.0, 1.9)
	f.subdivide_width = 28
	f.subdivide_depth = 6
	f.center_offset = Vector3(1.5, 0, 0)
	var m := ShaderMaterial.new()
	m.shader = load("res://src/shaders/flagge.gdshader")
	var farben: Array = [
		[Color(0.02, 0.12, 0.30), Color(0.85, 0.84, 0.80), Color(0.02, 0.12, 0.30), 0.20],
		[Color(0.10, 0.17, 0.07), Color(0.10, 0.17, 0.07), Color(0.10, 0.17, 0.07), 0.17],
		[Color(0.02, 0.24, 0.27), Color(0.86, 0.62, 0.14), Color(0.02, 0.24, 0.27), 0.0]][art]
	for i in 3:
		m.set_shader_parameter(["oben", "mitte", "unten"][i], farben[i])
	m.set_shader_parameter("sonne", farben[3])
	m.set_shader_parameter("takt", art * 2.1)
	var g := MeshInstance3D.new()
	g.mesh = f
	g.material_override = m
	g.position = Vector3(0.07, 10.85, 0)
	g.rotation.y = 0.5
	g.extra_cull_margin = 1.0
	mast.add_child(g)


func _lagekarte(t: Transform3D) -> void:
	var q := QuadMesh.new()
	q.size = Vector2(1.48, 1.62)
	var m := StandardMaterial3D.new()
	m.albedo_texture = load(ORDNER + "lagekarte.jpg")
	m.roughness = 0.7
	q.material = m
	var g := MeshInstance3D.new()
	g.mesh = q
	g.transform = t * Transform3D(Basis.IDENTITY, Vector3(0, 0, 0.034))
	g.visibility_range_end = 45.0
	add_child(g)


func _baeume() -> void:
	for b: Array in plan.baeume:
		var n := StadtPflanzen.neu(b[0])
		n.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(b[3])).scaled(Vector3.ONE * float(b[4])), Vector3(b[1], boden.hoehe(b[1], b[2]) - 0.04, b[2]))
		add_child(n)
		StadtPflanzen.sparsam(n, b[0], 18.0, 60.0)
		var c := CollisionShape3D.new()
		var z := CylinderShape3D.new()
		z.radius = 0.2 * float(b[4])
		z.height = 3.0
		c.shape = z
		c.position = n.position + Vector3.UP * 1.5
		_koerper(n.position).add_child(c)


func _fahrzeuge() -> void:
	for f: Array in plan.fahrzeuge:
		var m := MilFahrzeug.new()
		add_child(m)
		m.laden(f[0])
		var y := boden.hoehe(f[1], f[2])
		m.stellen(to_global(Vector3(f[1], y, f[2])), rotation.y + deg_to_rad(f[3]))
		if (f[4] as Dictionary).has("hang"): # steht schräg auf einem Hügel
			var v := -m.basis.z
			var a := boden.hoehe(f[1] + v.x * 2.4, f[2] + v.z * 2.4) - boden.hoehe(f[1] - v.x * 2.4, f[2] - v.z * 2.4)
			m.rotate_object_local(Vector3.RIGHT, atan2(a, 4.8))
		for l: String in f[4].get("auf", []):
			m.luke_sofort(l, 1.0)
		if f[4].has("turm") and m.waffe:
			m.waffe.turm().rotation.y = deg_to_rad(f[4].turm)
		if f[4].has("runde"):
			m.fahrer = MilFahrer.new(runde(f[4].runde), float(f[4].tempo))
		m.ort = self
		fahrzeuge.append(m)


## Höhe des Geländes an einer Stelle der Welt.
func bodenhoehe(x: float, z: float) -> float:
	var p := to_local(Vector3(x, 0, z))
	return global_position.y + boden.hoehe(p.x, p.z)


## Geschlossene, weich gerundete Strecke in Weltkoordinaten, ein Punkt etwa alle 3 m.
func runde(ecken: Array) -> PackedVector3Array:
	var c := Curve3D.new()
	var n := ecken.size()
	for i in n + 1:
		var p := Vector3(ecken[i % n][0], 0, ecken[i % n][1])
		var a := Vector3(ecken[(i - 1 + n) % n][0], 0, ecken[(i - 1 + n) % n][1])
		var b := Vector3(ecken[(i + 1) % n][0], 0, ecken[(i + 1) % n][1])
		var t := (b - a).normalized() * minf(p.distance_to(a), p.distance_to(b)) * 0.33
		c.add_point(p, -t, t)
	var aus := PackedVector3Array()
	var lang := c.get_baked_length()
	for i in int(lang / 3.0):
		var p := c.sample_baked(i * 3.0, true)
		aus.append(to_global(Vector3(p.x, boden.hoehe(p.x, p.z), p.z)))
	return aus


func _soldaten() -> void:
	soldaten = MilSoldaten.new()
	add_child(soldaten)
	var i := 0
	for p: Array in plan.leute:
		soldaten.posten(MilSoldaten.TRUPPE[(i * 7 + i / 3) % 4], p[0], Vector3(p[1], float(p[5]) if p.size() > 5 else maxf(boden.hoehe(p[1], p[2]), 0.02 if absf(p[1] + 119.0) < 21.0 else -1.0), p[2]), p[3], p[4])
		i += 1
	for g: Array in plan.gebaeude: # Posten auf den Türmen
		if g[0] == "turm":
			var t := Transform3D(Basis(Vector3.UP, deg_to_rad(g[3])), Vector3(g[1], boden.hoehe(g[1], g[2]), g[2]))
			soldaten.posten(MilSoldaten.TRUPPE[i % 4], "umschauen", t * Vector3(0.2, 7.58, 0.35), g[3], ["helm", "weste", "gewehr"])
			i += 1
	for w: Dictionary in plan.wege:
		var pts := PackedVector3Array()
		for k in w.punkte.size(): # dem Gelände folgen
			var a := Vector2(w.punkte[k][0], w.punkte[k][1])
			if k == w.punkte.size() - 1:
				pts.append(Vector3(a.x, boden.hoehe(a.x, a.y), a.y))
				break
			var b := Vector2(w.punkte[k + 1][0], w.punkte[k + 1][1])
			var n := maxi(1, int(a.distance_to(b) / 6.0))
			for q in n:
				var c := a.lerp(b, float(q) / n)
				pts.append(Vector3(c.x, boden.hoehe(c.x, c.y), c.y))
		for q in int(w.n):
			soldaten.streife(MilSoldaten.TRUPPE[i % 4], pts, (q + 0.35) / float(w.n), w.art, w.has("kreis"), w.get("eile", 1.0))
			i += 1
