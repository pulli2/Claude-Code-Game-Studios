class_name StadtZentrum
extends StadtOrt
## Stadtzentrum: zwei Wolkenkratzer und zwei Hochhäuser an einem Platz. In jedem Turm sind Halle und ein oberes Geschoss
## begehbar und mit dem Aufzug verbunden. Ringsum Häuserblöcke, damit der Blick von oben eine Stadt zeigt.

const TOWERS := {"deco": [-30.0, 0.0, 0.0], "glas": [30.0, 0.0, 0.0], "kontor": [-26.0, -46.0, PI], "wohnturm": [28.0, -46.0, PI]}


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
	_square()
	row._flush()
	start(0.0, -30.0, 0.05)
	player.eye.far = 4500.0
	(find_children("*", "WorldEnvironment", true, false)[0] as WorldEnvironment).environment.fog_density = 0.0008 # weiter Blick von oben


func _dress(root: Node3D, playable: bool) -> void:
	super(root, playable)
	for m: MeshInstance3D in root.find_children("*_schale_*", "MeshInstance3D", true, false):
		m.visibility_range_end = 0.0


## Türme in der übrigen Stadt: [Vorlage, x, y, Drehung]. Sie stehen auf ganzen Baufeldern des Rasters.
const FAR_TOWERS := [["glas", -185, 129, 0.0], ["deco", 265, 189, 0.0], ["kontor", 105, 129, 0.0], ["kontor", -105, -173, PI], ["wohnturm", 185, -173, PI], ["wohnturm", -265, -53, 0.0],
	["glas", 345, -53, 0.0], ["deco", -40, -293, 0.0], ["kontor", 345, 69, 0.0], ["wohnturm", -185, 309, 0.0], ["wohnturm", 265, -233, PI], ["kontor", -345, 189, 0.0], ["wohnturm", 425, 249, 0.0]]


func _far_towers(src: Node3D) -> void:
	for t: Array in FAR_TOWERS:
		copy_house(src.find_child(t[0], true, false), Transform3D(Basis(Vector3.UP, t[3]), v(t[1], t[2] + (18.0 if t[3] else -18.0), 0)), {}, ["_schale", "_sockel", "_halle", "_portal"])


func _ground_plan() -> void:
	# Allee von West nach Ost, Querstraße von Nord nach Süd
	box(-60, -30.0, -0.6, 60, -16.0, -0.148, "asphalt")
	for r: Array in [[-60.0, -16.0, 60.0, 46.0], [-60.0, -80.0, 60.0, -30.0]]:
		box(r[0], r[1], -0.5, r[2], r[3], -0.02, "gehweg")
	for y: float in [-16.14, -30.0]:
		box(-60, y, -0.5, 60, y + 0.14, -0.012, "granit")
	for i in 40: # Mittelstreifen
		box(-119 + i * 6, -23.08, -0.2, -116 + i * 6, -22.92, -0.146, "lack_weiss", false)
	for x: float in [-9.0, 9.0]: # Zebrastreifen
		for i in 14:
			box(x - 1.6, -29.6 + i * 0.98, -0.2, x + 1.6, -29.1 + i * 0.98, -0.146, "lack_weiss", false)
	box(-1560, -1560, -1.0, 1560, 1560, -0.15, "asphalt")
	box(-4000, -4000, -3.0, 4000, 4000, -0.5, "rasen")


