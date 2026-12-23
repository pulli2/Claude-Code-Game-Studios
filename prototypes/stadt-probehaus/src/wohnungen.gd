class_name StadtWohnungen
extends RefCounted
## Einrichtung der oberen Wohnungen im Probehaus. 2. OG: Familie mit Kind. 3. OG: Malerin mit Atelier und Dunkelkammer.
## Feste Einbauten stehen in blender/wohnen.py. Ausrichtung: 0 = Rücken zum Hof, 90 = Rücken nach links, -90 = nach rechts, 180 = zur Straße.

var s: Node3D
var z := 0.0
var c := 0.0 ## Deckenhöhe


func _init(street: Node3D, furnish := true) -> void:
	s = street
	if not furnish:
		return
	z = s.FLOOR[2]
	c = z + 3.1
	_family_kitchen()
	_kids()
	_parents()
	_family_bath()
	z = s.FLOOR[3]
	c = z + 3.1
	_studio()
	_loft()
	_music()
	_bedroom()
	_darkroom()
	_loft_bath()


## Kurzform: Höhe relativ zum Fußboden der aktuellen Wohnung.
func put(n: String, x: float, y: float, h := 0.0, deg := 0.0, o := {}) -> Node3D:
	return s.put(n, x, y, z + h, deg, o)


func wall(n: String, x: float, y: float, h: float, deg: float, scale := 1.0) -> void:
	put(n, x, y, h, deg, {"mode": "wall", "scale": scale})


func light(n: String, x: float, y: float, energy: float, reach := 7.0, down := 0.8) -> void:
	s.pendant(n, x, y, c, energy, reach, down)


## Bild als Fläche: Mitte (x, y, Höhe), Größe in Metern, region = Ausschnitt der Textur (0..1).
func picture(tex: String, x: float, y: float, h: float, w: float, hh: float, deg := 0.0, tilt := 0.0, region := Rect2(0, 0, 1, 1)) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(w, hh)
	var mt := StandardMaterial3D.new()
	mt.albedo_texture = load("res://assets/bilder/%s.jpg" % tex)
	mt.uv1_scale = Vector3(region.size.x, region.size.y, 1)
	mt.uv1_offset = Vector3(region.position.x, region.position.y, 0)
	mt.roughness = 0.72
	mt.cull_mode = BaseMaterial3D.CULL_DISABLED
	q.material = mt
	m.mesh = q
	m.position = s.v(x, y, z + h)
	m.rotation = Vector3(deg_to_rad(tilt), deg_to_rad(deg), 0)
	m.visibility_range_end = 25.0
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	s.into.add_child(m)
	return m


## Bild auf Keilrahmen an der Wand (Rückseite auf dem Punkt).
func canvas(tex: String, x: float, y: float, h: float, w: float, hh: float, deg: float, tilt := 0.0, thick := 0.028, frame := false) -> void:
	var g := Node3D.new()
	g.position = s.v(x, y, z + h)
	g.rotation = Vector3(deg_to_rad(tilt), deg_to_rad(deg), 0)
	s.into.add_child(g)
	var b := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(w, hh, thick)
	bm.material = StadtMaterials.get_mat("leinwand")
	b.mesh = bm
	b.position.z = thick / 2.0 + 0.001
	b.visibility_range_end = 25.0
	g.add_child(b)
	var p := picture(tex, 0, 0, 0, w - 0.004, hh - 0.004)
	p.get_parent().remove_child(p)
	p.position = Vector3(0, 0, thick + 0.0025)
	g.add_child(p)
	if not frame:
		return
	for i in 4: # schmale Holzleisten
		var r := MeshInstance3D.new()
		var rm := BoxMesh.new()
		var flat := i < 2
		rm.size = Vector3(w + 0.044, 0.022, thick + 0.012) if flat else Vector3(0.022, hh, thick + 0.012)
		rm.material = StadtMaterials.get_mat("kiefer")
		r.mesh = rm
		var q := (1.0 if i % 2 else -1.0)
		r.position = Vector3(0, q * (hh / 2.0 + 0.011), rm.size.z / 2.0) if flat else Vector3(q * (w / 2.0 + 0.011), 0, rm.size.z / 2.0)
		r.visibility_range_end = 25.0
		g.add_child(r)


