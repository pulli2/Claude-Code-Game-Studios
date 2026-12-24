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
	row._flush()
	start(-10.0, -5.6, G + 0.05)


## Beete an der Hauswand: Modell, Variante, Größe. Ohne Variante: Strauch aus assets/pflanzen
const BEET := [["lorbeer", "", 0.38], ["flower_gazania", "_h_LOD0", 1.5], ["periwinkle_plant", "_02_LOD0", 1.4], ["flower_ursinia", "_c_LOD0", 1.5], ["fern_02", "_b", 0.7], ["flower_empodium", "_c_LOD0", 1.6], ["buchskugel", "", 0.75]]


func _road() -> void:
	box(-95, -13.0, G - 0.4, 95, -7.0, G - 0.12, "asphalt")
	for y: Array in [[-7.0, -5.2], [-14.8, -13.0]]:
		box(-95, y[0], G - 0.4, 95, y[1], G, "gehweg")
	for y: float in [-7.0, -13.14]:
		box(-95, y, G - 0.4, 95, y + 0.14, G + 0.004, "granit")
	# weites Gelände hinter den Gärten
	box(-260, 20.0, G - 0.6, 260, 200, G - 0.04, "rasen")
	box(-260, -220, G - 0.6, 260, -40.0, G - 0.04, "rasen")
	for x: Array in [[-260, -95], [95, 260]]:
		box(x[0], -40.0, G - 0.6, x[1], 20.0, G - 0.04, "rasen")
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
		box(a, minf(y0 - ys * 5.2, y0 + ys * 20), G - 0.3, b, maxf(y0 - ys * 5.2, y0 + ys * 20), G - 0.005, "rasen")
		box(q[1] + w / 2.0 - 0.9, minf(y0, y0 - ys * 5.2), G - 0.2, q[1] + w / 2.0 + 0.9, maxf(y0, y0 - ys * 5.2), G + 0.004, "pflaster")
		hedge(a + 0.3, y0 - ys * 4.8, q[1] + w / 2.0 - 1.3, y0 - ys * 4.8, 0.85)
		hedge(q[1] + w / 2.0 + 1.3, y0 - ys * 4.8, b - 0.3, y0 - ys * 4.8, 0.85)
		_far_tree(b - 2.0, y0 + ys * 14.0, rng.randf_range(0.45, 0.65))
		_far_tree(a + 2.2, y0 + ys * 17.0, rng.randf_range(0.45, 0.65))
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
	tree(x + 14.8, 21.0, 40, G, 0.62)
	tree(a + 2.6, 19.2, 120, G, 0.52)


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
	tree(x + 16.4, 22.6, 200, G, 0.6)
	tree(a + 2.2, 22.0, 310, G, 0.5)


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
