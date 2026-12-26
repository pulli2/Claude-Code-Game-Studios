class_name StadtVorort
extends StadtOrt
## Wohnviertel: ruhige Straße mit Einfamilienhäusern. Klinkerhaus und Flachdachhaus sind begehbar, die übrigen
## Grundstücke zeigen eigene Farb- und Dachvarianten. Straße entlang x, Fahrbahn y -13..-7, Grundstücke nach +y und -y.

const G := -0.30 ## Geländehöhe
const KLINKER_X := -16.0
const FLACH_X := 6.0


func _ready() -> void:
	base()
	var src := load_houses("wohnhaus")
	add_child(src)
	_road()
	_neighbours(src)
	furnish(data.klinker, src.find_child("klinker", true, false), Transform3D(Basis.IDENTITY, v(KLINKER_X, 0, 0)))
	furnish(data.flachdach, src.find_child("flachdach", true, false), Transform3D(Basis.IDENTITY, v(FLACH_X, 0, 0)))
	_garden_klinker()
	_garden_flach()
	_street_life()
	_hinterland()
	row._flush()
	start(-10.0, -5.6, G + 0.05)


## Rasen aus gewachsenem Boden und echten Halmen; die Kollision liefert der Quader darunter. holes: Rechtecke ohne Halme.
func lawn(x0: float, y0: float, x1: float, y1: float, holes: Array = [], ground := G, density := 1.0) -> void:
	box(x0, y0, ground - 0.3, x1, y1, ground - 0.012, "rasen")
	var h := func(_x: float, _z: float) -> float: return ground
	var kahl := func(x: float, z: float) -> float: return clampf(0.10 + StadtKueste.rausch(x, z, 2.2) * 0.9, 0.0, 1.0)
	add_child(StadtGelaende.boden(Rect2(x0, -y1, x1 - x0, y1 - y0), 0.5, h, ["wiese", "erde"], [1.8, 1.8], [Vector3(0.24, 0.40, 0.17), Vector3(0.40, 0.42, 0.42)], kahl))
	var dichte := func(x: float, z: float) -> float:
		for r: Array in holes:
			if x > r[0] and x < r[2] and -z > r[1] and -z < r[3]:
				return 0.0
		return (0.92 - float(kahl.call(x, z)) * 0.7) * density
	add_child(StadtWiese.neu(Rect2(x0 + 0.03, -y1 + 0.03, x1 - x0 - 0.06, y1 - y0 - 0.06), h, dichte, "rasen", int(x0 * 7.0 + y0)))


## Obstbaum mit Kollision am Stamm.
func obst(art: String, x: float, y: float, size := 1.0) -> void:
	pflanze(art, x, y, G - 0.03, rng.randf() * 360, size)
	var s := CylinderShape3D.new()
	s.height = 2.0
	s.radius = 0.16 * size
	_static(s, v(x, y, G + 1.0))


## Blumen und Kräuter in Gruppen im Gras.
func kraut(x0: float, y0: float, x1: float, y1: float, zahl: int) -> void:
	for i in zahl:
		var x := rng.randf_range(x0, x1)
		var y := rng.randf_range(y0, y1)
		if StadtKueste.rausch(x + 60.0, y, 2.6) > 0.02:
			var n := pflanze(["loewenzahn_a", "loewenzahn_b", "scharbockskraut_a", "scharbockskraut_b", "loewenzahn_b"][rng.randi() % 5], x, y, G - 0.015, rng.randf() * 360, rng.randf_range(0.6, 1.0))
			StadtPflanzen.sparsam(n, "loewenzahn_a", 5.0, 14.0, 45.0)


## Hinter den Gärten steigt das Land an: Wiesen, dann Hügel mit Kiefern, Pinien und Fichten.
static func huegel(x: float, y: float) -> float:
	var d := Vector2(maxf(absf(x) - 100.0, 0.0), maxf(absf(y + 10.0) - 55.0, 0.0)).length()
	var h := smoothstep(25.0, 420.0, d) * 85.0
	return h * (0.75 + StadtKueste.rausch(x, y, 0.10) * 0.9) + minf(h, 6.0) * StadtKueste.rausch(x, y, 0.4)