func rug(x0: float, y0: float, x1: float, y1: float, mat := "teppich") -> void:
	s.box(x0, y0, z, x1, y1, z + 0.012, mat, false)


## Bunter Holzklotz, den man greifen und werfen kann.
func block(x: float, y: float, h: float, size: Vector3, mat: String, deg := 0.0) -> void:
	var b := RigidBody3D.new()
	b.mass = maxf(0.05, size.x * size.y * size.z * 600.0)
	b.collision_layer = 4
	b.collision_mask = 1 | 2 | 4
	b.sleeping = true
	var cs := CollisionShape3D.new()
	var sh := BoxShape3D.new()
	sh.size = size
	cs.shape = sh
	b.add_child(cs)
	var m := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	bm.material = StadtMaterials.get_mat(mat)
	m.mesh = bm
	m.visibility_range_end = 14.0
	b.add_child(m)
	b.position = s.v(x, y, z + h + size.y / 2.0)
	b.rotation.y = deg_to_rad(deg)
	s.loose.append(b)
	s.into.add_child(b)


# --- 2. OG: Familie ---------------------------------------------------------------------------------
func _family_kitchen() -> void:
	s.probe(0.35, 0.45, z, 7.28, 5.68, c)
	s.probe(7.46, 0.45, z, 11.38, 5.68, c)
	light("ceiling_fan", 3.4, 2.9, 1.6, 8.0, 1.0)
	light("hanging_industrial_lamp", 9.1, 2.55, 1.5, 7.0, 1.4)
	# Wohnen
	rug(1.0, 1.35, 4.3, 4.5, "teppich_blau")
	put("Sofa_01", 0.95, 2.9, 0, 90, {"scale": 1.3})
	put("throw_pillows_01", 0.98, 2.35, 0.50, 80, {"only": ["pillow01"], "mass": 0.4, "scale": 0.8})
	put("throw_pillows_01", 0.98, 3.5, 0.50, 105, {"only": ["pillow02"], "mass": 0.4, "scale": 0.8})
	put("coffee_table_round_01", 2.5, 2.9, 0.012, 20, {"scale": 0.8})
	put("tea_set_01", 2.62, 2.7, 0.405, 40, {"only": ["cup_small_01"], "mass": 0.25})
	put("office_notepads", 2.35, 3.05, 0.405, 15, {"only": ["_a4_a"], "solid": false})
	put("Ottoman_01", 2.9, 4.55, 0, 12, {"scale": 0.8, "mass": 7.0})
	put("ArmChair_01", 4.35, 4.1, 0, -135)
	put("drawer_cabinet", 6.15, 5.42, 0, 0)
	put("television_02", 6.15, 5.40, 0.79, 0, {"scale": 1.2})
	put("gaming_console", 5.72, 5.36, 0.79, 0, {"scale": 0.8})
	put("gamepad", 5.4, 4.6, 0, 200, {"solid": false})
	put("wooden_bookshelf_worn", 1.6, 5.38, 0, 0)
	s._books(1.6, 5.38, z, 0, 61)
	put("pachira_aquatica_01", 0.85, 0.95, 0.30, 0, {"only": ["_bark_d", "_leaves_d"], "scale": 0.8, "solid": false})
	put("planter_pot_clay", 0.85, 0.95, 0, 0, {"scale": 1.15})
	put("dirty_football", 4.9, 2.2, 0, 0, {"mass": 0.43})
	put("mantel_clock_01", 1.6, 5.38, 1.92, 0)
	for w in [["hanging_picture_frame_01", 0.33, 2.3, 1.75, 90], ["hanging_picture_frame_02", 0.33, 3.0, 1.85, 90], ["hanging_picture_frame_03", 0.33, 3.7, 1.75, 90]]:
		wall(w[0], w[1], w[2], w[3], w[4])
	# Essplatz und Küche
	for q in [[8.45, 1.95, 90], [8.45, 2.65, 90], [9.75, 1.95, -90], [9.75, 2.65, -90], [9.1, 1.35, 180]]:
		put("painted_wooden_chair_01", q[0], q[1], 0, q[2] + 5, {"mass": 4.0})
	put("wooden_bowl_01", 9.1, 2.3, 0.752, 0, {"mass": 0.5, "scale": 1.2})
	put("bananas", 9.1, 2.3, 0.80, 30, {"mass": 0.4})
	put("stationery_supplies", 9.15, 2.95, 0.752, 90, {"solid": false})
	picture("kind_2", 9.0, 2.75, 0.7535, 0.297, 0.21, 80, -90)
	for q in [[8.85, 1.95], [9.36, 2.0]]:
		put("tea_set_01", q[0], q[1], 0.752, 0, {"only": ["plate_large_circular_03"]})
		put("croissant", q[0], q[1], 0.768, q[0] * 90, {"mass": 0.08})
	put("electric_stove", 11.08, 1.83, 0, -90)
	put("pot_enamel_01", 11.14, 1.95, 0.865, -60, {"mass": 1.4})
	put("wooden_spoon", 11.0, 2.35, 0.905, 80, {"mass": 0.05})
	put("vintage_electric_kettle", 11.15, 1.25, 0.905, -60, {"mass": 1.0})
	put("vintage_microwave", 11.12, 0.92, 0.905, -90, {"scale": 0.48})
	put("wooden_cutting_board", 11.1, 2.45, 0.905, -85, {"mass": 0.6})
	put("yellow_onion", 11.08, 2.45, 0.945, 0, {"mass": 0.12})
	put("all_purpose_cleaner", 11.24, 3.28, 0.905, -90, {"mass": 0.8, "scale": 0.8})
	put("painted_wooden_shelves", 7.63, 0.95, 0, 90)
	put("wicker_basket_02", 7.62, 0.95, 0.50, 90, {"only": ["_base"], "scale": 0.9})
	put("ceramic_vase_02", 7.62, 0.95, 0.82, 0)
	# Kühlschrankinhalt und Kinderbild an der Tür (hängt am Türblatt, öffnet also mit)
	put("wine_bottles_01", 7.92, 5.45, 0.729, 0, {"only": ["alsace"], "mass": 1.2})
	put("lemon", 8.1, 5.42, 1.029, 0, {"mass": 0.1})
	put("lemon", 8.2, 5.46, 1.029, 80, {"mass": 0.1})
	put("strawberry_chocolate_cake", 8.05, 5.45, 0.429, 30, {"scale": 0.9})
	put("food_apple_01", 7.95, 5.4, 1.029, 0, {"mass": 0.15, "scale": 0.85})
	for m: Movable in s.movables:
		var n := String(m.target.name)
		if n.contains("kuehltuer_emaille_mint"):
			var p := picture("kind_1", 0, 0, 0, 0.31, 0.22)
			p.get_parent().remove_child(p)
			m.target.add_child(p)
			p.position = Vector3(0.26, 0.98, 0.0765)
			p.rotation.z = 0.05
	wall("wall_clock", 8.6, 5.69, 2.3, 0)
	# Flur
	s.probe(0.35, 5.86, z, 11.38, 7.48, c)
	for x in [2.2, 8.2]:
		light("modern_ceiling_lamp_01", x, 6.65, 1.1, 6.0)
	put("painted_wooden_bench", 5.75, 7.2, 0, 0, {"scale": 0.8})
	put("rubber_boots", 3.2, 7.25, 0, 10, {"mass": 1.0, "scale": 0.75})
	put("rubber_boots", 3.55, 7.25, 0, -8, {"mass": 1.0})
	put("baseball_bat", 8.0, 7.42, 0, 0, {"solid": false})
	picture("kind_3", 8.8, 7.494, 1.55, 0.42, 0.30)
	picture("kind_2", 9.35, 7.494, 1.48, 0.42, 0.30, 0.0)
	wall("hanging_picture_frame_02", 5.75, 7.49, 1.75, 0)
	wall("ornate_mirror_01", 0.33, 6.67, 1.6, 90)


