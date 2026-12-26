class_name StadtZentrum
extends StadtOrt
## Stadtzentrum: zwei Wolkenkratzer und zwei Hochhäuser an einem Platz. In jedem Turm sind Halle und ein oberes Geschoss
## begehbar und mit dem Aufzug verbunden. Ringsum Häuserblöcke, damit der Blick von oben eine Stadt zeigt.

const TOWERS := {"deco": [-30.0, 0.0, 0.0], "glas": [30.0, 0.0, 0.0], "kontor": [-26.0, -46.0, PI], "wohnturm": [28.0, -46.0, PI]}


var zeit: StadtTageszeit
var platz: StadtPlatz
var rand: StadtRand
var viertel: StadtViertel ## Straßen, Gehwege, Plätze und Ausstattung der Innenstadt
var ski: Skigebiet ## Berge mit Schneegebiet, fehlt ohne die Erweiterung Terrain3D
var wachen: GDScript = load("res://src/wachen_stadt.gd") if ResourceLoader.exists("res://src/wachen_stadt.gd") else null ## Einsatzgebäude aus prototypes/stadt-blaulicht


func _ready() -> void:
	baumart = "ahorn"
	base()
	var src := load_houses("hochhaus")
	add_child(src)
	_dress(src, false)
	_far_towers(src)
	for n: String in TOWERS:
		var t: Array = TOWERS[n]
		furnish(data[n], src.find_child(n, true, false), Transform3D(Basis(Vector3.UP, t[2]), v(t[0], t[1], 0)))
	_ground_plan()
	_blocks()
	start(0.5, -33.6, 0.05)
	zeit = StadtTageszeit.new(self)
	add_child(zeit)
	platz = StadtPlatz.new(self, zeit)
	viertel.stelle(zeit)
	viertel.plaetze.stelle(platz)
	if StadtViertel.bereich.z <= 0.0:
		StadtKueste.new(self, platz)
	if wachen and StadtViertel.bereich.z <= 0.0 and not "wachen" in StadtPlatz.ohne:
		wachen.new(self)
	if platz.verkehr:
		platz.verkehr.ampeln(viertel.kreuzungen.values().map(func(k: Array) -> Array: return [Vector2(k[0].x, -k[0].y), k[1], k[2], k[3]]))
	add_child(StadtLeben.new(viertel, platz.leute, zeit, platz.verkehr))
	add_child(StadtNah.new())
	if not "gruen" in StadtPlatz.ohne and StadtViertel.bereich.z <= 0.0:
		add_child(StadtWiesenring.new(rand))
	row._flush()
	zeit.stelle(zeit.stunde)
	player.eye.far = 4500.0
	ski = StadtBerge.an(self, player) if not "berge" in StadtPlatz.ohne else null
	if ski:
		ski.gelaende.material.set_shader_param("stadt_ton", Vector3(0.66, 0.90, 0.48)) # Wiese am Bergfuß im Grün der Stadtwiese
	var e: Environment = env.environment
	e.fog_density = 0.00025 if ski else 0.0006 # weiter Blick von oben, mit Bergen bis zum Kamm
	e.sdfgi_enabled = false # rechnet Türme und Platz als massive Blöcke und macht Schatten schwarz; das Himmelslicht genügt


## Im Zentrum stehen über tausend Pflanzen: sparsamere Stufen als in der Altbaustraße.
func pflanze(art: String, x: float, y: float, z: float, deg: float, size := 1.0) -> Node3D:
	var n := super(art, x, y, z, deg, size)
	if StadtPflanzen.netze(art)[0].get_aabb().size.y > 5.0:
		return StadtPflanzen.sparsam(n, art, 16.0, 48.0)
	return StadtPflanzen.sparsam(n, art, 6.0, 20.0, 260.0)


func _dress(root: Node3D, playable: bool) -> void:
	super(root, playable)
	for m: MeshInstance3D in root.find_children("*_schale_*", "MeshInstance3D", true, false):
		m.visibility_range_end = 0.0