func _hinterland() -> void:
	var h := func(x: float, z: float) -> float: return huegel(x, -z) + G - 0.03
	var misch := func(x: float, z: float) -> float: return clampf(0.10 + huegel(x, -z) / 60.0 + StadtKueste.rausch(x, z, 0.3) * 0.8, 0.0, 1.0)
	for r: Rect2 in [Rect2(-620, -560, 1240, 540), Rect2(-620, 40, 1240, 540), Rect2(-620, -20, 525, 60), Rect2(95, -20, 525, 60)]:
		add_child(StadtGelaende.boden(r, 6.0, h, ["wiese", "waldboden"], [2.6, 5.0], [Vector3(0.36, 0.50, 0.24), Vector3(0.26, 0.33, 0.17)], misch))
	var orte := {}
	for i in 9000:
		var x := rng.randf_range(-600.0, 600.0)
		var y := rng.randf_range(-560.0, 540.0)
		var b := huegel(x, y)
		if b < 1.5 or StadtKueste.rausch(x, y, 0.22) + smoothstep(8.0, 45.0, b) * 0.6 < 0.12:
			continue
		var nadel := smoothstep(5.0, 45.0, b)
		var nr: int = [6, 7, 6][rng.randi() % 3] if rng.randf() < nadel else [5, 2, 0, 1][rng.randi() % 4]
		var k := "%d|%d,%d" % [nr, floori(x / 300.0), floori(y / 300.0)]
		if not orte.has(k):
			orte[k] = []
		var s := rng.randf_range(0.8, 1.3)
		orte[k].append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * s), v(x, y, b + G - 0.3 * s)))
	for k: String in orte:
		add_child(StadtFernbaum.stapel(int(k.get_slice("|", 0)), orte[k], rng))


## Beete an der Hauswand: Modell, Variante, Größe. Ohne Variante: Strauch aus assets/pflanzen
const BEET := [["lorbeer", "", 0.38], ["flower_gazania", "_h_LOD0", 1.5], ["periwinkle_plant", "_02_LOD0", 1.4], ["flower_ursinia", "_c_LOD0", 1.5], ["fern_02", "_b", 0.7], ["flower_empodium", "_c_LOD0", 1.6], ["buchskugel", "", 0.75]]


func _road() -> void:
	box(-95, -13.0, G - 0.4, 95, -7.0, G - 0.12, "asphalt")
	for y: Array in [[-7.0, -5.2], [-14.8, -13.0]]:
		box(-95, y[0], G - 0.4, 95, y[1], G, "gehweg")
	for y: float in [-7.0, -13.14]:
		box(-95, y, G - 0.4, 95, y + 0.14, G + 0.004, "granit")
	# weites Gelände hinter den Gärten: Kollision, sichtbar ist das Netz aus _hinterland()
	box(-260, 20.0, G - 0.6, 260, 200, G - 0.10, "rasen")
	box(-260, -220, G - 0.6, 260, -40.0, G - 0.10, "rasen")
	for x: Array in [[-260, -95], [95, 260]]:
		box(x[0], -40.0, G - 0.6, x[1], 20.0, G - 0.10, "rasen")
	for i in 90: # Waldrand
		var a := i * TAU / 90.0
		var r := rng.randf_range(100, 128)
		var p := Vector2(cos(a) * r * 1.15, sin(a) * r * 0.75 - 10.0)
		if absf(p.y + 10.0) > 12.0 or absf(p.x) > 110.0:
			_far_tree(p.x, p.y, rng.randf_range(0.8, 1.25))