func _kids() -> void:
	s.probe(11.56, 0.45, z, 14.26, 5.84, c)
	light("modern_ceiling_lamp_01", 12.9, 3.6, 1.4, 6.5)
	rug(12.0, 1.7, 13.75, 4.0, "teppich_rot")
	put("SchoolDesk_01", 13.92, 1.75, 0, -90, {"scale": 0.85})
	put("painted_wooden_stool", 13.35, 1.75, 0, 10, {"mass": 3.0, "scale": 0.75})
	put("desk_lamp_arm_01", 14.05, 2.0, 0.748, -100, {"scale": 0.6})
	put("alarm_clock_01", 11.75, 1.95, 0.772, 70, {"mass": 0.3})
	put("rubber_duck_toy", 11.75, 0.85, 0.772, 60, {"mass": 0.1, "scale": 0.7})
	put("dutch_ship_medium", 11.74, 1.4, 0.772, 0, {"scale": 0.022, "solid": false})
	put("bronze_whale_statue", 11.75, 1.02, 0.42, 90, {"scale": 0.2, "mass": 0.6})
	put("book_encyclopedia_set_01", 11.72, 1.78, 0.42, 90, {"solid": false})
	put("football", 13.7, 4.35, 0, 0, {"mass": 0.43, "only": ["inflated"]})
	# Bauklötze: Burg auf dem Teppich, einige verstreut
	var col := ["lack_rot", "lack_blau", "kiefer", "emaille_mint", "stoff_ocker"]
	for i in 4:
		block(12.9 + (i % 2) * 0.16, 3.05 + (i / 2) * 0.16, 0.012, Vector3(0.06, 0.12, 0.06), col[i])
	block(12.98, 3.05, 0.132, Vector3(0.24, 0.04, 0.06), "kiefer")
	block(12.98, 3.21, 0.132, Vector3(0.24, 0.04, 0.06), "lack_rot")
	block(12.98, 3.13, 0.172, Vector3(0.08, 0.08, 0.20), "lack_blau")
	block(12.98, 3.13, 0.252, Vector3(0.06, 0.06, 0.06), "lack_rot", 20)
	for i in 9:
		block(12.3 + fmod(i * 0.47, 1.2), 2.0 + fmod(i * 0.61, 0.85), 0.012, Vector3(0.06, 0.06, [0.06, 0.12, 0.18][i % 3]), col[(i * 3) % 4], i * 47)
	for q in [["kind_1", 14.262, 2.55, 1.5, 0.42, 0.30], ["kind_3", 14.262, 1.95, 1.62, 0.42, 0.30], ["kind_2", 14.262, 1.4, 1.48, 0.42, 0.30]]:
		picture(q[0], q[1], q[2], q[3], q[4], q[5], -90)


