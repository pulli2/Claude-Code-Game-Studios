class_name Props
extends RefCounted
## Requisiten: echte Modelle aus den Fächern (siehe [ModelSlots]), sonst Grundformen als Platzhalter:
## Autos, Lieferwagen, Fässer, Kisten, Sandsäcke, Container, Bäume, Laternen, Balkone, Feuer.
## Jede Requisite bringt ihre Kollision mit (Ebene 1 = Welt), damit Navigation und Deckung sie kennen.

var mats: LevelMaterials
static var _leaf_mats: Dictionary = {}

## Höhe echter Baummodelle und größte Kronenbreite (die Straße ist 12 m breit).
const TREE_HEIGHT := 7.5
const TREE_MAX_CROWN := 6.5
## Balkonmodell: Breite der Platte und Stauchung in der Höhe (Geländer ca. 1 m).
const BALCONY_WIDTH := 2.8
const BALCONY_SQUASH := 0.8


func _init(materials: LevelMaterials) -> void:
	mats = materials


## Auto oder Lieferwagen. [param along_z]: Längsachse entlang z. [param wreck]: ausgebrannt.
func car(parent: Node3D, x: float, z: float, along_z: bool, color: Color, kind: String, wreck: bool) -> Node3D:
	var root := StaticBody3D.new()
	root.name = "Auto"
	root.position = Vector3(x, 0, z)
	if along_z:
		root.rotation.y = PI * 0.5
	parent.add_child(root)
	var paint := StandardMaterial3D.new()
	paint.albedo_color = color.darkened(0.75) if wreck else color
	paint.metallic = 0.0 if wreck else 0.55
	paint.roughness = 0.9 if wreck else 0.32
	var van := kind == "van"
	var length := 5.0 if van else 4.4
	var width := 1.95 if van else 1.8
	var body_h := 1.95 if van else 0.95
	_shape(root, Vector3(length, body_h - 0.25, width), Vector3(0, 0.25 + (body_h - 0.25) * 0.5, 0))
	if not van:
		_shape(root, Vector3(2.3, 0.5, width - 0.2), Vector3(-0.2, 1.2, 0))
	var slot := "cars/van" if van else "cars/sedan"
	if wreck and not ModelSlots.files("cars/wreck").is_empty():
		slot = "cars/wreck"
	if _use_model(root, slot, length, int(x * 7 + z * 3)):
		return root
	_mesh(root, _box(Vector3(length, body_h - 0.3, width)), Vector3(0, 0.3 + (body_h - 0.3) * 0.5, 0), paint)
	if van:
		_mesh(root, _box(Vector3(0.9, 0.7, width - 0.1)), Vector3(length * 0.5 - 0.5, body_h - 0.55, 0), mats.get_mat(&"glass"))
	else:
		_mesh(root, _box(Vector3(2.3, 0.5, width - 0.2)), Vector3(-0.2, 1.2, 0), paint)
		_mesh(root, _box(Vector3(2.0, 0.42, width - 0.16)), Vector3(-0.2, 1.2, 0), mats.get_mat(&"glass"))
	var tyre := mats.get_mat(&"rubber")
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			var w := MeshInstance3D.new()
			var cyl := CylinderMesh.new()
			cyl.top_radius = 0.34
			cyl.bottom_radius = 0.34
			cyl.height = 0.24
			w.mesh = cyl
			w.material_override = tyre
			w.rotation.x = PI * 0.5
			w.position = Vector3(sx * (length * 0.5 - 0.85), 0.34 if not wreck else 0.22, sz * (width * 0.5 - 0.05))
			root.add_child(w)
	return root


func barrel(parent: Node3D, x: float, z: float, seed_value: int) -> void:
	var b := StaticBody3D.new()
	b.name = "Fass"
	b.position = Vector3(x, 0, z)
	parent.add_child(b)
	if not _use_model(b, "props/barrel", 0.6, seed_value):
		var m := StandardMaterial3D.new()
		m.albedo_color = [Color(0.6, 0.15, 0.1), Color(0.15, 0.3, 0.55), Color(0.25, 0.4, 0.2)][seed_value % 3]
		m.metallic = 0.5
		m.roughness = 0.55
		var c := CylinderMesh.new()
		c.top_radius = 0.3
		c.bottom_radius = 0.3
		c.height = 0.9
		_mesh(b, c, Vector3(0, 0.45, 0), m)
	var cs := CollisionShape3D.new()
	var shape := CylinderShape3D.new()
	shape.radius = 0.3
	shape.height = 0.9
	cs.shape = shape
	cs.position.y = 0.45
	b.add_child(cs)