## Baum ohne Kollision (Waldrand, Gärten weiter weg).
func _far_tree(x: float, y: float, size: float) -> void:
	var art := "linde_strasse_a" if size < 0.7 else ["buche_park_a", "linde_strasse_b", "ahorn_strasse_a"][rng.randi() % 3] as String
	pflanze(art, x, y, G - 0.05, rng.randf() * 360, size if art.begins_with("buche") else size * 1.3)


func _neighbours(src: Node3D) -> void:
	var k := src.find_child("klinker", true, false) as Node3D
	var f := src.find_child("flachdach", true, false) as Node3D
	_dress(k, false)
	_dress(f, false)
	var flip := Transform3D(Basis(Vector3.UP, PI))
	var mirror := Transform3D(Basis.from_scale(Vector3(-1, 1, 1)))
	# [Vorlage, x, Südseite?, gespiegelt?, Farben]
	for q: Array in [
			[k, -39.0, false, true, {"ziegel_dunkel_a": "putz_weiss", "ziegel_ton": "schiefer_grau", "klinker_a": "stein_grau", "klinker_b": "stein_grau", "klinker_c": "stein_grau", "kiefer": "lack_anthrazit"}],
			[k, 32.0, false, false, {"ziegel_dunkel_a": "ziegel_gelb_a", "ziegel_ton": "schiefer_grau", "eiche": "lack_weiss"}],
			[f, -66.0, false, false, {"putz_neu_weiss": "ziegel_dunkel_a", "kiefer": "lack_weiss", "laerche": "lack_weiss", "laerche_hell": "lack_weiss", "laerche_dunkel": "lack_weiss"}],
			[k, 56.0, false, true, {"ziegel_dunkel_a": "putz_blau", "klinker_a": "stuck", "klinker_b": "stuck", "klinker_c": "stuck"}],
			[f, -34.0, true, true, {"putz_neu_weiss": "putz_grau", "kiefer": "lack_weiss", "laerche": "lack_weiss", "laerche_hell": "lack_weiss", "laerche_dunkel": "lack_weiss"}],
			[k, -10.0, true, false, {"ziegel_dunkel_a": "putz_ocker", "klinker_a": "stuck", "klinker_b": "stuck", "klinker_c": "stuck"}],
			[k, 14.0, true, true, {"ziegel_dunkel_a": "ziegel_bunt_a", "ziegel_ton": "schiefer_grau"}],
			[f, 38.0, true, false, {"putz_neu_weiss": "putz_rosa", "kiefer": "lack_creme", "laerche": "lack_creme", "laerche_hell": "lack_creme", "laerche_dunkel": "lack_creme"}],
			[k, -58.0, true, false, {"ziegel_dunkel_a": "putz_gruen", "klinker_a": "stuck", "klinker_b": "stuck", "klinker_c": "stuck"}],
			[f, 66.0, true, true, {"kiefer": "lack_anthrazit", "laerche": "lack_anthrazit", "laerche_hell": "lack_anthrazit", "laerche_dunkel": "lack_anthrazit"}]]:
		var south: bool = q[2]
		var w: float = 10.4 if q[0] == k else 14.0
		var d: float = 9.2 if q[0] == k else 10.0
		var fr := Transform3D(Basis.IDENTITY, v(q[1], 0, 0))
		if south:
			fr = Transform3D(Basis(Vector3.UP, PI), v(q[1] + w, -20, 0))
		if q[3]:
			fr = fr * Transform3D(Basis.IDENTITY, Vector3(w, 0, 0)) * mirror
		copy_house(q[0], fr, q[4])
		var s := BoxShape3D.new()
		s.size = Vector3(w, 6, d)
		_static(s, v(q[1] + w / 2.0, -20 - d / 2.0 if south else d / 2.0, 3))
		# Garten der Nachbarn: Rasen, Weg, Hecke, Baum
		var ys := -1.0 if south else 1.0
		var y0 := -20.0 if south else 0.0
		var a: float = q[1] - 5.0
		var b: float = q[1] + w + 5.0
		lawn(a, minf(y0 - ys * 5.2, y0 + ys * 20), b, maxf(y0 - ys * 5.2, y0 + ys * 20), [[q[1] - 0.1, minf(y0, y0 + ys * d), q[1] + w + 0.1, maxf(y0, y0 + ys * d)], [q[1] + w / 2.0 - 0.95, minf(y0, y0 - ys * 5.2), q[1] + w / 2.0 + 0.95, maxf(y0, y0 - ys * 5.2)]], G - 0.004)
		box(q[1] + w / 2.0 - 0.9, minf(y0, y0 - ys * 5.2), G - 0.2, q[1] + w / 2.0 + 0.9, maxf(y0, y0 - ys * 5.2), G + 0.004, "pflaster")
		hedge(a + 0.3, y0 - ys * 4.8, q[1] + w / 2.0 - 1.3, y0 - ys * 4.8, 0.85)
		hedge(q[1] + w / 2.0 + 1.3, y0 - ys * 4.8, b - 0.3, y0 - ys * 4.8, 0.85)
		var art: Array = [["apfelbaum", "kirschbaum"], ["orangenbaum", "orangenbaum"], ["kirschbaum", "pinie_b"], ["apfelbaum", "apfelbaum"], ["faecherpalme_b", "orangenbaum"]][rng.randi() % 5]
		obst(art[0], b - 2.6, y0 + ys * 14.0, rng.randf_range(0.9, 1.1))
		obst(art[1], a + 2.8, y0 + ys * 17.0, rng.randf_range(0.9, 1.1))
		if rng.randf() < 0.6:
			obst(["apfelbaum", "kirschbaum", "orangenbaum"][rng.randi() % 3], q[1] + w / 2.0, y0 + ys * 16.5, rng.randf_range(0.85, 1.0))
		kraut(a + 1, minf(y0 + ys * 11.0, y0 + ys * 19.5), b - 1, maxf(y0 + ys * 11.0, y0 + ys * 19.5), 60)
	k.position = Vector3.ZERO