func _parents() -> void:
	s.probe(4.06, 7.66, z, 11.38, 11.56, c)
	light("modern_ceiling_lamp_01", 7.7, 9.6, 1.6, 8.0)
	rug(8.4, 8.5, 11.0, 11.0, "teppich")
	for y in [8.65, 10.85]:
		put("ClassicNightstand_01", 11.12, y, 0, -90)
	put("desk_lamp_arm_01", 11.12, 8.65, 0.70, -90, {"scale": 0.7})
	put("standing_picture_frame_01", 11.15, 10.8, 0.70, -90, {"mass": 0.3})
	put("painted_wooden_table", 4.55, 9.6, 0, 90)
	put("SchoolChair_01", 5.25, 9.6, 0, -90, {"mass": 4.0})
	put("classic_laptop", 4.55, 9.6, 0.965, 90)
	put("office_notepads", 4.55, 10.1, 0.966, 75, {"only": ["_note_stack"], "solid": false})
	put("stationery_supplies", 4.42, 9.1, 0.966, 90, {"only": ["_pencilcup"], "solid": false})
	put("mid_century_lounge_chair", 5.0, 11.0, 0, 125)
	put("potted_plant_01", 6.95, 11.1, 0, 200)
	put("wicker_basket_01", 8.0, 7.95, 0, 0, {"scale": 1.1})
	wall("fancy_picture_frame_01", 11.39, 9.75, 1.85, -90, 1.2)
	wall("hanging_picture_frame_03", 4.05, 9.0, 1.75, 90)
	wall("ornate_mirror_01", 5.4, 7.65, 1.65, 180, 1.2)
	put("drawer_cabinet", 5.35, 7.92, 0, 180)


