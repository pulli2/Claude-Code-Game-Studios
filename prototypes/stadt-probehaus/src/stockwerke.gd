class_name StadtStockwerke
extends RefCounted
## Obergeschosse der Straßenhäuser ab dem 2. OG (blender/stockwerke.py). Wände und Vorhänge stehen immer,
## Kollision, Möbel und Licht einer Etage entstehen in kleinen Portionen, sobald jemand in die Nähe kommt.

const DIR := "res://assets/haus/stock/"
const NEAR := 24.0 ## ab diesem Abstand zur Fassade wird eine Etage eingerichtet
const BUDGET := 3000 ## Mikrosekunden Aufbauzeit je Bild
const DAYLIGHT := 1.0

var s: Node3D
var floors: Array[Dictionary] = []
var active := {} ## Etage, auf der die Kamera steht (leer = keine)
var _row: StadtHaeuser
var _jobs: Array[Callable] = []
var _busy := {}
var _tv: SubViewport
var _tv_on := 0
var _atlas_up := false


## houses: Hausname -> {frame, w}. names leer = alle Häuser mit Datei.
func _init(street: Node3D, row: StadtHaeuser, houses: Dictionary, names: PackedStringArray = []) -> void:
	s = street
	_row = row
	for n: String in houses:
		if not names.is_empty() and not n in names:
			continue
		var data: Variant = _json(DIR + n + ".json")
		if data == null:
			continue
		var root := _scene(DIR + n + ".glb")
		if root == null:
			continue
		s.add_child(root)
		root.transform = houses[n].frame
		s._dress(root, false)
		for d: Dictionary in data:
			var node := root.find_child(d.name, true, false) as Node3D
			var stuff := Node3D.new()
			stuff.visible = false
			node.add_child(stuff)
			for m: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if "_zier" in m.name else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			floors.append({"d": d, "node": node, "stuff": stuff, "frame": houses[n].frame, "w": houses[n].w, "state": 0, "lamps": [], "panes": [], "parts": {}})


static func _json(path: String) -> Variant:
	return JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else null


## Lädt die importierte Szene; beim Bauen (Umgebung ROH) direkt die glb-Datei ohne Import.
static func _scene(path: String) -> Node3D:
	if not OS.get_environment("ROH") and ResourceLoader.exists(path):
		return (load(path) as PackedScene).instantiate() as Node3D
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(ProjectSettings.globalize_path(path), state) != OK:
		return null
	return doc.generate_scene(state) as Node3D


# --- Aufbau -----------------------------------------------------------------------------------------
## Richtet alle Etagen sofort ein (Tests, Filme).
func build_all() -> void:
	for f in floors:
		if f.state == 0:
			_plan(f)
		while not _jobs.is_empty():
			(_jobs.pop_front() as Callable).call()
		f.state = 2


func _begin(f: Dictionary) -> void:
	f.state = 1
	_busy = f
	for p: Array in f.d.dinge: # Modelle im Hintergrund laden, damit das Aufstellen nicht ruckelt
		var path := _path(p[0])
		if path != "" and not ResourceLoader.has_cached(path):
			ResourceLoader.load_threaded_request(path)
	_plan(f)


func _path(n: String) -> String:
	for path: String in ["res://assets/models/%s/%s.gltf" % [n, n], "res://assets/models/%s.glb" % n]:
		if ResourceLoader.exists(path):
			return path
	return ""


func _loading() -> bool:
	for p: Array in _busy.d.dinge:
		var path := _path(p[0])
		if path != "" and ResourceLoader.load_threaded_get_status(path) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			return true
	return false


func _plan(f: Dictionary) -> void:
	var d: Dictionary = f.d
	for m: MeshInstance3D in f.node.find_children("*", "MeshInstance3D", true, false):
		_jobs.append(_body.bind(f, m))
	for p: Array in d.dinge:
		_jobs.append(_thing.bind(f, p))
	_jobs.append(func() -> void:
		_row._flush())
	for r: Array in d.teppiche:
		_jobs.append(func() -> void:
			_enter(f)
			s.box(r[0], r[1], r[5], r[2], r[3], r[5] + 0.012, r[4], false))
	for l: Array in d.lampen:
		_jobs.append(_lamp.bind(f, l))
	for q: Array in d.fenster:
		_jobs.append(_pane.bind(f, q))
	for g: Dictionary in d.geraete:
		_jobs.append(_device.bind(f, g))
	_jobs.append(_wire.bind(f))