## Oberkanten der Kisten je Standort (für Stapel).
var _grates: Dictionary = {}
var _crate_tops: Dictionary = {}


func crate(parent: Node3D, x: float, z: float, size: float, base_y: float) -> void:
	# gestapelt: auf die echte Oberkante der Kiste darunter setzen (Modelle sind oft flacher als ihr Würfel)
	var key := Vector2i(roundi(x * 10.0), roundi(z * 10.0))
	if base_y > 0.0 and _crate_tops.has(key):
		base_y = _crate_tops[key]
	var b := StaticBody3D.new()
	b.name = "Kiste"
	b.rotation.y = fmod(x * 0.37 + z * 0.11, 0.3) - 0.15
	parent.add_child(b)
	var h := size
	var m := ModelSlots.instance_fitted("props/crate", size, absi(int(x * 5 + z)))
	if m:
		var box := ModelSlots._bounds(m, Transform3D(Basis.from_scale(m.scale), Vector3.ZERO))
		h = clampf(box.size.y, size * 0.25, size)
		m.position.y = -h * 0.5
		b.add_child(m)
	else:
		_mesh(b, _box(Vector3.ONE * size), Vector3.ZERO, mats.get_mat(&"wood"))
	b.position = Vector3(x, base_y + h * 0.5, z)
	_shape(b, Vector3(size, h, size), Vector3.ZERO)
	_crate_tops[key] = base_y + h


## Sandsackwall, Länge entlang x.
func sandbags(parent: Node3D, x: float, z: float, length: float) -> void:
	var b := StaticBody3D.new()
	b.name = "Sandsaecke"
	b.position = Vector3(x, 0, z)
	parent.add_child(b)
	_shape(b, Vector3(length, 0.95, 0.5), Vector3(0, 0.475, 0))
	if _use_model(b, "props/sandbags", length, int(x + z)):
		return
	var mat := mats.get_mat(&"sand")
	var n := int(length / 0.55)
	for layer in 3:
		for k in n - (layer % 2):
			var cap := CapsuleMesh.new()
			cap.radius = 0.16
			cap.height = 0.6
			var mi := MeshInstance3D.new()
			mi.mesh = cap
			mi.material_override = mat
			mi.rotation.z = PI * 0.5
			mi.scale = Vector3(1, 1, 1.4)
			mi.position = Vector3(-length * 0.5 + 0.3 + k * 0.55 + (layer % 2) * 0.27, 0.15 + layer * 0.28, 0)
			b.add_child(mi)


func dumpster(parent: Node3D, x: float, z: float) -> void:
	var b := StaticBody3D.new()
	b.name = "Container"
	b.position = Vector3(x, 0, z)
	parent.add_child(b)
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.15, 0.35, 0.22)
	m.metallic = 0.4
	m.roughness = 0.6
	_shape(b, Vector3(1.9, 1.35, 1.2), Vector3(0, 0.675, 0))
	if not _use_model(b, "props/dumpster", 1.9, int(x)):
		var rusty := mats.get_mat(&"metal")
		var body := rusty.duplicate() as StandardMaterial3D
		body.albedo_color = Color(0.45, 0.62, 0.5) if body.albedo_texture else m.albedo_color
		_mesh(b, _box(Vector3(1.9, 1.15, 1.2)), Vector3(0, 0.72, 0), body)
		_mesh(b, _box(Vector3(1.96, 0.06, 1.26)), Vector3(0, 1.33, 0.03), rusty).rotation.x = -0.08
		for sx in [-0.75, 0.75]:
			_mesh(b, _box(Vector3(0.12, 0.15, 1.0)), Vector3(sx, 0.08, 0), mats.get_mat(&"rubber"))
	# Müllsäcke daneben (nur Optik, keine Kollision)
	var bags := ModelSlots.instance_fitted("props/trash", 1.3, int(x + z))
	if bags:
		bags.position = Vector3(1.55, 0, 0.1)
		bags.rotation.y = float(int(x * 13.0) % 7)
		b.add_child(bags)