func _family_bath() -> void:
	s.probe(0.35, 7.66, z, 3.88, 11.56, c)
	light("modern_ceiling_lamp_01", 2.1, 9.6, 1.4, 6.0)
	wall("ornate_mirror_01", 3.88, 9.75, 1.85, -90, 1.2)
	put("rubber_duck_toy", 0.86, 9.78, 0.61, 20, {"mass": 0.1, "scale": 0.45})
	put("rubber_duck_toy", 1.35, 10.2, 0, 70, {"mass": 0.1, "scale": 0.45})
	put("all_purpose_cleaner", 0.5, 8.2, 0.85, 90, {"mass": 0.8})
	put("wicker_basket_02", 3.55, 10.5, 0, -90, {"scale": 1.5})
	rug(1.4, 9.9, 2.1, 11.1, "stoff_weiss")
	put("potted_plant_04", 1.75, 11.75, 0.85, 0, {"mass": 0.8})


# --- 3. OG: Malerin ---------------------------------------------------------------------------------
func _studio() -> void:
	s.probe(0.35, 0.45, z, 7.28, 7.48, c)
	for x in [1.9, 5.0]:
		light("hanging_industrial_lamp", x, 2.6, 1.7, 8.0, 1.4)
	light("hanging_industrial_lamp", 3.6, 6.6, 1.3, 7.0, 1.4)
	light("hanging_industrial_lamp", 8.9, 6.65, 1.0, 6.0, 1.4)
	# Bilder auf den Staffeleien (Neigung der Staffelei 10 Grad)
	for q in [["gemaelde_1", 2.45, 1.75, 0.35, 0.95, 0.68], ["gemaelde_6", 6.45, 1.75, -0.75, 0.70, 0.86], ["gemaelde_2", 2.1, 4.9, 2.5, 0.86, 0.65]]:
		var f := Vector2(sin(q[3]), -cos(q[3])) # Richtung zur Malerin (Hauskoordinaten)
		var d: float = 0.02 - (0.85 + q[5] / 2.0) * tan(deg_to_rad(10))
		canvas(q[0], q[1] + f.x * d, q[2] + f.y * d, 0.85 + q[5] / 2.0, q[4], q[5], rad_to_deg(q[3]), -10)
	# Arbeitstisch voller Material
	put("spray_paint_bottles", 4.1, 3.45, 0.86, 20, {"mass": 0.4})
	put("spray_paint_bottles", 4.35, 3.55, 0.86, 100, {"mass": 0.4})
	put("chemistry_set", 5.7, 3.55, 0.86, 180, {"only": ["_bottle_dark_a", "_beaker_med", "_beaker_large"], "solid": false})
	put("horse_statue_01", 5.1, 3.5, 0.86, 200, {"mass": 0.8})
	put("industrial_pipe_lamp", 5.95, 3.3, 0.86, 200)
	put("wooden_bowl_02", 4.7, 3.1, 0.86, 0, {"mass": 0.2})
	put("stationery_supplies", 4.4, 3.05, 0.86, 30, {"solid": false})
	put("brass_vase_03", 5.4, 3.0, 0.86, 0, {"mass": 0.6})
	put("food_apple_01", 5.25, 3.0, 0.86, 0, {"mass": 0.15, "scale": 0.85})
	put("lemon", 5.18, 3.12, 0.86, 40, {"mass": 0.1})
	for q in [[3.95, 3.0, 12], [4.85, 3.4, -20]]:
		picture("gemaelde_6", q[0], q[1], 0.8625, 0.24, 0.30, q[2], -90)
	put("metal_stool_02", 4.4, 2.45, 0, 0, {"mass": 4.0})
	put("metal_stool_02", 2.9, 1.0, 0, 40, {"mass": 4.0})
	put("wooden_stool_01", 5.9, 1.25, 0, 30, {"mass": 3.0, "scale": 0.9})
	put("marble_bust_01", 0.75, 3.35, 0.915, 60)
	put("vintage_video_camera", 0.75, 4.0, 0.915, 90, {"mass": 1.0})
	put("wooden_ladder", 0.55, 4.75, 0, 90, {"solid": false})
	put("sofa_02", 4.6, 7.05, 0, 0, {"scale": 1.1})
	put("industrial_coffee_table", 4.55, 6.05, 0, 0, {"scale": 0.72})
	put("tea_set_01", 4.5, 6.0, 0.465, 10, {"only": ["cup_small_01"], "mass": 0.25})
	put("boombox", 6.6, 0.55, 0.78, 200, {"scale": 0.7, "mass": 2.0})
	put("potted_plant_01", 3.0, 7.1, 0, 60)
	put("anthurium_botany_01", 0.8, 0.85, 0.30, 0, {"only": ["_a"], "solid": false, "scale": 1.2})
	put("planter_pot_clay", 0.8, 0.85, 0, 0, {"scale": 1.1})
	put("folding_wooden_stool", 1.3, 5.75, 0, 20, {"mass": 2.0})
	# fertige Bilder an der Ziegelwand
	canvas("gemaelde_3", 0.33, 1.7, 1.75, 0.78, 0.82, 90)
	canvas("gemaelde_4", 7.29, 2.6, 1.6, 0.92, 1.0, -90)
	canvas("gemaelde_5", 4.6, 7.49, 1.72, 1.25, 0.96, 0)
	canvas("gemaelde_1", 7.12, 4.95, 0.36, 0.95, 0.68, -90, -12)


