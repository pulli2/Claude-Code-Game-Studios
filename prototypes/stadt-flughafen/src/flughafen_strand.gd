class_name StadtFlughafenStrand
extends StadtFlughafen
## Zweiter Flughafen der Stadt, nah am Meer: flaches Terminal unter sieben Holztonnen, Palmenhof, Strandbar, 1,6 km Bahn.
## Technik und Bedienung kommen vom Flughafen am Berg; hier stehen Lageplan, Umgebung, Pflanzen und Menschen.

const UFER := 640.0 ## mittlere Lage der Wasserlinie (Haus-y), wenn der Flughafen allein läuft
const PARKPLAETZE: Array[Rect2] = [Rect2(-95, -60, 65, 36), Rect2(30, -60, 65, 36)]

var leute: Node3D ## StadtPassanten, wenn die Figuren im Projekt liegen
var _faehrt_los := false


func _plan() -> void:
	bau_dateien = ["terminal_strand", "vorfeld_strand"]
	bahn_0 = -900.0
	bahn_l = 1600.0
	bahn_name = "27"
	quer = [-860.0, -60.0, 660.0]
	zubringer = [84.0, -84.0]
	beton = [Rect2(-100, 44, 240, 106)]
	turm = Vector2(64.0, 18.0)
	turm_h = 24.0
	umriss = Rect2(-42, 0, 84, 34)
	# Gate 1 bis 3, dahinter zwei freie Stände für Gäste vom anderen Flughafen
	staende = [["mittel", -34.0, 62.0, 180.0], ["regio", 0.0, 60.0, 180.0], ["klein", 24.0, 62.0, 180.0], ["klein", 92.0, 66.0, 180.0], ["mittel", 62.0, 62.0, 180.0], ["regio", -74.0, 60.0, 180.0]]
	eigene = 4
	hangar_stand = -1
	fahrzeuge = [["schlepper", -22.0, 71.0, 160.0], ["tankwagen", -50.5, 84.0, 0.0], ["foerderband", 13.5, 74.0, 90.0], ["gepaeckschlepper", 25.4, 50.9, 90.0], ["feuerwehr", 112.4, 69.0, 0.0]]
	koffer = [[-33.6, 8.2, 0], [-29.2, 7.9, 1], [-25.4, 8.3, 2], [-9.6, 4.4, 3], [9.4, 4.2, 4], [15.8, 5.6, 0], [18.9, 0.9, 5]]
	fluege = [
		{"zeit": "14:10", "flug": "CR 118", "ziel": "Flughafen Berg", "gate": 1, "schalter": "1-4", "linie": "Corail", "typ": "C-200   38 m   2 Triebwerke"},
		{"zeit": "14:25", "flug": "AZ 52", "ziel": "Ajaccio", "gate": 2, "schalter": "5-6", "linie": "Alizé", "typ": "R-50   27 m   2 Propeller"},
		{"zeit": "14:40", "flug": "BG 3", "ziel": "Küstenrundflug", "gate": 3, "schalter": "7-8", "linie": "Bourgogne", "typ": "B-9   14 m   1 Propeller"},
		{"zeit": "14:50", "flug": "CR 120", "ziel": "Flughafen Berg", "gate": 0, "schalter": "1-4", "linie": "Corail", "typ": ""},
		{"zeit": "15:35", "flug": "AZ 60", "ziel": "Palma", "gate": 0, "schalter": "5-6", "linie": "Alizé", "typ": ""},
		{"zeit": "16:20", "flug": "CR 330", "ziel": "Catania", "gate": 0, "schalter": "1-4", "linie": "Corail", "typ": ""},
	]
	frisch = 0.8
	raumlicht = Color(1.0, 0.955, 0.88)
	horizont = Transform3D(Basis(Vector3.UP, PI / 2.0), Vector3(900.0, 0.0, 0.0))


func titel() -> String:
	return FlugOrt.stadt() + " Beach Airport"


func _ready() -> void:
	super()
	_gruen()
	_brunnen()
	_menschen()


func schalter_text(i: int) -> Array:
	var k := 0 if i < 4 else (1 if i < 6 else 2)
	return [["CORAIL", "ALIZÉ", "BOURGOGNE"][k], ["C-200  Gate 1", "R-50  Gate 2", "B-9  Gate 3"][k], [Color(0.66, 0.13, 0.07), Color(0.01, 0.27, 0.26), Color(0.26, 0.02, 0.07)][k], Color(1.0, 0.84, 0.52)]


func band_text(_b: int) -> String:
	return "Corail CR 117   Flughafen Berg"


func karte(i: int) -> Array:
	return [["Frisch gemixt", [["Mango Limette", "5,20"], ["Kiwi Minze", "5,20"], ["Kokos Ananas", "5,80"], ["Orange gepresst", "4,40"], ["Granatapfel Soda", "4,90"]]],
		["Aus der Küche", [["Fisch-Taco", "7,90"], ["Acai-Schale", "8,40"], ["Croissant", "2,10"], ["Möhrenkuchen", "4,90"], ["Erdbeertorte", "5,20"]]],
		["Kaffee und Eis", [["Espresso", "2,20"], ["Eiskaffee", "4,60"], ["Cappuccino", "3,90"], ["Zitronensorbet", "3,80"], ["Kokoseis", "3,80"]]]][i]


# --- Gelände --------------------------------------------------------------------------------------------------
func _wege() -> Array[Rect2]:
	return [Rect2(-90, -12.2, 180, 12.2), Rect2(-42.4, -9, 84.8, 54), Rect2(-98, -22, 196, 10), PARKPLAETZE[0], PARKPLAETZE[1], Rect2(-7, -46, 14, 25), Rect2(-42.4, 20, 84.8, 28), Rect2(56, 10, 16, 36), Rect2(88, -7.4, 13, 6), Rect2(100, -10.5, 9, 7)]


