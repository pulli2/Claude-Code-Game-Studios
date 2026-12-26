class_name StadtHaeuser
extends RefCounted
## Häuserzeile der Altbaustraße: 13 begehbare Häuser aus strasse.glb mit Läden, Treppenhäusern und Wohnungen im 1. Stock,
## dazu Fernfassaden für die Verlängerung und die Querbebauung. Grundrisse und Einrichtung stehen in strasse.json.

const HOUSE_DIR := "res://assets/haus/"
## Reihenfolge der Fernfassaden: [Kante am spielbaren Teil, Nordseite?, Häuser von dort nach außen, nach links?]. Andere Folge als im spielbaren Teil.
const FAR := [
	[-27.6, true, ["schreiner", "gemuese", "hotel", "uhren", "brasserie", "spielzeug", "apotheke"], true],
	[-27.6, false, ["wein", "blumen", "buch", "kino", "baeckerei", "friseur", "hotel"], true],
	[41.0, true, ["gemuese", "hotel", "uhren", "apotheke", "schreiner", "spielzeug", "brasserie"], false],
	[41.0, false, ["wein", "buch", "blumen", "friseur", "kino", "baeckerei", "friseur", "uhren"], false],
]

var s: Node3D
var flats: Array[Dictionary] = [] ## {node, frame, w, name, shop, flat}
var film: VideoStreamPlayer
var _batch := {}
var _proto := {}
var _w: StadtWohnungen


## street_row = false: nur die Aufstellhilfen (_item, _many, _flush) für andere Orte.
func _init(street: Node3D, street_row := true) -> void:
	s = street
	_w = StadtWohnungen.new(street, false)
	if not street_row:
		return
	var root := (load(HOUSE_DIR + "strasse.glb") as PackedScene).instantiate() as Node3D
	s.add_child(root)
	s._dress(root, true)
	var data: Array = JSON.parse_string(FileAccess.get_file_as_string(HOUSE_DIR + "strasse.json"))
	for d: Dictionary in data:
		_furnish(d, root.find_child(d.name, true, false) as Node3D)
	s.into = s
	s.house_frame = Transform3D.IDENTITY
	_far()
	_block()


## Blendet Einrichtungen aus, die vom Standort aus niemand sehen kann, und startet den Film nur in der Nähe des Kinos.
func tick(cam: Camera3D) -> void:
	if cam == null:
		return
	for f in flats:
		var c: Vector3 = f.frame.affine_inverse() * cam.global_position # x entlang der Fassade, z zur Straße
		var dx: float = maxf(0.0, maxf(-c.x, c.x - f.w))
		var inside: bool = dx == 0.0 and c.z < 0.2 and c.z > -12.0
		var front: bool = c.z > 0.0 and dx < (30.0 if c.z < 18.8 else 9.0) # aus einem Haus gegenüber sieht man nur einen Ausschnitt
		(f.shop as Node3D).visible = (inside and c.y < 5.2) or front
		(f.flat as Node3D).visible = (inside and c.y > 1.2) or (front and dx < 14.0 and c.y > 0.5)
		# Fassadenschmuck: aus den Räumen derselben Straßenseite unsichtbar, Schatten nur in der Nähe
		var hidden: bool = c.z < 0.2 and c.z > -12.0 and dx > 0.0
		var shade := GeometryInstance3D.SHADOW_CASTING_SETTING_ON if front and dx < 16.0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for m: MeshInstance3D in f.trim:
			if m.visible == hidden:
				m.visible = not hidden
			if m.cast_shadow != shade:
				m.cast_shadow = shade
	if film:
		var near := film.get_meta("ort") as Vector3
		var on := near.distance_to(cam.global_position) < 22.0
		if film.is_playing() != on:
			if on:
				film.play()
			else:
				film.stop()