## Straßenraster rund um das Zentrum. Nahe Baufelder zeigen die Fassaden der Altbaustraße, weiter weg genügen Baukörper
## mit den gemalten Vorderseiten (tools/fassaden.gd); einzelne Felder sind Parks.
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
		fake[n] = []
	var plates := [[], [], []] # Gehwegplatten, Parks, Hofgärten
	var used := {}
	var reklame := 0
	for t: Array in FAR_TOWERS:
		used[Vector2i(t[1], t[2])] = true
	var xs: Array[int] = [-40, 40]
	for i in 18:
		xs.append_array([105 + i * 80, -105 - i * 80])
	for x0: int in xs:
		for j in range(-24, 25):
			var y0 := 9 + j * 60 if j >= 0 else -53 + (j + 1) * 60
			if absi(x0) < 60 and (y0 == 9 or y0 == -53):
				continue
			var c := Vector2(x0, y0 + 0.0)
			var near := c.distance_to(Vector2(0, -20)) < 130.0
			if near:
				box(c.x - 36, c.y - 25, -0.4, c.x + 36, c.y + 25, -0.06, "gehweg")
			else:
				plates[0].append(Transform3D(Basis.IDENTITY, v(c.x, c.y, 0)))
			if used.has(Vector2i(x0, y0)):
				continue
			if rng.randf() < 0.08 and not near: # Park
				plates[1].append(Transform3D(Basis.IDENTITY, v(c.x, c.y, 0)))
				for i in 9 if c.length() < 420.0 else 0:
					pflanze("buche_park_a" if i % 3 else "linde_strasse_b", c.x + rng.randf_range(-30, 30), c.y + rng.randf_range(-19, 19), 0.0, rng.randf() * 360, rng.randf_range(0.8, 1.15))
				continue
			plates[2].append(Transform3D(Basis.IDENTITY, v(c.x, c.y, 0)))
			if near:
				_yards(c)
			for side: float in [1.0, -1.0]:
				var x := -34.0
				while x < 28.0:
					var n: String = names[rng.randi() % names.size()]
					var w: float = info[n].W
					if x + w > 35.0:
						break
					var f := Transform3D(Basis.IDENTITY, v(c.x + x, c.y - 22, 0)) if side > 0 else Transform3D(Basis(Vector3.UP, PI), v(c.x + x + w, c.y + 22, 0))
					(real if near else fake)[n].append(f)
					if near and info[n].top > 9.0 and (x < -33.9 or x + w > 27.0) and rng.randf() < 0.55: # Giebel zur Querstraße
						var links := x < -33.9
						reklame = reklame % 3 + 1
						_reklame(reklame, c.x + (x if links else x + w), c.y - side * 16.0, info[n].top * 0.62, minf(8.4, info[n].top * 0.55), Vector3.LEFT if links else Vector3.RIGHT)
					x += w
	for n: String in names:
		for m: MeshInstance3D in src.find_child("fern_" + n, true, false).get_children():
			for f: Transform3D in real[n]: # einzeln, damit jede Fassade ihre eigene Detailstufe hat
				var g := MeshInstance3D.new()
				g.mesh = m.mesh
				g.transform = f * m.transform
				g.lod_bias = 0.35
				g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if m.name.ends_with("_zier") else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
				add_child(g)
		_instances(_mass(n, info[n].W, info[n].top), fake[n], Transform3D.IDENTITY, 1.0, false)
	src.free()
	var into_was := into
	into = Node3D.new()
	box(-36, -25, -0.4, 36, 25, -0.06, "gehweg", false)
	box(-34, -23, -0.3, 34, 23, 0.02, "rasen", false)
	box(-32, -7, -0.3, 32, 7, -0.02, "rasen", false)
	for i in 3:
		var m := into.get_child(i) as MeshInstance3D
		m.mesh.surface_set_material(0, m.material_override)
		_instances(m.mesh, plates[i], Transform3D.IDENTITY, 1.0, false)
	into.free()
	into = into_was


## Höfe im Blockinneren: Mauern zwischen den Grundstücken, Pflaster, Schuppen, Bäume. Streifen y -10..10 zwischen den Hauszeilen.
func _yards(c: Vector2) -> void:
	var hof := (load("res://assets/haus/hof.glb") as PackedScene).instantiate() as Node3D
	_dress(hof, false)
	box(c.x - 33.6, c.y - 0.12, -0.2, c.x + 33.6, c.y + 0.12, 2.0, "hofmauer", false)
	box(c.x - 33.6, c.y - 0.17, 2.0, c.x + 33.6, c.y + 0.17, 2.08, "granit", false)
	var x := -33.6
	while x < 33.0:
		var w := rng.randf_range(9.0, 14.0)
		if x + w > 28.0:
			w = 33.6 - x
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


