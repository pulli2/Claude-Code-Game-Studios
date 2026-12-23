class_name StadtHof
extends RefCounted
## Außenanlage hinter dem Haus: Boden, Möbel, Pflanzen, Licht und alles, was auf Bedienen reagiert.
## Geometrie aus blender/hof.py, gleiche Hauskoordinaten wie street.gd (Hof von y = 12 bis 27).

const WALLS := [[-0.15, 12.0, 0.15, 27.0], [14.45, 12.0, 14.75, 27.0], [0.15, 27.0, 14.45, 27.3]]
const BEDS := [[0.15, 18.75, 0.95, 22.6], [13.65, 18.75, 14.45, 22.4], [3.95, 26.25, 11.0, 27.0]]
const FIRE := Vector2(7.425, 24.2)

var s: Node3D
var hof: Node3D
var lights: Array[Light3D] = []
var bulbs: Array[StandardMaterial3D] = []
var fire: Node3D
var fire_light: OmniLight3D
var water: Node3D
var lit := true
var _r := RandomNumberGenerator.new()


func _init(street: Node3D) -> void:
	s = street
	_r.seed = 11
	hof = (load("res://assets/haus/hof.glb") as PackedScene).instantiate() as Node3D
	hof.name = "Hof"
	s.yard_side.add_child(hof)
	s._dress(hof, true)
	_ground()
	_furniture()
	_shed()
	_beds()
	_grass()
	_ivy()
	_lights()
	_pump()
	_fire()


func _ground() -> void:
	s.box(0.15, 12.0, -0.4, 14.45, 18.6, -0.02, "pflaster")
	s.box(0.15, 18.6, -0.4, 14.45, 27.0, -0.035, "rasen")
	for q in [[-39.0, 12.0, -0.15, 36.0], [14.75, 12.0, 53.0, 36.0], [-0.15, 27.3, 14.75, 36.0]]: # Nachbargrundstücke
		s.box(q[0], q[1], -0.4, q[2], q[3], -0.05, "rasen")
	for q in [[-5.0, 17.0, 40, 0.5], [18.5, 20.0, 200, 0.45], [-9.5, 23.0, 90, 0.55], [23.0, 15.8, 10, 0.4], [5.0, 31.8, 300, 0.5], [13.2, 32.5, 70, 0.42], [-14.0, 31.0, 150, 0.5], [32.0, 24.0, 20, 0.55]]:
		s.pflanze("linde_strasse_a" if q[2] % 20 else "ahorn_strasse_b", q[0], q[1], -0.05, q[2], q[3] * 1.7)
	s.probe(0.2, 12.05, -0.3, 14.4, 26.95, 7.0, false)