## Brandwände und Geschossdecken verdecken, was dahinter liegt.
func _occluders(node: Node3D, d: Dictionary) -> void:
	var parts := [[0.08, 0.5, 0.1, 0.14, 11.5, d.top - 0.5], [d.W - 0.14, 0.5, 0.1, d.W - 0.08, 11.5, d.top - 0.5]]
	for k in range(1, d.F.size()):
		var hall: Array = d.raeume.get("hall", [0, 0, 0, 0]) # über dem Treppenhaus bleibt die Decke offen
		var a: float = hall[2] if hall[0] < 1.0 else 0.4
		var b: float = d.W - 0.4 if hall[0] < 1.0 else hall[0]
		parts.append([a, 0.5, d.F[k] - 0.16, b, 11.5, d.F[k] - 0.10])
	for q: Array in parts:
		var o := OccluderInstance3D.new()
		var box := BoxOccluder3D.new()
		box.size = Vector3(q[3] - q[0], q[5] - q[2], q[4] - q[1])
		o.occluder = box
		o.position = Vector3((q[0] + q[3]) / 2.0, (q[2] + q[5]) / 2.0, -(q[1] + q[4]) / 2.0)
		node.add_child(o)


# --- Einrichtung ------------------------------------------------------------------------------------
func _furnish(d: Dictionary, node: Node3D) -> void:
	var frame := Transform3D(Basis(Vector3.UP, d.rot), Vector3(d.x, 0, -d.y))
	s.house_frame = frame
	var shop := Node3D.new()
	var flat := Node3D.new()
	node.add_child(shop)
	node.add_child(flat)
	flats.append({"node": node, "frame": frame, "w": d.W, "name": d.name, "shop": shop, "flat": flat, "trim": node.find_children("*_zier*", "MeshInstance3D", true, false)})
	var up: float = d.F[1]
	_occluders(node, d)
	for p: Array in d.dinge:
		s.into = flat if p[3] > up - 0.5 else shop
		_item(p[0], p[1], p[2], p[3], p[4], p[5])
	for p: Array in d.obst:
		s.into = shop
		_many(p[0], p[1], p[2], p[3], p[4], {"scale": p[5]})
	_flush()
	for l: Array in d.lampen:
		s.into = flat if l[3] > up + 0.5 else shop
		s.pendant(l[0], l[1], l[2], l[3], l[4], l[5], l[6])
	for l: Array in d.lichter:
		s.lamp(l[0], l[1], l[2], l[3], l[4], false)
	for r: Array in d.teppiche:
		var z: float = r[5] if r.size() > 5 else 0.0
		s.into = flat if z > 1.0 else shop
		s.box(r[0], r[1], z, r[2], r[3], z + 0.012, r[4], false)
	for t: Dictionary in d.treppen:
		s.flight(t.x0, t.x1, t.z0, t.z1)
	var q: Array = d.raeume.shop
	s.probe(q[0], q[1], 0, q[2], q[3], up - 0.3)
	if d.raeume.has("living"):
		q = d.raeume.living
		s.probe(q[0], q[1], up, q[2], q[3], (d.F[2] if d.F.size() > 2 else d.top) - 0.3)


func _item(n: String, x: float, y: float, z: float, deg: float, o: Dictionary) -> void:
	if n.begins_with("bild:"):
		_w.z = 0.0
		_w.canvas(n.substr(5), x, y, z, o.w, o.h, deg, -90.0 if o.has("flach") else o.get("kippe", 0.0), 0.0012 if o.has("flach") else o.get("dick", 0.028), o.has("holz"))
	elif n.begins_with("blume:"): # Pflanze im Tontopf
		_many("planter_pot_clay", x, y, z, deg, {"scale": 0.42})
		var kind := n.substr(6)
		var sort: Array = TOPF.get(kind, ["", 0.34])
		for i in 2: # zwei versetzte Stauden füllen den Topf
			_many(kind, x, y, z + 0.11 - i * 0.02, deg + i * 97.0, {"only": [sort[0]], "fit": sort[1] * (1.0 - i * 0.15)})
	elif n == "klotz":
		_blocks(x, y, z, deg)
	elif n == "buecher":
		_books(x, y, z, deg, int(o.get("seed", 1)))
	elif n in ["globus", "basketball"] or n.begins_with("teil:"):
		s.special(n, x, y, z, deg, o)
	elif n == "film":
		_screen(x, y, z, o.w, o.h)
	elif not o.get("solid", true) and not o.has("mass"):
		_many(n, x, y, z, deg, o)
	else:
		s.put(n, x, y, z, deg, o)


