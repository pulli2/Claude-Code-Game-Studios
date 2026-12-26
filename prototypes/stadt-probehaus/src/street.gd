extends Node3D
## Baut die Probestraße: Haus aus Blender, Nachbarn, Einrichtung, Licht, bewegliche Teile.
## Angaben in Hauskoordinaten: x entlang der Fassade, y ins Haus hinein, z Höhe (Meter).

const FLOOR := [0.0, 4.2, 7.6, 11.0]
const CHALK_Z := 0.215
const CHALK_TILT := -0.26
const NO_COLLISION := ["_zier", "gardine", "gesimse", "leisten", "rosette", "schrift", "fasche", "kragkonsole", "handtuch", "treppe",
	"fensterbekleidung", "markise", "sohlbank", "quader", "rinne"]

## Rahmen: Name, Bildbreite, Bildhöhe, Mitte y, Foto hoch (0) oder quer (1), Tiefe.
const PICTURES := [["hanging_picture_frame_01", 0.46, 0.70, 0.0, 0, 0.012], ["hanging_picture_frame_02", 0.62, 0.37, -0.03, 1, 0.028]]

var movables: Array[Movable] = []
var loose: Array[RigidBody3D] = []
var env: WorldEnvironment
var sun: DirectionalLight3D
var baumart := "linde" ## Straßenbäume dieses Ortes: linde oder ahorn
var player: StadtPlayer
var lamps: Array[OmniLight3D] = []
var street_lights: Array[OmniLight3D] = []
var yard: StadtHof
## Gruppen, die je nach Standort ganz ausgeblendet werden: Straßenraum, Hof mit hinterem Block.
var street_side := Node3D.new()
var yard_side := Node3D.new()
## Lage des Hauses, das gerade eingerichtet wird (Lampen, Kollision und Spiegelungen rechnen in Hauskoordinaten).
var house_frame := Transform3D.IDENTITY
var row: StadtHaeuser
var upper: StadtStockwerke ## Obergeschosse der Straßenhäuser
var into: Node3D ## Ziel für put() und box()
var _photo := 0


static func v(x: float, y: float, z: float) -> Vector3:
	return Vector3(x, z, -y)


func _ready() -> void:
	add_child(street_side)
	add_child(yard_side)
	into = self
	_light()
	_houses()
	_ground()
	_stairs()
	_cafe()
	_storage()
	_stairwell()
	_flat()
	StadtWohnungen.new(self)
	into = street_side
	_outside()
	into = yard_side
	yard = StadtHof.new(self)
	into = self
	_garlands()
	_leaks()
	_occluders()
	_awnings()
	var houses := {}
	for f in row.flats:
		houses[f.name] = f
	upper = StadtStockwerke.new(self, row, houses)
	into = self
	house_frame = Transform3D.IDENTITY
	player = StadtPlayer.new()
	add_child(player)
	player.position = v(6.15, -2.6, 0.05)
	player.eye.attributes = _exposure()


func _process(_dt: float) -> void:
	cull_lamps()
	row.tick(get_viewport().get_camera_3d())
	upper.tick(get_viewport().get_camera_3d())
	yard.tick(Time.get_ticks_msec() / 1000.0)


## Lampen anderer Geschosse und weit entfernte Schatten abschalten (spart den Großteil der Renderzeit).
func cull_lamps() -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	var c := cam.global_position
	var outside := c.z > 0.0 and c.z < 19.0
	street_side.visible = c.z > -11.95 # aus dem Hof verdeckt der Häuserblock die Straße und umgekehrt
	yard_side.visible = c.z < 0.0
	for l in lamps:
		var d := l.position - c
		l.visible = d.length() < (26.0 if outside else 14.0) and (absf(d.y - 1.0) < (3.4 if outside else 2.3))
		var shade: bool = l.get_meta("shadow") and d.length() < 7.5
		if l.shadow_enabled != shade: # jedes Setzen erzwingt neue Schattenbilder, auch ohne Änderung
			l.shadow_enabled = shade


## Abendstimmung: Dämmerungshimmel, Straßenlaternen an.
func evening() -> void:
	var e := env.environment
	(e.sky.sky_material as PanoramaSkyMaterial).panorama = load("res://assets/hdri/abend.hdr")
	e.background_energy_multiplier = 0.55
	e.fog_light_color = Color(0.16, 0.18, 0.26)
	sun.visible = false
	StadtMaterials.abend(true)
	for p in [[-1.5, -3.05], [17.5, -3.05], [7.0, -15.95], [-20.0, -3.05], [36.0, -3.05]]:
		var l := OmniLight3D.new()
		l.position = v(p[0], p[1], 4.15)
		l.light_color = Color(1.0, 0.72, 0.42)
		l.light_energy = 5.0
		l.omni_range = 14.0
		l.shadow_enabled = true
		add_child(l)
		street_lights.append(l)
	for k in [1, 2, 3]: # Licht hinter einigen Fenstern
		for x in [-9.0, -5.0, 3.0, 9.4, 12.9, 18.0, 23.0]:
			if (int(x) + k) % 3 != 0:
				var w := OmniLight3D.new()
				w.position = v(x, 2.6, FLOOR[k] + 2.0)
				w.light_color = Color(1.0, 0.76, 0.46)
				w.light_energy = 3.0
				w.omni_range = 5.0
				add_child(w)
	for m: MultiMeshInstance3D in find_children("*", "MultiMeshInstance3D", true, false):
		var mt := m.multimesh.mesh.surface_get_material(0) as StandardMaterial3D
		if mt.emission_enabled:
			mt.emission_energy_multiplier = 7.0


# --- Licht --------------------------------------------------------------------------------------
func _light() -> void:
	var e := Environment.new()
	var sky := Sky.new()
	var pm := PanoramaSkyMaterial.new()
	pm.panorama = load("res://assets/hdri/sky.hdr")
	sky.sky_material = pm
	e.background_mode = Environment.BG_SKY
	e.sky = sky
	e.sky_rotation = Vector3(0, deg_to_rad(-8), 0)
	e.background_energy_multiplier = 1.0
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.tonemap_exposure = 1.0
	e.sdfgi_enabled = true
	e.sdfgi_use_occlusion = true
	e.sdfgi_cascades = 4
	e.sdfgi_min_cell_size = 0.12
	e.sdfgi_bounce_feedback = 0.45
	e.ssao_enabled = true
	e.ssao_radius = 0.7
	e.ssao_intensity = 2.2
	e.ssil_enabled = true
	e.ssil_intensity = 0.7
	e.ssr_enabled = true
	e.glow_enabled = true
	e.glow_intensity = 0.35
	e.glow_bloom = 0.02
	e.fog_enabled = true
	e.fog_light_color = Color(0.66, 0.73, 0.80)
	e.fog_density = 0.0016
	e.fog_aerial_perspective = 0.55 # Dunst nimmt die Farbe des Himmels an, kein harter Horizont
	e.fog_sky_affect = 0.0
	e.adjustment_enabled = true
	e.adjustment_contrast = 1.06
	e.adjustment_saturation = 1.04
	env = WorldEnvironment.new()
	env.environment = e
	add_child(env)
	sun = DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.93, 0.82)
	sun.light_energy = 2.6
	sun.light_angular_distance = 0.5
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 90.0
	sun.shadow_bias = 0.03
	sun.shadow_normal_bias = 1.0
	add_child(sun)
	var to_sun := Vector3(-0.766 * cos(deg_to_rad(48)), sin(deg_to_rad(48)), 0.643 * cos(deg_to_rad(48)))
	sun.look_at_from_position(to_sun * 50.0, Vector3.ZERO)