## Türme in der übrigen Stadt: [Vorlage, x, y, Drehung]. Sie stehen auf ganzen Baufeldern des Rasters.
const FAR_TOWERS := [["glas", 505, 129, 0.0], ["deco", 265, 189, 0.0], ["kontor", 105, 129, 0.0], ["kontor", -105, -173, PI], ["wohnturm", 185, -173, PI], ["wohnturm", -105, 249, 0.0],
	["glas", 345, -53, 0.0], ["deco", -32, -293, 0.0], ["kontor", 345, 69, 0.0], ["wohnturm", 185, 309, 0.0], ["wohnturm", 265, -233, PI], ["glas", -105, 429, 0.0], ["wohnturm", 425, 249, 0.0]]


func _far_towers(src: Node3D) -> void:
	for t: Array in FAR_TOWERS:
		if StadtViertel.im_bild(Vector2(t[1], t[2])):
			copy_house(src.find_child(t[0], true, false), Transform3D(Basis(Vector3.UP, t[3]), v(t[1] + StadtViertel.verschub(t[1]), t[2] + (18.0 if t[3] else -18.0), 0)), {}, ["_schale", "_wand", "_zier", "_fluegel"])


func _ground_plan() -> void:
	# Platz, Gehwege und Allee baut src/platz.gd
	# Die Fahrbahn liegt unter den dichten Feldern (_blocks), am Rand baut src/stadtrand.gd die Straßen, das Land src/kueste.gd
	box(-188, StadtKueste.SUED, -1.0, -141, StadtKueste.NORD, -0.19, "asphalt")
	var s := BoxShape3D.new()
	s.size = Vector3(2400, 2.0, 6800)
	_static(s, v(1059, 0, -1.15))