func _ufer(x: float) -> float:
	return UFER + 14.0 * sin(x * 0.006 + 0.8) + 5.0 * sin(x * 0.021) + 1.6 * sin(x * 0.09)


## Allein: Land bis zum Strand, dahinter das Meer. In der Welt nur das Gelände des Flughafens.
func _wiese() -> void:
	if eingebettet:
		frisch = 1.0
		_flugfeld()
		return
	var land := UFER - 62.0
	_solid_box(-25000, -12.0, 25000, land, 0.0, 20.0)
	_solid_box(-25000, -25000, 25000, -12.0, -0.15, 20.0)
	_plate(-25000, -12.0, 25000, land, -0.05, "feld")
	_plate(-25000, -25000, 25000, -12.0, -0.21, "feld")
	var ufer := func(x: float) -> float: return -_ufer(x)
	var r := FastNoiseLite.new()
	r.seed = 9
	r.frequency = 0.05
	var hoehe := func(x: float, z: float) -> float:
		var d: float = z - float(ufer.call(x))
		var y := StadtGelaende.PEGEL + (d * 0.085 if d < 0.0 else 1.35 * (1.0 - exp(-d * 0.045)))
		y += maxf(0.0, r.get_noise_2d(x, z) + 0.2) * 2.6 * smoothstep(14.0, 26.0, d) * (1.0 - smoothstep(48.0, 60.0, d)) # Dünen
		return maxf(lerpf(y, -0.10, smoothstep(52.0, 62.0, d + 10.0 * r.get_noise_2d(x * 2.0, 3.0))), -6.0)
	add_child(StadtGelaende.strand(Rect2(-1500, -UFER - 60.0, 3000, 135), 3.0, hoehe, ufer))
	if _neue_pflanzen():
		var q := RandomNumberGenerator.new()
		q.seed = 31
		var fern := {}
		for i in 60: # Palmen auf den Dünen
			var x := q.randf_range(-1200.0, 1000.0)
			var z := float(ufer.call(x)) + q.randf_range(24.0, 44.0)
			_merk(fern, ["kokospalme_a", "kokospalme_b", "kokospalme_c"][i % 3], Vector3(x, float(hoehe.call(x, z)) - 0.05, z), q.randf() * TAU, q.randf_range(0.85, 1.15))
		_stapel(fern, "LOD1")


## In der Welt: gemähtes Flugfeld mit flacher Böschung am Rand; davor liegt das Gelände der Stadt.
func _flugfeld() -> void:
	var r := StadtFlughafenWelt.FELD
	_solid_box(r.position.x, r.position.y, r.end.x, r.end.y, 0.0, 20.0)
	_solid_box(StadtFlughafenWelt.VORN.position.x, StadtFlughafenWelt.VORN.position.y, StadtFlughafenWelt.VORN.end.x, StadtFlughafenWelt.VORN.end.y, -0.15, 20.0)
	_plate(r.position.x, r.position.y, r.end.x, r.end.y, -0.05, "feld")
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ecken := [r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]
	var a := r.grow(4.0)
	var aussen := [a.position, Vector2(a.end.x, a.position.y), a.end, Vector2(a.position.x, a.end.y)]
	for i in 4:
		var k := (i + 1) % 4
		var q := [v(ecken[i].x, ecken[i].y, -0.05), v(ecken[k].x, ecken[k].y, -0.05), v(aussen[k].x, aussen[k].y, -0.40), v(aussen[i].x, aussen[i].y, -0.40)]
		for j: int in [0, 1, 2, 0, 2, 3]:
			st.set_normal(Vector3.UP)
			st.add_vertex(q[j])
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	m.material_override = _belag("feld")
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)


func _merk(fern: Dictionary, art: String, ort: Vector3, dreh: float, mass: float) -> void:
	if not fern.has(art):
		fern[art] = []
	fern[art].append(Transform3D(Basis(Vector3.UP, dreh).scaled(Vector3.ONE * mass), ort))


## Pflanzen abseits der Wege als ein Stapel je Art und Abschnitt von 300 m, damit sie kaum Zeichenaufrufe kosten.
func _stapel(fern: Dictionary, stufe: String) -> void:
	for art: String in fern:
		var n := _pflanze(art)
		var mesh := (n.get_node(stufe) as MeshInstance3D).mesh
		var schatten := (n.get_node("LOD2") as MeshInstance3D).mesh
		n.free()
		var felder := {}
		for t: Transform3D in fern[art]:
			var k := floori(t.origin.x / 300.0)
			if not felder.has(k):
				felder[k] = []
			felder[k].append(t)
		for k: int in felder:
			for e: Array in [[mesh, GeometryInstance3D.SHADOW_CASTING_SETTING_OFF], [schatten, GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY]]:
				var mm := MultiMesh.new()
				mm.transform_format = MultiMesh.TRANSFORM_3D
				mm.mesh = e[0]
				mm.instance_count = felder[k].size()
				for i in mm.instance_count:
					mm.set_instance_transform(i, felder[k][i])
				var g := MultiMeshInstance3D.new()
				g.name = "LODstapel"
				g.multimesh = mm
				g.cast_shadow = e[1]
				add_child(g)