func _furniture() -> void:
	# Laube mit gedecktem Tisch
	s.put("wooden_picnic_table", 3.35, 13.75, -0.02, 90)
	s.put("wicker_basket_01", 3.1, 13.75, 0.735, 20)
	for i in 4:
		s.put("food_apple_01", 3.04 + (i % 2) * 0.11, 13.70 + (i / 2) * 0.1, 0.765, i * 80, {"scale": 0.85, "mass": 0.15})
	s.put("tea_set_01", 3.75, 13.62, 0.735, 30, {"only": ["teapot_01"], "mass": 0.7})
	for q in [[2.5, 13.55], [4.2, 13.95], [2.65, 14.0], [4.1, 13.5]]:
		s.put("tea_set_01", q[0], q[1], 0.735, q[0] * 90, {"only": ["cup_small_01"], "mass": 0.25})
	s.put("painted_wooden_bench", 1.0, 14.6, -0.02, 90)
	s.put("potted_plant_01", 5.55, 12.6, -0.02, 30)
	s.put("garden_hose_wall_mounted_01", 6.25, 12.0, 1.05, 180, {"mode": "wall"})
	s.put("watering_can_metal_01", 5.95, 12.55, -0.02, 70, {"mass": 1.2})
	# Sitzplatz unter dem Schirm
	s.put("outdoor_table_chair_set_01", 10.4, 16.0, -0.02, 0, {"only": ["_table"]})
	for q in [[9.55, 16.05, 95], [11.2, 15.8, -80], [10.5, 16.95, 185]]:
		s.put("outdoor_table_chair_set_01", q[0], q[1], -0.02, q[2], {"only": ["_chair_01"], "mass": 4.0})
	# Pflaster: Töpfe, Werkzeug, Fässer
	for q in [["planter_box_03", 9.35, 12.45, 180], ["planter_box_02", 1.35, 18.05, 0], ["planter_box_02", 12.6, 18.05, 0]]:
		s.put(q[0], q[1], q[2], -0.02, q[3])
	for q in [[1.05, 18.05], [1.65, 18.05], [12.3, 18.05], [12.9, 18.05]]:
		s.put("flower_empodium", q[0], q[1], 0.40, q[0] * 70, {"only": ["_a_LOD0"], "scale": 1.3, "solid": false})
	s.put("wine_barrel_01", 0.62, 12.62, -0.02, 20)
	s.put("wooden_bucket_01", 12.6, 16.75, -0.02, 30, {"mass": 1.5})
	s.put("rubber_boots", 8.75, 12.45, -0.02, 170, {"only": ["_boots_l", "_boots_r"], "mass": 1.0})
	s.put("wooden_broom", 14.05, 14.5, 0.02, 90, {"solid": false}).rotate(Vector3.BACK, -0.20)
	s.put("football", 4.9, 20.3, -0.03, 0, {"mass": 0.43, "only": ["football_inflated"]})
	for q in [["planter_pot_clay", 6.05, 17.95, 1.2], ["planter_pot_clay", 8.8, 17.95, 1.2], ["planter_pot_clay", 5.6, 18.05, 0.9], ["planter_pot_clay", 14.05, 17.9, 1.1]]:
		s.put(q[0], q[1], q[2], -0.02, q[1] * 60, {"scale": q[3], "mass": 3.0})
		plant("flower_gazania", ["_h_LOD0", "_g_LOD0"][int(q[1]) % 2], q[1], q[2], 0.17 * q[3], 1.5)
	s.box(8.97, 12.19, 0.30, 9.73, 12.71, 0.68, "erde", false) # Kübel an der Hauswand
	for i in 3:
		plant("fern_02", ["_b", "_c", "_a"][i], 9.13 + i * 0.22, 12.45, 0.67, 0.6)
	# Feuerplatz
	s.put("stone_fire_pit", FIRE.x, FIRE.y, -0.012, 0, {"solid": false})
	s.put("painted_wooden_bench", FIRE.x + 1.45, FIRE.y + 0.75, -0.012, -62)
	s.put("painted_wooden_bench", FIRE.x - 0.7, FIRE.y + 1.45, -0.012, 26)
	s.put("tree_stump_01", FIRE.x + 1.25, FIRE.y - 0.95, -0.03, 60, {"scale": 0.36})
	s.put("wooden_axe", FIRE.x + 1.51, FIRE.y - 0.95, 0.70, 0, {"solid": false}).rotate(Vector3.BACK, PI - 0.42) # steckt im Hackklotz
	# Garten
	s.pflanze("ahorn_strasse_b", 11.4, 20.9, -0.035, 120, 0.62)
	var trunk := CylinderShape3D.new()
	trunk.radius = 0.16
	trunk.height = 3.0
	s._static(trunk, s.v(11.4, 20.9, 1.5))
	s.put("garden_gnome", 4.35, 26.0, -0.03, 25, {"scale": 0.62})
	s.put("compost_bags", 0.55, 26.85, -0.03, 0, {"only": ["_floorstacked"], "solid": false})
	s.put("wooden_bucket_02", 10.75, 25.9, -0.03, 0, {"scale": 0.8})
	s.put("garden_sprinkler_01", 9.8, 21.9, -0.02, 30, {"mass": 0.6})


## Einzelne Pflanze aus einem Pflanzen-Set, ohne Kollision.
func plant(set_name: String, part: String, x: float, y: float, z: float, size: float) -> void:
	if part == "":
		s.pflanze(set_name, x, y, z, _r.randf() * 360.0, size)
		return
	s.put(set_name, x, y, z, _r.randf() * 360.0, {"only": [part], "scale": size, "solid": false})