## Einfacher Baukörper: gemalte Fassade vorn und hinten, Brandwände, Satteldach.
func _mass(n: String, w: float, top: float) -> ArrayMesh:
	var d := 12.0
	var r := top + 3.0
	var out := ArrayMesh.new()
	var face := StandardMaterial3D.new()
	face.albedo_texture = load("res://assets/bilder/fern_%s.jpg" % n)
	face.roughness = 0.8
	var parts := [
		[face, [[Vector3(0, 0, 0), Vector3(w, 0, 0), Vector3(w, top, 0), Vector3(0, top, 0)], [Vector3(w, 0, -d), Vector3(0, 0, -d), Vector3(0, top, -d), Vector3(w, top, -d)]]],
		[StadtMaterials.get_mat("ziegel"), [[Vector3(w, 0, 0), Vector3(w, 0, -d), Vector3(w, top, -d), Vector3(w, top, 0)], [Vector3(0, 0, -d), Vector3(0, 0, 0), Vector3(0, top, 0), Vector3(0, top, -d)],
			[Vector3(w, top, 0), Vector3(w, top, -d), Vector3(w, r, -d / 2)], [Vector3(0, top, -d), Vector3(0, top, 0), Vector3(0, r, -d / 2)]]],
		[StadtMaterials.get_mat("dachziegel" if n.length() % 2 else "schiefer_grau"), [[Vector3(0, top, 0.3), Vector3(w, top, 0.3), Vector3(w, r, -d / 2), Vector3(0, r, -d / 2)], [Vector3(w, top, -d - 0.3), Vector3(0, top, -d - 0.3), Vector3(0, r, -d / 2), Vector3(w, r, -d / 2)]]]]
	for p: Array in parts:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for q: Array in p[1]:
			var nn: Vector3 = (q[1] - q[0]).cross(q[2] - q[0]).normalized()
			var uv := [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]
			for i: int in [0, 2, 1, 0, 3, 2].slice(0, 6 if q.size() == 4 else 3):
				st.set_normal(nn)
				st.set_uv(uv[i] if p[0] == face else Vector2(q[i].x + q[i].z, -q[i].y))
				st.add_vertex(q[i])
		st.generate_tangents()
		st.set_material(p[0])
		st.commit(out)
	return out


func _square() -> void:
	for x: float in [-56, -44, -8, 8, 48, 56]:
		tree(x, -14.4, x * 13.0, -0.02, 0.55)
		tree(x + 2.0, -31.6, x * 29.0, -0.02, 0.55)
	for x: float in [-50.0, -14.0, 14.0, 50.0]:
		put("street_lamp_01", x, -15.4, -0.02, 0, {"scale": 1.35, "far": true})
		put("street_lamp_01", x, -30.7, -0.02, 0, {"scale": 1.35, "far": true})
	for q: Array in [["skoda_octavia", -40.0, -18.0, 90], ["bmw_e30", -20.0, -18.0, 90], ["mercedes_sprinter", 20.0, -18.1, 90], ["bmw_e30", 38.0, -28.2, -90], ["skoda_octavia", -30.0, -28.2, -90],
			["skoda_octavia", 24.0, -25.0, -90], ["bmw_e30", -4.0, -21.0, 90], ["skoda_octavia", 70.0, -21.0, 90], ["mercedes_sprinter", -72.0, -25.0, -90]]:
		put(q[0], q[1], q[2], -0.15, q[3], {"far": true})
	for q: Array in [[-3.0, -10.0, 0], [3.0, -10.0, 0], [-3.0, -36.0, 180], [3.0, -36.0, 180]]:
		put("modular_street_seating", q[0], q[1], -0.02, q[2])
	put("CoffeeCart_01", -9.5, -8.0, -0.02, 160)
	put("standing_chalkboard_01", -7.6, -9.6, -0.02, 200)
	put("korean_public_payphone_01", 12.0, -14.6, -0.02, 180)
	put("fire_hydrant", -12.6, -14.9, -0.02, 0)
	put("metal_trash_can", 6.5, -11.0, -0.02, 0, {"only": ["trash_can", "handle_left", "handle_right", "_lid"]})
	put("utility_box_01", 17.0, -31.8, -0.02, 0)