func tree(parent: Node3D, x: float, z: float, seed_value: int) -> void:
	var b := StaticBody3D.new()
	b.name = "Baum"
	b.position = Vector3(x, 0.15, z)
	parent.add_child(b)
	var cs0 := CollisionShape3D.new()
	var shape0 := CylinderShape3D.new()
	shape0.radius = 0.18
	shape0.height = 3.2
	cs0.shape = shape0
	cs0.position.y = 1.6
	b.add_child(cs0)
	var height := TREE_HEIGHT * (0.85 + float(seed_value % 5) * 0.075)
	var m := ModelSlots.instance_fitted("nature/tree_green", height, seed_value, true)
	if m:
		_leaf_cutout(m)
	else:
		m = ModelSlots.instance_fitted("nature/tree", height, seed_value, true)
	if m:
		# Stammfuß = Ursprung des Modells: Wurzeln und hängende Zweige reichen tiefer und weiter als der
		# Stamm, deshalb nicht an der Unterkante ausrichten (sonst schwebt der Baum)
		var inner := m.get_child(0) as Node3D
		if inner:
			inner.position = Vector3.ZERO
		_clamp_width(m, TREE_MAX_CROWN)
		m.rotation.y = float(seed_value % 17) * 0.37
		b.add_child(m)
		_tree_grate(b)
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	var trunk := CylinderMesh.new()
	trunk.top_radius = 0.1
	trunk.bottom_radius = 0.16
	trunk.height = 3.2
	_mesh(b, trunk, Vector3(0, 1.6, 0), mats.get_mat(&"bark"))
	for k in 4:
		var s := SphereMesh.new()
		var r := rng.randf_range(1.0, 1.5)
		s.radius = r
		s.height = r * 1.7
		_mesh(b, s, Vector3(rng.randf_range(-0.7, 0.7), rng.randf_range(3.4, 4.6), rng.randf_range(-0.7, 0.7)), mats.get_mat(&"leaves"))


## Baumscheibe im Gehweg: Erde mit gusseisernem Gitter und Rahmen.
func _tree_grate(b: Node3D) -> void:
	var soil := BoxMesh.new()
	soil.size = Vector3(1.3, 0.02, 1.3)
	_mesh(b, soil, Vector3(0, 0.0, 0), _grate_mat("soil"))
	var bar := BoxMesh.new()
	bar.size = Vector3(1.3, 0.03, 0.05)
	for i in 2:
		_mesh(b, bar, Vector3(0, 0.012, -0.625 + i * 1.25), _grate_mat("iron"))
	var bar2 := BoxMesh.new()
	bar2.size = Vector3(0.05, 0.03, 1.3)
	for i in 2:
		_mesh(b, bar2, Vector3(-0.625 + i * 1.25, 0.012, 0), _grate_mat("iron"))
	var slat := BoxMesh.new()
	slat.size = Vector3(1.2, 0.02, 0.025)
	for i in 9:
		var z := -0.5 + i * 0.125
		if absf(z) < 0.2:
			continue
		_mesh(b, slat, Vector3(0, 0.012, z), _grate_mat("iron"))


func _grate_mat(kind: String) -> StandardMaterial3D:
	var key := "grate_" + kind
	if not _grates.has(key):
		var m := StandardMaterial3D.new()
		if kind == "soil":
			m.albedo_color = Color(0.2, 0.16, 0.12)
			m.roughness = 1.0
		else:
			m.albedo_color = Color(0.13, 0.13, 0.13)
			m.metallic = 0.7
			m.roughness = 0.55
		_grates[key] = m
	return _grates[key]