func _shed() -> void:
	s.put("metal_toolbox", 1.5, 26.25, 0.87, 175, {"solid": false})
	s.put("hand_plane_no4", 2.35, 26.3, 0.87, 20, {"mass": 1.5})
	s.put("wooden_hammer_01", 2.75, 26.2, 0.87, 60, {"mass": 0.5})
	s.put("seeding_tray_01", 3.05, 26.3, 0.87, 5)
	for q in [["handsaw_wood", 1.35, 1.42], ["hatchet", 2.0, 1.40], ["trowel_01", 2.35, 1.42], ["garden_gloves_01", 2.75, 1.42]]:
		_hang(q[0], q[1], 26.50, q[2])
	for q in [["planter_pot_clay", 24.85, 0.478, 0.9], ["planter_pot_clay", 25.25, 0.478, 0.8], ["metal_jerrycan", 25.7, 0.478, 0.9], ["wooden_crate_01", 25.0, 0.978, 0.7], ["watering_can_metal_01", 25.7, 0.978, 0.9],
			["planter_pot_clay", 24.8, 1.478, 0.8], ["wicker_basket_01", 25.3, 1.478, 0.8], ["vintage_oil_lamp", 25.8, 1.478, 0.5]]:
		s.put(q[0], 0.83, q[1], q[2], q[1] * 70, {"scale": q[3], "solid": false})
	s.put("rusted_spade_01", 3.38, 24.2, 0.062, 90, {"solid": false})
	s.put("wooden_stool_01", 2.6, 25.3, 0.062, 0, {"mass": 3.0})
	s.put("compost_bags", 1.0, 24.15, 0.062, 90, {"only": ["_floor"], "solid": false})
	s.put("wooden_ladder", 3.25, 26.0, 0.062, 90, {"solid": false})
	s.put("caged_hanging_light", 2.05, 25.1, 2.62, 90, {"mode": "ceil", "scale": 0.55})


## Hängt ein Werkzeug flach an die Lochwand über der Werkbank.
func _hang(n: String, x: float, y: float, z: float) -> void:
	var h: Node3D = s.put(n, x, y, z, 0, {"solid": false, "mode": "wall"})
	var a: AABB = _bounds(h)
	if a.size.x < 0.08 and a.size.z > 0.12: # hochkant quer zur Wand: drehen
		h.rotation.y = PI / 2.0
		h.position.z -= (a.size.x - 0.0) / 2.0 - a.size.x
	elif a.size.y < 0.12 and a.size.z > 0.15: # liegend: aufrichten
		h.rotation.x = PI / 2.0


func _bounds(h: Node3D) -> AABB:
	return s.bounds(h.get_child(h.get_child_count() - 1) as Node3D)