func _exposure() -> CameraAttributesPractical:
	var a := CameraAttributesPractical.new()
	a.auto_exposure_enabled = true
	a.auto_exposure_scale = 0.34
	a.auto_exposure_speed = 1.6
	a.auto_exposure_min_sensitivity = 60.0
	a.auto_exposure_max_sensitivity = 700.0
	return a


## Warme Lampe mit Schatten; energy in Godot-Einheiten.
func lamp(x: float, y: float, z: float, energy: float, reach: float, shadow := true) -> void:
	var l := OmniLight3D.new()
	l.position = house_frame * v(x, y, z)
	l.light_color = Color(1.0, 0.88, 0.72)
	l.light_energy = energy
	l.omni_range = reach
	l.light_size = 0.06
	l.shadow_enabled = shadow
	l.shadow_bias = 0.04
	l.distance_fade_enabled = true
	l.omni_shadow_mode = OmniLight3D.SHADOW_CUBE
	l.distance_fade_begin = 30.0
	l.distance_fade_shadow = 11.0
	l.distance_fade_length = 6.0
	l.set_meta("shadow", shadow)
	lamps.append(l)
	add_child(l)


func probe(x0: float, y0: float, z0: float, x1: float, y1: float, z1: float, interior := true) -> void:
	var p := ReflectionProbe.new()
	p.position = house_frame * ((v(x0, y0, z0) + v(x1, y1, z1)) / 2.0)
	p.size = (v(x1, y1, z1) - v(x0, y0, z0)).abs() + Vector3.ONE * 0.1
	p.box_projection = true
	p.interior = interior
	p.ambient_mode = ReflectionProbe.AMBIENT_DISABLED
	p.max_distance = 40.0
	p.enable_shadows = false
	add_child(p)


# --- Häuser ---------------------------------------------------------------------------------------
func _houses() -> void:
	var h := (load("res://assets/haus/probehaus.glb") as PackedScene).instantiate() as Node3D
	h.name = "Probehaus"
	add_child(h)
	_dress(h, true)
	row = StadtHaeuser.new(self)


func _dress(root: Node3D, playable: bool) -> void:
	for m: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		var glass := false
		for i in m.mesh.get_surface_count():
			var mat := m.mesh.surface_get_material(i)
			if mat and not mat is ShaderMaterial and StadtMaterials.kennt(mat.resource_name):
				m.mesh.surface_set_material(i, StadtMaterials.get_mat(mat.resource_name))
			glass = glass or (mat and mat.resource_name in ["glas", "fensterscheibe"])
		var n := String(m.name)
		if n.contains("gardine") or n.contains("schrift") or n.contains("heizkoerper"):
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if not playable or n.contains("schrift") else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		if not playable:
			if n.contains("fensterfern") or n.contains("_fern"):
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			continue
		if n.get_slice("_", 0) in ["dreh", "zug", "kipp", "pendel", "schirm", "feder", "wippe", "kreisel", "vorhang"]:
			_movable(m)
			continue
		var skip := false
		for k: String in NO_COLLISION:
			skip = skip or n.contains(k)
		if not skip:
			m.create_trimesh_collision()


## Macht aus einem Bauteil ein bedienbares: Art und Weg stehen im Objektnamen (dreh_p88_…, zug_p34_…).
func _movable(m: MeshInstance3D) -> void:
	var p := String(m.name).split("_")
	var amount := float(p[1].substr(1)) * (-1.0 if p[1].begins_with("m") else 1.0)
	var gear: bool = p[0] in ["feder", "wippe", "kreisel"] or String(m.name).contains("_sitz") or String(m.name).contains("klettertau")
	var b: Movable = Spielgeraet.new() if gear else (Swing.new() if p[0] == "pendel" else Movable.new())
	var s := CollisionShape3D.new()
	var a := m.mesh.get_aabb()
	if p[0] == "dreh":
		var box := BoxShape3D.new()
		box.size = Vector3(a.size.x, a.size.y, 0.05)
		s.shape = box
		s.position = a.get_center()
	elif p[0] == "pendel":
		var box := BoxShape3D.new()
		box.size = Vector3(a.size.x, 0.12, a.size.z + 0.06)
		s.shape = box
		s.position = Vector3(0, a.position.y + 0.06, 0)
	elif p[0] == "schirm":
		var c := CylinderShape3D.new()
		c.radius = 0.5
		c.height = a.size.y
		s.shape = c
		s.position = a.get_center()
	elif String(m.name).contains("schalter"):
		var box := BoxShape3D.new()
		box.size = Vector3.ONE * 0.10
		s.shape = box
	elif p[0] in ["kipp", "feder", "wippe", "vorhang"]:
		var box := BoxShape3D.new()
		box.size = a.size
		s.shape = box
		s.position = a.get_center()
	else:
		s.shape = m.mesh.create_trimesh_shape()
	b.add_child(s)
	m.add_child(b)
	b.name = "Beweglich"
	b.setup(m, amount if p[0] in ["dreh", "kipp", "pendel", "feder", "wippe", "kreisel"] else 0.0, Vector3(0, 0, amount / 100.0) if p[0] == "zug" else Vector3.ZERO)
	if p[0] in ["kipp", "pendel", "feder", "wippe"]:
		b.axis = Vector3.RIGHT
	if gear:
		(b as Spielgeraet).prepare(p[0], a)
	elif p[0] == "schirm":
		b.folded = Vector3(0.13, 2.7, 0.13)
	elif p[0] == "vorhang": # Schal zieht sich zur Fenstermitte auf
		b.folded = Vector3(amount / 100.0, 1, 1)
	movables.append(b)