## Straßenraster rund um das Zentrum. Nahe Baufelder zeigen die Fassaden der Altbaustraße, weiter weg stehen
## die Fernmodelle derselben Häuser (src/fernhaus.gd), ab 420 m ohne Gauben und Schornsteine; einzelne Felder sind Parks.
func _blocks() -> void:
	var src := (load("res://assets/haus/fern.glb") as PackedScene).instantiate() as Node3D
	_dress(src, false)
	var info := {}
	for d: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://assets/haus/strasse.json")):
		info[d.name] = d
	var names := info.keys()
	var real := {}
	var fake := {}
	for n: String in names:
		real[n] = []
	var plates := [[], [], [], []] # Gehwegplatten, Parks, Hofgärten, Fahrbahn unter dem Feld
	rand = StadtRand.new(self)
	viertel = StadtViertel.new(self)
	var used := {}
	var reklame := 0
	for t: Array in FAR_TOWERS:
		used[Vector2i(t[1], t[2])] = true
	var xs: Array[float] = [-32.5, 32.5]
	for i in 18:
		xs.append(105 + i * 80)
		if i == 0:
			xs.append(-105)
	for x0: float in xs:
		for j in range(-24, 25):
			var y0 := 9 + j * 60 if j >= 0 else -53 + (j + 1) * 60
			if absf(x0) < 60 and (y0 == 9 or y0 == -53):
				continue
			var c := Vector2(x0, y0 + 0.0)
			var typ := StadtRand.art(c)
			if typ == StadtRand.DICHT or (typ == StadtRand.FREI and c.distance_to(StadtRand.MITTE) < 620.0):
				pass
			else:
				rand.merke(c, typ)
				continue
			if not StadtViertel.im_bild(c):
				continue
			var feld := Vector2i(int(x0), y0)
			if not feld in [Vector2i(185, 9), Vector2i(185, 69)]: # im Stadtpark liegt der Teich tiefer als die Fahrbahn
				plates[3].append(Transform3D(Basis.IDENTITY, v(c.x, c.y, 0)))
			var art := StadtViertel.HAEUSER
			if (wachen and wachen.belegt(c)) or typ == StadtRand.FREI or feld in StadtKueste.BAHNHOF: # Grundstück mit eigenem Belag
				art = StadtViertel.FREMD
			elif used.has(feld):
				art = StadtViertel.TURM
			elif feld in [Vector2i(185, 9), Vector2i(185, 69)]:
				art = StadtViertel.STADTPARK
			elif feld == Vector2i(-32, -113):
				art = StadtViertel.MARKT
			elif posmod(roundi(x0 / 80.0) * 3 + roundi(y0 / 60.0) * 5, 13) == 4 and c.length() > 150.0:
				art = StadtViertel.PARK
			viertel.feld(c + Vector2(StadtViertel.verschub(x0), 0.0), art)
			c.x += StadtViertel.verschub(x0)
			if art == StadtViertel.FREMD and not (wachen and wachen.belegt(c)):
				plates[0].append(Transform3D(Basis.IDENTITY, v(c.x, c.y, 0)))
				plates[1].append(Transform3D(Basis.IDENTITY, v(c.x, c.y, 0)))
				for i in 12:
					_fernbaum(2 if i % 3 else 0, c.x + rng.randf_range(-31, 31), c.y + rng.randf_range(-20, 20), fake)
			if art != StadtViertel.HAEUSER:
				continue
			var hb: float = viertel.bloecke[Vector2i(c)].hb - 3.0
			var near := c.distance_to(Vector2(0, -20)) < 130.0 or (x0 == -105 and y0 > -120 and y0 < 130)
			plates[2].append(Transform3D(Basis.from_scale(Vector3(hb / 34.0, 1, 1)), v(c.x, c.y, 0)))
			if near:
				_yards(c, hb)
			else:
				_fernblock(c, fake, hb)
				continue
			for side: float in [1.0, -1.0]:
				var x := -hb
				while x < hb - 6.0:
					var n: String = names[rng.randi() % names.size()]
					var w: float = info[n].W
					if x + w > hb + 1.0:
						break
					var f := Transform3D(Basis.IDENTITY, v(c.x + x, c.y - 22, 0)) if side > 0 else Transform3D(Basis(Vector3.UP, PI), v(c.x + x + w, c.y + 22, 0))
					real[n].append(f)
					if info[n].top > 9.0 and (x < -hb + 0.1 or x + w > hb - 7.0) and rng.randf() < 0.55: # Giebel zur Querstraße
						var links := x < -hb + 0.1
						reklame = reklame % 3 + 1
						_reklame(reklame, c.x + (x if links else x + w), c.y - side * 16.0, info[n].top * 0.62, minf(8.4, info[n].top * 0.55), Vector3.LEFT if links else Vector3.RIGHT)
					x += w
	StadtKueste.zeile(self, info, func(n: String, f: Transform3D) -> void: real[n].append(f), func(q: Array, f: Transform3D) -> void:
		var key := "%s|%d|1|kueste%d" % [q[0], q[1], signi(int(f.origin.z))]
		if not fake.has(key):
			fake[key] = []
		fake[key].append(f), rng)
	rand.stiche()
	rand.baue(fake)
	viertel.plane(fake)
	for n: String in names:
		if not real[n].is_empty():
			add_child(StadtFernhaus.rueckwand(n, real[n], rng))
		for m: MeshInstance3D in src.find_child("fern_" + n, true, false).get_children():
			for f: Transform3D in real[n]: # einzeln, damit jede Fassade ihre eigene Detailstufe hat
				var g := MeshInstance3D.new()
				g.mesh = m.mesh
				g.transform = f * m.transform
				g.lod_bias = 0.35
				g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if m.name.ends_with("_zier") else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
				add_child(g)
	for key: String in fake:
		var k := key.split("|")
		if k[0] == "baum":
			add_child(StadtFernbaum.stapel(int(k[1]), fake[key], rng))
			continue
		add_child(StadtFernhaus.stapel(k[0], int(k[1]), k[2] == "1", fake[key], rng, k[2] == "1"))
	src.free()
	var into_was := into
	into = Node3D.new()
	box(-36, -25, -0.4, 36, 25, -0.06, "gehweg", false)
	box(-34, -23, -0.3, 34, 23, 0.02, "rasen", false)
	box(-32, -7, -0.3, 32, 7, -0.02, "rasen", false)
	box(-41, -35, -1.0, 41, 35, -0.19, "asphalt", false)
	for i in 4:
		var m := into.get_child(i) as MeshInstance3D
		m.mesh.surface_set_material(0, m.material_override)
		_instances(m.mesh, plates[i], Transform3D.IDENTITY, 1.0, false)
	into.free()
	into = into_was