func _beds() -> void:
	# Staudenbeete an den Mauern: hinten hoch, vorn niedrig
	var tall := [["lorbeer", "", 0.42], ["hartriegel", "", 0.38], ["fern_02", "_b", 1.0], ["hasel", "", 0.27], ["periwinkle_plant", "_02_LOD0", 1.5], ["fern_02", "_c", 1.0]]
	var low := [["flower_gazania", "_h_LOD0", 1.3], ["celandine_01", "_c_LOD0", 1.2], ["flower_empodium", "_a_LOD0", 1.4], ["periwinkle_plant", "_01_LOD0", 1.0], ["flower_ursinia", "_c_LOD0", 1.3],
		["flower_gazania", "_f_LOD0", 1.3], ["fern_02", "_a", 0.8], ["flower_empodium", "_c_LOD0", 1.5], ["shrub_03", "_a", 1.2]]
	for bi in BEDS.size():
		var b: Array = BEDS[bi]
		var along: bool = b[3] - b[1] > b[2] - b[0]
		var a0: float = b[1] if along else b[0]
		var a1: float = b[3] if along else b[2]
		var t := a0 + 0.45
		var i := bi * 2
		while t < a1 - 0.3:
			var q: Array = tall[i % tall.size()]
			var back: float = (b[0] + 0.28 if bi == 0 else b[2] - 0.28) if along else b[3] - 0.27
			plant(q[0], q[1], back if along else t, t if along else back, 0.0, q[2])
			t += 0.52
			i += 1
		t = a0 + 0.2
		while t < a1 - 0.12:
			var q: Array = low[i % low.size()]
			var fr: float = (b[2] - 0.2 if bi == 0 else b[0] + 0.2) if along else b[1] + 0.2
			fr += _r.randf_range(-0.05, 0.08)
			plant(q[0], q[1], fr if along else t, t if along else fr, 0.012, q[2] * _r.randf_range(0.85, 1.15))
			t += _r.randf_range(0.12, 0.20)
			i += 1
	# Hochbeet mit Kräutern und Blumen, Frühbeet mit Setzlingen
	for i in 44:
		var q: Array = [["celandine_01", "_a_LOD0", 1.0], ["periwinkle_plant", "_04_LOD0", 1.1], ["flower_empodium", "_a_LOD0", 1.2], ["fern_02", "_d", 0.5]][i % 11 / 3]
		plant(q[0], q[1], 11.60 + (i % 11) * 0.232 + _r.randf_range(-0.03, 0.03), 23.13 + (i / 11) * 0.21 + _r.randf_range(-0.03, 0.03), 0.415, q[2] * _r.randf_range(0.85, 1.15))
	for i in 24:
		plant("calathea_orbifolia_01" if i % 3 == 0 else "celandine_01", "_e" if i % 3 == 0 else "_e_LOD0", 11.6 + (i % 8) * 0.325, 25.35 + (i / 8) * 0.28, 0.415, 0.42 if i % 3 == 0 else 0.7)
	# Wildwuchs an Mauerfüßen
	for q in [[0.35, 15.9], [14.2, 13.6], [14.25, 17.2], [0.4, 17.3], [5.9, 18.35], [9.2, 18.35], [3.75, 24.6], [3.75, 26.3], [14.2, 24.6], [11.2, 26.75]]:
		plant("fern_02", "_a", q[0], q[1], -0.02, _r.randf_range(0.6, 0.95))
		plant("grass_medium_02", "_e", q[0] + 0.1, q[1] + 0.25, -0.02, 0.8)
	for i in 40: # Löwenzahn und höhere Büschel im Rasen
		var p := _lawn_point()
		if i % 4 == 0:
			plant("dandelion_01", "_d_LOD0", p.x, p.y, -0.035, 1.0)
		else:
			plant("grass_medium_02", ["_a", "_b", "_c"][i % 3], p.x, p.y, -0.035, _r.randf_range(0.6, 0.9))


func _on_lawn(x: float, y: float) -> bool:
	if x < 0.25 or x > 14.35 or y < 18.8 or y > 26.95 or Vector2(x, y).distance_to(FIRE) < 2.12:
		return false
	for b: Array in BEDS + [[6.6, 18.6, 8.25, 22.5], [1.2, 22.85, 6.0, 23.8], [0.4, 23.6, 3.7, 26.8], [11.3, 22.85, 14.2, 24.0], [11.3, 25.05, 14.2, 26.2]]:
		if x > b[0] - 0.09 and x < b[2] + 0.09 and y > b[1] - 0.09 and y < b[3] + 0.09:
			return false
	return true


func _lawn_point() -> Vector2:
	while true:
		var p := Vector2(_r.randf_range(0.3, 14.3), _r.randf_range(18.8, 26.9))
		if _on_lawn(p.x, p.y):
			return p
	return Vector2.ZERO


static func leaf_material(dark: Color, light: Color, sway: float, tall: float) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://src/shaders/blatt.gdshader")
	m.set_shader_parameter("dark", dark)
	m.set_shader_parameter("light", light)
	m.set_shader_parameter("sway", sway)
	m.set_shader_parameter("tall", tall)
	return m