## Fläche in Hauskoordinaten, damit Muster über Stöße hinweg durchlaufen. rand: Eckpunkte (x, y), der Reihe nach.
func _belegt(rand_: PackedVector2Array, z: float, mat: String) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ix := Geometry2D.triangulate_polygon(rand_)
	for k in range(0, ix.size(), 3):
		var t := [rand_[ix[k]], rand_[ix[k + 1]], rand_[ix[k + 2]]]
		if (t[1] - t[0]).cross(t[2] - t[0]) > 0.0: # von oben sichtbar: im Uhrzeigersinn
			t = [t[0], t[2], t[1]]
		for q: Vector2 in t:
			st.set_normal(Vector3.UP)
			st.add_vertex(v(q.x, q.y, z))
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	m.material_override = _belag(mat)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)


func _platz(x0: float, y0: float, x1: float, y1: float, z: float, mat: String) -> void:
	_belegt(PackedVector2Array([Vector2(x0, y0), Vector2(x1, y0), Vector2(x1, y1), Vector2(x0, y1)]), z, mat)


func _vorplatz() -> void:
	# Promenade in Wellenpflaster vor dem Haus und an beiden Seiten
	for q: Array in [[-90.0, -12.0, 90.0, -9.0], [-90.0, -9.0, -42.2, 0.0], [42.2, -9.0, 90.0, 0.0], [42.2, 0.0, 74.0, 13.0]]:
		box(q[0], q[1], -0.4, q[2], q[3], -0.006, "gehweg", false)
		_platz(q[0], q[1], q[2], q[3], 0.001, "promenade")
	box(-90, -12.18, -0.5, 90, -12.0, 0.0, "granit", false)
	_plate(-98, -22, 98, -12.18, -0.156, "weg_asphalt")
	for sx: float in [-1.0, 1.0]: # Bordsteine an den Enden der Vorfahrt
		_bord(sx * 90.0, -12.09, sx * 98.0, -12.09)
		_bord(sx * 98.0, -22.0, sx * 98.0, -12.0)
		_bord(sx * 95.0, -22.0, sx * 98.0, -22.0)
	for i in 32:
		_mark(-95.0 + i * 6.0, -17.1, 3.0, 0.14)
	for x: float in [-24.0, 0.0, 24.0]:
		for i in 9:
			_mark(x - 1.8, -21.4 + i * 1.02, 3.6, 0.5, true)
	# Einfahrt vom Kreisel
	if eingebettet: # die Straße der Stadt reicht bis -24
		_plate(-7, -24.2, 7, -22, -0.158, "weg_asphalt")
	else:
		_plate(-7, -48, 7, -22, -0.156, "weg_asphalt")
		_mark(-0.07, -44.0, 0.14, 17.0)
		_kreisel()
	_parking()
	_bahnweg()


## Nur für den Flughafen allein: Kreisel und Küstenstraße. In der Welt liegen dort die Straßen der Stadt.
func _kreisel() -> void:
	var aussen := PackedVector2Array()
	for i in 72:
		aussen.append(Vector2(0, -70) + Vector2.from_angle(TAU * i / 72.0) * 26.0)
	_belegt(aussen, -0.158, "weg_asphalt")
	var insel := PackedVector2Array()
	for i in 48:
		insel.append(Vector2(0, -70) + Vector2.from_angle(TAU * i / 48.0) * 14.0)
	_belegt(insel, -0.02, "erde")
	_plate(-900, -78, -24, -66, -0.160, "weg_asphalt")
	_plate(24, -78, 900, -66, -0.160, "weg_asphalt")
	for i in 130:
		_mark(-860.0 + i * 6.4, -72.07, 3.0, 0.14)
		_mark(30.0 + i * 6.4, -72.07, 3.0, 0.14)
	if not _neue_pflanzen():
		return
	var fern := {}
	for i in 40: # Palmenallee an der Küstenstraße
		for sy: float in [-81.0, -63.0]:
			for sx: float in [-1.0, 1.0]:
				if i < 8 and sy > -70.0 and sx > 0.0 or i % 2 == 0 and sy > -70.0:
					continue
				_merk(fern, "kokospalme_a" if i % 3 else "kokospalme_b", v(sx * (34.0 + i * 16.0), sy, -0.24), i * 47.0 + sy, 0.92 + 0.05 * (i % 4))
	_stapel(fern, "LOD1")


## Promenade zur Bahnstation: 5 m breit, Palmen und Beete an beiden Seiten. Ziel ist der Weg der Station bei (150, -65).
func _bahnweg() -> void:
	var p := PackedVector2Array([Vector2(90, -4.5), Vector2(101, -6.0), Vector2(110, -13), Vector2(118, -30), Vector2(130, -48), Vector2(150, -65)])
	var links := PackedVector2Array()
	var rechts := PackedVector2Array()
	var c := Curve2D.new()
	for i in p.size():
		var t := (p[mini(i + 1, p.size() - 1)] - p[maxi(i - 1, 0)]).normalized() * 5.0
		c.add_point(p[i], -t, t)
	c.bake_interval = 0.5
	var lang := c.get_baked_length()
	for i in 41:
		var s := lang * i / 40.0
		var t := (c.sample_baked(minf(s + 0.4, lang)) - c.sample_baked(maxf(s - 0.4, 0.0))).normalized()
		var n := Vector2(-t.y, t.x) * 2.5
		links.append(c.sample_baked(s) + n)
		rechts.append(c.sample_baked(s) - n)
	for i in 40: # Kanten und Kollision: der Weg liegt auf Gehweghöhe über dem Gelände
		var a := (links[i] + rechts[i]) / 2.0
		var b := (links[i + 1] + rechts[i + 1]) / 2.0
		var d := b - a
		var k := CollisionShape3D.new()
		var q := BoxShape3D.new()
		q.size = Vector3(d.length() + 0.3, 0.6, 5.0)
		k.shape = q
		k.transform = Transform3D(Basis(Vector3.UP, d.angle()), v((a.x + b.x) / 2.0, (a.y + b.y) / 2.0, -0.3))
		_feet.add_child(k)
		for e: PackedVector2Array in [links, rechts]:
			var m := MeshInstance3D.new()
			var w := BoxMesh.new()
			w.size = Vector3(e[i].distance_to(e[i + 1]) + 0.02, 0.5, 0.14)
			m.mesh = w
			m.material_override = FlugMaterial.get_mat("granit")
			m.transform = Transform3D(Basis(Vector3.UP, (e[i + 1] - e[i]).angle()), v((e[i].x + e[i + 1].x) / 2.0, (e[i].y + e[i + 1].y) / 2.0, -0.245))
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(m)
		if i % 6 == 3:
			for q2: Array in [[links[i], 1.0], [rechts[i], -1.0]]:
				var o: Vector2 = (q2[0] as Vector2) + (links[i] - rechts[i]).normalized() * float(q2[1]) * 1.5
				_baum(o.x, o.y, i * 53.0, -0.21, 0.6, 0.95, i)
		if i % 6 == 0 and i > 0:
			var o := links[i] + (links[i] - rechts[i]).normalized() * 0.9
			put("street_lamp_02", o.x, o.y, -0.21, 0, {"scale": 1.35, "far": true, "solid": false})
	rechts.reverse()
	links.append_array(rechts)
	_belegt(links, 0.001, "promenade")