func _garden_klinker() -> void:
	var x := KLINKER_X
	var a := x - 4.6
	var b := x + 17.4
	# Vorgarten, Einfahrt, Weg
	lawn(a, -5.2, x + 4.9, 0.0, [[x, -0.6, x + 4.9, 0]])
	lawn(x + 7.1, -5.2, x + 11.8, 0.0, [[x + 7.1, -0.6, x + 10.4, 0]])
	box(x + 4.9, -5.2, G - 0.3, x + 7.1, -1.6, G + 0.004, "pflaster")
	box(x + 11.8, -5.2, G - 0.3, x + 15.2, 6.0, G + 0.004, "pflaster")
	lawn(x + 15.2, -5.2, b, 6.0)
	fence(a, -5.1, x + 4.8, -5.1)
	fence(x + 7.2, -5.1, x + 11.7, -5.1)
	put("bmw_e30", x + 13.5, 0.4, G, 0, {"far": true})
	# Beete an der Hauswand
	for q: Array in [[x + 0.2, x + 4.7], [x + 7.3, x + 10.3]]:
		box(q[0], -0.6, G - 0.1, q[1], 0.0, G + 0.03, "erde", false)
		var u: float = q[0] + 0.25
		while u < q[1] - 0.15:
			var plant: Array = BEET[rng.randi() % BEET.size()]
			if plant[1] == "":
				pflanze(plant[0], u, -0.3 + rng.randf_range(-0.1, 0.1), G + 0.02, rng.randf() * 360, plant[2] * rng.randf_range(0.85, 1.15))
			else:
				row._many(plant[0], u, -0.3 + rng.randf_range(-0.1, 0.1), G + 0.02, rng.randf() * 360, {"only": [plant[1]], "scale": plant[2] * rng.randf_range(0.85, 1.15), "fern": true})
			u += 0.42
	# Garten hinten
	lawn(a, 0.0, x, 24.0, [[x - 0.3, 0, x, 9.2]])
	lawn(x, 12.7, x + 10.4, 24.0, [[x + 1.5, 13.8, x + 3.6, 16.1]])
	lawn(x + 7.2, 9.2, x + 10.4, 12.7)
	lawn(x + 10.4, 6.0, b, 24.0)
	box(x + 10.4, -0.5, G - 0.3, x + 11.8, 6.0, G - 0.002, "kies")
	hedge(a + 0.3, -4.2, a + 0.3, 23.6, 1.6)
	hedge(b - 0.3, -4.2, b - 0.3, 23.6, 1.6)
	hedge(a + 1.0, 23.7, b - 1.0, 23.7, 1.7)
	put("outdoor_table_chair_set_01", x + 2.4, 10.9, -0.05, 20)
	put("potted_plant_01", x + 0.8, 11.8, -0.05, 0)
	put("planter_box_02", x + 6.4, 9.6, -0.05, 0)
	put("wooden_picnic_table", x + 13.6, 15.0, G, 30)
	put("stone_fire_pit", x + 13.8, 19.4, G, 0)
	put("garden_gnome", x + 4.2, 13.4, G, 200, {"mass": 3.0})
	put("dirty_football", x + 5.2, 16.2, G, 0, {"mass": 0.43})
	put("wooden_bucket_01", x + 2.0, 15.0, G + 0.12, 0, {"scale": 0.6, "mass": 0.6})
	put("garden_sprinkler_01", x + 12.6, 10.4, G, 0)
	put("rusted_spade_01", x + 10.52, 8.2, G, 90, {"solid": false})
	into = self
	obst("apfelbaum", x + 14.6, 20.8, 1.1)
	obst("kirschbaum", a + 3.0, 19.0, 1.05)
	obst("apfelbaum", x + 7.6, 21.2, 0.95)
	kraut(a + 1.0, 10.0, b - 1.0, 23.0, 170)
	kraut(a + 0.5, -5.0, x + 4.6, -1.0, 24)