## Rasen aus Halmbüscheln (MultiMesh in Feldern, damit Verdecktes wegfällt).
func _grass() -> void:
	var meshes: Array[Mesh] = []
	for k in 3:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in 15:
			var a := _r.randf() * TAU
			var o := Vector3(_r.randf_range(-0.075, 0.075), 0, _r.randf_range(-0.075, 0.075))
			var h := _r.randf_range(0.035, 0.075)
			var side := Vector3(cos(a), 0, sin(a)) * _r.randf_range(0.0016, 0.0028)
			var bend := Vector3(-sin(a), 0, cos(a)) * _r.randf_range(0.008, 0.035)
			var mid := o + bend * 0.35 + Vector3.UP * h * 0.6
			var tip := o + bend + Vector3.UP * h
			var n := (Vector3.UP + Vector3(-sin(a), 0, cos(a)) * 0.4).normalized()
			for v: Vector3 in [o - side, o + side, mid + side * 0.8, o - side, mid + side * 0.8, mid - side * 0.8, mid - side * 0.8, mid + side * 0.8, tip]:
				st.set_normal(n)
				st.add_vertex(v)
		meshes.append(st.commit())
	var mat := leaf_material(Color(0.045, 0.095, 0.022), Color(0.21, 0.30, 0.075), 0.006, 0.07)
	for fx in 5:
		for fy in 3:
			var x0 := 0.2 + fx * 2.86
			var y0 := 18.7 + fy * 2.77
			var pts: Array[Transform3D] = []
			for i in 1150:
				var x := x0 + _r.randf() * 2.86
				var y := y0 + _r.randf() * 2.77
				if _on_lawn(x, y):
					pts.append(Transform3D(Basis(Vector3.UP, _r.randf() * TAU).scaled(Vector3(1, _r.randf_range(0.7, 1.25), 1)), s.v(x, y, -0.037)))
			_multi(meshes[(fx + fy) % 3], mat, pts, 26.0)


func _multi(mesh: Mesh, mat: Material, pts: Array[Transform3D], far: float) -> void:
	if pts.is_empty():
		return
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	mm.instance_count = pts.size()
	for i in pts.size():
		mm.set_instance_transform(i, pts[i])
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if far < 30.0 else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	mi.visibility_range_end = far
	s.yard_side.add_child(mi)