## Schmaler Bordstein zwischen zwei Punkten einer geraden Kante.
func _bord(x0: float, y0: float, x1: float, y1: float) -> void:
	box(minf(x0, x1) - 0.08, minf(y0, y1) - 0.08, -0.5, maxf(x0, x1) + 0.08, maxf(y0, y1) + 0.08, -0.05, "granit", false)


func _parking() -> void:
	var cars := ["skoda_octavia", "bmw_e30", "mercedes_sprinter"]
	var parked := {}
	for q in PARKPLAETZE:
		_plate(q.position.x, q.position.y, q.end.x, q.end.y, -0.156, "weg_asphalt")
		_bord(q.position.x, q.position.y, q.end.x, q.position.y)
		_bord(q.position.x, q.position.y, q.position.x, q.end.y)
		_bord(q.end.x, q.position.y, q.end.x, q.end.y)
		var ein := -34.5 if q.position.x < 0.0 else 35.5 # hinter der Schranke
		_plate(ein - 2.9, -24.1, ein + 2.9, -21.9, -0.156, "weg_asphalt")
		for k: Array in [[q.position.x, ein - 2.9], [ein + 2.9, q.end.x]]:
			box(k[0], -24.0, -0.5, k[1], -22.0, -0.03, "gehweg")
			_platz(k[0], -24.0, k[1], -22.0, -0.024, "promenade")
		var reihen := [-27.0, -39.6, -44.8, -57.2]
		var n := int((q.size.x - 3.0) / 2.9)
		for r in 4:
			var y: float = reihen[r]
			for i in n + 1:
				_mark(q.position.x + 1.5 + i * 2.9, y - 2.5, 0.1, 5.0)
			for i in n:
				var x := q.position.x + 2.95 + i * 2.9
				var w := rng.randf()
				if w > 0.66 or r == 0 and absf(x - ein) < 4.4:
					continue
				var art: String = cars[0 if w < 0.29 else (1 if w < 0.58 else 2)]
				var key := "%s|%d|%d|%d" % [art, r, i / 11, int(q.position.x)]
				if not parked.has(key):
					parked[key] = []
				parked[key].append(Transform3D(Basis(Vector3.UP, deg_to_rad((0.0 if r % 2 else 180.0) + rng.randf_range(-1.5, 1.5))), v(x + rng.randf_range(-0.12, 0.12), y + rng.randf_range(-0.15, 0.15), -0.15)))
		for i in 4: # Pflanzinseln zwischen den Reihen
			var x := q.position.x + 8.0 + i * 16.4
			box(x - 6.6, -42.85, -0.4, x + 6.6, -41.55, 0.02, "granit", false)
			box(x - 6.45, -42.7, -0.3, x + 6.45, -41.7, 0.05, "erde", false)
			_baum(x - 3.4, -42.2, x * 7.0, 0.03, 0.42, 0.72, i)
			put("street_lamp_02", x + 4.6, -42.2, 0.02, 0, {"scale": 1.4, "far": true, "solid": false})
			if _neue_pflanzen():
				for k in 7:
					_setz(["agave_blau", "strandhafer_a", "agave_bunt", "strandhafer_b"][(k + i) % 4], x - 5.8 + k * 1.85, -42.2 + 0.2 * sin(k * 2.0), 0.04, k * 77.0, 0.75 + 0.2 * sin(k * 1.7 + i))
	_abstellen(parked, cars)
	for q: Array in [["skoda_octavia", -53.0, -13.6, 90], ["skoda_octavia", -46.5, -13.6, 90], ["bmw_e30", -13.0, -13.6, 90], ["mercedes_sprinter", 12.0, -13.9, 90], ["bmw_e30", 33.0, -13.6, 90]]:
		put(q[0], q[1], q[2], -0.15, q[3], {"far": true})


## Eine Pflanze ohne Kollision.
func _setz(art: String, x: float, y: float, z: float, deg: float, mass: float) -> void:
	var n := _pflanze(art)
	n.position = v(x, y, z)
	n.rotation.y = deg_to_rad(deg)
	n.scale = Vector3.ONE * mass
	add_child(n)