func _enter(f: Dictionary) -> void:
	s.into = f.stuff
	s.house_frame = f.frame


func _body(f: Dictionary, m: MeshInstance3D) -> void:
	var n := String(m.name)
	var kind := n.get_slice("_", 0)
	if kind in ["dreh", "zug", "kipp", "pendel", "vorhang", "rollo"]:
		var had: int = s.movables.size()
		s._movable(m)
		var b: Movable = s.movables[had]
		if kind == "rollo":
			b.folded = Vector3(1, 0.14, 1)
		f.parts[n] = b
		return
	if kind == "lose": # eigenes Bauteil als greifbarer Gegenstand; Masse in 100 g steht im Namen
		_loose(m, float(n.get_slice("_", 1).substr(1)) / 10.0)
		return
	if kind == "rampe": # unsichtbare Lauffläche über Stufen
		m.create_trimesh_collision()
		m.visible = false
		return
	for k: String in s.NO_COLLISION:
		if n.contains(k):
			return
	m.create_trimesh_collision()


func _loose(m: MeshInstance3D, mass: float) -> void:
	var b := RigidBody3D.new()
	b.mass = mass
	b.collision_layer = 4
	b.collision_mask = 1 | 2 | 4
	b.sleeping = true
	b.continuous_cd = true # dünne Teile fallen sonst durch Tischplatten und Böden
	var c := CollisionShape3D.new()
	c.shape = m.mesh.create_convex_shape(true, true)
	b.add_child(c)
	var a := m.mesh.get_aabb()
	if a.size.y > 1.2 * minf(a.size.x, a.size.z): # hohe schmale Dinge: fester Fuß und tiefer Schwerpunkt, damit sie stehen
		var foot := AABB(a.get_center() * Vector3(1, 0, 1) + Vector3.UP * a.position.y, Vector3.ZERO)
		for p: Vector3 in m.mesh.get_faces():
			if p.y < a.position.y + a.size.y * 0.04:
				foot = foot.expand(p)
		var q := CollisionShape3D.new()
		var x := BoxShape3D.new()
		x.size = Vector3(foot.size.x, a.size.y * 0.05, foot.size.z)
		q.shape = x
		q.position = Vector3(foot.get_center().x, a.position.y + a.size.y * 0.025, foot.get_center().z)
		b.add_child(q)
		b.center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
		b.center_of_mass = Vector3(foot.get_center().x, a.position.y + a.size.y * 0.2, foot.get_center().z)
	var p := m.get_parent()
	p.add_child(b)
	b.transform = m.transform
	m.reparent(b)
	m.transform = Transform3D.IDENTITY
	s.loose.append(b)


func _thing(f: Dictionary, p: Array) -> void:
	_enter(f)
	var o: Dictionary = p[5]
	if p[0] == "globus":
		_globe(p[1], p[2], p[3], p[4])
	elif o.has("an"):
		_use(f, s.put(p[0], p[1], p[2], p[3], p[4], o), o)
	else:
		_row._item(p[0], p[1], p[2], p[3], p[4], o)


func _lamp(f: Dictionary, l: Array) -> void:
	_enter(f)
	if l[0] == "decke":
		_dome(l)
	elif l[0] != "":
		s.pendant(l[0], l[1], l[2], l[3], l[4], l[5], l[6])
	else:
		s.lamp(l[1], l[2], l[3] - l[6], l[4], l[5])
	var q: OmniLight3D = s.lamps.pop_back()
	if l[0] == "decke":
		q.set_meta("glas", f.stuff.get_child(-1))
	q.set_meta("raum", l[7])
	q.visible = false
	f.lamps.append(q)


