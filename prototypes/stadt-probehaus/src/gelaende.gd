class_name StadtGelaende
extends RefCounted
## Bodenflächen, Gehweg mit Rinne und Randsteinen, Strand mit Meer. Alle Maße in m, Höhen kommen als Callable hoehe(x, z).

const ORDNER := "res://assets/boden/"
const PEGEL := -0.30

static var _weisse_gischt: Texture2D


static func bild(n: String) -> Texture2D:
	return load(ORDNER + n + ".jpg")


## Netz über einem Rechteck; farbe(x, z) -> Color ist die Mischung für den Shader.
static func netz(flaeche: Rect2, schritt: float, hoehe: Callable, farbe := Callable()) -> ArrayMesh:
	var nx := maxi(1, roundi(flaeche.size.x / schritt))
	var nz := maxi(1, roundi(flaeche.size.y / schritt))
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in nz + 1:
		for i in nx + 1:
			var x := flaeche.position.x + flaeche.size.x * i / nx
			var z := flaeche.position.y + flaeche.size.y * j / nz
			st.set_uv(Vector2(x, z))
			st.set_color(farbe.call(x, z) if farbe.is_valid() else Color.BLACK)
			st.add_vertex(Vector3(x, hoehe.call(x, z), z))
	for j in nz:
		for i in nx:
			var k := j * (nx + 1) + i
			for q: int in [k, k + 1, k + nx + 1, k + 1, k + nx + 2, k + nx + 1]:
				st.add_index(q)
	st.generate_normals()
	st.generate_tangents()
	return st.commit()


static func _knoten(n: String, m: Mesh, stoff: Material) -> MeshInstance3D:
	var k := MeshInstance3D.new()
	k.name = n
	k.mesh = m
	k.material_override = stoff
	return k


## Zwei Beläge aus assets/boden, etwa ["wiese", "erde"]; mischung(x, z) 0 = erster, 1 = zweiter.
static func boden(flaeche: Rect2, schritt: float, hoehe: Callable, belag: Array, mass: Array, ton: Array, mischung := Callable(), satt := Vector2(1, 0.6)) -> MeshInstance3D:
	var m := ShaderMaterial.new()
	m.shader = load("res://src/shaders/boden.gdshader")
	for i in 2:
		var k: String = ["a", "b"][i]
		for q in [["bild", "diff"], ["nor", "nor"], ["arm", "arm"]]:
			m.set_shader_parameter("%s_%s" % [k, q[0]], bild("%s_%s" % [belag[i], q[1]]))
		m.set_shader_parameter(k + "_mass", mass[i])
		m.set_shader_parameter(k + "_ton", ton[i])
	m.set_shader_parameter("satt", satt)
	m.set_shader_parameter("flecken", StadtWiese.flecken())
	var farbe := (func(x: float, z: float) -> Color: return Color(clampf(mischung.call(x, z), 0, 1), 0, 0)) if mischung.is_valid() else Callable()
	return _knoten("Boden", netz(flaeche, schritt, hoehe, farbe), m)


static func _pflaster(art: String, mass: float, ton: Vector3, sand: float, relief: float) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://src/shaders/pflaster.gdshader")
	for q in [["bild", "diff"], ["normalen", "nor"], ["arm", "arm"]]:
		m.set_shader_parameter(q[0], bild("%s_%s" % [art, q[1]]))
	m.set_shader_parameter("sand", bild("sand_diff"))
	m.set_shader_parameter("flecken", StadtWiese.flecken())
	m.set_shader_parameter("mass", mass)
	m.set_shader_parameter("ton", ton)
	m.set_shader_parameter("versandung", sand)
	m.set_shader_parameter("relief", relief)
	return m