## Markisen des Cafés: Kurbelkasten neben dem Schaufenster fährt sie ein und aus.
func _awnings() -> void:
	for m: MeshInstance3D in find_children("probehaus_markise*", "MeshInstance3D", true, false):
		var b := Movable.new()
		var s := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(0.14, 0.45, 0.14)
		s.shape = box
		b.add_child(s)
		add_child(b)
		var x := m.global_position.x + (1.72 if m.global_position.x < 6.0 else -1.72)
		b.position = v(x, -0.06, 1.25)
		b.setup(m, 0.0, Vector3.ZERO)
		b.folded = Vector3(1.0, 0.30, 0.10)
		movables.append(b)
		var rod := MeshInstance3D.new()
		var rm := CylinderMesh.new()
		rm.top_radius = 0.011
		rm.bottom_radius = 0.011
		rm.height = 2.1
		rod.mesh = rm
		rod.material_override = StadtMaterials.get_mat("zink")
		rod.position = v(x, -0.07, 2.25)
		add_child(rod)
		for q in [[Vector3(0.0, 1.2, 0.07), Vector3(0.02, 0.02, 0.12)], [Vector3(0.0, 1.12, 0.125), Vector3(0.022, 0.18, 0.022)], [Vector3(0.0, 1.03, 0.16), Vector3(0.026, 0.026, 0.09)],
				[Vector3(0.0, 2.95, 0.03), Vector3(0.03, 0.03, 0.09)], [Vector3(0.0, 1.35, 0.03), Vector3(0.03, 0.03, 0.09)]]:
			var c := MeshInstance3D.new()
			var cm := BoxMesh.new()
			cm.size = q[1]
			c.mesh = cm
			c.material_override = StadtMaterials.get_mat("lack_laden" if q[1].z < 0.1 and q[1].y < 0.03 else "zink")
			c.position = Vector3(x, 0, 0) + q[0]
			add_child(c)


func _static(shape: Shape3D, pos: Vector3, rot := Basis.IDENTITY) -> void:
	pos = house_frame * pos
	rot = house_frame.basis * rot
	var b := StaticBody3D.new()
	var s := CollisionShape3D.new()
	s.shape = shape
	b.add_child(s)
	b.transform = Transform3D(rot, pos)
	add_child(b)


## Schräge Ebenen statt Einzelstufen, dazu unsichtbare Wände an den Geländern.
func _stairs() -> void:
	for k in 3:
		flight(11.55, 14.27, FLOOR[k], FLOOR[k + 1])


## Kollision einer Treppe mit Zwischenpodest (gleiche Maße wie stairs() in blender/house.py).
func flight(x0: float, x1: float, z0: float, z1: float, y0 := 7.05, back := 11.58) -> void:
	var xm := (x0 + x1) / 2.0
	var n := roundi((z1 - z0) / 2.0 / 0.172)
	var td := 0.275
	var zm := (z0 + z1) / 2.0
	var ye := y0 + (n - 1) * td
	var run := n * td
	var ang := atan2(zm - z0, run)
	for f in 2:
		var s := BoxShape3D.new()
		s.size = Vector3(x1 - xm - 0.06, 0.12, Vector2(run, zm - z0).length())
		var cx := (xm + 0.06 + x1) / 2.0 if f == 0 else (x0 + xm - 0.06) / 2.0
		var y_mid := y0 + run / 2.0 - (td if f == 0 else 0.0)
		var z_mid := (z0 + zm) / 2.0 if f == 0 else (zm + z1) / 2.0
		var basis_ := Basis(Vector3.RIGHT, ang if f == 0 else -ang)
		_static(s, v(cx, y_mid, z_mid) - basis_.y * 0.06, basis_)
		var r := BoxShape3D.new()
		r.size = Vector3(0.05, 1.0, s.size.z - 0.75)
		_static(r, v(xm + (0.06 if f == 0 else -0.06), y_mid, z_mid + 0.55), basis_)
	var land := BoxShape3D.new()
	land.size = Vector3(x1 - x0, 0.2, back - ye)
	_static(land, v(xm, (ye + back) / 2.0, zm - 0.1))


func box(x0: float, y0: float, z0: float, x1: float, y1: float, z1: float, mat: String, collide := true) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var a := v(x0, y1, z0)
	var b := v(x1, y0, z1)
	for f in 6:
		var ax := f / 2
		var n := Vector3.ZERO
		n[ax] = 1.0 if f % 2 == 0 else -1.0
		var u := Vector3.ZERO
		u[(ax + 1) % 3] = 1.0
		var w := n.cross(u)
		var c := (a + b) / 2.0
		var e := (b - a) / 2.0
		for q in [[-1, -1], [1, 1], [1, -1], [-1, -1], [-1, 1], [1, 1]]:
			var p: Vector3 = c + (n + u * q[0] + w * q[1]) * e
			st.set_normal(n)
			st.set_uv(Vector2(p.x, p.z) if ax == 1 else (Vector2(p.x, -p.y) if ax == 2 else Vector2(p.z, -p.y)))
			st.add_vertex(p)
	st.generate_tangents()
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	m.material_override = StadtMaterials.get_mat(mat)
	into.add_child(m)
	if collide:
		var s := BoxShape3D.new()
		s.size = (b - a).abs()
		_static(s, (a + b) / 2.0)


func _ground() -> void:
	for s in [[0.0, 1.0], [-19.0, -1.0]]: # Gehwege beider Seiten: Mosaik, Platten, Mosaik, Bordstein
		var y0: float = s[0]
		var d: float = s[1]
		for q in [[0.0, 0.75, "mosaik"], [0.75, 2.75, "gehweg"], [2.75, 3.36, "mosaik"], [3.36, 3.5, "granit"]]:
			var a: float = y0 - d * q[0]
			var b: float = y0 - d * q[1]
			box(-97, minf(a, b), -0.4, 111, maxf(a, b), -0.02 if q[2] != "granit" else -0.012, q[2])
	box(-97, -15.5, -0.5, 111, -3.5, -0.15, "asphalt")
	for y in [-3.72, -15.5]:
		box(-97, y, -0.3, 111, y + 0.22, -0.142, "mosaik", false)


# --- Modelle setzen ------------------------------------------------------------------------------------
func _model(n: String, only: Array) -> Node3D:
	if n == "book_encyclopedia_set_01":
		return _book_set()
	var path := "res://assets/models/%s/%s.gltf" % [n, n]
	if not ResourceLoader.exists(path):
		path = "res://assets/models/%s.glb" % n
	var s := (load(path) as PackedScene).instantiate() as Node3D
	for fr: Array in PICTURES:
		if n == fr[0]: # leere Bilderrahmen mit Fotos füllen
			var q := MeshInstance3D.new()
			var pm := QuadMesh.new()
			pm.size = Vector2(fr[1], fr[2])
			var mt := StandardMaterial3D.new()
			mt.albedo_texture = load("res://assets/bilder/foto_%d.jpg" % (_photo % 2 * 2 + int(fr[4])))
			mt.roughness = 0.5
			pm.material = mt
			q.mesh = pm
			q.position = Vector3(0, fr[3], fr[5])
			s.add_child(q)
			_photo += 1
	if not only.is_empty():
		for m: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
			var keep := false
			for k: String in only:
				keep = keep or String(m.name).ends_with(k)
			if not keep:
				m.mesh = null
	return s


static var _books_mesh: Mesh