## Flache Deckenleuchte aus Opalglas mit Messingring für niedrige Räume.
func _dome(l: Array) -> void:
	var ring := MeshInstance3D.new()
	var t := CylinderMesh.new()
	t.top_radius = 0.19
	t.bottom_radius = 0.185
	t.height = 0.035
	t.material = StadtMaterials.get_mat("messing")
	ring.mesh = t
	ring.position = s.v(l[1], l[2], l[3] - 0.018)
	ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	s.into.add_child(ring)
	s.lamp(l[1], l[2], l[3] - l[6], l[4], l[5])
	var m := MeshInstance3D.new()
	var b := SphereMesh.new()
	b.radius = 0.17
	b.height = 0.17
	b.is_hemisphere = true
	m.mesh = b
	m.rotation.x = PI
	m.scale.y = 0.62
	m.position = s.v(l[1], l[2], l[3] - 0.034)
	m.material_override = StadtMaterials.get_mat("opalglas")
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	s.into.add_child(m)


## Himmelslicht: Flächenleuchte im Fenster.
func _pane(f: Dictionary, q: Array) -> void:
	var l := AreaLight3D.new()
	var into_room: Vector3 = s.v(q[5], q[6], 0)
	var at: Vector3 = s.v(q[0], q[1], q[2] + q[4] / 2.0) + into_room * 0.22 # vor dem Vorhang
	l.transform = f.frame * Transform3D(Basis.looking_at(into_room), at)
	l.area_size = Vector2(q[3] - 0.15, q[4] - 0.15)
	l.light_color = Color(0.86, 0.93, 1.0)
	l.light_energy = DAYLIGHT * q[3] * q[4]
	l.light_specular = 0.3
	l.area_range = 14.0 # reicht über die ganze Etage hinaus, sonst zeichnet sich die Grenze als helle Scheibe auf der Wand ab
	l.shadow_enabled = true
	l.shadow_bias = 0.04
	l.visible = false
	s.add_child(l)
	f.panes.append(l)


# --- Bedienbares ------------------------------------------------------------------------------------
## Klickfläche um ein Ding; ruft on(an) auf.
func _button(parent: Node3D, box: AABB, on: Callable) -> Movable:
	var b := Movable.new()
	var c := CollisionShape3D.new()
	var q := BoxShape3D.new()
	q.size = box.size.max(Vector3.ONE * 0.04)
	c.shape = q
	c.position = box.get_center()
	b.add_child(c)
	parent.add_child(b)
	b.setup(parent, 0.0, Vector3.ZERO)
	b.used.connect(on)
	s.movables.append(b)
	return b


## Gegenstand mit Funktion: an = "licht" (Tisch- oder Stehlampe; lx, ly, lz = Lichtpunkt über dem Fuß),
## "klang:<datei>" (Radio, Uhr, Instrument; dauer: true = läuft weiter), "drehen" (Globus, Hocker).
func _use(f: Dictionary, h: Node3D, o: Dictionary) -> void:
	var a: AABB = s.bounds(h)
	a.position -= h.position
	a = AABB(Vector3(-a.size.x / 2, 0, -a.size.z / 2), a.size)
	var kind := String(o.an)
	if kind == "licht":
		var l := OmniLight3D.new()
		l.position = Vector3(o.get("lx", 0.0), o.get("lz", a.size.y * 0.8), -float(o.get("ly", 0.0)))
		l.light_color = Color(1.0, 0.82, 0.60)
		l.light_energy = o.get("energie", 0.5)
		l.omni_range = o.get("reichweite", 3.2)
		l.light_size = 0.05
		l.shadow_enabled = true
		l.shadow_bias = 0.04
		l.distance_fade_enabled = true
		l.distance_fade_begin = 9.0
		l.distance_fade_length = 3.0
		l.set_meta("raum", "")
		l.visible = false
		h.add_child(l)
		for m: MeshInstance3D in h.find_children("*", "MeshInstance3D", true, false):
			m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		f.lamps.append(l)
		if not o.get("hell", false):
			l.set_meta("aus", true)
		_button(h, a, func(_on: bool) -> void:
			_toggle(l)
			_sound(h, "klick"))
	elif kind.begins_with("klang:"):
		var p := _player(h, kind.substr(6), o.get("dauer", false))
		_button(h, a, func(_on: bool) -> void:
			if p.playing:
				p.stop()
			else:
				p.play())
	elif kind == "drehen":
		var b := _button(h, a, func(_on: bool) -> void: pass)
		b.angle = o.get("grad", 120.0)