## Kleiner Turm aus Holzklötzen.
func _blocks(x: float, y: float, z: float, deg: float) -> void:
	var r := RandomNumberGenerator.new()
	r.seed = int(x * 100 + y * 10 + z * 7)
	var cols := ["lack_rot", "lack_blau", "lack_ocker", "lack_salbei", "kiefer"]
	for i in 5:
		var h := 0.05
		_w.z = 0.0
		var a := i * TAU / 3.0
		var off := Vector2(cos(a), sin(a)) * 0.045 if i < 3 else Vector2.ZERO
		_w.block(x + off.x, y + off.y, z + (0.001 if i < 3 else h * (i - 2) + 0.002), Vector3(h, h, h), cols[r.randi() % 5], deg + r.randf_range(-15, 15) + i * 30)


func _books(x: float, y: float, z: float, deg: float, seed_: int) -> void:
	var r := RandomNumberGenerator.new()
	r.seed = seed_
	var b := Basis(Vector3.UP, deg_to_rad(deg))
	for h: float in [0.10, 0.40, 0.68, 0.96, 1.28, 1.66]:
		var u := -0.56
		while u < 0.36:
			var p := b * Vector3(u + 0.13, 0, 0.05)
			if r.randf() < 0.72:
				_many("book_encyclopedia_set_01", x + p.x, y - p.z, z + h + 0.003, deg, {"scale": 0.95})
			else:
				_many(["ceramic_vase_02", "potted_plant_04", "wooden_bowl_01"][r.randi() % 3], x + p.x, y - p.z, z + h + 0.003, r.randf() * 360, {"scale": 0.75})
			u += 0.27


## Leinwand: spielt den Rundgang durch das Probehaus.
func _screen(x: float, y: float, z: float, w: float, h: float) -> void:
	film = VideoStreamPlayer.new()
	film.stream = load("res://assets/bilder/film.ogv")
	film.loop = true
	film.volume_db = -80.0
	film.visible = false
	film.set_meta("ort", s.house_frame * s.v(x, y - 5.0, z))
	s.add_child(film)
	var vp := SubViewport.new()
	vp.size = Vector2i(960, 402)
	vp.render_target_update_mode = SubViewport.UPDATE_WHEN_PARENT_VISIBLE
	s.add_child(vp)
	film.reparent(vp)
	film.visible = true
	film.expand = true
	film.size = Vector2(960, 540)
	film.position = Vector2(0, -69)
	var m := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(w, h)
	var mt := StandardMaterial3D.new()
	mt.albedo_color = Color.BLACK
	mt.emission_enabled = true
	mt.emission_texture = vp.get_texture()
	mt.emission_energy_multiplier = 1.1
	mt.roughness = 1.0
	q.material = mt
	m.mesh = q
	m.position = s.v(x, y, z)
	s.into.add_child(m)
	var glow := OmniLight3D.new() # Widerschein im Saal
	glow.position = s.v(x, y - 1.6, z)
	glow.light_color = Color(0.72, 0.80, 1.0)
	glow.light_energy = 0.9
	glow.omni_range = 7.5
	glow.distance_fade_enabled = true
	glow.distance_fade_begin = 14.0
	s.into.add_child(glow)