func _loft() -> void:
	s.probe(7.46, 0.45, z, 11.38, 5.68, c)
	light("hanging_industrial_lamp", 10.0, 2.45, 1.6, 7.0, 1.4)
	for q in [[9.4, 2.05, 90], [9.4, 2.85, 90], [10.6, 2.05, -90], [10.6, 2.85, -90]]:
		put("metal_stool_02", q[0], q[1], 0, q[2], {"mass": 4.0})
	put("electric_stove", 7.76, 2.22, 0, 90)
	put("brass_pan_01", 7.72, 2.1, 0.865, 200, {"mass": 1.0})
	put("wine_bottles_01", 7.6, 2.75, 0.905, 0, {"only": ["burgundy"], "mass": 1.2})
	put("wine_bottles_01", 10.05, 2.4, 0.75, 0, {"only": ["bordeaux"], "mass": 1.2})
	put("wooden_candlestick", 9.95, 2.05, 0.75, 0)
	put("vintage_electric_kettle", 7.7, 3.2, 0.905, 60, {"mass": 1.0})
	put("chinese_cabinet", 10.55, 5.4, 0, 0, {"scale": 0.85})
	put("strawberry_chocolate_cake", 7.98, 5.45, 0.729, 0)
	put("wine_bottles_01", 7.85, 5.45, 0.429, 0, {"only": ["champagne"], "mass": 1.2})
	put("wine_bottles_01", 8.05, 5.45, 0.429, 0, {"only": ["alsace"], "mass": 1.2})
	put("lemon", 7.95, 5.45, 1.029, 0, {"mass": 0.1})
	put("potted_plant_02", 9.6, 0.80, 0, 0, {"mass": 9.0})
	canvas("gemaelde_6", 11.39, 2.45, 1.7, 0.98, 1.2, -90)


func _music() -> void:
	s.probe(11.56, 0.45, z, 14.26, 5.84, c)
	light("modern_ceiling_lamp_01", 12.9, 3.0, 1.5, 6.5)
	rug(12.0, 1.4, 13.6, 4.6, "teppich")
	put("wooden_stool_01", 13.2, 3.3, 0.012, 0, {"mass": 3.0})
	put("mantel_clock_01", 14.08, 3.0, 1.25, -90)
	put("brass_candleholders", 14.08, 3.75, 1.25, -90, {"only": ["_02"], "scale": 0.7})
	put("vintage_grandfather_clock_01", 12.0, 5.62, 0, 0)
	put("ArmChair_01", 13.6, 5.1, 0, -30)
	put("Ukulele_01", 11.95, 2.2, 0, 90, {"mass": 0.6})
	put("cassette_player", 11.7, 1.6, 1.02, 90)
	for r in 4:
		for q in (3 if r != 2 else 1):
			put("book_encyclopedia_set_01", 11.70, 0.9 + q * 0.30, 0.09 + r * 0.363, 90, {"solid": false})
	wall("fancy_picture_frame_02", 14.27, 1.4, 1.7, -90)