## Buchreihe: 20 Bücher als ein leichtes Netz (blender/buecher.py) mit den Materialien des Originalmodells.
func _book_set() -> Node3D:
	if _books_mesh == null:
		var src := (load("res://assets/models/book_encyclopedia_set_01/book_encyclopedia_set_01.gltf") as PackedScene).instantiate()
		var mats := {}
		for m: MeshInstance3D in src.find_children("*", "MeshInstance3D", true, false):
			for i in m.mesh.get_surface_count():
				mats[m.mesh.surface_get_material(i).resource_name] = m.mesh.surface_get_material(i)
		src.free()
		var light := (load("res://assets/haus/buecher.glb") as PackedScene).instantiate()
		_books_mesh = (light.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
		for i in _books_mesh.get_surface_count():
			var kind: String = _books_mesh.surface_get_material(i).resource_name
			var mat := (mats[kind] as BaseMaterial3D).duplicate() as BaseMaterial3D
			mat.vertex_color_use_as_albedo = kind.ends_with("cover")
			_books_mesh.surface_set_material(i, mat)
		light.free()
	var root := Node3D.new()
	var mi := MeshInstance3D.new()
	mi.mesh = _books_mesh
	mi.lod_bias = 0.25
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(mi)
	return root


static func bounds(s: Node3D) -> AABB:
	var out := AABB()
	var first := true
	for m: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
		if m.mesh == null:
			continue
		var x := m.transform
		var p := m.get_parent()
		while p != s and p is Node3D:
			x = (p as Node3D).transform * x
			p = p.get_parent()
		if s is Node3D:
			x = s.transform * x
		var a := x * m.mesh.get_aabb()
		out = a if first else out.merge(a)
		first = false
	return out


static var _weight := {}

static func _heavy(m: Mesh) -> bool:
	if not _weight.has(m):
		var n := 0
		if m is ArrayMesh:
			for i in m.get_surface_count():
				n += (m as ArrayMesh).surface_get_array_index_len(i) / 3
		_weight[m] = n > 9000
	return _weight[m]


## Stellt ein Modell auf. mode: floor (Unterkante auf z), ceil (Oberkante auf z), wall (Rückseite auf Punkt, z = Mitte).
func put(n: String, x: float, y: float, z: float, deg := 0.0, o := {}) -> Node3D:
	var s := _model(n, o.get("only", []))
	if o.has("first"):
		var ms := s.find_children("*", "MeshInstance3D", true, false)
		for i in range(1, ms.size()):
			(ms[i] as MeshInstance3D).mesh = null
	var sc: float = o.get("scale", 1.0)
	s.scale = Vector3.ONE * sc * s.scale.x
	var a := bounds(s)
	var c := a.get_center()
	var mode: String = o.get("mode", "floor")
	var piv := Vector3(c.x, a.position.y, c.z)
	if mode == "ceil":
		piv.y = a.end.y
	elif mode == "wall":
		piv = Vector3(c.x, c.y, a.position.z)
	s.position -= piv
	var mass: float = o.get("mass", 0.0)
	var h: Node3D
	if mass > 0.0:
		var b := RigidBody3D.new()
		b.mass = mass
		b.collision_layer = 4
		b.collision_mask = 1 | 2 | 4
		b.sleeping = true
		b.can_sleep = true
		loose.append(b)
		h = b
		for m: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
			if m.mesh:
				var q := CollisionShape3D.new()
				q.shape = m.mesh.create_convex_shape(true, true)
				var t := m.transform
				var p := m.get_parent()
				while p != s:
					t = (p as Node3D).transform * t
					p = p.get_parent()
				t = s.transform * t
				var sc3 := t.basis.get_scale()
				if not sc3.is_equal_approx(Vector3.ONE):
					var pts := (q.shape as ConvexPolygonShape3D).points
					for i in pts.size():
						pts[i] = Basis.from_scale(sc3) * pts[i]
					(q.shape as ConvexPolygonShape3D).points = pts
					t.basis = t.basis.orthonormalized()
				q.transform = t
				b.add_child(q)
	else:
		h = Node3D.new()
		if o.get("solid", mode == "floor"):
			if n.contains("table") or n.contains("shelves"): # genaue Form, damit Stühle darunter passen
				for m: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
					if m.mesh and not String(m.name).contains("cloth") and not String(m.name).contains("drawer"):
						m.create_trimesh_collision()
			else:
				var q := BoxShape3D.new()
				q.size = a.size.max(Vector3.ONE * 0.02)
				var b2 := StaticBody3D.new()
				var cs := CollisionShape3D.new()
				cs.shape = q
				cs.position = a.get_center() - piv
				b2.add_child(cs)
				h.add_child(b2)
	h.add_child(s)
	if not o.has("far"): # Einrichtung aus der Ferne ausblenden, Kleinteile früher
		var size := (a.size * 1.0).length()
		for m: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
			m.visibility_range_end = clampf(size * 40.0, 12.0, 60.0)
			if m.mesh and _heavy(m.mesh):
				m.lod_bias = 0.35
			if size < 0.3 or mode == "ceil":
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	h.position = v(x, y, z)
	h.rotation.y = deg_to_rad(deg)
	into.add_child(h)
	for m: MeshInstance3D in s.find_children("*_drawer_*", "MeshInstance3D", true, false):
		var b3 := Movable.new()
		var c3 := CollisionShape3D.new()
		c3.shape = m.mesh.create_convex_shape()
		b3.add_child(c3)
		m.add_child(b3)
		b3.setup(m, 0.0, Vector3(0.24, 0, 0) if n.begins_with("wooden_display") else Vector3(0, 0, 0.3))
		movables.append(b3)
	return h


func pendant(n: String, x: float, y: float, ceiling: float, energy: float, reach: float, down: float) -> void:
	# Leuchten aus der Lichtberechnung nehmen: direkt am Lichtpunkt würde ihre Fläche unendlich hell, das ergibt weiße Flecke auf Glas
	for m: MeshInstance3D in put(n, x, y, ceiling, 0, {"mode": "ceil"}).find_children("*", "MeshInstance3D", true, false):
		m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	lamp(x, y, ceiling - down, energy, reach)


# --- Räume ----------------------------------------------------------------------------------------------
func _cafe() -> void:
	for x in [2.0, 4.4, 7.9, 10.2]:
		pendant("hanging_industrial_lamp", x, 2.4, 3.88, 1.5, 6.5, 1.5)
	for x in [4.2, 6.15, 8.1]:
		pendant("hanging_industrial_lamp", x, 5.95, 3.88, 1.5, 6.0, 1.5)
	probe(-14.0, -19.0, -0.3, 29.0, -0.05, 18.0, false)
	# bewusst keine Spiegelsonde: ihre Aufnahme enthielt ungültige Werte (Raum schwarz-weiß), GI und SSR reichen hier
	var i := 0
	for t in [[1.45, 2.0], [3.3, 2.5], [9.0, 2.5], [10.5, 3.9], [1.4, 4.6]]:
		put("round_wooden_table_02", t[0], t[1], 0, i * 37)
		for s in [-1, 1]:
			var a := deg_to_rad(20 + i * 55)
			put("dining_chair_02", t[0] + s * 0.62 * sin(a), t[1] - s * 0.62 * cos(a), 0, 20 + i * 55 + (180 if s > 0 else 0) + s * 7, {"mass": 5.0})
		put("tea_set_01", t[0] + 0.12, t[1] + 0.05, 0.752, i * 60, {"only": ["cup_small_01"], "mass": 0.25})
		if i % 2 == 0:
			put("tea_set_01", t[0] - 0.14, t[1] - 0.1, 0.752, 0, {"only": ["plate_large_circular_03"]})
			put("croissant", t[0] - 0.14, t[1] - 0.1, 0.768, i * 70, {"mass": 0.08})
		put("potted_plant_04", t[0] - 0.05, t[1] + 0.2, 0.752, i * 80, {"scale": 0.75, "mass": 0.8})
		i += 1
	for x in [7.35, 8.0, 8.65]:
		put("bar_chair_round_01", x, 5.36, 0, x * 40, {"mass": 5.0})
	put("CashRegister_01", 7.35, 6.12, 1.062, 180)
	for q in 5:
		put("carrot_cake" if q % 2 else "strawberry_chocolate_cake", 3.98 + q * 0.34, 6.08, 1.09, q * 50)
	for q in 9:
		put("croissant", 5.65 + (q % 3) * 0.24, 5.93 + (q / 3) * 0.11, 1.09, 80 + q * 13)
	put("wicker_basket_01", 6.6, 6.08, 1.09, 0)
	for q in 5:
		put("croissant", 6.52 + (q % 3) * 0.07, 6.04 + (q % 2) * 0.08, 1.115 + q * 0.012, q * 47)
	for q in 9: # Croissants auf der Etagere
		put("croissant", 3.95 + q * 0.33, 6.05, 1.30, 60 + q * 9)
	put("vintage_electric_kettle", 6.9, 7.95, 0.94, 20)
	put("brass_pot_01", 5.2, 7.95, 0.94, 0, {"mass": 1.2})
	put("wooden_cutting_board", 4.4, 7.9, 0.94, 8)
	put("wicker_basket_01", 3.7, 7.95, 0.94, 5)
	for q in 4:
		put("lemon", 3.64 + (q % 2) * 0.09, 7.9 + (q / 2) * 0.09, 0.975, q * 70)
	var bot := ["bordeaux", "alsace", "burgundy", "champagne"]
	for q in 26:
		if q % 9 != 7:
			put("wine_bottles_01", 3.55 + q * 0.2, 8.04, 2.485, q * 31, {"only": [bot[(q * 5 + q / 4) % 4]], "mass": 1.2})
	for q in 9:
		put("tea_set_01", 3.6 + q * 0.17, 8.04, 2.035, q * 23, {"only": ["cup_small_01"]})
	put("tea_set_01", 5.5, 8.04, 2.035, 10, {"only": ["teapot_01"]})
	put("ceramic_vase_01", 6.0, 8.04, 2.035)
	put("ceramic_vase_02", 6.4, 8.04, 2.035)
	put("potted_plant_04", 6.9, 8.04, 2.035)
	put("book_encyclopedia_set_01", 7.6, 8.06, 2.035)
	put("potted_plant_04", 8.6, 8.04, 2.035, 70)
	for q in 8:
		put("wine_bottles_01", 3.6 + q * 0.13, 8.04, 1.585, q * 31, {"only": [bot[q % 4]]})
	put("potted_plant_04", 5.0, 8.04, 1.585, 30)
	for q in 8:
		put("tea_set_01", 5.4 + q * 0.17, 8.04, 1.585, q * 23, {"only": ["cup_small_01"]})
	put("potted_plant_01", 11.0, 5.9, 0, 40)
	put("potted_plant_02", 0.85, 7.55, 0, 90, {"mass": 9.0})
	put("wooden_display_shelves_01", 0.56, 6.2, 0, 0)
	for q in 3:
		put("wine_bottles_01", 0.55, 5.95 + q * 0.2, 1.2, q * 30, {"only": [bot[q]]})
	for w in [["hanging_picture_frame_01", 0.33, 2.2, 90], ["fancy_picture_frame_01", 0.33, 3.2, 90], ["hanging_picture_frame_03", 0.33, 4.1, 90],
			["ornate_mirror_01", 0.33, 5.0, 90], ["hanging_picture_frame_02", 11.39, 2.0, -90], ["fancy_picture_frame_02", 11.39, 3.3, -90],
			["hanging_picture_frame_01", 11.39, 4.6, -90], ["hanging_picture_frame_03", 11.39, 5.6, -90], ["wall_clock", 1.9, 8.19, 0]]:
		put(w[0], w[1], w[2], 1.95, w[3], {"mode": "wall"})
	for w in [1.7, 3.7, 8.6, 10.6]: # Auslage in den Schaufenstern
		put("potted_plant_04", w, 0.40, 0.65, w * 60)
	put("strawberry_chocolate_cake", 2.3, 0.40, 0.65)
	put("carrot_cake", 2.9, 0.40, 0.65, 40)
	put("wicker_basket_01", 9.2, 0.40, 0.65)
	for q in 5:
		put("croissant", 9.12 + (q % 3) * 0.07, 0.36 + (q % 2) * 0.08, 0.675 + q * 0.012, q * 47)
	put("brass_vase_01", 10.0, 0.40, 0.65, 0, {"scale": 0.7})


func _storage() -> void:
	probe(0.35, 8.35, 0, 11.38, 11.56, 3.9)
	for x in [3.0, 8.5]:
		pendant("hanging_industrial_lamp", x, 10.0, 3.88, 1.6, 7.0, 1.5)
	var jars := ["ceramic_vase_01", "brass_pot_01", "wicker_basket_01", "wooden_bowl_01", "ceramic_vase_02"]
	for x in 4:
		for q in 6:
			put("wine_bottles_01", 0.85 + x * 1.3 + q * 0.13, 11.3, 1.655, q * 50, {"only": [["bordeaux", "burgundy"][x % 2]]})
		put(jars[x], 1.2 + x * 1.3, 11.28, 1.147, x * 40)
		put(jars[(x + 2) % 5], 0.9 + x * 1.3, 11.28, 1.147, x * 40)
	for x in [1.2, 2.5, 3.8, 5.1]:
		put("steel_frame_shelves_01", x, 11.28, 0, 0, {"scale": 0.1})
	for q in 7:
		put("cardboard_box_01", 1.0 + q * 0.68, 11.28, [0.135, 0.642, 0.135][q % 3], q * 4 - 10, {"scale": 0.75})
	for q in 3:
		put("wooden_crate_01", 11.0, 9.7, q * 0.352, 90 + q * 3.0, {"mass": 5.0})
	put("wine_barrel_01", 9.0, 11.1, 0)
	put("wine_barrel_01", 9.95, 11.1, 0, 70)
	put("trashbag", 0.8, 9.0, 0)
	put("metal_trash_can", 10.9, 11.1, 0, 0, {"only": ["trash_can", "handle_left", "handle_right"]})


func _stairwell() -> void:
	probe(11.55, 0.45, 0, 14.27, 11.56, 3.9)
	for p in [[12.9, 3.0, 3.88], [12.9, 6.4, 7.28], [12.9, 6.4, 10.68]]:
		pendant("modern_ceiling_lamp_01", p[0], p[1], p[2], 1.3, 6.5, 0.8)
	put("hanging_picture_frame_02", 11.55, 3.6, 1.8, 90, {"mode": "wall"})
	put("potted_plant_02", 13.75, 5.2, 0, 30, {"mass": 9.0})


func _flat() -> void:
	var z: float = FLOOR[1]
	var c := z + 3.1
	# Salon
	probe(0.35, 0.45, z, 7.28, 5.68, c)
	put("Chandelier_03", 3.85, 3.0, c - 0.04, 0, {"mode": "ceil"})
	lamp(3.85, 3.0, c - 1.25, 1.6, 8.0)
	box(1.0, 1.45, z, 4.6, 4.45, z + 0.012, "teppich", false)
	put("sofa_03", 0.95, 2.95, z, 90)
	put("throw_pillows_01", 0.95, 2.2, z + 0.46, 80, {"only": ["pillow01"], "mass": 0.4, "scale": 0.8})
	put("throw_pillows_01", 0.95, 3.75, z + 0.46, 100, {"only": ["pillow02"], "mass": 0.4, "scale": 0.8})
	put("modern_coffee_table_01", 2.3, 2.95, z + 0.012, 0)
	put("tea_set_01", 2.3, 2.7, z + 0.405, 40, {"only": ["teapot_01"], "mass": 0.7})
	put("tea_set_01", 2.4, 3.0, z + 0.405, 10, {"only": ["cup_small_01"], "mass": 0.25})
	put("wooden_bowl_01", 2.25, 3.3, z + 0.405, 0, {"mass": 0.4})
	put("modern_arm_chair_01", 3.75, 2.0, z + 0.012, -65)
	put("mid_century_lounge_chair", 3.85, 3.75, z + 0.012, -110)
	put("wooden_bookshelf_worn", 1.9, 5.38, z, 0)
	_books(1.9, 5.38, z, 0, 3)
	put("modern_wooden_cabinet", 7.02, 2.1, z, -90)
	put("Television_01", 7.0, 1.6, z + 0.685, -90)
	put("brass_vase_01", 7.05, 2.6, z + 0.685, 0, {"mass": 2.0, "scale": 0.7})
	put("ceramic_vase_02", 7.05, 2.95, z + 0.685, 0, {"mass": 1.0})
	put("drawer_cabinet", 6.15, 5.43, z, 0)
	put("potted_plant_01", 0.8, 0.95, z, 10)
	put("potted_plant_02", 6.85, 5.0, z, 10, {"mass": 9.0})
	for w in [["fancy_picture_frame_02", 0.33, 2.95, 1.9, 90], ["hanging_picture_frame_01", 0.33, 2.05, 1.85, 90], ["hanging_picture_frame_03", 0.33, 3.8, 1.85, 90],
			["ornate_mirror_01", 7.29, 2.6, 1.75, -90], ["hanging_picture_frame_02", 5.3, 5.69, 1.75, 0]]:
		put(w[0], w[1], w[2], z + w[3], w[4], {"mode": "wall"})
	# Küche
	probe(7.46, 0.45, z, 11.38, 5.68, c)
	pendant("modern_ceiling_lamp_01", 9.6, 2.8, c - 0.04, 1.5, 7.0, 0.8)
	put("electric_stove", 7.76, 2.22, z, 90)
	put("brass_pot_01", 7.7, 2.1, z + 0.865, 0, {"mass": 1.2, "scale": 0.8})
	put("dining_table", 9.6, 2.8, z, 90)
	for q in [[8.94, 2.35, 90], [8.94, 3.2, 90], [10.26, 2.35, -90], [10.26, 3.2, -90]]:
		put("dining_chair_02", q[0], q[1], z, q[2] + 4, {"mass": 5.0})
	put("wooden_bowl_01", 9.6, 2.8, z + 0.80, 0, {"mass": 0.5, "scale": 1.25})
	for q in 4:
		put("food_apple_01", 9.54 + (q % 2) * 0.11, 2.75 + (q / 2) * 0.11, z + 0.84, q * 80, {"mass": 0.15, "scale": 0.85})
	put("vintage_electric_kettle", 7.7, 3.2, z + 0.905, 60, {"mass": 1.0})
	put("wooden_cutting_board", 7.72, 2.75, z + 0.905, 95, {"mass": 0.6})
	put("croissant", 7.72, 2.75, z + 0.945, 30, {"mass": 0.08})
	put("wall_clock", 9.35, 5.69, z + 2.45, 0, {"mode": "wall"})
	put("hanging_picture_frame_01", 11.39, 2.7, z + 1.8, -90, {"mode": "wall"})
	put("potted_plant_04", 8.45, 0.40, z + 0.78, 0, {"mass": 0.8})
	# Schlafzimmer
	probe(11.56, 0.45, z, 14.26, 5.84, c)
	pendant("modern_ceiling_lamp_01", 12.9, 3.6, c, 1.2, 6.5, 0.8)
	put("GothicBed_01", 13.2, 2.3, z, -90)
	put("ClassicNightstand_01", 14.02, 1.15, z, -90)
	put("ClassicNightstand_01", 14.02, 3.4, z, -90)
	put("desk_lamp_arm_01", 14.02, 3.4, z + 0.70, -90, {"scale": 0.7})
	put("hanging_picture_frame_02", 14.27, 2.3, z + 1.95, -90, {"mode": "wall"})
	# Flur
	probe(0.35, 5.86, z, 11.38, 7.48, c)
	for x in [2.2, 8.2]:
		pendant("modern_ceiling_lamp_01", x, 6.65, c, 1.1, 6.0, 0.8)
	put("ClassicConsole_01", 0.6, 6.67, z, 90)
	put("ornate_mirror_01", 0.33, 6.67, z + 1.65, 90, {"mode": "wall"})
	put("hanging_picture_frame_01", 4.4, 7.49, z + 1.7, 0, {"mode": "wall"})
	put("fancy_picture_frame_01", 9.4, 7.49, z + 1.7, 0, {"mode": "wall"})
	# Bad
	probe(0.35, 7.66, z, 3.88, 11.56, c)
	pendant("modern_ceiling_lamp_01", 2.1, 9.6, c, 1.4, 6.0, 0.8)
	put("ornate_mirror_01", 0.34, 9.3, z + 1.85, 90, {"mode": "wall", "scale": 1.25})
	put("side_table_01", 3.55, 9.75, z, -90)
	put("potted_plant_04", 3.55, 9.75, z + 0.55, 0, {"mass": 0.8})
	# Arbeitszimmer
	probe(4.06, 7.66, z, 11.38, 11.56, c)
	pendant("modern_ceiling_lamp_01", 7.7, 9.6, c, 1.6, 8.0, 0.8)
	box(5.9, 8.8, z, 9.3, 10.8, z + 0.012, "teppich", false)
	put("painted_wooden_table", 10.9, 9.9, z, -90)
	put("SchoolChair_01", 10.2, 9.9, z, 90, {"mass": 4.0})
	put("vintage_day_bed", 4.55, 10.0, z, 90)
	put("wooden_bookshelf_worn", 9.6, 7.96, z, 180)
	put("wooden_bookshelf_worn", 8.15, 7.96, z, 180)
	put("Rockingchair_01", 7.0, 10.6, z + 0.012, 30)
	put("Ukulele_01", 5.35, 8.3, z, 0, {"mass": 0.6})
	put("football", 7.9, 10.4, z + 0.012, 0, {"mass": 0.43, "only": ["inflated"]})
	put("chess_set", 10.85, 10.45, z + 0.965, -90, {"scale": 0.8})
	put("classic_laptop", 10.85, 9.75, z + 0.965, -90)
	put("vintage_oil_lamp", 11.0, 9.1, z + 0.965, 0, {"mass": 1.0})
	for x in [9.6, 8.15]:
		_books(x, 7.96, z, 180, int(x * 10))
	put("hanging_picture_frame_02", 4.05, 10.0, z + 1.8, 90, {"mode": "wall"})
	put("fancy_picture_frame_02", 11.39, 9.9, z + 1.9, -90, {"mode": "wall"})


func _outside() -> void:
	for t in [[1.9, 10], [3.6, 70], [8.7, 35], [10.4, 100]]:
		put("round_wooden_table_02", t[0], -1.35, -0.02, t[1], {"scale": 0.9})
		var a := deg_to_rad(t[1])
		for s in [-1, 1]:
			put("dining_chair_02", t[0] + s * 0.58 * sin(a), -1.35 - s * 0.58 * cos(a), -0.02, t[1] + (180 if s > 0 else 0) + s * 9, {"mass": 5.0})
		put("potted_plant_04", t[0], -1.3, 0.66, t[1], {"scale": 0.8, "mass": 0.8})
	var board := put("standing_chalkboard_01", 4.75, -1.9, -0.02, 14)
	var chalk := Label3D.new()
	chalk.text = "Heute\n\nCappuccino   2,80\nCroissant   1,90\nErdbeertorte   3,60\nHausmischung   2,40"
	chalk.font_size = 58
	chalk.pixel_size = 0.00118
	chalk.line_spacing = 14
	chalk.modulate = Color(0.86, 0.85, 0.80)
	chalk.outline_size = 0
	chalk.shaded = true
	chalk.double_sided = false
	board.add_child(chalk)
	chalk.position = Vector3(0, 0.86, CHALK_Z)
	chalk.rotation.x = CHALK_TILT
	put("trashbag", -3.4, -3.05, -0.02, 20)
	put("metal_trash_can", -4.1, -3.0, -0.02, 0, {"only": ["trash_can", "handle_left", "handle_right", "_lid"]})
	for x in [4.68, 7.62]:
		put("planter_box_01", x, -0.42, -0.02)
		put("periwinkle_plant", x - 0.15, -0.42, 0.33, x * 50, {"solid": false, "only": ["_02_LOD0"], "scale": 1.2})
		put("periwinkle_plant", x + 0.15, -0.42, 0.33, x * 90, {"solid": false, "only": ["_01_LOD0"], "scale": 1.2})
	put("street_lamp_01", -1.5, -3.05, -0.02, 0, {"scale": 1.25, "far": true})
	put("street_lamp_01", 17.5, -3.05, -0.02, 0, {"scale": 1.25, "far": true})
	put("street_lamp_01", 7.0, -15.95, -0.02, 0, {"scale": 1.25, "far": true})
	put("street_lamp_01", -20.0, -3.05, -0.02, 0, {"scale": 1.25, "far": true})
	put("street_lamp_01", 36.0, -3.05, -0.02, 0, {"scale": 1.25, "far": true})
	put("water_manhole_cover", 5.5, -8.2, -0.17, 20, {"solid": false})
	for t in [[-9.5, -2.95, 0], [22.0, -2.95, 60], [-3.0, -16.1, 130], [16.0, -16.1, 200], [33.0, -16.1, 20], [-22, -16.1, 80]]:
		tree(t[0], t[1], t[2])
		box(t[0] - 0.7, t[1] - 0.35, -0.3, t[0] + 0.7, t[1] + 0.35, -0.008, "bitumen", false)
	for q in [["bmw_e30", -7.0, -4.7, 90], ["skoda_octavia", 15.8, -4.75, 90], ["mercedes_sprinter", 23.5, -4.95, 90], ["skoda_octavia", -14.0, -4.75, -90],
			["bmw_e30", 9.0, -14.4, -90], ["mercedes_sprinter", -8.0, -14.2, -90], ["skoda_octavia", 2.6, -14.3, -90], ["bmw_e30", 27.0, -14.4, 90],
			["skoda_octavia", 42.0, -4.75, 90], ["bmw_e30", -30.0, -4.7, 90], ["skoda_octavia", 50.0, -14.3, -90], ["bmw_e30", -40.0, -14.4, -90]]:
		put(q[0], q[1], q[2], -0.15, q[3], {"far": true})


## Straßenbaum mit Krone über Kopfhöhe, zwei Wuchsformen im Wechsel. size 0.5 entspricht rund 9 m Höhe.
func tree(x: float, y: float, deg: float, ground := -0.02, size := 0.5) -> void:
	var form := "a" if absi(roundi(x * 3.0 + y)) % 2 == 0 else "b"
	pflanze("%s_strasse_%s" % [baumart, form], x, y, ground, deg, size * 1.9)
	var s := CylinderShape3D.new()
	s.height = 3.0
	s.radius = 0.36 * size
	_static(s, v(x, y, ground + 1.4))


## Baum oder Strauch aus assets/pflanzen, ohne Kollision (Arten: tools/pflanzen.py).
func pflanze(art: String, x: float, y: float, z: float, deg: float, size := 1.0) -> Node3D:
	var n := StadtPflanzen.neu(art)
	n.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(deg)).scaled(Vector3.ONE * size), v(x, y, z))
	into.add_child(n)
	return n