## Efeu: Ranken wachsen als Zufallswege über Mauern, Rückwand und Laube.
func _ivy() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rim := [Vector3(0, 0.055, 0.004), Vector3(-0.016, 0.026, 0.008), Vector3(-0.042, 0.022, 0.0), Vector3(-0.026, 0.0, 0.007), Vector3(-0.030, -0.026, 0.0), Vector3(0, -0.018, 0.009),
		Vector3(0.030, -0.026, 0.0), Vector3(0.026, 0.0, 0.007), Vector3(0.042, 0.022, 0.0), Vector3(0.016, 0.026, 0.008)]
	for i in rim.size():
		var a: Vector3 = rim[i]
		var b: Vector3 = rim[(i + 1) % rim.size()]
		for v: Vector3 in [Vector3(0, 0, 0.013), b, a]:
			st.set_normal((Vector3(v.x * 7.0, v.y * 5.0, 1.0)).normalized())
			st.add_vertex(v)
	var leaf := st.commit()
	var mat := leaf_material(Color(0.040, 0.105, 0.026), Color(0.20, 0.33, 0.085), 0.003, 0.05)
	# Fläche: Ursprung, Laufrichtung, Normale, Breite, Höhe, Startpunkte, Ranken je Start
	for w in [[Vector3(0.155, 0, -19.0), Vector3(0, 0, -1), Vector3(1, 0, 0), 7.6, 2.35, [0.6, 2.2, 3.1, 5.4, 6.8], 9], [Vector3(14.445, 0, -26.8), Vector3(0, 0, 1), Vector3(-1, 0, 0), 8.0, 2.35, [0.7, 1.7, 4.4, 7.0], 8],
			[Vector3(4.0, 0, -26.995), Vector3(1, 0, 0), Vector3(0, 0, 1), 10.2, 2.35, [0.8, 2.4, 3.3, 6.0, 8.8], 9], [Vector3(0.155, 0, -12.2), Vector3(0, 0, -1), Vector3(1, 0, 0), 6.0, 2.35, [2.8, 4.4], 7],
			[Vector3(8.6, 0, -12.005), Vector3(1, 0, 0), Vector3(0, 0, -1), 6.0, 6.8, [5.4, 5.8], 14]]:
		var pts: Array[Transform3D] = []
		for start: float in w[5]:
			for k in int(w[6]) * 2:
				var u := start + _r.randf_range(-0.15, 0.15)
				var h := 0.02
				var a := _r.randf_range(-0.9, 0.9)
				var reach: float = w[4] * _r.randf_range(0.45, 1.05)
				var walked := 0.0
				while walked < reach * 1.25 and h < w[4]:
					a = clampf(a + _r.randf_range(-0.42, 0.42), -1.35, 1.35)
					u += sin(a) * 0.05
					h += cos(a) * 0.05
					walked += 0.05
					if u < 0.05 or u > w[3] or h < 0.0:
						break
					var wide := 0.13 * (1.0 - walked / reach * 0.65)
					for j in 4:
						_leaf(pts, w[0] + w[1] * (u + _r.randf_range(-wide, wide)) + Vector3.UP * (h + _r.randf_range(-wide, wide)) + w[2] * _r.randf_range(0.01, 0.07), w[2], 0.72)
		_multi(leaf, mat, pts, 45.0)
	var pts: Array[Transform3D] = [] # Weinlaub auf der Laube
	for k in 60:
		var x := _r.randf_range(0.7, 6.0)
		var y := _r.randf_range(12.1, 15.9)
		var a := _r.randf() * TAU
		for i in 55:
			a += _r.randf_range(-0.5, 0.5)
			x += cos(a) * 0.05
			y += sin(a) * 0.05
			if x < 0.5 or x > 6.2 or y < 12.05 or y > 16.1:
				break
			for j in 2:
				_leaf(pts, s.v(x + _r.randf_range(-0.07, 0.07), y + _r.randf_range(-0.07, 0.07), 2.93 + _r.randf_range(-0.02, 0.09)), Vector3.UP, 1.1)
			if _r.randf() < 0.035: # herabhängende Triebe
				for j in _r.randi_range(4, 11):
					_leaf(pts, s.v(x + _r.randf_range(-0.03, 0.03), y + _r.randf_range(-0.03, 0.03), 2.86 - j * 0.055), Vector3(_r.randf_range(-1, 1), 0.3, _r.randf_range(-1, 1)).normalized(), 1.0)
	for post in [0.85, 3.35, 5.85]:
		for i in 260:
			var h := _r.randf() * 2.7
			var a := h * 3.1 + _r.randf_range(-0.5, 0.5)
			_leaf(pts, s.v(post + cos(a) * 0.09, 15.5 + sin(a) * 0.09, h), Vector3(cos(a), 0.2, -sin(a)).normalized(), 0.85)
	_multi(leaf, leaf_material(Color(0.055, 0.130, 0.024), Color(0.27, 0.40, 0.085), 0.006, 0.05), pts, 45.0)


func _leaf(pts: Array[Transform3D], at: Vector3, n: Vector3, size := 1.0) -> void:
	var up := Vector3.UP if absf(n.y) < 0.9 else Vector3.FORWARD
	var b := Basis.looking_at(-n, up)
	b = b * Basis(Vector3.BACK, _r.randf_range(-2.6, 2.6) if absf(n.y) > 0.9 else PI + _r.randf_range(-0.8, 0.8)) * Basis(Vector3.RIGHT, _r.randf_range(-0.6, 0.35)) * Basis(Vector3.UP, _r.randf_range(-0.5, 0.5))
	pts.append(Transform3D(b.scaled(Vector3.ONE * _r.randf_range(0.7, 1.25) * size), at))