func _bedroom() -> void:
	s.probe(4.06, 7.66, z, 7.58, 11.56, c)
	light("modern_ceiling_lamp_01", 5.9, 9.7, 1.2, 6.0)
	rug(4.9, 8.5, 7.0, 10.6, "teppich")
	put("wooden_crate_01", 4.4, 10.35, 0, 90)
	put("industrial_pipe_lamp", 4.4, 10.35, 0.36, 60)
	put("vintage_suitcase", 4.35, 8.0, 0, 140, {"only": ["_01_bottom", "_01_clasp", "_01_handle", "_01_top"]})
	put("painted_wooden_cabinet_02", 7.27, 10.2, 0, -90, {"scale": 0.8})
	put("painted_wooden_chair_02", 7.1, 11.1, 0, -120, {"mass": 4.0, "scale": 0.8})
	canvas("gemaelde_2", 4.05, 9.35, 1.7, 1.1, 0.83, 90)


func _darkroom() -> void:
	for q in [[10.6, 9.6, 2.3], [8.4, 8.9, 2.5]]: # Rotlicht
		var l := OmniLight3D.new()
		l.position = s.v(q[0], q[1], z + q[2])
		l.light_color = Color(1.0, 0.10, 0.04)
		l.light_energy = 1.7
		l.omni_range = 5.0
		l.shadow_enabled = true # sonst scheint es rot durch die Wände
		l.light_size = 0.05
		l.set_meta("shadow", true)
		s.lamps.append(l)
		s.add_child(l)
		put("caged_hanging_light", q[0], q[1], 3.1, 0, {"mode": "ceil", "scale": 0.8})
	for i in 14: # Abzüge auf den Leinen
		var row := i / 7
		var t := 0.10 + (i % 7) * 0.13
		var u := 0.05 + t * 0.9
		var h := 2.12 - 0.24 * u * (1.0 - u) - 0.115
		picture("abzuege", 9.4 - 1.65 + 3.63 * u, 9.0 + row * 0.7, h, 0.17, 0.23, (i * 37) % 11 - 5, 0, Rect2((i * 3 % 4) * 0.25, (i % 2) * 0.5, 0.25, 0.5))
	picture("abzuege", 11.07, 8.98, 0.93, 0.17, 0.23, 5, -90, Rect2(0.25, 0, 0.25, 0.5))
	put("chemistry_set", 11.25, 8.9, 1.578, -90, {"solid": false, "only": ["_bottle_dark_a", "_beaker_large", "_beaker_med", "_beaker_small"]})
	put("chemistry_set", 11.25, 10.3, 1.578, -90, {"solid": false})
	put("Camera_01", 11.0, 9.75, 0.90, -60, {"mass": 0.6})
	for q in 3:
		put("cardboard_box_01", 11.05, 8.4 + q * 0.95, 0.276, 90 + q * 6, {"scale": 0.75})
	put("steel_frame_shelves_01", 8.03, 10.6, 0, 90, {"scale": 0.1})
	put("filmstrip_projector_8mm", 8.05, 10.35, 1.147, 90, {"solid": false})
	put("vintage_video_camera", 8.05, 10.9, 1.147, 90, {"mass": 1.0})
	put("vintage_suitcase", 8.1, 8.6, 0, 90, {"only": ["_02_bottom", "_02_clasp", "_02_handle", "_02_top"]})
	put("metal_stool_02", 10.35, 10.7, 0, 0, {"mass": 4.0})


func _loft_bath() -> void:
	s.probe(0.35, 7.66, z, 3.88, 11.56, c)
	light("modern_ceiling_lamp_01", 2.1, 9.4, 1.4, 6.0)
	wall("ornate_mirror_01", 3.88, 9.9, 1.85, -90, 1.2)
	put("side_table_01", 3.6, 10.7, 0, -90)
	put("potted_plant_04", 3.6, 10.7, 0.55, 0, {"mass": 0.8})
	rug(1.4, 10.6, 2.2, 11.2, "stoff_weiss")