## Blätter als ausgeschnittene Karten statt halbdurchsichtig (keine Sortierfehler, wirft Schatten).
static func _leaf_cutout(n: Node) -> void:
	if n is MeshInstance3D:
		var mi := n as MeshInstance3D
		if mi.mesh:
			for s in mi.mesh.get_surface_count():
				var mat := mi.get_active_material(s) as BaseMaterial3D
				if mat and mat.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
					if not _leaf_mats.has(mat):
						var c := mat.duplicate() as BaseMaterial3D
						c.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
						c.alpha_scissor_threshold = 0.45
						c.cull_mode = BaseMaterial3D.CULL_DISABLED
						c.roughness = 0.85
						_leaf_mats[mat] = c
					mi.set_surface_override_material(s, _leaf_mats[mat])
	for c in n.get_children():
		_leaf_cutout(c)


## Straßenlaterne am Gehweg; [param dir] zeigt zur Fahrbahn.
func lamp(parent: Node3D, x: float, z: float, dir: Vector3) -> void:
	var b := StaticBody3D.new()
	b.name = "Laterne"
	b.position = Vector3(x, 0.15, z)
	parent.add_child(b)
	var cs := CollisionShape3D.new()
	var shape := CylinderShape3D.new()
	shape.radius = 0.1
	shape.height = 6.0
	cs.shape = shape
	cs.position.y = 3.0
	b.add_child(cs)
	var m := ModelSlots.instance_fitted("props/lamp", 4.6, int(x + z), true)
	if m:
		b.add_child(m)
		return
	var metal := mats.get_mat(&"metal")
	var pole := CylinderMesh.new()
	pole.top_radius = 0.06
	pole.bottom_radius = 0.09
	pole.height = 6.0
	_mesh(b, pole, Vector3(0, 3.0, 0), metal)
	_mesh(b, _box(Vector3(0.08, 0.08, 1.3) if absf(dir.z) > 0.5 else Vector3(1.3, 0.08, 0.08)), Vector3(0, 5.95, 0) + dir * 0.65, metal)
	_mesh(b, _box(Vector3(0.5, 0.14, 0.3)), Vector3(0, 5.85, 0) + dir * 1.25, metal)


## Balkon an der Fassade: Platte 2,8 × 1,3 m mit Geländer.
func balcony(parent: Node3D, x: float, z: float, y: float, out: Vector3) -> void:
	var b := StaticBody3D.new()
	b.name = "Balkon"
	b.position = Vector3(x, y, z + out.z * 0.65)
	parent.add_child(b)
	_shape(b, Vector3(2.8, 0.2, 1.3), Vector3(0, -0.1, 0))
	_shape(b, Vector3(2.8, 1.0, 0.1), Vector3(0, 0.5, out.z * 0.63))
	for s in [-1.0, 1.0]:
		_shape(b, Vector3(0.1, 1.0, 1.3), Vector3(s * 1.4, 0.5, 0))
	var m := ModelSlots.instance_fitted("props/balcony", BALCONY_WIDTH, int(x))
	if m:
		var holder := Node3D.new()
		holder.position.y = -0.2
		holder.scale.y = BALCONY_SQUASH
		# Modell: Geländer vorn bei +z; zur Straße drehen
		holder.rotation.y = 0.0 if out.z > 0.0 else PI
		holder.add_child(m)
		b.add_child(holder)
		return
	var conc := mats.get_mat(&"concrete")
	var metal := mats.get_mat(&"metal")
	_mesh(b, _box(Vector3(2.8, 0.2, 1.3)), Vector3(0, -0.1, 0), conc)
	_mesh(b, _box(Vector3(2.8, 1.0, 0.05)), Vector3(0, 0.5, out.z * 0.63), metal)
	for s in [-1.0, 1.0]:
		_mesh(b, _box(Vector3(0.05, 1.0, 1.3)), Vector3(s * 1.4, 0.5, 0), metal)


