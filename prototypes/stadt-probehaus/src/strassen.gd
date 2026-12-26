class_name StadtStrassen
extends StadtZentrum
## Straßennetz nach Karte 4: Autobahn mit 2 x 3 Spuren und sechs Ausfahrten, Ringstraße ohne Ende, Stadt- und Landstraßen,
## Brücken, Unterführungen und Tunnel. Geometrie und Lage stammen aus tools/strassennetz.py.

const KOLLISION := 170.0 ## feste Körper nur für Bauteile in diesem Umkreis
const FERN_HAUS := 170.0
const LAGE_TUNNEL := 1 << 9 ## Lichtebene ohne Sonne

const WELT := Vector2(820, 2030) ## Ursprung dieser Szene in der Karte (x, z)

var stuetzpunkt: MilStuetzpunkt
var netz: Node3D
var plan := {}
var verkehr: StadtStrassenVerkehr
var wald: StadtStrassenWald
var _zellen: Array[MeshInstance3D] = []
var _fest := {} ## MeshInstance3D -> StaticBody3D
var _halme: Node3D
var _halm_stoff: ShaderMaterial
var _leuchten: Array[OmniLight3D] = []
var _uhr := 0.0


func _ready() -> void:
	base()
	_stimmung()
	plan = JSON.parse_string(FileAccess.get_file_as_string("res://assets/haus/strassen.json"))
	MilStuetzpunkt.freihalten(plan, WELT)
	StadtFlughafenWelt.freihalten(plan, WELT)
	StadtFlughafenBerg.freihalten(plan, WELT)
	_bauteile()
	_muster()
	_haeuser()
	_gruen()
	_ausstattung()
	row._flush()
	_licht_unten()
	start(406.4, 214.0, 0.2, 200.0)
	player.eye.far = 6000.0
	var belichtung := player.eye.attributes as CameraAttributesPractical
	belichtung.auto_exposure_scale = 0.41
	belichtung.auto_exposure_min_sensitivity = 130.0 # untere Grenze der gemessenen Helligkeit: sonst überstrahlt die offene Landschaft
	_gras()
	verkehr = StadtStrassenVerkehr.new(plan.wege, player)
	add_child(verkehr)
	stuetzpunkt = MilStuetzpunkt.new()
	stuetzpunkt.position = MilStuetzpunkt.ORT - Vector3(WELT.x, 0, WELT.y)
	add_child(stuetzpunkt)
	stuetzpunkt.bauen()
	_umkreis(player.position)


## Weite Landschaft am späten Nachmittag: ohne SDFGI (Lichtlecks unter Brücken), dafür kräftige Kontaktschatten.
func _stimmung() -> void:
	var e := env.environment
	e.sdfgi_enabled = false
	e.ssao_radius = 1.8
	e.ssao_intensity = 3.0
	e.ssao_power = 1.6
	e.ssil_radius = 5.0
	e.ssil_intensity = 0.9
	e.glow_intensity = 0.16
	e.glow_bloom = 0.0
	e.glow_hdr_threshold = 1.6
	e.fog_density = 0.00028
	e.fog_aerial_perspective = 0.75
	e.adjustment_contrast = 1.06
	e.adjustment_saturation = 1.08
	sun.light_color = Color(1.0, 0.91, 0.78)
	sun.light_energy = 3.5
	sun.light_cull_mask &= ~LAGE_TUNNEL
	sun.directional_shadow_max_distance = 190.0
	var up := deg_to_rad(33)
	sun.look_at_from_position(Vector3(-0.74 * cos(up), sin(up), 0.673 * cos(up)) * 50.0, Vector3.ZERO)


## Straßen, Brücken, Gelände und Ausstattung in Zellen.
func _bauteile() -> void:
	netz = (load("res://assets/haus/strassen.glb") as PackedScene).instantiate() as Node3D
	add_child(netz)
	StadtFlughafenWelt.anpassen(netz)
	StadtFlughafenBerg.anpassen(netz)
	for m: MeshInstance3D in netz.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			m.mesh.surface_set_material(i, StadtStrassenMaterial.get_mat(m.mesh.surface_get_material(i).resource_name))
		var art := String(m.name).get_slice("_", 0)
		if art == "vorlage":
			m.visible = false
			continue
		m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		if art in ["fahrbahn", "markierung", "gelaende", "stadt", "tunnel", "tunnelmarke"]:
			m.lod_bias = 64.0 # vereinfachte Netze würden sich am Rand der Fahrbahn lösen
		if art.begins_with("tunnel"): # im Tunnel scheint keine Sonne, auch wenn die Schatten in der Ferne enden
			m.layers = LAGE_TUNNEL
		if art in ["markierung", "tunnelmarke"]:
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			m.visibility_range_end = 1500.0
		else:
			_zellen.append(m)