# --- Licht, Wasser, Feuer -----------------------------------------------------------------------------
func _lights() -> void:
	for q in [[6.35, 12.0, 2.35], [8.62, 12.0, 2.35]]:
		s.put("industrial_wall_lamp", q[0], q[1], q[2], 180, {"mode": "wall"})
		_light(q[0], q[1] + 0.42, q[2] - 0.05, 1.6, 6.5, true)
	_light(2.05, 25.1, 2.0, 1.0, 4.0, false)
	for q in [6.67, 8.18]:
		_light(q, 18.6, 2.35, 0.5, 3.5, false)
	# Lichterketten: Laube und über den Hof
	var runs := [[[0.6, 15.45, 2.5], [6.1, 15.45, 2.5], 14, 0.16], [[0.8, 12.15, 2.5], [5.95, 15.4, 2.5], 14, 0.2], [[5.95, 12.15, 2.5], [0.8, 15.4, 2.5], 14, 0.2],
		[[6.2, 12.1, 4.3], [14.4, 17.9, 2.4], 20, 0.35], [[6.1, 15.5, 2.7], [14.4, 13.4, 2.4], 18, 0.35]]
	for r: Array in runs:
		_string(r[0], r[1], r[2], r[3])
	_light(3.35, 13.8, 2.2, 0.9, 5.0, false)
	_light(10.4, 14.9, 2.7, 0.6, 5.5, false)
	for m: Movable in s.movables:
		if String(m.target.name).contains("lichtschalter"):
			m.set_amount(1.0)
			m.used.connect(set_lights)
			var plate := m.target.get_parent()
			plate.set_meta("schalter", m)


func _light(x: float, y: float, z: float, energy: float, reach: float, shadow: bool) -> void:
	var l := OmniLight3D.new()
	l.position = s.v(x, y, z)
	l.light_color = Color(1.0, 0.78, 0.50)
	l.light_energy = energy
	l.omni_range = reach
	l.light_size = 0.05
	l.shadow_enabled = shadow
	l.distance_fade_enabled = true
	l.distance_fade_begin = 28.0
	l.distance_fade_shadow = 14.0
	l.distance_fade_length = 6.0
	lights.append(l)
	s.yard_side.add_child(l)


func set_lights(on: bool) -> void:
	lit = on
	for l in lights:
		l.visible = on
	for b in bulbs:
		b.emission_enabled = on


func _string(a: Array, b: Array, n: int, sag: float) -> void:
	var p0: Vector3 = s.v(a[0], a[1], a[2])
	var p1: Vector3 = s.v(b[0], b[1], b[2])
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var side := (p1 - p0).cross(Vector3.UP).normalized() * 0.005
	var pts: Array[Transform3D] = []
	var prev := p0
	for i in range(1, n * 2 + 1):
		var t := i / (n * 2.0)
		var p := p0.lerp(p1, t) + Vector3.DOWN * sag * 4.0 * t * (1.0 - t)
		for o: Vector3 in [side, Vector3.UP * 0.005]:
			for v: Vector3 in [prev - o, prev + o, p + o, prev - o, p + o, p - o]:
				st.set_normal(o.cross(p1 - p0).normalized())
				st.add_vertex(v)
		prev = p
		if i % 2 == 1:
			pts.append(Transform3D(Basis.IDENTITY, p + Vector3.DOWN * 0.05))
	var cable := MeshInstance3D.new()
	cable.mesh = st.commit()
	var dark := StandardMaterial3D.new()
	dark.albedo_color = Color(0.02, 0.02, 0.02)
	dark.cull_mode = BaseMaterial3D.CULL_DISABLED
	cable.material_override = dark
	s.yard_side.add_child(cable)
	var bulb := SphereMesh.new()
	bulb.radius = 0.024
	bulb.height = 0.062
	bulb.radial_segments = 10
	bulb.rings = 5
	var glow := StandardMaterial3D.new()
	glow.albedo_color = Color(1.0, 0.86, 0.62)
	glow.emission_enabled = true
	glow.emission = Color(1.0, 0.70, 0.36)
	glow.emission_energy_multiplier = 2.4
	bulb.material = glow
	bulbs.append(glow)
	_multi(bulb, glow, pts, 40.0)


func _pump() -> void:
	water = Node3D.new()
	water.position = s.v(13.45 - 0.35, 16.0, 0.74)
	s.yard_side.add_child(water)
	var jet := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = 0.021
	c.bottom_radius = 0.030
	c.height = 0.31
	c.cap_top = false
	c.cap_bottom = false
	jet.mesh = c
	jet.material_override = StadtMaterials.water(1.0)
	jet.position.y = -0.155
	water.add_child(jet)
	var p := GPUParticles3D.new()
	p.amount = 40
	p.lifetime = 0.45
	p.position.y = -0.31
	var pm := ParticleProcessMaterial.new()
	pm.direction = Vector3.UP
	pm.spread = 55.0
	pm.initial_velocity_min = 0.5
	pm.initial_velocity_max = 1.1
	pm.scale_min = 0.5
	pm.scale_max = 1.2
	p.process_material = pm
	var drop := SphereMesh.new()
	drop.radius = 0.006
	drop.height = 0.014
	drop.radial_segments = 6
	drop.rings = 3
	drop.material = StadtMaterials.water(1.0)
	p.draw_pass_1 = drop
	water.add_child(p)
	water.visible = false
	for m: Movable in s.movables:
		if String(m.target.name).contains("schwengel"):
			m.used.connect(func(on: bool) -> void: water.visible = on)