func _garden_flach() -> void:
	var x := FLACH_X
	var a := x - 4.4
	var b := x + 18.4
	box(x + 0.3, -5.2, G - 0.3, x + 3.9, -2.2, G + 0.004, "kies")
	put("skoda_octavia", x + 2.05, 3.0, -0.0, 0, {"far": true})
	lawn(a, -5.2, x + 0.3, 0.0)
	lawn(x + 3.9, -5.2, x + 5.8, 0.0)
	lawn(x + 7.45, -5.2, b, 0.0, [[x + 7.6, -0.9, x + 14.0, 0]])
	for i in 5: # Trittplatten zur Tür
		box(x + 5.9, -5.2 + i * 0.66, G - 0.2, x + 7.35, -4.66 + i * 0.66, G + 0.006, "stein_hell")
	box(x + 5.8, -5.2, G - 0.3, x + 7.45, -1.95, G - 0.01, "kies")
	box(x + 7.6, -0.9, G - 0.1, x + 14.0, 0.0, G + 0.03, "erde", false)
	for i in 9:
		row._many(["fern_02", "calathea_orbifolia_01", "shrub_03"][i % 3], x + 7.95 + i * 0.7, -0.45, G + 0.02, i * 77, {"fit": 0.62})
	hedge(a + 0.3, -4.8, x - 0.2, -4.8, 0.9)
	hedge(x + 8.0, -4.8, b - 0.3, -4.8, 0.9)
	hedge(b - 0.3, -4.0, b - 0.3, 25.6, 1.7)
	hedge(a + 1.0, 25.7, b - 1.0, 25.7, 1.8)
	var pool := [x + 3.5, 14.3, x + 12.0, 18.9]
	lawn(a, 0.0, x, 26.0)
	lawn(x + 14.0, 0.0, b, 26.0)
	lawn(x, 10.0, x + 2.0, 14.3)
	lawn(x + 2.0, 13.4, x + 14.0, 14.3)
	lawn(x, 14.3, x + 3.5, 18.9)
	lawn(x + 12.0, 14.3, x + 14.0, 18.9)
	lawn(x, 18.9, x + 14.0, 26.0)
	var water := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(7.5, 3.6)
	var wet := StadtMaterials.water(0.0)
	wet.set_shader_parameter("tint", Vector3(0.05, 0.30, 0.36))
	wet.set_shader_parameter("cover", 0.42)
	wet.set_shader_parameter("repeat", Vector2(3.0, 1.5))
	pm.material = wet
	water.mesh = pm
	water.position = v(x + 7.75, 16.6, G - 0.10)
	add_child(water)
	put("gallinera_table", x + 10.6, 11.7, -0.04, 0)
	for q: Array in [[x + 10.0, 10.9, 180], [x + 11.2, 10.9, 180], [x + 10.0, 12.5, 0], [x + 11.2, 12.5, 0]]:
		put("gallinera_chair", q[0], q[1], -0.04, q[2], {"mass": 4.0})
	for u: float in [5.0, 7.0]:
		put("vintage_day_bed", x + u, 19.9, G, 180, {"scale": 0.8})
	put("potted_plant_01", x + 2.6, 10.6, -0.04, 0)
	put("potted_plant_01", x + 13.2, 13.0, -0.04, 90)
	put("rubber_duck_toy", x + 6.4, 16.4, G - 0.12, 30, {"solid": false, "scale": 1.6})
	put("planter_box_03", x + 8.4, 10.5, -0.04, 0)
	put("gallinera_chair", x + 12.4, 3.0, 3.14, 90, {"mass": 4.0})
	put("gallinera_chair", x + 12.4, 4.4, 3.14, 90, {"mass": 4.0})
	put("potted_plant_02", x + 13.2, 6.4, 3.14, 0, {"mass": 9.0})
	obst("faecherpalme_b", x + 16.2, 22.4, 0.85) # am Pool: Palmen, Agaven und Orangen
	obst("orangenbaum", a + 2.4, 21.8, 1.05)
	obst("orangenbaum", a + 2.2, 13.2, 0.95)
	for q: Array in [["zwergpalme", 14.9, 20.6, 0.9], ["agave_blau", 15.2, 18.8, 0.75], ["agave_bunt", 14.8, 17.2, 0.7], ["zwergpalme", 1.0, 21.0, 0.8], ["agave_blau", 2.2, 22.4, 0.8]]:
		pflanze(q[0], x + q[1], q[2], G - 0.02, rng.randf() * 360, q[3])
	kraut(a + 1.0, 19.6, b - 1.0, 25.0, 90)