## Wiederholte Teile (Geländer, Pfosten, Lager, Leuchten) als Stapel in Kacheln.
func _muster() -> void:
	var weite := {"gelaender": 500.0, "plankenpfosten": 220.0, "lager": 300.0, "tunnelleuchte": 300.0, "wandreflektor": 160.0, "leitpfosten": 420.0, "notruf": 600.0, "nasenpoller": 700.0, "ablauf": 90.0}
	for n: String in plan.muster: # rueck_<Haus> stellt _haeuser() auf
		var vorlage := netz.find_child("vorlage_" + n, true, false) as MeshInstance3D
		var kacheln := {}
		for p: Array in plan.muster[n]:
			var k := Vector2i(floori(p[0] / 100.0), floori(p[1] / 100.0))
			var b := Basis(Vector3.UP, p[3]) * Basis(Vector3.BACK, p[4])
			kacheln.get_or_add(k, []).append(Transform3D(b.scaled(Vector3.ONE * float(p[5])), v(p[0], p[1], p[2])))
		for k: Vector2i in kacheln:
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = vorlage.mesh
			mm.instance_count = kacheln[k].size()
			for i in mm.instance_count:
				mm.set_instance_transform(i, kacheln[k][i])
			var g := MultiMeshInstance3D.new()
			g.multimesh = mm
			g.visibility_range_end = weite[n] + 70.0
			g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			if n in ["ablauf", "wandreflektor", "tunnelleuchte"]:
				g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(g)
		if n in ["notruf", "nasenpoller", "gelaender"]: # feste Körper; das Geländer hält auch Spieler auf der Brücke
			var a := vorlage.mesh.get_aabb()
			var s := BoxShape3D.new()
			s.size = a.size.max(Vector3.ONE * 0.08)
			for p: Array in plan.muster[n]:
				var t := Transform3D(Basis(Vector3.UP, p[3]) * Basis(Vector3.BACK, p[4]), v(p[0], p[1], p[2]))
				_static(s, t * a.get_center(), t.basis)


## Straßenzeilen: nah die Fassaden der Altbaustraße, fern einfache Baukörper mit gemalten Fronten.
func _haeuser() -> void:
	var src := (load("res://assets/haus/fern.glb") as PackedScene).instantiate() as Node3D
	_dress(src, false)
	var info := {}
	for d: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://assets/haus/strasse.json")):
		info[d.name] = d
	var r := RandomNumberGenerator.new()
	r.seed = 7
	for h: Array in plan.haeuser:
		var n: String = h[0]
		var t := Transform3D(Basis(Vector3.UP, h[4]), v(h[1], h[2], h[3]))
		for m: MeshInstance3D in src.find_child("fern_" + n, true, false).get_children():
			var g := MeshInstance3D.new()
			g.mesh = m.mesh
			g.transform = t * m.transform
			g.lod_bias = 0.5
			g.visibility_range_end = FERN_HAUS
			g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if m.name.ends_with("_zier") else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			add_child(g)
			g.custom_aabb = g.global_transform.affine_inverse() * (t * AABB(Vector3(0, 0, -12), Vector3(info[n].W, info[n].top, 12)))
		var rueck := MeshInstance3D.new()
		rueck.mesh = (netz.find_child("vorlage_rueck_" + n, true, false) as MeshInstance3D).mesh
		rueck.transform = t
		rueck.visibility_range_end = FERN_HAUS
		rueck.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		add_child(rueck)
		var f := StadtFernhaus.stapel(n, 0, false, [Transform3D.IDENTITY], r, true)
		f.transform = t
		f.visibility_range_begin = FERN_HAUS
		add_child(f)
		var s := BoxShape3D.new()
		s.size = Vector3(info[n].W, info[n].top, 12.0)
		_static(s, t * Vector3(info[n].W / 2.0, info[n].top / 2.0, -6.0), t.basis)
	src.free()