## Statt Laubbäumen stehen hier Palmen.
func _baum(x: float, y: float, deg: float, z: float, alt: float, neu: float, k: int) -> void:
	if not _neue_pflanzen():
		super(x, y, deg, z, alt, neu, k)
		return
	_setz(["faecherpalme_a", "kokospalme_a", "faecherpalme_b", "kokospalme_c"][k % 4], x, y, z - 0.03, deg, neu)
	var s := CylinderShape3D.new()
	s.height = 3.0
	s.radius = 0.22 * neu
	_static(s, v(x, y, z + 1.4))


## Palmengarten zwischen den Parkplätzen und alle Pflanzen des Hauses.
func _gruen() -> void:
	if not _neue_pflanzen():
		return
	for q: Array in haus.data.pflanzen:
		_setz(q[0], q[1], q[2], q[3], q[4], q[5])
	var r := RandomNumberGenerator.new()
	r.seed = 12
	for sx: float in [-1.0, 1.0]:
		var x0 := 7.4 if sx > 0 else -28.6
		var x1 := 28.6 if sx > 0 else -7.4
		for q: Array in [[x0, -46.0, x1, -45.82], [x0, -22.2, x1, -22.02], [x0, -45.82, x0 + 0.18, -22.2], [x1 - 0.18, -45.82, x1, -22.2]]:
			box(q[0], q[1], -0.4, q[2], q[3], 0.06, "granit", false)
		_solid_box(x0, -46.0, x1, -22.0, 0.02, 1.0)
		box(minf(sx * 28.6, sx * 30.0), -46.0, -0.5, maxf(sx * 28.6, sx * 30.0), -22.0, -0.03, "gehweg")
		_platz(minf(sx * 28.6, sx * 30.0), -46.0, maxf(sx * 28.6, sx * 30.0), -22.0, -0.024, "promenade")
		add_child(StadtWiese.neu(Rect2(x0 + 0.3, 22.4, x1 - x0 - 0.6, 23.2), func(_x: float, _z: float) -> float: return 0.0, func(x: float, z: float) -> float: return 1.3 if z < 28.6 or z > 34.5 else 0.0, "rasen"))
		_platz(x0 + 0.18, -45.82, x1 - 0.18, -22.2, 0.0, "erde")
		for i in 5:
			for yy: float in [-25.0, -42.5]:
				_baum(sx * (9.8 + i * 4.3), yy + r.randf_range(-0.6, 0.6), i * 70.0 + yy, 0.0, 0.5, r.randf_range(0.9, 1.1), i % 2 * 2 + int(yy < -30.0))
		for i in 46: # Beet um den Schriftzug
			var x := sx * r.randf_range(8.6, 28.0)
			var y := -r.randf_range(31.2, 34.2) if i % 3 else -r.randf_range(28.4, 29.2)
			_setz(["agave_blau", "agave_bunt", "strandhafer_a", "zwergpalme", "strandhafer_b", "farn_a", "strandhafer_c"][r.randi() % 7], x, y, 0.0, r.randf() * 360.0, r.randf_range(0.55, 0.95))
	for q: Array in [[-84.0, -3.0], [-72.0, -5.4], [-60.0, -3.0], [58.0, -3.0], [70.0, -5.4], [82.0, -3.0]]: # Palmen auf der Promenade in runden Beeten
		var c := CylinderMesh.new()
		c.top_radius = 1.15
		c.bottom_radius = 1.2
		c.height = 0.46
		c.radial_segments = 40
		c.rings = 1
		var m := MeshInstance3D.new()
		m.mesh = c
		m.material_override = FlugMaterial.get_mat("strand_wand")
		m.position = v(q[0], q[1], 0.23)
		add_child(m)
		var s := CylinderShape3D.new()
		s.height = 0.46
		s.radius = 1.2
		_static(s, m.position)
		var e := MeshInstance3D.new()
		var d := CylinderMesh.new()
		d.top_radius = 1.02
		d.bottom_radius = 1.02
		d.height = 0.02
		e.mesh = d
		e.material_override = FlugMaterial.get_mat("erde")
		e.position = v(q[0], q[1], 0.462)
		add_child(e)
		_baum(q[0], q[1], q[0] * 13.0, 0.46, 0.5, 1.0, 1 if int(q[0]) % 4 else 3)
		for k in 6:
			_setz(["agave_bunt", "farn_a", "agave_blau"][k % 3], q[0] + 0.68 * cos(k * 1.05), q[1] + 0.68 * sin(k * 1.05), 0.46, k * 60.0, 0.5)
	for i in 9: # Insel im Kreisverkehr
		_baum(8.5 * cos(i * 0.7), -70.0 + 8.5 * sin(i * 0.7), i * 40.0, -0.02, 0.5, r.randf_range(0.9, 1.2), i % 4)
	for i in 60:
		var a := r.randf() * TAU
		var l := r.randf_range(2.0, 12.0)
		_setz(["agave_blau", "agave_bunt", "strandhafer_a", "zwergpalme"][i % 4], l * cos(a), -70.0 + l * sin(a), -0.03, i * 50.0, r.randf_range(0.7, 1.1))
	if eingebettet:
		_umgebung(r)