# --- Sammelnetze ------------------------------------------------------------------------------------
## Merkt einen Gegenstand vor; gleiche Modelle eines Raumes werden als MultiMesh in einem Zug gezeichnet.
func _many(n: String, x: float, y: float, z: float, deg: float, o: Dictionary) -> void:
	var key := "%s|%s|%s|%s" % [n, o.get("only", []), o.get("first", false), o.get("fit", 0)]
	var place := key
	if o.has("fern"): # auch weit sichtbar; je 20-m-Feld ein Stapel, damit Detailstufe und Ausblenden örtlich wirken
		place += "|fern|%d|%d" % [floori(x / 20.0), floori(y / 20.0)]
	elif n in ["book_encyclopedia_set_01", "wine_bottles_01"] or n.begins_with("food_"): # viele Dreiecke: nur Waren direkt vor dem Spieler in voller Feinheit
		place += "|zelle|%d|%d" % [floori(x / 2.0), floori(y / 2.0)]
	var parent: Node3D = s.into
	if not _batch.has(parent):
		_batch[parent] = {}
	if not _batch[parent].has(place):
		_batch[parent][place] = []
	if not _proto.has(key):
		_proto[key] = _parts(n, o)
	var b := Basis(Vector3.UP, deg_to_rad(deg)).scaled(Vector3.ONE * float(o.get("scale", 1.0)))
	_batch[parent][place].append(Transform3D(b, s.v(x, y, z)))


## Netze eines Modells, auf Mitte und Unterkante bezogen.
func _parts(n: String, o: Dictionary) -> Array:
	var m: Node3D = s._model(n, o.get("only", []))
	var list := m.find_children("*", "MeshInstance3D", true, false)
	if o.has("first"):
		for i in range(1, list.size()):
			(list[i] as MeshInstance3D).mesh = null
	var a: AABB = s.bounds(m)
	var k := 1.0
	if o.has("fit"):
		k = float(o.fit) / maxf(a.size.x, a.size.z)
	var base := Transform3D(Basis.from_scale(Vector3.ONE * k), -Vector3(a.get_center().x, a.position.y, a.get_center().z) * k) * m.transform
	var out := []
	for q: MeshInstance3D in list:
		if q.mesh == null:
			continue
		var t := q.transform
		var p := q.get_parent()
		while p != m:
			t = (p as Node3D).transform * t
			p = p.get_parent()
		out.append([q.mesh, base * t, a.size.length() * k])
	m.free()
	return out


## Topfpflanzen: Variante des Modells und Breite im Topf
const TOPF := {"flower_gazania": ["_c_LOD0", 0.32], "flower_ursinia": ["_a_LOD0", 0.36], "flower_empodium": ["_a_LOD0", 0.28], "periwinkle_plant": ["_02_LOD0", 0.30], "fern_02": ["_b", 0.44],
	"calathea_orbifolia_01": ["_b", 0.40], "anthurium_botany_01": ["_c", 0.46], "celandine_01": ["_a_LOD0", 0.34]}

## Einbandfarben der Buchreihen, multipliziert mit der Textur
const EINBAND := [Color(1, 1, 1), Color(0.55, 0.75, 0.95), Color(0.95, 0.45, 0.35), Color(0.45, 0.85, 0.55), Color(0.60, 0.55, 0.50), Color(1, 0.85, 0.65)]


func _flush() -> void:
	for parent: Node3D in _batch:
		for key: String in _batch[parent]:
			var at: Array = _batch[parent][key]
			for part: Array in _proto[key.get_slice("|fern|", 0).get_slice("|zelle|", 0)]:
				var mm := MultiMesh.new()
				mm.transform_format = MultiMesh.TRANSFORM_3D
				mm.mesh = part[0]
				var books := key.begins_with("book_encyclopedia_set_01")
				mm.use_colors = books
				mm.instance_count = at.size()
				for i in at.size():
					mm.set_instance_transform(i, at[i] * part[1])
					if books:
						mm.set_instance_color(i, EINBAND[absi(hash(at[i].origin.snappedf(0.01))) % EINBAND.size()])
				var g := MultiMeshInstance3D.new()
				g.multimesh = mm
				g.lod_bias = 0.25
				if not "|fern|" in key:
					g.visibility_range_end = clampf(float(part[2]) * 50.0, 14.0, 32.0) + 4.0
				g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if float(part[2]) < 0.45 or "|zelle|" in key else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
				parent.add_child(g)
	_batch.clear()