func _gruen() -> void:
	wald = StadtStrassenWald.new()
	add_child(wald)
	for i in plan.baeume.size(): # an der Landstraße Pinien, dazwischen einzelne Laubbäume und Kiefern
		var b: Array = plan.baeume[i]
		if (i * 7) % 10 < 7:
			b[0] = ["pinie_a", "pinie_b", "pinie_a", "kiefer_a"][i % 4]
	wald.dazu(plan.baeume)
	wald.dazu(plan.strassenbaeume)
	wald.dazu(plan.straeucher)
	var w := [] # Nadelwald mit Inseln aus Laubbäumen, am Rand und in tiefen Lagen Pinien
	for b: Array in plan.wald:
		var lage := StadtKueste.rausch(b[1], b[2], 0.10) + smoothstep(4.0, 34.0, b[3]) * 0.30
		var art := int(b[0])
		var liste: Array = ["fichte_a", "fichte_b", "fichte_a", "kiefer_b"] if lage > 0.10 else ["pinie_a", "kiefer_a", "pinie_b", "kiefer_b"] if lage > -0.16 else ["linde_strasse_b", "buche_park_a", "ahorn_strasse_a", "pinie_a"]
		w.append([liste[art], b[1], b[2], b[3] - 0.1, rad_to_deg(b[4]), b[5]])
	wald.dazu(w, 1.1)
	wald.fertig()
	for liste: Array in [plan.baeume, plan.strassenbaeume]:
		for b: Array in liste:
			var s := CylinderShape3D.new()
			s.radius = 0.20 * float(b[5])
			s.height = 3.0
			_static(s, v(b[1], b[2], b[3] + 1.4))


func _ausstattung() -> void:
	var r := RandomNumberGenerator.new()
	r.seed = 21
	for a: Array in plan.autos:
		var c := StadtStrassenAuto.new(a[0], r.randi() % 11)
		c.position = v(a[1], a[2], a[3])
		c.rotation.y = deg_to_rad(a[4] - 90.0)
		add_child(c)
		var s := BoxShape3D.new()
		s.size = Vector3(c.breite, c.hoehe - 0.1, c.laenge)
		_static(s, c.position + Vector3.UP * (c.hoehe * 0.5 + 0.05), c.basis)
	for l: Array in plan.laternen:
		put("street_lamp_01", l[0], l[1], l[2], l[3], {"scale": 1.35, "far": true})
	var st := StandardMaterial3D.new() # Schachtdeckel: Guss mit Riffelung
	st.albedo_color = Color(0.095, 0.092, 0.088)
	st.metallic = 0.6
	st.roughness = 0.55
	st.normal_enabled = true
	st.normal_texture = StadtMaterials.tex("rubber_tiles", "nor")
	st.normal_scale = 1.4
	st.uv1_scale = Vector3(3, 3, 1)
	var m := CylinderMesh.new()
	m.top_radius = 0.31
	m.bottom_radius = 0.33
	m.height = 0.02
	m.radial_segments = 40
	m.material = st
	for d: Array in plan.deckel:
		var g := MeshInstance3D.new()
		g.mesh = m
		g.position = v(d[0], d[1], d[2] - 0.003)
		g.visibility_range_end = 60.0
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(g)


## Licht in Unterführungen und im Tunnel: Leuchten an der Decke und Sonden, die das Himmelslicht dort dämpfen.
func _licht_unten() -> void:
	for p: Array in plan.muster.tunnelleuchte:
		var l := OmniLight3D.new()
		l.position = v(p[0], p[1], p[2] - 0.25)
		l.light_color = Color(1.0, 0.92, 0.78)
		l.light_energy = 2.2
		l.omni_range = 9.0
		l.distance_fade_enabled = true
		l.distance_fade_begin = 130.0
		l.distance_fade_length = 40.0
		add_child(l)
		_leuchten.append(l)
	for q: Array in plan.sonden: # Mitte, Maße, Drehung, Überblendung, Himmelsanteil
		var s := ReflectionProbe.new()
		s.position = v(q[0][0], q[0][1], q[0][2])
		s.rotation.y = q[2]
		s.size = Vector3(q[1][0], q[1][2], q[1][1])
		s.blend_distance = q[3]
		s.interior = true
		s.box_projection = true
		s.ambient_mode = ReflectionProbe.AMBIENT_COLOR
		s.ambient_color = Color(0.72, 0.76, 0.80)
		s.ambient_color_energy = float(q[4]) * 0.5
		s.update_mode = ReflectionProbe.UPDATE_ONCE
		s.max_distance = 120.0
		s.intensity = 0.35
		add_child(s)