## Regenschlieren unter Sohlbänken und Gesimsen.
func _leaks() -> void:
	var r := RandomNumberGenerator.new()
	r.seed = 4
	for k in [1, 2, 3]:
		for x in [1.55, 3.85, 6.15, 8.45, 10.75, 13.05]:
			var door: bool = k < 3 and (x == 3.85 or x == 10.75)
			for s in [-1, 1]:
				if door:
					continue
				_leak(x + s * r.randf_range(0.45, 0.68), FLOOR[k] + 0.70, r.randf_range(0.18, 0.4), r.randf_range(0.6, 1.3), r)
	for i in 11:
		_leak(0.7 + i * 1.3, FLOOR[1] - 0.34, r.randf_range(0.6, 1.2), r.randf_range(0.5, 1.0), r)
		_leak(0.7 + i * 1.3, 13.2, r.randf_range(0.6, 1.2), r.randf_range(0.6, 1.4), r)


## Verblasste Wandreklame (tools/werbung.py) auf einer Brandwand; nach = Außenrichtung der Wand.
func _reklame(nr: int, x: float, y: float, z: float, breit: float, nach: Vector3) -> void:
	var d := Decal.new()
	d.texture_albedo = load("res://assets/decals/reklame_%d.png" % nr)
	d.size = Vector3(breit, 1.0, breit * 2.0 / 3.0)
	d.transform = Transform3D(Basis(Vector3.UP.cross(nach), nach, Vector3.DOWN), v(x, y, z))
	d.normal_fade = 0.7
	d.albedo_mix = 0.9
	d.distance_fade_enabled = true
	d.distance_fade_begin = 170.0
	add_child(d)