# --- Umgebung ---------------------------------------------------------------------------------------
func _far() -> void:
	var src := (load(HOUSE_DIR + "fern.glb") as PackedScene).instantiate() as Node3D
	s._dress(src, false)
	_light_trim(src)
	var width := {}
	for f in flats:
		width[f.name] = f.w
	for r: Array in FAR:
		var x: float = r[0]
		for n: String in r[2]:
			var h := src.find_child("fern_" + n, true, false).duplicate() as Node3D
			var w: float = width[n]
			if r[3]:
				x -= w
			h.transform = Transform3D(Basis.IDENTITY, s.v(x, 0, 0)) if r[1] else Transform3D(Basis(Vector3.UP, PI), s.v(x + w, -19, 0))
			(s if r[1] else s.street_side).add_child(h)
			if not r[3]:
				x += w
	# Querbebauung an beiden Straßenenden
	for e: Array in [[111.0, -PI / 2.0, ["hotel", "buch", "apotheke"]], [-97.5, PI / 2.0, ["wein", "schreiner", "friseur"]]]:
		var along := -7.0
		for n: String in e[2]:
			var h := src.find_child("fern_" + n, true, false).duplicate() as Node3D
			h.transform = Transform3D(Basis(Vector3.UP, e[1]), Vector3(e[0], 0, along if e[1] < 0 else along + width[n]))
			s.add_child(h)
			along += width[n]
	src.free()
	_skyline()


## Schmuck ferner Fassaden: kein Schatten, gröbere Detailstufen.
func _light_trim(root: Node3D) -> void:
	for m: MeshInstance3D in root.find_children("*_zier*", "MeshInstance3D", true, false):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.lod_bias = 0.5


## Wolkenkratzer des Zentrums am Ende der Straße (nur die Außenhaut).
func _skyline() -> void:
	var src := (load(HOUSE_DIR + "hochhaus.glb") as PackedScene).instantiate() as Node3D
	s._dress(src, false)
	for t: Array in [["glas", -430.0, 40.0, 0.4], ["deco", -330.0, -110.0, 0.9], ["kontor", -250.0, 62.0, -0.3], ["wohnturm", 330.0, 70.0, 0.5], ["deco", 520.0, -30.0, 0.2], ["kontor", 390.0, -95.0, 0.7]]:
		var h := src.find_child(t[0], true, false).duplicate() as Node3D
		h.transform = Transform3D(Basis(Vector3.UP, t[3]), Vector3(t[1], 0, t[2]))
		s.add_child(h)
	src.free()


## Rückwärtige Häuser um den Hof schließen den Block.
func _block() -> void:
	var n := (load(HOUSE_DIR + "nachbarn.glb") as PackedScene).instantiate() as Node3D
	s._dress(n, false)
	_light_trim(n)
	for q: Node3D in n.get_children():
		if not q.name.begins_with("nachbar_"):
			continue
		for over in ([0.0, 27.6] if q.name.begins_with("nachbar_ll") else [0.0]):
			var f := q.duplicate() as Node3D
			f.transform = Transform3D(Basis(Vector3.UP, PI), s.v(13.8 - over, 48.0, 0)) * q.transform
			s.yard_side.add_child(f)
		if q.name.begins_with("nachbar_l"):
			for side in [1.0, -1.0]:
				var f := q.duplicate() as Node3D
				var o := 12.6 if q.name.begins_with("nachbar_ll") else 27.3
				f.transform = Transform3D(Basis(Vector3.UP, side * PI / 2.0), s.v(53.6, o, 0) if side > 0 else s.v(-39.6, o + (14.6 if o < 20 else 13.0), 0))
				s.yard_side.add_child(f)
	n.free()