## In der Welt: Palmen und Büsche auf den Wiesen vor dem Flughafen und am Zaun entlang, als Stapel mit wenig Last.
func _umgebung(r: RandomNumberGenerator) -> void:
	var fern := {}
	var klein := {}
	var gruppen := [Vector2(-46, -84), Vector2(-74, -76), Vector2(-112, -60), Vector2(-108, -30), Vector2(112, -44), Vector2(-150, -44), Vector2(-190, -70), Vector2(-240, -36), Vector2(-300, -64), Vector2(-46, -116), Vector2(-90, -128), Vector2(-150, -110),
		Vector2(178, -40), Vector2(214, -26), Vector2(262, -46), Vector2(318, -30), Vector2(52, -112), Vector2(96, -126), Vector2(150, -108)]
	for q: Vector2 in gruppen:
		for i in r.randi_range(3, 6):
			var p := q + Vector2.from_angle(r.randf() * TAU) * r.randf_range(1.5, 9.0)
			_merk(fern, ["kokospalme_a", "kokospalme_b", "faecherpalme_a", "kokospalme_c"][r.randi() % 4], v(p.x, p.y, -0.26), r.randf() * TAU, r.randf_range(0.85, 1.2))
			var s := CylinderShape3D.new()
			s.height = 3.0
			s.radius = 0.22
			_static(s, v(p.x, p.y, 1.2))
		for i in 12:
			var p := q + Vector2.from_angle(r.randf() * TAU) * r.randf_range(0.5, 10.0)
			_merk(klein, ["zwergpalme", "strandhafer_a", "agave_blau", "strandhafer_b", "strandhafer_c"][r.randi() % 5], v(p.x, p.y, -0.24), r.randf() * TAU, r.randf_range(0.8, 1.35))
	_stapel(fern, "LOD1")
	_stapel(klein, "LOD1")


## Wasserstrahlen im Teich des Palmenhofs.
func _brunnen() -> void:
	for q: Array in haus.data.brunnen:
		var p := GPUParticles3D.new()
		var m := ParticleProcessMaterial.new()
		m.direction = Vector3.UP
		m.spread = 9.0
		m.initial_velocity_min = 3.0
		m.initial_velocity_max = 3.5
		m.gravity = Vector3(0, -9.8, 0)
		m.scale_min = 0.5
		m.scale_max = 1.2
		p.process_material = m
		p.amount = 260
		p.lifetime = 0.68
		p.preprocess = 1.0
		p.visibility_aabb = AABB(Vector3(-1, -0.2, -1), Vector3(2, 1.4, 2))
		var t := SphereMesh.new()
		t.radius = 0.014
		t.height = 0.045
		t.radial_segments = 6
		t.rings = 3
		t.material = StadtMaterials.water(1.0)
		p.draw_pass_1 = t
		p.position = v(q[0], q[1], q[2])
		p.visibility_range_end = 45.0
		add_child(p)
	FlugKlang.loop_at(haus.parts.get("fest_hof", haus), "wasser", 14.0, 0.8)


func _outside_city() -> void:
	_skyline()


## Schriftzüge: über dem Eingang und zweigeteilt auf der Mauer im Palmengarten.
func _names() -> void:
	var weiss := StandardMaterial3D.new()
	weiss.albedo_color = Color(0.82, 0.80, 0.75)
	weiss.roughness = 0.4
	weiss.emission_enabled = true
	weiss.emission = Color(1.0, 0.94, 0.82)
	weiss.emission_energy_multiplier = 0.15
	var d: Array = haus.data.dachname
	_letters(titel(), Vector3(d[0], d[1], d[2]), 0.0, 1.25, 15.0, 0.12, weiss)
	_letters(FlugOrt.stadt().to_upper(), Vector3(-18.5, -30.0, 0.65), 0.0, 1.45, 17.0, 0.22, weiss)
	_letters("BEACH AIRPORT", Vector3(18.5, -30.0, 0.65), 0.0, 1.45, 17.0, 0.22, FlugMaterial.get_mat("strand_koralle"))
	_letters("Willkommen in " + FlugOrt.stadt(), Vector3(29.0, 33.80, 3.01), 0.0, 0.62, 9.8, 0.03, FlugMaterial.get_mat("strand_tief"))


# --- Licht -----------------------------------------------------------------------------------------------------
func _mood() -> void:
	super()
	env.environment.adjustment_saturation = 1.14
	sun.light_color = Color(1.0, 0.92, 0.79)
	var up := deg_to_rad(38)
	sun.look_at_from_position(v(-0.80 * cos(up), -0.60 * cos(up), sin(up)) * 50.0, Vector3.ZERO)


func _probes() -> void:
	for x: float in [-42.0, -14.0, 14.0]: # Halle unter den Holztonnen
		_room(x, 0.1, 0.02, x + 28.0, 12.9, 8.9, 0.80, 2.2)
	_room(-41.9, 13.1, 0.02, -18.1, 33.9, 8.9, 0.76, 2.2)
	_room(-17.9, 13.1, 0.02, -6.1, 25.0, 8.9, 0.76, 2.2)
	_room(-18.1, 25.1, 0.02, 13.9, 33.9, 8.9, 0.78, 2.2)
	_room(14.1, 13.1, 0.02, 41.9, 33.9, 8.9, 0.76, 2.2)


func _player_setup() -> void:
	super()
	spieler.position = v(3.2, -11.0, 0.05)


# --- Flugzeuge ---------------------------------------------------------------------------------------------------
## Hier gibt es keine Brücken: solange das große Flugzeug am Stand auf Fluggäste wartet, steht die Treppe an der Tür.
func _stairs_to(p: Flugzeug, open: bool) -> void:
	var i := flotte.find(p)
	super(p, open or (not _faehrt_los and i >= 0 and at_stand(i) and not p.occupied))


func _vehicles() -> void:
	super()
	for p in flotte:
		if p.kind in ["gross", "mittel"]:
			_stairs_to(p, true)


func _ready_to_go(p: Flugzeug) -> void:
	_faehrt_los = true
	super(p)
	_faehrt_los = false


func angekommen(p: Flugzeug) -> void:
	super(p)
	if p.kind in ["gross", "mittel"]:
		_stairs_to(p, true)