func _leak(x: float, z: float, w: float, h: float, r: RandomNumberGenerator) -> void:
	var d := Decal.new()
	d.texture_albedo = load("res://assets/decals/leak_%s.png" % ["001", "003", "005"][r.randi() % 3])
	d.size = Vector3(w, 0.5, h)
	d.modulate = Color(0.55, 0.50, 0.42, 1.0)
	d.albedo_mix = r.randf_range(0.35, 0.7)
	d.position = v(x, 0.0, z - h / 2.0)
	d.rotation.x = PI / 2.0
	d.normal_fade = 0.6
	d.distance_fade_enabled = true
	d.distance_fade_begin = 45.0
	add_child(d)


## Auslagen und Licht in den Läden der direkten Nachbarn.
## Verdeckungskörper: Häuserblöcke und Geschossdecken, damit Unsichtbares nicht gezeichnet wird.
func _occluders() -> void:
	for b in [[0.4, 0.5, 3.95, 11.4, 11.5, 4.1], [0.4, 0.5, 7.35, 11.4, 11.5, 7.5], [0.4, 0.5, 10.75, 14.2, 5.8, 10.9],
			[0.1, 0.5, 0.2, 0.2, 11.5, 14.0], [14.4, 0.5, 0.2, 14.5, 11.5, 14.0], [11.42, 0.5, 0.2, 11.5, 11.5, 3.9]]:
		var o := OccluderInstance3D.new()
		var s := BoxOccluder3D.new()
		s.size = (v(b[3], b[4], b[5]) - v(b[0], b[1], b[2])).abs()
		o.occluder = s
		o.position = (v(b[0], b[1], b[2]) + v(b[3], b[4], b[5])) / 2.0
		add_child(o)