func _fire() -> void:
	fire = Node3D.new()
	fire.position = s.v(FIRE.x, FIRE.y, 0.10)
	s.yard_side.add_child(fire)
	for i in 7: # Scheite
		var a := i * TAU / 7.0 + 0.3
		var log := MeshInstance3D.new()
		var c := CylinderMesh.new()
		c.top_radius = 0.032
		c.bottom_radius = 0.042
		c.height = 0.46
		c.radial_segments = 9
		log.mesh = c
		var bark := StadtMaterials.get_mat("kantholz").duplicate() as StandardMaterial3D
		bark.albedo_color = Color(0.55, 0.42, 0.34)
		bark.uv1_scale = Vector3(1, 1, 1)
		log.material_override = bark
		log.transform = Transform3D(Basis(Vector3.UP, a) * Basis(Vector3.RIGHT, deg_to_rad(52)), Vector3(sin(a) * 0.17, 0.17, cos(a) * 0.17) * Vector3(-1, 1, -1))
		fire.add_child(log)
	var flames := Node3D.new()
	flames.name = "Flammen"
	fire.add_child(flames)
	var mat := ShaderMaterial.new()
	mat.shader = load("res://src/shaders/flamme.gdshader")
	var t := NoiseTexture2D.new()
	var n := FastNoiseLite.new()
	n.frequency = 0.018
	t.noise = n
	t.seamless = true
	mat.set_shader_parameter("noise", t)
	for q in [[0.0, 0.0, 0.50, 0.85], [-0.12, 0.07, 0.34, 0.55], [0.12, 0.05, 0.36, 0.60], [0.02, -0.12, 0.34, 0.50], [-0.06, 0.13, 0.30, 0.46]]:
		var f := MeshInstance3D.new()
		var m := QuadMesh.new()
		m.size = Vector2.ONE
		m.center_offset = Vector3(0, 0.5, 0)
		f.mesh = m
		f.material_override = mat
		f.extra_cull_margin = 1.0
		f.position = Vector3(q[0], 0.05, q[1])
		f.scale = Vector3(q[2], q[3], q[2])
		f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		flames.add_child(f)
	fire_light = OmniLight3D.new()
	fire_light.position = Vector3(0, 0.55, 0)
	fire_light.light_color = Color(1.0, 0.60, 0.30)
	fire_light.light_energy = 1.2
	fire_light.omni_range = 5.5
	fire_light.light_specular = 0.15
	fire_light.shadow_enabled = true
	fire_light.light_size = 0.1
	flames.add_child(fire_light)
	var b := Movable.new() # Feuerstelle anzünden und löschen
	var cs := CollisionShape3D.new()
	var cy := CylinderShape3D.new()
	cy.radius = 0.55
	cy.height = 0.5
	cs.shape = cy
	b.add_child(cs)
	fire.add_child(b)
	b.position.y = 0.2
	b.name = "Feuerstelle"
	b.setup(flames, 0.0, Vector3.ZERO)
	b.folded = Vector3.ONE * 1.0
	flames.scale = Vector3.ONE * 0.01
	b.closed = flames.transform
	b.folded = Vector3.ONE * 100.0
	flames.visible = false
	b.used.connect(func(on: bool) -> void: flames.visible = on)
	s.movables.append(b)


## Flackern des Feuers.
func tick(time: float) -> void:
	if fire_light.is_visible_in_tree():
		fire_light.light_energy = 1.2 + 0.25 * sin(time * 9.0) + 0.15 * sin(time * 23.0 + 1.0)