## Halme in Kacheln, die mit der Kamera wandern; Höhe und Dichte aus der Halmkarte.
func _gras() -> void:
	var h: Dictionary = plan.halme
	var roh := FileAccess.get_file_as_bytes("res://assets/haus/strassen_halme.bin").decompress(int(h.breite) * int(h.hoehe) * 3, FileAccess.COMPRESSION_DEFLATE)
	var bild := Image.create_from_data(int(h.breite), int(h.hoehe), false, Image.FORMAT_RGB8, roh)
	MilStuetzpunkt.halme_frei(bild, h, WELT)
	StadtFlughafenWelt.halme_frei(bild, h, WELT)
	StadtFlughafenBerg.halme_frei(bild, h, WELT)
	RingBoden.halme(bild, h, WELT)
	var r := RandomNumberGenerator.new()
	r.seed = 5
	var vs := PackedVector3Array()
	var ns := PackedVector3Array()
	var uv := PackedVector2Array()
	var cu := PackedFloat32Array()
	var ix := PackedInt32Array()
	for i in 6200:
		var f := Vector2(r.randf_range(-3.25, 3.25), r.randf_range(-3.25, 3.25))
		var a := r.randf() * TAU
		var side := Vector3(cos(a), 0, sin(a)) * r.randf_range(0.0035, 0.007)
		var lean := Vector3(-sin(a), 0, cos(a)) * r.randf_range(-0.09, 0.09)
		var hh := r.randf_range(0.08, 0.24)
		var n0 := vs.size()
		for q: Array in [[-1.0, 0.0], [1.0, 0.0], [-0.7, 0.55], [0.7, 0.55], [0.0, 1.0]]:
			var p: Vector3 = side * q[0] + lean * q[1] * q[1] + Vector3(0, hh * q[1], 0)
			vs.append(p + Vector3(f.x, 0, f.y))
			ns.append(Vector3(-sin(a), 0.3, cos(a)).normalized())
			uv.append(Vector2(q[0] * 0.5 + 0.5, q[1]))
			cu.append_array([p.x, p.z])
		ix.append_array([n0, n0 + 2, n0 + 1, n0 + 1, n0 + 2, n0 + 3, n0 + 2, n0 + 4, n0 + 3])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = vs
	arr[Mesh.ARRAY_NORMAL] = ns
	arr[Mesh.ARRAY_TEX_UV] = uv
	arr[Mesh.ARRAY_CUSTOM0] = cu
	arr[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr, [], {}, Mesh.ARRAY_CUSTOM_RG_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	_halm_stoff = ShaderMaterial.new()
	_halm_stoff.shader = load("res://src/shaders/strassengras.gdshader")
	_halm_stoff.set_shader_parameter("karte", ImageTexture.create_from_image(bild))
	_halm_stoff.set_shader_parameter("lage", Vector4(float(h.x0) + global_position.x, float(h.y1) - global_position.z, h.mass, float(h.unten) + global_position.y)) # der Shader rechnet in Weltmetern
	_halm_stoff.set_shader_parameter("umfang", h.umfang)
	_halme = Node3D.new()
	add_child(_halme)
	for i in range(-4, 5):
		for k in range(-4, 5):
			if Vector2(i, k).length() > 4.4:
				continue
			var g := MeshInstance3D.new()
			g.mesh = m
			g.custom_aabb = AABB(Vector3(-3.4, -60, -3.4), Vector3(6.8, 120, 6.8))
			g.material_override = _halm_stoff
			g.position = Vector3(i * 6.5, 0, k * 6.5)
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			_halme.add_child(g)


## Rückt die Halme zur Kamera nach.
func halme_nach() -> void:
	var c := get_viewport().get_camera_3d()
	if c == null:
		return
	var p := c.global_position
	_halme.global_position = Vector3(snappedf(p.x, 6.5), 0, snappedf(p.z, 6.5))
	_halm_stoff.set_shader_parameter("mitte", p)


## Feste Körper für die Zellen rund um p anlegen, weiter weg wieder entfernen.
func _umkreis(p: Vector3) -> void:
	for m in _zellen:
		var a := m.global_transform * m.get_aabb()
		var q := p.clamp(a.position, a.end)
		var d := Vector2(p.x - q.x, p.z - q.z).length()
		if d < KOLLISION and not _fest.has(m):
			m.create_trimesh_collision()
			for c in m.get_children():
				if c is StaticBody3D:
					_fest[m] = c
		elif d > KOLLISION + 80.0 and _fest.has(m):
			_fest[m].queue_free()
			_fest.erase(m)


func _process(dt: float) -> void:
	halme_nach()
	_uhr += dt
	if _uhr > 1.0:
		_uhr = 0.0
		_umkreis(player.global_position)