## Brennendes Autowrack: Flammen, Rauch und flackerndes Licht.
func fire(parent: Node3D, pos: Vector3) -> void:
	var root := Node3D.new()
	root.name = "Feuer"
	root.position = pos
	parent.add_child(root)
	root.add_child(_particles(true))
	var smoke := _particles(false)
	smoke.position.y = 0.4
	root.add_child(smoke)
	var light := OmniLight3D.new()
	light.light_color = Color(1.0, 0.55, 0.2)
	light.light_energy = 2.5
	light.omni_range = 8.0
	light.position.y = 0.8
	light.set_script(preload("res://src/fx/flicker_light.gd"))
	root.add_child(light)


func _particles(flame: bool) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.amount = 48 if flame else 40
	p.lifetime = 0.9 if flame else 4.5
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	pm.emission_sphere_radius = 0.5 if flame else 0.4
	pm.direction = Vector3.UP
	pm.spread = 15.0
	pm.initial_velocity_min = 1.0 if flame else 1.2
	pm.initial_velocity_max = 2.0 if flame else 2.0
	pm.gravity = Vector3(0.6, 0.4, 0.3) if flame else Vector3(1.0, 0.5, 0.5)
	pm.scale_min = 0.5 if flame else 1.2
	pm.scale_max = 1.0 if flame else 2.4
	var curve := Curve.new()
	curve.add_point(Vector2(0, 0.4 if flame else 0.5))
	curve.add_point(Vector2(1, 0.0 if flame else 1.0))
	var ct := CurveTexture.new()
	ct.curve = curve
	pm.scale_curve = ct
	var g := Gradient.new()
	if flame:
		g.set_color(0, Color(1.0, 0.85, 0.4, 1.0))
		g.set_color(1, Color(0.8, 0.15, 0.02, 0.0))
	else:
		g.set_color(0, Color(0.2, 0.19, 0.18, 0.55))
		g.set_color(1, Color(0.35, 0.35, 0.36, 0.0))
	var gt := GradientTexture1D.new()
	gt.gradient = g
	pm.color_ramp = gt
	p.process_material = pm
	var quad := QuadMesh.new()
	quad.size = Vector2(0.8, 0.8)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED if flame else BaseMaterial3D.SHADING_MODE_PER_PIXEL
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD if flame else BaseMaterial3D.BLEND_MODE_MIX
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.vertex_color_use_as_albedo = true
	m.albedo_texture = _soft_dot()
	m.disable_receive_shadows = true
	quad.material = m
	p.draw_pass_1 = quad
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return p


static var _dot: Texture2D


static func _soft_dot() -> Texture2D:
	if _dot:
		return _dot
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 1))
	g.set_color(1, Color(1, 1, 1, 0))
	var t := GradientTexture2D.new()
	t.gradient = g
	t.fill = GradientTexture2D.FILL_RADIAL
	t.fill_from = Vector2(0.5, 0.5)
	t.fill_to = Vector2(0.5, 0.0)
	t.width = 64
	t.height = 64
	_dot = t
	return t


static func soft_dot() -> Texture2D:
	return _soft_dot()


## Setzt ein echtes Modell aus dem Fach [param slot] ein, falls vorhanden (siehe [ModelSlots]).
func _use_model(parent: Node3D, slot: String, length: float, pick: int) -> bool:
	var m := ModelSlots.instance_fitted(slot, length, absi(pick))
	if m == null:
		return false
	parent.add_child(m)
	return true


## Staucht ein Modell waagerecht, wenn es breiter als [param max_w] ist (z. B. ausladende Baumkronen).
static func _clamp_width(m: Node3D, max_w: float) -> void:
	var box := ModelSlots._bounds(m, Transform3D(Basis.from_scale(m.scale), Vector3.ZERO))
	var w := maxf(box.size.x, box.size.z)
	if w > max_w:
		var f := max_w / w
		m.scale = Vector3(m.scale.x * f, m.scale.y, m.scale.z * f)


func _mesh(parent: Node3D, mesh: Mesh, pos: Vector3, mat: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = mat
	mi.position = pos
	parent.add_child(mi)
	return mi


func _shape(parent: Node3D, size: Vector3, pos: Vector3) -> void:
	var cs := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = size
	cs.shape = s
	cs.position = pos
	parent.add_child(cs)


func _box(size: Vector3) -> BoxMesh:
	var b := BoxMesh.new()
	b.size = size
	return b