## Geschlossener Häuserblock aus Fernmodellen: zwei Zeilen und meist Häuser an den Querstraßen. Je Sektor ein Stapel, damit
## nur Sichtbares gezeichnet wird. fake: "Haus|Geschossstufe|fein|Sektor" -> Orte.
func _fernblock(c: Vector2, fake: Dictionary, hb := 34.0) -> void:
	var fern := c.distance_to(Vector2(0, -20))
	var fein := fern < 420.0
	var sektor := "%d,%d" % [floori(c.x / 280.0 + 0.5), floori(c.y / 280.0 + 0.5)] if fein else "%d,%d" % [floori(c.x / 800.0), floori(c.y / 800.0)]
	var setze := func(q: Array, f: Transform3D) -> void:
		var key := "%s|%d|%d|%s" % [q[0], q[1], int(fein), sektor]
		if not fake.has(key):
			fake[key] = []
		fake[key].append(f)
	for i in rng.randi_range(3, 7): # Hofbäume
		_fernbaum(_baumart(c.x), c.x + rng.randf_range(-20, 20), c.y + rng.randf_range(-7, 7), fake)
	for side: float in [1.0, -1.0]:
		var x := -hb + rng.randf_range(0.0, 1.5)
		var last := ""
		while true:
			var q := StadtFernhaus.wahl(rng, last)
			var w: float = StadtFernhaus.HAUS[q[0]].W
			if x + w > hb + 1.0:
				if hb + 1.0 - x < 6.5:
					break
				q = ["blumen" if hb + 1.0 - x < 7.0 else "uhren", 1]
				w = StadtFernhaus.HAUS[q[0]].W
			last = q[0]
			setze.call(q, Transform3D(Basis.IDENTITY, v(c.x + x, c.y - 22, 0)) if side > 0 else Transform3D(Basis(Vector3.UP, PI), v(c.x + x + w, c.y + 22, 0)))
			x += w
		if rng.randf() < 0.65: # Querstraße: 20 m zwischen den Zeilen
			var paar: Array = [["gemuese", "spielzeug"], ["brasserie", "uhren"], ["wein", "buch"], ["schreiner", "wein"], ["gegen_1"], ["gegen_3"], ["apotheke", "gemuese"], ["buch", "schreiner"]][rng.randi() % 8]
			var y := 0.0
			for n: String in paar:
				y -= StadtFernhaus.HAUS[n].W / 2.0
			for n: String in paar:
				var w: float = StadtFernhaus.HAUS[n].W
				setze.call([n, rng.randi_range(0, 1)], Transform3D(Basis(Vector3.UP, side * PI / 2.0), v(c.x + side * hb, c.y + side * y, 0)))
				y += w


## Bäume nach Lage: an der Küste Palmen, in der Stadt Linde und Ahorn, vor den Hügeln Pinien und Nadelbäume.
func _baumart(x: float) -> int:
	if rng.randf() < 0.85 * smoothstep(230.0, -110.0, x):
		return 3 + rng.randi() % 2
	if rng.randf() < 0.65 * smoothstep(600.0, 1350.0, x):
		return 5 + rng.randi() % 3
	return rng.randi() % 2


func _fernbaum(art: int, x: float, y: float, fake: Dictionary, groesse := 0.0) -> void:
	var key := "baum|%d|%d,%d" % [art, floori(x / 800.0), floori(y / 800.0)]
	if not fake.has(key):
		fake[key] = []
	fake[key].append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * (groesse if groesse > 0.0 else rng.randf_range(0.7, 1.15))), v(x, y, 0)))