## Gerader Gehweg entlang z, Mitte im Ursprung: Pflaster mit Dachgefälle, Kopfsteinrinne und einzelne Randsteine auf beiden Seiten.
static func weg(breite: float, laenge: float, keim := 1) -> Node3D:
	var n := Node3D.new()
	n.name = "Weg"
	var halb := breite * 0.5
	var rinne := 0.34
	var innen := halb - rinne
	var kuppe := func(x: float, z: float) -> float: return 0.045 - 0.055 * pow(absf(x) / halb, 2.0) + 0.004 * sin(x * 2.1 + z * 0.7) * sin(z * 1.3)
	var rand := func(x: float, _z: float) -> Color: return Color(smoothstep(innen - 1.1, innen, absf(x)), 0, 0)
	n.add_child(_knoten("Pflaster", netz(Rect2(-innen, -laenge * 0.5, innen * 2, laenge), 0.25, kuppe, rand), _pflaster("pflaster", 2.0, Vector3(1.42, 1.30, 1.14), 0.62, 1.5)))
	var stein := _pflaster("rinne", 1.36, Vector3(1.0, 0.95, 0.86), 0.42, 1.7)
	for s: float in [-1.0, 1.0]:
		var x0 := innen if s > 0 else -halb
		var mulde := func(x: float, z: float) -> float: return float(kuppe.call(x, z)) - 0.030 * sin(PI * clampf((absf(x) - innen) / rinne, 0, 1))
		n.add_child(_knoten("Rinne", netz(Rect2(x0, -laenge * 0.5, rinne, laenge), 0.085, mulde, func(_x: float, _z: float) -> Color: return Color(0.35, 0.3, 0)), stein))
	n.add_child(_randsteine(halb, laenge, keim))
	return n


static func _randsteine(halb: float, laenge: float, keim: int) -> MultiMeshInstance3D:
	var zufall := RandomNumberGenerator.new()
	zufall.seed = keim
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = _randstein()
	var zahl := int(laenge / 1.0)
	mm.instance_count = zahl * 2
	for i in zahl * 2:
		var s := -1.0 if i < zahl else 1.0
		var b := Basis(Vector3.UP, zufall.randf_range(-0.006, 0.006) + (PI if s > 0 else 0.0)) * Basis(Vector3.BACK, zufall.randf_range(-0.012, 0.012))
		mm.set_instance_transform(i, Transform3D(b, Vector3(s * (halb + 0.065 + zufall.randf_range(-0.004, 0.004)), zufall.randf_range(-0.005, 0.005), -laenge * 0.5 + (i % zahl) + 0.5)))
		var g := zufall.randf_range(0.80, 1.08)
		mm.set_instance_color(i, Color(g, g * zufall.randf_range(0.96, 1.0), g * zufall.randf_range(0.90, 0.98)))
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.albedo_texture = bild("bordstein_diff")
	m.albedo_color = Color(0.98, 0.95, 0.90)
	m.normal_enabled = true
	m.normal_texture = bild("bordstein_nor")
	m.normal_scale = 1.3
	m.roughness_texture = bild("bordstein_arm")
	m.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
	m.uv1_triplanar = true
	m.uv1_world_triplanar = true
	m.uv1_scale = Vector3.ONE * 0.9
	var k := MultiMeshInstance3D.new()
	k.name = "Randsteine"
	k.multimesh = mm
	k.material_override = m
	return k


## Ein Stein, 0,99 m lang, 13 cm breit, 9 cm über dem Weg, Kanten gefast.
static func _randstein() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(-1)
	var profil := [Vector2(-0.065, -0.20), Vector2(-0.065, 0.066), Vector2(-0.058, 0.080), Vector2(-0.044, 0.088), Vector2(0.050, 0.090), Vector2(0.060, 0.085), Vector2(0.065, 0.074), Vector2(0.065, -0.20)]
	var laengs := [[-0.495, 0.008], [-0.487, 0.0], [0.487, 0.0], [0.495, 0.008]] # Stirnkanten leicht eingezogen
	for i in laengs.size() - 1:
		for j in profil.size() - 1:
			var e: Array[Vector3] = []
			for q in [[i, j], [i, j + 1], [i + 1, j + 1], [i + 1, j]]:
				var p: Vector2 = profil[q[1]]
				var zug: float = laengs[q[0]][1]
				e.append(Vector3(p.x - signf(p.x) * zug, p.y - (zug if p.y > 0 else 0.0), laengs[q[0]][0]))
			for q in [0, 1, 2, 0, 2, 3]:
				st.add_vertex(e[q])
	for s in [0, laengs.size() - 1]:
		var e: Array[Vector3] = []
		for p: Vector2 in profil:
			var zug: float = laengs[s][1]
			e.append(Vector3(p.x - signf(p.x) * zug, p.y - (zug if p.y > 0 else 0.0), laengs[s][0]))
		for j in range(1, profil.size() - 1):
			for q: int in ([0, j + 1, j] if s == 0 else [0, j, j + 1]):
				st.add_vertex(e[q])
	st.generate_normals()
	return st.commit()