## Globuskugel zum Drehen; den Ständer liefert Blender (stockmoebel.globus).
func _globe(x: float, y: float, z: float, deg: float) -> void:
	var tilt := Node3D.new()
	s.into.add_child(tilt)
	tilt.position = s.v(x, y, z)
	tilt.rotation = Vector3(0, deg_to_rad(deg), deg_to_rad(-23))
	var m := MeshInstance3D.new()
	var b := SphereMesh.new()
	b.radius = 0.15
	b.height = 0.30
	var mt := StandardMaterial3D.new()
	mt.albedo_texture = load("res://assets/bilder/globus.jpg")
	mt.roughness = 0.35
	b.material = mt
	m.mesh = b
	tilt.add_child(m)
	_button(m, AABB(Vector3.ONE * -0.15, Vector3.ONE * 0.30), func(_on: bool) -> void:
		var tw := m.create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.tween_property(m, "rotation:y", m.rotation.y + 7.5, 4.0))


func _toggle(l: Light3D) -> void:
	if l.has_meta("aus"):
		l.remove_meta("aus")
	else:
		l.set_meta("aus", true)


func _player(at: Node3D, file: String, loop := false) -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new()
	var w := load("res://assets/klang/%s.wav" % file) as AudioStreamWAV
	if loop:
		w = w.duplicate() as AudioStreamWAV
		w.loop_mode = AudioStreamWAV.LOOP_FORWARD
		w.loop_end = int(w.get_length() * w.mix_rate)
	p.stream = w
	p.unit_size = 2.0
	p.max_distance = 14.0
	at.add_child(p)
	return p


func _sound(at: Node3D, file: String) -> void:
	var p := _player(at, file)
	p.finished.connect(p.queue_free)
	p.play()


func _device(f: Dictionary, g: Dictionary) -> void:
	var part: Movable = f.parts.get(g.teil)
	if g.teil != null and part == null:
		push_warning("Teil fehlt: %s in %s" % [g.teil, f.d.name])
		return
	var here := Node3D.new()
	f.stuff.add_child(here)
	here.position = s.v(g.x, g.y, g.z)
	here.rotation.y = deg_to_rad(g.deg)
	match g.art:
		"wasser", "dusche": # Strahl der Länge l; Dusche: Kranz aus feinen Strahlen
			var c := CylinderMesh.new()
			var rain: bool = g.art == "dusche"
			c.top_radius = 0.0012 if rain else 0.006
			c.bottom_radius = 0.0016 if rain else 0.008
			c.height = g.l
			c.radial_segments = 5 if rain else 10
			c.rings = 1
			c.material = StadtMaterials.water(1.0)
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = c
			mm.instance_count = 42 if rain else 1
			for i in mm.instance_count:
				var r: float = 0.105 * sqrt((i + 0.5) / 42.0) if rain else 0.0
				var w := i * 2.39996
				mm.set_instance_transform(i, Transform3D(Basis.IDENTITY, Vector3(cos(w) * r, -g.l / 2.0, sin(w) * r)))
			var jet := MultiMeshInstance3D.new()
			jet.multimesh = mm
			jet.visible = false
			jet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			here.add_child(jet)
			var p := _player(here, "dusche" if rain else "wasser", true)
			part.used.connect(func(on: bool) -> void:
				jet.visible = on
				if on: p.play()
				else: p.stop())
		"klang": # einmaliges Geräusch beim Bedienen
			part.used.connect(func(_on: bool) -> void: _sound(here, g.datei))
		"tv":
			_screen(f, here, g)
		"herd": # Glutringe auf dem Kochfeld
			var m := MeshInstance3D.new()
			var t := TorusMesh.new()
			t.inner_radius = g.r * 0.55
			t.outer_radius = g.r
			t.material = StadtMaterials.get_mat("leuchtrot")
			m.mesh = t
			m.scale.y = 0.05
			m.visible = false
			here.add_child(m)
			part = part if part else _button(here, AABB(Vector3(-0.1, -0.02, -0.1), Vector3(0.2, 0.05, 0.2)), func(_o: bool) -> void: pass)
			part.used.connect(func(on: bool) -> void: m.visible = on)
		"leuchten": # Bauteil g.netz leuchtet, solange das bedienbare Teil an ist
			for m: MeshInstance3D in f.node.find_children("*%s*" % g.netz, "MeshInstance3D", true, false):
				var mat := StadtMaterials.get_mat(g.mat)
				part.used.connect(func(on: bool) -> void: m.material_override = mat if on else null)