## Die Hallen der Türme sind bis zu neun Meter hoch: Ihre Kronleuchter hängen über der Grenze für Zimmer und blieben sonst dunkel.
func cull_lamps() -> void:
	super()
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	for l in lamps:
		var d := l.position - cam.global_position
		if d.y > 2.0 and d.y < 9.0 and d.length() < 26.0:
			l.visible = true


## Von oben gesehen reichen die Sonnenschatten bis in die Stadt, auf der Straße bleiben sie nah und fein.
func _process(dt: float) -> void:
	super(dt)
	var cam := get_viewport().get_camera_3d()
	if cam and sun:
		var weit := clampf(90.0 + (cam.global_position.y - 12.0) * 6.0, 90.0, 900.0)
		if absf(weit - sun.directional_shadow_max_distance) > 8.0:
			sun.directional_shadow_max_distance = weit


## Höfe im Blockinneren: Mauern zwischen den Grundstücken, Pflaster, Schuppen, Bäume. Streifen y -10..10 zwischen den Hauszeilen.
func _yards(c: Vector2, hb: float) -> void:
	var e := hb - 0.4
	var hof := (load("res://assets/haus/hof.glb") as PackedScene).instantiate() as Node3D
	_dress(hof, false)
	box(c.x - e, c.y - 0.12, -0.2, c.x + e, c.y + 0.12, 2.0, "hofmauer", false)
	box(c.x - e, c.y - 0.17, 2.0, c.x + e, c.y + 0.17, 2.08, "granit", false)
	var x := -e
	while x < e - 0.6:
		var w := rng.randf_range(9.0, 14.0)
		if x + w > e - 5.6:
			w = e - x
		for s: float in [1.0, -1.0]:
			box(c.x + x - 0.12, minf(c.y, c.y + s * 10.0), -0.2, c.x + x + 0.12, maxf(c.y, c.y + s * 10.0), 2.0, "hofmauer", false)
			box(c.x + x + 0.12, minf(c.y + s * 6.4, c.y + s * 10.0), -0.2, c.x + x + w - 0.12, maxf(c.y + s * 6.4, c.y + s * 10.0), 0.035, "pflaster", false)
			box(c.x + x + 0.5, minf(c.y + s * 0.15, c.y + s * 1.0), -0.2, c.x + x + w - 0.5, maxf(c.y + s * 0.15, c.y + s * 1.0), 0.05, "erde", false)
			pflanze(["linde_strasse_a", "ahorn_strasse_a", "linde_strasse_b"][rng.randi() % 3], c.x + x + w * rng.randf_range(0.52, 0.8), c.y + s * 3.8, 0.0, rng.randf() * 360, rng.randf_range(0.7, 1.0))
			for i in int(w / 1.3):
				pflanze("lorbeer" if i % 3 else "buchskugel", c.x + x + 0.9 + i * 1.25, c.y + s * 0.6, 0.03, rng.randf() * 360, rng.randf_range(0.55, 0.95))
			if rng.randf() < 0.6: # Schuppen in der Ecke; steht in hof.glb bei x 0,55..3,55 und y 23,7..26,65
				for n: String in ["schuppen", "schuppenfenster", "schuppentuer_l", "schuppentuer_r"]:
					var m := hof.find_child(n, true, false) as MeshInstance3D
					if m:
						var g := MeshInstance3D.new()
						g.mesh = m.mesh
						var f := Transform3D(Basis.IDENTITY, v(c.x + x + 0.2, c.y - 28.3, 0)) if s < 0 else Transform3D(Basis(Vector3.UP, PI), v(c.x + x + 4.4, c.y + 28.3, 0))
						g.transform = f * m.transform
						add_child(g)
		x += w
	hof.free()


func _instances(mesh: Mesh, at: Array, local: Transform3D, lod: float, shadow: bool) -> void:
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
	add_child(g)