# --- Menschen ------------------------------------------------------------------------------------------------------
## Reisende, Bargäste und Personal. Die Figuren gehören zum Paket der Stadt; ohne sie bleibt der Flughafen leer.
func _menschen() -> void:
	if not ResourceLoader.exists("res://src/passanten.gd") or not ResourceLoader.exists("res://assets/menschen/f_jeans.glb"):
		return
	leute = (load("res://src/passanten.gd") as GDScript).new()
	leute.name = "Leute"
	add_child(leute)
	# Figur, Bewegung, x, y, Höhe, Blick nach (dx, dy), Farbton
	for q: Array in [
		# Halle: Check-in, Automaten, Auskunft, Autovermietung
		["f_kostuem", "stehen", -35.5, 10.75, 0.0, 0, -1, 2], ["m_blau", "umschauen", -31.5, 10.75, 0.0, 0, -1, 0], ["f_rock", "reden", -27.5, 10.75, 0.0, 0, -1, 1], ["m_hemd", "stehen", -23.5, 10.75, 0.0, 0, -1, 0],
		["m_shirt", "reden_2", -27.9, 8.0, 0.0, 0.1, 1, 0], ["f_jeans", "zuhoeren", -28.9, 7.9, 0.0, 0.4, 1, 1], ["m_pulli", "handy", -31.9, 7.8, 0.0, 0.2, 1, 0], ["f_sport", "umschauen", -34.0, 5.7, 0.0, 1, 0.1, 0], ["m_sakko", "stehen", -31.9, 5.7, 0.0, 1, 0, 2], ["f_alt", "stehen", -29.4, 6.75, 0.0, -1, 0, 0],
		["f_kleid", "handy", -8.8, 4.55, 0.0, 0, 1, 0], ["m_anzug", "stehen", 8.8, 4.55, 0.0, 0, 1, 0], ["f_kostuem", "reden", 13.1, 8.75, 0.0, 0.1, -1, 0], ["m_shirt", "zuhoeren", 12.8, 5.95, 0.0, 0.1, 1, 3], ["f_jeans", "umschauen", 13.7, 5.9, 0.0, -0.3, 1, 4],
		["m_sakko", "stehen", 9.4, 15.8, 0.0, 0, -1, 0], ["f_rock", "stehen", 11.0, 13.9, 0.0, -0.2, 1, 2],
		["m_hemd", "umschauen", 22.2, 11.4, 0.0, 0, -1, 3], ["f_kleid", "stehen", 24.8, 9.2, 0.0, 0.2, 1, 5], ["f_sport", "stehen", 21.4, 7.6, 0.0, 0, -1, 2],
		["m_pulli", "reden", -2.2, 3.6, 0.0, 1, 0.3, 3], ["f_jeans", "reden_2", -1.0, 4.0, 0.0, -1, -0.3, 4], ["m_shirt", "zuhoeren", -1.7, 4.9, 0.0, 0.1, -1, 1],
		# Kontrolle
		["m_blau", "stehen", -16.9, 16.4, 0.0, 1, 0, 0], ["m_blau", "umschauen", -11.2, 16.6, 0.0, 0.3, -1, 0], ["f_kostuem", "stehen", -7.4, 19.3, 0.0, -1, -0.4, 0], ["m_pulli", "stehen", -12.4, 16.6, 0.0, -1, 0.3, 1], ["f_sport", "handy", -10.7, 20.4, 0.0, 0, 1, 1],
		# Bar
		["f_kleid", "stehen", -26.8, 14.9, 0.0, 0.1, 1, 2], ["m_hemd", "umschauen", -23.4, 14.9, 0.0, -0.2, 1, 0], ["m_shirt", "sitzen", -29.4, 17.55, 0.30, 0, -1, 0], ["f_jeans", "sitzen_handy", -28.43, 17.55, 0.30, 0, -1, 2], ["m_sakko", "sitzen", -24.55, 17.55, 0.30, 0, -1, 0],
		["f_sport", "sitzen", -26.55, 21.39, 0.0, -1, -0.55, 1], ["m_pulli", "sitzen", -28.25, 21.39, 0.0, 1, -0.55, 0], ["f_alt", "sitzen", -23.15, 20.49, 0.0, -1, -0.55, 0], ["m_hemd", "sitzen", -24.85, 20.49, 0.0, 1, -0.55, 2], ["f_rock", "reden", -21.7, 22.0, 0.0, 0.6, -0.8, 3],
		# Ruhezone und Gates
		["m_anzug", "sitzen_handy", -36.11, 30.23, 0.0, -1, -0.4, 0], ["f_kleid", "sitzen", -37.96, 31.18, 0.0, 0.2, -1, 4], ["f_jeans", "sitzen", -30.0, 31.35, 0.0, -1, -0.5, 1],
		["m_shirt", "stehen", -36.0, 32.5, 0.0, 0, 1, 4], ["f_kostuem", "stehen", -20.5, 29.0, 0.0, 0, -1, 0], ["f_kostuem", "umschauen", -8.5, 29.0, 0.0, 0, -1, 2], ["m_blau", "stehen", 3.5, 29.0, 0.0, 0, -1, 0],
		["m_sakko", "stehen", -24.6, 30.2, 0.0, 0, 1, 0], ["f_rock", "handy", -24.7, 29.2, 0.0, 0.1, 1, 0], ["m_hemd", "stehen", -24.5, 28.2, 0.0, 0, 1, 1], ["f_sport", "reden", -12.6, 29.8, 0.0, 1, 0.2, 3], ["m_pulli", "zuhoeren", -11.5, 30.0, 0.0, -1, -0.2, 4],
		# Andenken, Gepäck, Palmenhof
		["f_jeans", "stehen", 8.6, 26.2, 0.0, 0.1, 1, 3], ["m_shirt", "umschauen", 10.6, 28.9, 0.0, 1, 0, 5], ["f_rock", "stehen", 8.4, 32.6, 0.0, 0, -1, 0],
		["m_anzug", "handy", 27.0, 28.6, 0.0, 0, -1, 1], ["f_kleid", "umschauen", 30.4, 28.8, 0.0, 0.2, -1, 1], ["m_shirt", "stehen", 32.8, 28.7, 0.0, -0.2, -1, 2], ["f_alt", "stehen", 25.2, 20.5, 0.0, 0.2, 1, 3], ["m_blau", "stehen", 38.7, 14.4, 0.0, 0, 1, 0],
		["f_sport", "handy", 3.6, 16.6, -0.02, -1, 0.3, 0], ["m_hemd", "umschauen", 2.9, 21.6, -0.02, -1, -0.5, 4],
		# Vor dem Haus
		["m_pulli", "handy", 49.0, -8.0, 0.0, 0.2, -1, 2], ["f_jeans", "sitzen", 50.7, -8.7, 0.0, 0, -1, 0], ["m_sakko", "umschauen", -47.6, -10.4, 0.0, 0.3, -1, 3], ["f_kleid", "reden", 21.4, -7.6, 0.0, -1, 0.2, 0], ["m_shirt", "reden_2", 20.2, -7.4, 0.0, 1, -0.2, 0],
		# Vorfeld
		["m_blau", "reden", -40.5, 66.0, 0.0, 1, 0.2, 0], ["m_hemd", "zuhoeren", -39.3, 66.2, 0.0, -1, -0.2, 2], ["m_blau", "stehen", 13.0, 70.0, 0.0, -1, 0.1, 0], ["m_pulli", "umschauen", -48.6, 80.0, 0.0, 1, 0, 1], ["m_shirt", "handy", 30.5, 63.0, 0.0, -1, 0.4, 3], ["m_blau", "umschauen", 114.0, 82.0, 0.0, 0, 1, 0], ["m_hemd", "reden", 116.0, 82.6, 0.0, -1, -0.2, 4],
		["f_kostuem", "stehen", -28.0, 65.0, 0.0, 0.4, -1, 1], ["m_anzug", "stehen", 4.6, 63.4, 0.0, 0, -1, 0],
	]:
		leute.steht(q[0], q[1], v(q[2], q[3], q[4]), rad_to_deg(atan2(float(q[5]), -float(q[6]))), q[7])
	# Wege: Figur, Punkte (x, y), Anfang 0..1, im Kreis, Farbton, mit Telefon
	for q: Array in [
		["f_kostuem", [[-20, 2.2], [-6, 2.6], [6, 2.4], [19, 2.6]], 0.1, false, 1, false], ["m_anzug", [[-6, 7.6], [-12, 10.2], [-20.2, 9.6], [-20.4, 5.2], [-12, 3.4], [-5, 4.2]], 0.5, true, 0, true], ["f_jeans", [[17, 11.4], [17, 7.0], [19, 4.4], [24, 2.0], [24, -6.4], [38, -10.2], [60, -7.6]], 0.3, false, 3, false],
		["m_shirt", [[-4.2, 9.0], [4.4, 9.8], [5.0, 3.4], [-4.0, 3.0]], 0.7, true, 3, false], ["m_pulli", [[0, -7.4], [0, 1.6], [-2.8, 2.4], [-11, 5.0], [-11.9, 10.4]], 0.15, false, 0, false], ["f_sport", [[31.6, 5.2], [18.4, 4.8], [17.2, 11.0]], 0.4, false, 2, true],
		["f_rock", [[-12.6, 23.6], [-19.8, 24.6], [-31, 25.4], [-39.6, 26.2], [-39.8, 31.8]], 0.2, false, 0, false], ["m_sakko", [[4.6, 25.6], [-8, 26.0], [-21, 26.0], [-31, 25.2]], 0.6, false, 1, false], ["f_kleid", [[24, 32.6], [23, 29.6], [20.6, 26.8], [20.6, 19.4], [17.2, 16.0], [17, 14.2]], 0.5, false, 2, false], ["m_hemd", [[38.6, 17.4], [33.6, 19.8], [22.6, 18.6], [22.0, 29.4], [36.6, 30.4], [39.4, 24.4]], 0.8, true, 3, false],
		["f_jeans", [[-24, 36], [-24.6, 45], [-28.6, 62.5]], 0.5, false, 5, false], ["m_sakko", [[0, 36], [0.2, 46], [2.8, 61.5]], 0.2, false, 0, false], ["m_blau", [[34, 52], [56, 52.4], [80, 52]], 0.3, false, 0, false],
		["m_blau", [[-40, -6.6], [-24, -6.4], [0, -7.4], [24, -6.4], [44, -7.0], [88, -6.6]], 0.3, false, 0, false], ["f_alt", [[-60, -7.6], [-43, -7.2], [-24, -5.6], [-24, 1.8], [-27, 4.6]], 0.6, false, 4, false], ["m_shirt", [[88, -4.4], [101, -6], [110, -13], [118, -30], [130, -48], [149, -64]], 0.4, false, 2, false], ["f_jeans", [[88, -4.4], [101, -6], [110, -13], [118, -30], [130, -48], [149, -64]], 0.8, false, 1, true],
	]:
		var weg := PackedVector3Array()
		for a: Array in q[1]:
			weg.append(v(a[0], a[1], 0.0))
		leute.geht(q[0], weg, q[2], q[3], 0.35, q[4], q[5])
	for m: MeshInstance3D in leute.find_children("*", "MeshInstance3D", true, false):
		m.visibility_range_end = 75.0 # im Haus verdecken Wände den Rest
		m.layers = 2 # Schatten nur von der Sonne, nicht in jedem Deckenstrahler