## Strand mit Meer. Land liegt bei +z. ufer(x) ist die z-Lage der Wasserlinie, hoehe(x, z) der Sand (PEGEL = Wasserstand).
static func strand(flaeche: Rect2, schritt: float, hoehe: Callable, ufer: Callable) -> Node3D:
	var n := Node3D.new()
	n.name = "Strand"
	# COLOR.R: Abstand zur Wasserlinie, -8 bis 24 m auf 0 bis 1
	var lage := func(x: float, z: float) -> Color: return Color(clampf((z - float(ufer.call(x)) + 8.0) / 32.0, 0, 1), 0, 0)
	n.add_child(_knoten("Sand", netz(flaeche, schritt, hoehe, lage), sandstoff()))
	var xs := PackedFloat32Array() # fein am Ufer, nach außen immer gröber bis zum Horizont
	var x := 0.0
	while x < 900.0:
		xs.append(x)
		x += 0.30 if x < 24.0 else 0.30 + (x - 24.0) * 0.06
	n.add_child(meer(flaeche, hoehe, ufer, xs))
	return n


static func sandstoff() -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://src/shaders/sand.gdshader")
	for q in [["trocken", "sand_diff"], ["trocken_nor", "sand_nor"], ["nass", "sand_nass_diff"], ["nass_nor", "sand_nass_nor"], ["rippel", "sand_rippel_nor"]]:
		m.set_shader_parameter(q[0], bild(q[1]))
	m.set_shader_parameter("flecken", StadtWiese.flecken())
	m.set_shader_parameter("gischt", gischt())
	return m


static func gischt() -> Texture2D:
	if _weisse_gischt == null:
		var r := FastNoiseLite.new()
		r.noise_type = FastNoiseLite.TYPE_CELLULAR
		r.cellular_return_type = FastNoiseLite.RETURN_DISTANCE2_SUB
		r.frequency = 0.030
		r.fractal_octaves = 3
		r.fractal_gain = 0.55
		r.domain_warp_enabled = true
		r.domain_warp_amplitude = 22.0
		r.domain_warp_frequency = 0.012
		var b := r.get_seamless_image(1024, 1024)
		b.generate_mipmaps()
		_weisse_gischt = ImageTexture.create_from_image(b)
	return _weisse_gischt


## Wasserfläche; xs sind die Stützstellen längs des Ufers (gespiegelt), weit der Abstand zum Horizont,
## bucht(x) die geglättete Uferlinie, der die Wellen weiter draußen folgen (ohne Angabe eine Gerade).
static func meer(flaeche: Rect2, hoehe: Callable, ufer: Callable, xs: PackedFloat32Array, weit := 1200.0, bucht := Callable()) -> MeshInstance3D:
	var alle := PackedFloat32Array()
	for i in range(xs.size() - 1, 0, -1):
		alle.append(-xs[i])
	alle.append_array(xs)
	var ds := PackedFloat32Array()
	var d := -4.0 # Abstand zur Wasserlinie, negativ = an Land
	while d < weit:
		ds.append(d)
		d += 0.16 if d < 26.0 else 0.16 + (d - 26.0) * 0.05
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for a in ds:
		for b in alle:
			var z := lerpf(ufer.call(b), bucht.call(b) if bucht.is_valid() else 0.0, smoothstep(40.0, 200.0, a)) - a
			var tiefe := 6.0
			if flaeche.has_point(Vector2(b, z)):
				tiefe = PEGEL - float(hoehe.call(b, z))
			st.set_uv(Vector2(a, tiefe))
			st.set_normal(Vector3.UP)
			st.add_vertex(Vector3(b, 0, z))
	var w := alle.size()
	for j in ds.size() - 1:
		for i in w - 1:
			var k := j * w + i
			for q: int in [k, k + w, k + 1, k + 1, k + w, k + w + 1]:
				st.add_index(q)
	var m := ShaderMaterial.new()
	m.shader = load("res://src/shaders/meer.gdshader")
	m.set_shader_parameter("gischt", gischt())
	var r := FastNoiseLite.new()
	r.frequency = 0.016
	r.fractal_octaves = 5
	var b := r.get_seamless_image(512, 512)
	b.bump_map_to_normal_map(9.0)
	b.generate_mipmaps()
	m.set_shader_parameter("wellen", ImageTexture.create_from_image(b))
	m.set_shader_parameter("flecken", StadtWiese.flecken())
	var k := _knoten("Meer", st.commit(), m)
	k.position.y = PEGEL
	k.extra_cull_margin = 2.0
	k.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return k