func _street_life() -> void:
	for q: Array in [["skoda_octavia", -28.0, -8.0, 90], ["mercedes_sprinter", 27.0, -8.1, 90], ["bmw_e30", 4.0, -12.0, -90], ["skoda_octavia", -46.0, -12.0, -90], ["bmw_e30", 50.0, -8.0, 90]]:
		put(q[0], q[1], q[2], G - 0.12, q[3], {"far": true})
	for x: float in [-60.0, -30.0, 0.0, 30.0, 60.0]:
		put("street_lamp_02", x, -6.7, G, 90, {"far": true})
	put("fire_hydrant", 23.2, -5.6, G, 0)
	put("utility_box_01", -22.0, -5.5, G, 180)
	put("metal_trash_can", 1.0, -5.5, G, 0, {"only": ["trash_can", "handle_left", "handle_right", "_lid"]})
	for q: Array in [[-24.5, -14.0], [22.5, -14.0], [-48.0, -6.0], [47.0, -14.0], [26.0, -6.0]]:
		tree(q[0], q[1], q[0] * 17.0, G, 0.5)
	for x: float in [KLINKER_X + 7.5, FLACH_X + 7.9]: # Briefkästen an der Pforte
		box(x - 0.03, -5.34, G, x + 0.03, -5.28, G + 1.05, "schmiedeeisen")
		box(x - 0.18, -5.42, G + 1.05, x + 0.18, -5.20, G + 1.36, "lack_petrol")