## Fernseher: Bedienen schaltet das Bild ein; alle Geräte zeigen dasselbe Programm.
func _screen(f: Dictionary, here: Node3D, g: Dictionary) -> void:
	var m := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(g.w, g.h)
	m.mesh = q
	var off := StandardMaterial3D.new()
	off.albedo_color = Color(0.012, 0.013, 0.015)
	off.roughness = 0.12
	m.material_override = off
	var canvas := g.has("leinwand") # Projektion: ausgeschaltet sieht man die helle Leinwand dahinter
	m.visible = not canvas
	here.add_child(m)
	var glow := OmniLight3D.new()
	glow.position = Vector3(0, 0, 0.5)
	glow.light_color = Color(0.70, 0.80, 1.0)
	glow.light_energy = 0.35
	glow.omni_range = 3.5
	glow.visible = false
	here.add_child(glow)
	_button(here, AABB(Vector3(-g.w / 2.0, -g.h / 2.0, -0.06), Vector3(g.w, g.h, 0.08)), func(on: bool) -> void:
		if on:
			var mt := StandardMaterial3D.new()
			mt.albedo_color = Color.BLACK
			mt.emission_enabled = true
			mt.emission_texture = _program().get_texture()
			mt.emission_energy_multiplier = 1.2
			mt.roughness = 0.3
			m.material_override = mt
		else:
			m.material_override = off
		m.visible = on or not canvas
		glow.visible = on
		_tv_on += 1 if on else -1
		_play())


func _program() -> SubViewport:
	if _tv == null:
		_tv = SubViewport.new()
		_tv.size = Vector2i(640, 360)
		_tv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		s.add_child(_tv)
		var v := VideoStreamPlayer.new()
		v.stream = load("res://assets/bilder/film.ogv")
		v.loop = true
		v.volume_db = -80.0
		v.expand = true
		v.size = Vector2(640, 360)
		_tv.add_child(v)
	return _tv


func _play() -> void:
	if _tv == null:
		return
	var v := _tv.get_child(0) as VideoStreamPlayer
	if _tv_on > 0 and not v.is_playing():
		v.play()
	elif _tv_on == 0:
		v.stop()


## Lichtschalter mit den Lampen ihres Raumes verbinden; Griffe an Türen und Schubladen klingen.
func _wire(f: Dictionary) -> void:
	for n: String in f.parts:
		if not n.contains("lichtschalter_"):
			continue
		var room := n.get_slice("lichtschalter_", 1)
		var mine: Array = f.lamps.filter(func(l: OmniLight3D) -> bool: return l.get_meta("raum") == room)
		if mine.is_empty():
			push_warning("Schalter ohne Lampen: %s in %s" % [n, f.d.name])
		var b: Movable = f.parts[n]
		b.used.connect(func(off: bool) -> void:
			_sound(b, "klick")
			for l: OmniLight3D in mine:
				if off:
					l.set_meta("aus", true)
				elif l.has_meta("aus"):
					l.remove_meta("aus")
				if l.has_meta("glas"):
					(l.get_meta("glas") as MeshInstance3D).material_override = StadtMaterials.get_mat("opalglas_aus" if off else "opalglas"))