## Füllt ein Bücherregal; Böden des Modells liegen auf festen Höhen.
func _books(x: float, y: float, z: float, deg: float, seed_: int) -> void:
	var r := RandomNumberGenerator.new()
	r.seed = seed_
	var dir := 1.0 if deg == 0.0 else -1.0
	for h: float in [0.10, 0.40, 0.68, 0.96, 1.28, 1.66]:
		var u := -0.56
		while u < 0.36:
			if r.randf() < 0.72:
				put("book_encyclopedia_set_01", x + dir * (u + 0.13), y - dir * 0.05, z + h + 0.003, deg, {"scale": r.randf_range(0.9, 1.0), "solid": false})
				u += 0.27
			else:
				var k: String = ["ceramic_vase_02", "potted_plant_04", "wooden_bowl_01"][r.randi() % 3]
				put(k, x + dir * (u + 0.13), y - dir * 0.05, z + h + 0.003, r.randf() * 360, {"scale": 0.75, "solid": false})
				u += 0.27


## Lichterketten quer über die Straße.
func _garlands() -> void:
	var cable := SurfaceTool.new()
	cable.begin(Mesh.PRIMITIVE_TRIANGLES)
	var bulbs: Array[Vector3] = []
	for g in [[-3.0, 0.4, 6.0], [4.7, 11.3, 6.2], [10.2, 3.0, 5.9], [17.5, 20.0, 6.1]]:
		var a := v(g[0], -0.05, g[2])
		var b := v(g[1], -18.95, g[2] + 0.3)
		var prev := a
		for i in range(1, 49):
			var t := i / 48.0
			var p := a.lerp(b, t) + Vector3.DOWN * 1.25 * 4.0 * t * (1.0 - t)
			for k in 4:
				var o0 := Vector3(cos(k * PI / 2), sin(k * PI / 2), 0) * 0.009
				var o1 := Vector3(cos((k + 1) * PI / 2), sin((k + 1) * PI / 2), 0) * 0.009
				for q: Vector3 in [prev + o0, p + o1, p + o0, prev + o0, prev + o1, p + o1]:
					cable.set_normal(o0.normalized())
					cable.add_vertex(q)
			prev = p
			if i % 2 == 0 and i < 48:
				bulbs.append(p)
	var cm := MeshInstance3D.new()
	cm.mesh = cable.commit()
	var dark := StandardMaterial3D.new()
	dark.albedo_color = Color(0.02, 0.02, 0.02)
	dark.cull_mode = BaseMaterial3D.CULL_DISABLED
	cm.material_override = dark
	add_child(cm)
	var bulb := SphereMesh.new()
	bulb.radius = 0.038
	bulb.height = 0.095
	bulb.radial_segments = 12
	bulb.rings = 6
	var glow := StandardMaterial3D.new()
	glow.albedo_color = Color(1.0, 0.86, 0.62)
	glow.emission_enabled = true
	glow.emission = Color(1.0, 0.70, 0.36)
	glow.emission_energy_multiplier = 2.2
	bulb.material = glow
	var socket := CylinderMesh.new()
	socket.top_radius = 0.016
	socket.bottom_radius = 0.02
	socket.height = 0.06
	socket.radial_segments = 8
	socket.rings = 0
	socket.material = dark
	for part in [[bulb, -0.10], [socket, -0.03]]:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = part[0]
		mm.instance_count = bulbs.size()
		for i in bulbs.size():
			mm.set_instance_transform(i, Transform3D(Basis.IDENTITY, bulbs[i] + Vector3.UP * float(part[1])))
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		add_child(mi)