# --- Laufzeit ---------------------------------------------------------------------------------------
func tick(cam: Camera3D) -> void:
	if cam == null:
		return
	_work(cam)
	active = {}
	var c := cam.global_position
	for f in floors:
		var p: Vector3 = f.frame.affine_inverse() * c
		var dx: float = maxf(0.0, maxf(-p.x, p.x - f.w))
		var inside: bool = dx == 0.0 and p.z < 0.2 and p.z > -12.0
		var front: bool = p.z > 0.0 and dx < (26.0 if p.z < 18.8 else 6.0)
		var level: bool = p.y > f.d.z - 0.3 and p.y < f.d.zt + 0.2
		if inside and level:
			active = f
		f.node.visible = front or (inside and p.y > f.d.z - 4.5) or (p.z < -12.0 and dx < 30.0)
		# Von der Straße aus sieht man durch die Fenster nur die Decke. Möbel erscheinen erst, wenn man etwa auf Augenhöhe steht.
		f.stuff.visible = (inside and absf(p.y - f.d.z - 1.5) < 2.6) or (front and dx < 12.0 and p.y > f.d.z - 1.5)
	_lights(c)


func _work(cam: Camera3D) -> void:
	if _busy.is_empty():
		var best := {}
		var way := NEAR
		for f in floors:
			if f.state != 0:
				continue
			var p: Vector3 = f.frame.affine_inverse() * cam.global_position
			var gap := Vector2(maxf(0.0, maxf(-p.x, p.x - f.w)), maxf(0.0, maxf(p.z, -12.0 - p.z))).length() + absf(p.y - f.d.z) * 0.5
			if gap < way:
				way = gap
				best = f
		if not best.is_empty():
			_begin(best)
		return
	if _loading():
		return
	var until := Time.get_ticks_usec() + BUDGET
	while not _jobs.is_empty() and Time.get_ticks_usec() < until:
		(_jobs.pop_front() as Callable).call()
	s.into = s
	s.house_frame = Transform3D.IDENTITY
	if _jobs.is_empty():
		_busy.state = 2
		_busy = {}


## Oben brauchen bis zu 5 Lampen und 4 Fenster je einen großen Platz im Schattenspeicher (Lampen zwei). In der Voreinstellung
## gibt es nur 8, dann verdrängen sie sich gegenseitig und werden jedes Bild neu gezeichnet. Darum gilt oben eine eigene Aufteilung.
func _shadow_atlas(upstairs: bool) -> void:
	if upstairs == _atlas_up:
		return
	_atlas_up = upstairs
	var vp := s.get_viewport()
	vp.positional_shadow_atlas_quad_2 = Viewport.SHADOW_ATLAS_QUADRANT_SUBDIV_4 if upstairs else Viewport.SHADOW_ATLAS_QUADRANT_SUBDIV_16
	vp.positional_shadow_atlas_quad_3 = Viewport.SHADOW_ATLAS_QUADRANT_SUBDIV_4 if upstairs else Viewport.SHADOW_ATLAS_QUADRANT_SUBDIV_64


## Nur die Etage, auf der man steht, ist beleuchtet; die nächsten Lampen werfen Schatten, damit kein Licht durch Wände fällt.
func _lights(c: Vector3) -> void:
	for f in floors:
		if f.state == 0:
			continue
		var on: bool = is_same(f, active)
		var near: Array = f.lamps
		if on:
			near = f.lamps.duplicate()
			near.sort_custom(func(a: Node3D, b: Node3D) -> bool: return a.global_position.distance_squared_to(c) < b.global_position.distance_squared_to(c))
		var k := 0
		for l: OmniLight3D in near:
			var lit: bool = on and k < 6 and not l.has_meta("aus")
			if l.visible != lit:
				l.visible = lit
			if on and not l.has_meta("aus"):
				var shade := k < 5
				if l.shadow_enabled != shade:
					l.shadow_enabled = shade
				k += 1
		for l: AreaLight3D in f.panes:
			var lit: bool = on and l.global_position.distance_to(c) < 13.0
			if l.visible != lit:
				l.visible = lit
	_shadow_atlas(not active.is_empty())
	if active.is_empty():
		return
	for l: OmniLight3D in s.lamps: # Lampen der Geschosse darunter und darüber
		if l.position.y < active.d.z - 0.1 or l.position.y > active.d.zt + 0.1:
			l.visible = false
