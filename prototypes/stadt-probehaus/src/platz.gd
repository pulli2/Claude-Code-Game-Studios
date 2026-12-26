class_name StadtPlatz
extends RefCounted
## Sunrock Plaza und Allee im Zentrum: Granitpflaster mit Bändern, Wasserbecken, Baumreihen, Beete, Bänke, Café, Schriftzug,
## Straßenlampen, Fahrbahn mit Markierung, parkende Autos, Verkehr und Passanten. Maße in Hauskoordinaten (x Ost, y Nord, z Höhe).

const BANK := ["legs_single", "legs_double", "crossbar", "suspended_support_01", "back_support_r", "back_support_l", "arm_rest_01", "arm_rest_02", "seat", "seat_back"]
const NAESSE := 0.68
const FAHRBAHN := -0.132
const G := -0.02 ## Höhe des Gehwegs
const BECKEN := [-3.0, 9.0, 4.0, 25.0]

static var ohne: PackedStringArray = [] ## zum Messen: "autos", "leute", "lampen", "gruen" weglassen

var o: StadtOrt
var zeit: StadtTageszeit
var leute: StadtPassanten
var verkehr: StadtStrassenVerkehr
var _linien := SurfaceTool.new()
var _birnen: BaseMaterial3D


func _init(ort: StadtOrt, uhr: StadtTageszeit) -> void:
	o = ort
	zeit = uhr
	_boden()
	_fahrbahn()
	if not "gruen" in ohne:
		_baeume()
		_beete()
	_becken()
	_moebel()
	if not "lampen" in ohne:
		_lampen()
	_hallenlicht()
	_terrasse()
	_schriftzug()
	if not "autos" in ohne:
		_autos()
	if not "leute" in ohne:
		_menschen()


static func v(x: float, y: float, z: float) -> Vector3:
	return Vector3(x, z, -y)


# --- Boden --------------------------------------------------------------------------------------------
static var _pflaster := {}

## Granitpflaster; art "platz" mit Bändern, "weg" schmale Platten ohne Raster.
static func pflaster(art: String) -> ShaderMaterial:
	if not _pflaster.has(art):
		var m := ShaderMaterial.new()
		m.shader = load("res://src/shaders/platz.gdshader")
		m.set_shader_parameter("t_korn", StadtMaterials.tex("concrete_wall_008", "diff"))
		m.set_shader_parameter("t_korn_n", StadtMaterials.tex("concrete_wall_008", "nor"))
		m.set_shader_parameter("naesse", NAESSE)
		if art == "weg":
			m.set_shader_parameter("raster", Vector2.ZERO)
			m.set_shader_parameter("platte", Vector2(0.60, 0.40))
			m.set_shader_parameter("hell", Vector3(0.33, 0.325, 0.315))
		elif art == "dunkel":
			m.set_shader_parameter("raster", Vector2.ZERO)
			m.set_shader_parameter("platte", Vector2(0.45, 0.45))
			m.set_shader_parameter("hell", Vector3(0.115, 0.118, 0.125))
		_pflaster[art] = m
	return _pflaster[art]


## Quader mit eigenem Material, ohne Umweg über die Materialtabelle.
func klotz(x0: float, y0: float, z0: float, x1: float, y1: float, z1: float, m: Material, fest := true) -> MeshInstance3D:
	o.box(x0, y0, z0, x1, y1, z1, "granit", fest)
	var g := o.into.get_child(-2 if fest else -1) as MeshInstance3D # mit Kollision steht der feste Körper dahinter
	g.material_override = m
	return g


func _boden() -> void:
	klotz(-60, -16, -0.5, 60, 46, G, pflaster("platz"))
	klotz(-60, -80, -0.5, 60, -30, G, pflaster("platz"))
	for q: Array in [[-60.0, -17.0, 60.0, -16.0, 0], [-60.0, -30.0, 60.0, -29.0, 1]]: # Streifen am Bordstein: dunkles Kleinpflaster
		var y: float = -16.0 if q[4] == 0 else -31.1
		klotz(-60, y, -0.3, 60, y + 1.1, G + 0.004, pflaster("dunkel"), false)
	for y: float in [-16.16, -30.0]:
		var x := -60.0
		while x < 60.0: # Bordsteine einzeln, mit Fuge; am Zebrastreifen abgesenkt
			var tief := absf(absf(x + 0.5) - 9.0) < 2.3
			o.box(x + 0.004, y, -0.5, x + 0.996, y + 0.16, -0.105 if tief else -0.008, "granit", false)
			x += 1.0
	for q: Array in [[69.0, 141.0], [-141.0, -69.0]]:
		for y: float in [-16.02, -28.14]:
			o.box(q[0], y, -0.4, q[1], y + 0.16, -0.045, "granit", false)


## Fahrbahn der Allee als feines Netz: Eckenfarben tragen Rollspuren, Alter und Randschmutz.
func _fahrbahn() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := RandomNumberGenerator.new()
	n.seed = 3
	for teil: Array in [[-150.0, -60.0, -28.0, -16.0], [-60.0, 60.0, -29.86, -16.14], [60.0, 150.0, -28.0, -16.0]]:
		var nx := roundi((teil[1] - teil[0]) / 3.0)
		var ny := 42
		for i in nx + 1:
			var alt := 0.42 + 0.22 * sin(i * 0.37 + teil[0]) + n.randf_range(-0.05, 0.05)
			for j in ny + 1:
				var y := lerpf(teil[2], teil[3], j / float(ny))
				var spur := 0.0
				for m: float in [-24.9, -21.1]:
					for s: float in [-0.76, 0.76]:
						spur = maxf(spur, 1.0 - smoothstep(0.12, 0.62, absf(y - m - s)))
				var rand := 1.0 - smoothstep(0.0, 1.1, minf(y - teil[2], teil[3] - y))
				st.set_color(Color(spur, alt, rand, 1.0))
				st.set_normal(Vector3.UP)
				st.set_uv(Vector2(teil[0] + i * 3.0, y))
				st.add_vertex(v(teil[0] + i * 3.0, y, FAHRBAHN))
	var basis_ := 0
	for nx: int in [30, 40, 30]: # Dreiecke je Teilstück, passend zu den Ecken oben
		for i in nx:
			for j in 42:
				var a := basis_ + i * 43 + j
				for k: int in [a, a + 1, a + 43, a + 43, a + 1, a + 44]:
					st.add_index(k)
		basis_ += (nx + 1) * 43
	var g := MeshInstance3D.new()
	g.mesh = st.commit()
	var m := (StadtStrassenMaterial.get_mat("fahrbahn") as ShaderMaterial).duplicate() as ShaderMaterial
	m.set_shader_parameter("naesse", NAESSE + 0.17) # Asphalt hält das Wasser länger
	g.material_override = m
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	o.into.add_child(g)
	var tisch := BoxShape3D.new()
	tisch.size = Vector3(300, 0.5, 14)
	o._static(tisch, v(0, -23, FAHRBAHN - 0.25))
	# Markierung
	_linien.begin(Mesh.PRIMITIVE_TRIANGLES)
	var x := -148.0
	while x < 148.0: # Leitlinie, vor den Zebrastreifen ausgesetzt
		if absf(absf(x + 1.5) - 9.0) > 4.5:
			_strich(x, -23.06, x + 3.0, -22.94)
		x += 6.0
	for y: float in [-19.06, -27.06]: # Parkstreifen
		for q: Array in [[-58.0, -13.0], [13.0, 58.0]]:
			_strich(q[0], y, q[1], y + 0.12)
			var p: float = q[0]
			while p <= q[1] + 0.1:
				_strich(p - 0.05, y if y > -23 else -29.6, p + 0.05, -16.5 if y > -23 else y)
				p += 5.6
	for s: float in [-9.0, 9.0]:
		for i in 14:
			_strich(s - 1.8, -29.55 + i * 0.98, s + 1.8, -29.05 + i * 0.98)
	for q: Array in [[-13.2, -27.0, -23.1], [4.8, -27.0, -23.1], [-5.2, -22.9, -19.0], [12.8, -22.9, -19.0]]: # Haltlinien
		_strich(q[0], q[1], q[0] + 0.4, q[2])
	var l := MeshInstance3D.new()
	l.mesh = _linien.commit()
	l.material_override = StadtStrassenMaterial.get_mat("markierung")
	l.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	o.into.add_child(l)
	for q: Array in [[-31.0, -20.9], [22.0, -25.2], [47.0, -20.8], [-52.0, -24.8]]:
		o.put("water_manhole_cover", q[0], q[1], FAHRBAHN - 0.012, 0, {"far": true, "solid": false})


func _strich(x0: float, y0: float, x1: float, y1: float) -> void:
	for q: Array in [[x0, y0], [x0, y1], [x1, y0], [x1, y0], [x0, y1], [x1, y1]]:
		_linien.set_normal(Vector3.UP)
		_linien.set_uv(Vector2(q[0], q[1]))
		_linien.add_vertex(v(q[0], q[1], FAHRBAHN + 0.004))


# --- Grün ---------------------------------------------------------------------------------------------
## Baum in einer Scheibe aus Splitt mit Rahmen aus Cortenstahl.
func baum(x: float, y: float, groesse := 0.52, strahler := true) -> void:
	var r := 0.85
	klotz(x - r, y - r, -0.3, x + r, y + r, G + 0.012, StadtStrassenMaterial.get_mat("baumscheibe"), false)
	for q: Array in [[x - r - 0.05, y - r - 0.05, x + r + 0.05, y - r], [x - r - 0.05, y + r, x + r + 0.05, y + r + 0.05], [x - r - 0.05, y - r, x - r, y + r], [x + r, y - r, x + r + 0.05, y + r]]:
		o.box(q[0], q[1], -0.2, q[2], q[3], G + 0.022, "lack_anthrazit", false)
	o.tree(x, y, fposmod(x * 37.0 + y * 91.0, 360.0), G, groesse)
	if strahler: # Bodenstrahler hebt die Krone am Abend hervor
		for s: float in [-1.0, 1.0]:
			var l := SpotLight3D.new()
			l.position = v(x + s * 0.62, y - 0.62, G + 0.05)
			l.rotation = Vector3(deg_to_rad(83), 0, deg_to_rad(s * 8.0))
			l.spot_angle = 30.0
			l.spot_range = 11.0
			l.light_color = Color(1.0, 0.80, 0.55)
			l.light_size = 0.05
			l.distance_fade_enabled = true
			l.distance_fade_begin = 60.0
			o.add_child(l)
			zeit.lampe(l, 9.0)
			_glasscheibe(l.position, 0.075)


func _glasscheibe(p: Vector3, r: float) -> void:
	var g := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = r
	c.bottom_radius = r
	c.height = 0.02
	c.radial_segments = 20
	g.mesh = c
	g.position = p - Vector3(0, 0.02, 0)
	g.material_override = _leuchte(Color(1.0, 0.84, 0.62), 0.0, 5.0)
	g.visibility_range_end = 60.0
	o.add_child(g)


var _leuchten := {}

func _leuchte(f: Color, tag: float, nacht: float) -> StandardMaterial3D:
	var k := "%s|%s|%s" % [f, tag, nacht]
	if not _leuchten.has(k):
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(0.75, 0.74, 0.72)
		m.roughness = 0.25
		m.emission_enabled = true
		m.emission = f
		zeit.gluehen(m, tag, nacht)
		_leuchten[k] = m
	return _leuchten[k]


func _baeume() -> void:
	o.baumart = "ahorn"
	for x: float in [-57.0, -47.0, -38.5, -21.5, -3.6, 3.6, 21.5, 38.5, 47.0, 57.0]:
		baum(x, -14.2, 0.56, absf(x) < 45.0)
		baum(x, -32.2, 0.54, false)
	o.baumart = "linde"
	for y: float in [3.0, 10.5, 18.0, 25.5, 33.0]: # Baumhain beiderseits des Beckens
		baum(-7.4, y, 0.50)
		baum(8.4, y, 0.50)
	for y: float in [2.0, 14.0, 26.0, 38.0]:
		baum(-54.5, y, 0.55, false)
		baum(54.0, y, 0.55, false)


## Wasserbecken mit Sitzkante, dunklem Grund, Sprudlern und Unterwasserlicht.
func _becken() -> void:
	var b := BECKEN
	var stein := StadtMaterials.get_mat("granit")
	var r := 0.55
	for q: Array in [[b[0], b[1], b[2], b[1] + r], [b[0], b[3] - r, b[2], b[3]], [b[0], b[1] + r, b[0] + r, b[3] - r], [b[2] - r, b[1] + r, b[2], b[3] - r]]:
		klotz(q[0] + 0.05, q[1] + 0.05, -0.2, q[2] - 0.05, q[3] - 0.05, 0.36, pflaster("dunkel"))
		klotz(q[0], q[1], 0.36, q[2], q[3], 0.45, stein)
	klotz(b[0] + r, b[1] + r, -0.3, b[2] - r, b[3] - r, 0.02, pflaster("dunkel"), false)
	var w := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(b[2] - b[0] - 2.0 * r, b[3] - b[1] - 2.0 * r)
	w.mesh = pm
	var m := StadtMaterials.water(0.0).duplicate() as ShaderMaterial
	m.set_shader_parameter("cover", 0.62)
	m.set_shader_parameter("tint", Color(0.010, 0.035, 0.040))
	m.set_shader_parameter("repeat", Vector2(4.0, 11.0))
	w.material_override = m
	w.position = v((b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0, 0.33)
	w.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	o.add_child(w)
	var kasten := BoxShape3D.new()
	kasten.size = Vector3(pm.size.x, 0.6, pm.size.y)
	o._static(kasten, w.position + Vector3(0, 0.1, 0))
	for i in 5:
		_fontaene(0.5, 11.8 + i * 2.6, 1.5 + 0.5 * sin(i * 1.57))


func _fontaene(x: float, y: float, h: float) -> void:
	var p := GPUParticles3D.new()
	var t := 0.55
	p.amount = 240
	p.lifetime = 2.0 * sqrt(2.0 * h / 9.8)
	p.preprocess = 2.0
	p.fixed_fps = 60
	p.position = v(x, y, 0.33)
	var m := ParticleProcessMaterial.new()
	m.direction = Vector3.UP
	m.spread = 3.2
	m.gravity = Vector3(0, -9.8, 0)
	m.initial_velocity_min = sqrt(2.0 * 9.8 * h) * 0.90
	m.initial_velocity_max = sqrt(2.0 * 9.8 * h)
	m.scale_min = 0.5
	m.scale_max = 1.3
	p.process_material = m
	var q := QuadMesh.new()
	q.size = Vector2(0.035, 0.11) * t * 2.0
	var s := StandardMaterial3D.new()
	s.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	s.billboard_keep_scale = true
	s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	s.albedo_color = Color(0.90, 0.95, 1.0, 0.34)
	s.albedo_texture = _tropfen()
	s.roughness = 0.2
	s.backlight_enabled = true
	s.backlight = Color(0.6, 0.65, 0.7)
	q.material = s
	p.draw_pass_1 = q
	p.visibility_aabb = AABB(Vector3(-1, -0.2, -1), Vector3(2, h + 0.6, 2))
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.visibility_range_end = 90.0
	o.add_child(p)
	var l := OmniLight3D.new()
	l.position = v(x, y, 0.45)
	l.light_color = Color(0.45, 0.85, 1.0)
	l.omni_range = 5.0
	l.distance_fade_enabled = true
	l.distance_fade_begin = 70.0
	o.add_child(l)
	zeit.lampe(l, 3.2)


static var _tropfenbild: Texture2D

static func _tropfen() -> Texture2D:
	if _tropfenbild == null:
		var g := GradientTexture2D.new()
		g.width = 32
		g.height = 32
		g.fill = GradientTexture2D.FILL_RADIAL
		g.fill_from = Vector2(0.5, 0.5)
		g.fill_to = Vector2(0.5, 0.0)
		g.gradient = Gradient.new()
		g.gradient.set_color(0, Color(1, 1, 1, 1))
		g.gradient.set_color(1, Color(1, 1, 1, 0))
		_tropfenbild = g
	return _tropfenbild


## Hochbeet mit Sitzkante: Granitmauer, Erde, Sträucher. Unter der Kante liegt ein Lichtband.
func beet(x0: float, y0: float, x1: float, y1: float, arten: Array, dichte := 0.75) -> void:
	var r := 0.32
	var wand := pflaster("dunkel")
	for q: Array in [[x0, y0, x1, y0 + r], [x0, y1 - r, x1, y1], [x0, y0 + r, x0 + r, y1 - r], [x1 - r, y0 + r, x1, y1 - r]]:
		klotz(q[0], q[1], -0.2, q[2], q[3], 0.38, wand)
	for q: Array in [[x0 - 0.04, y0 - 0.04, x1 + 0.04, y0 + r + 0.04], [x0 - 0.04, y1 - r - 0.04, x1 + 0.04, y1 + 0.04], [x0 - 0.04, y0 + r + 0.04, x0 + r + 0.04, y1 - r - 0.04], [x1 - r - 0.04, y0 + r + 0.04, x1 + 0.04, y1 - r - 0.04]]:
		o.box(q[0], q[1], 0.38, q[2], q[3], 0.45, "granit", false)
	klotz(x0 + r, y0 + r, -0.2, x1 - r, y1 - r, 0.37, StadtMaterials.get_mat("erde"), true)
	var band := _leuchte(Color(1.0, 0.78, 0.50), 0.0, 3.2)
	for q: Array in [[x0 + 0.02, y0 - 0.02, x1 - 0.02, y0 - 0.005], [x0 + 0.02, y1 + 0.005, x1 - 0.02, y1 + 0.02]]:
		klotz(q[0], q[1], 0.350, q[2], q[3], 0.368, band, false)
	var n := maxi(1, int((x1 - x0 - 0.8) / dichte))
	var k := maxi(1, int((y1 - y0 - 0.8) / dichte))
	for i in n:
		for j in k:
			var x := lerpf(x0 + 0.5, x1 - 0.5, (i + 0.5) / n) + o.rng.randf_range(-0.12, 0.12)
			var y := lerpf(y0 + 0.5, y1 - 0.5, (j + 0.5) / k) + o.rng.randf_range(-0.12, 0.12)
			var art: String = arten[o.rng.randi() % arten.size()]
			o.pflanze(art, x, y, 0.35, o.rng.randf() * 360.0, o.rng.randf_range(0.55, 0.8) * (0.55 if art in ["hasel", "hartriegel"] else 1.0))


func _beete() -> void:
	var bunt := ["lorbeer", "buchskugel", "hartriegel", "buchskugel"]
	beet(-23.0, -9.6, -14.5, -7.0, bunt)
	beet(14.5, -9.6, 23.0, -7.0, bunt)
	beet(-46.0, -9.6, -37.0, -7.0, bunt)
	beet(37.0, -9.6, 46.0, -7.0, bunt)
	beet(-39.0, -39.2, -30.5, -36.8, bunt)
	beet(-21.5, -39.2, -13.0, -36.8, bunt)
	beet(15.5, -39.2, 23.5, -36.8, bunt)
	beet(32.5, -39.2, 41.0, -36.8, bunt)
	# Grüne Ränder: Rasen mit Hecke und Bäumen zwischen und neben den Hochhäusern
	for q: Array in [[-8.5, -78.0, -1.0, -47.0], [5.5, -78.0, 13.0, -47.0], [-59.0, -78.0, -43.5, -47.0], [43.5, -78.0, 59.0, -47.0]]:
		o.lawn(q[0], q[1], q[2], q[3], [], G + 0.03, 90.0)
		for y: float in [-52.0, -60.5, -69.0, -75.5]:
			o.pflanze(["buche_park_a", "linde_strasse_b", "ahorn_strasse_a"][int(absf(y)) % 3], (q[0] + q[2]) / 2.0 + o.rng.randf_range(-1.5, 1.5), y, G, o.rng.randf() * 360.0, o.rng.randf_range(0.75, 0.95))
		o.hedge(q[0] + 0.4, q[1] + 0.4, q[0] + 0.4, q[3] - 0.4, 0.75, G)
		o.hedge(q[2] - 0.4, q[1] + 0.4, q[2] - 0.4, q[3] - 0.4, 0.75, G)
	o.hedge(-10.5, 42.5, -2.0, 42.5, 1.1, G)
	o.hedge(3.0, 42.5, 11.5, 42.5, 1.1, G)


# --- Möbel --------------------------------------------------------------------------------------------
var _baenke := [] ## [x, y, Grad]

func bank(x: float, y: float, grad: float) -> void:
	o.put("modular_street_seating", x, y, G, grad, {"only": BANK})
	_baenke.append([x, y, grad])


## Kreideschrift auf beiden Seiten des Aufstellers; die Flächen lehnen 12 Grad zurück.
func _menuetafel(tafel: Node3D) -> void:
	for seite in 2:
		var flaeche := Node3D.new()
		flaeche.transform = Transform3D(Basis(Vector3.UP, PI * seite), Vector3.ZERO) * Transform3D(Basis(Vector3.RIGHT, deg_to_rad(-12.0)), Vector3(0.0, 0.874, 0.1475) + Vector3(0, 0.208, 0.978) * 0.038)
		tafel.add_child(flaeche)
		for q: Array in [["Sunrock Kaffee", 0.0, 0.43, 74, HORIZONTAL_ALIGNMENT_CENTER, Color(0.93, 0.80, 0.55)],
				["Espresso\nCappuccino\nFlat White\nEiskaffee\nZimtschnecke", -0.32, 0.03, 54, HORIZONTAL_ALIGNMENT_LEFT, Color(0.86, 0.86, 0.82)],
				["2,20\n3,40\n3,80\n4,50\n2,90", 0.32, 0.03, 54, HORIZONTAL_ALIGNMENT_RIGHT, Color(0.86, 0.86, 0.82)],
				["auch zum Mitnehmen", 0.0, -0.43, 44, HORIZONTAL_ALIGNMENT_CENTER, Color(0.70, 0.84, 0.80)]]:
			var t := Label3D.new()
			t.text = q[0]
			t.font = load("res://assets/schrift/PatrickHand.woff2")
			t.font_size = q[3]
			t.pixel_size = 0.0014
			t.outline_size = 0
			t.horizontal_alignment = q[4]
			t.modulate = q[5]
			t.shaded = true
			t.double_sided = false
			t.position = Vector3(q[1], q[2], 0)
			t.visibility_range_end = 40.0
			flaeche.add_child(t)


## Papierkorb: Stahlzylinder mit Holzlatten, Deckelring und dunkler Öffnung, 0,92 m hoch.
func eimer(x: float, y: float) -> void:
	var stahl := StadtMaterials.get_mat("lack_anthrazit")
	for q: Array in [[0.215, 0.215, 0.80, 0.44, stahl], [0.255, 0.255, 0.035, 0.05, stahl], [0.262, 0.262, 0.05, 0.845, stahl], [0.15, 0.262, 0.045, 0.892, stahl], [0.152, 0.152, 0.006, 0.914, _schwarz()]]:
		var c := CylinderMesh.new()
		c.top_radius = q[0]
		c.bottom_radius = q[1]
		c.height = q[2]
		c.radial_segments = 32
		c.rings = 1
		_koerper(c, v(x, y, G + q[3]), q[4])
	var latte := BoxMesh.new()
	latte.size = Vector3(0.058, 0.74, 0.020)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = latte
	mm.instance_count = 22
	for i in 22:
		var b := Basis(Vector3.UP, TAU * i / 22.0)
		mm.set_instance_transform(i, Transform3D(b, b.z * 0.238))
	var g := MultiMeshInstance3D.new()
	g.multimesh = mm
	g.position = v(x, y, G + 0.445)
	g.material_override = StadtMaterials.get_mat("laerche_dunkel")
	g.visibility_range_end = 90.0
	o.add_child(g)
	var s := CylinderShape3D.new()
	s.radius = 0.26
	s.height = 0.92
	o._static(s, v(x, y, G + 0.46))


func _schwarz() -> Material:
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.008, 0.008, 0.009)
	m.roughness = 1.0
	return m


func _moebel() -> void:
	for y: float in [6.7, 14.2, 21.7, 29.2]:
		bank(-7.4, y, 90)
		bank(8.4, y, -90)
	for x: float in [-26.5, -19.0, 19.0, 26.5]:
		bank(x, -10.6 if absf(x) < 20.0 else -4.0, 0)
	for x: float in [-26.0, 28.0]:
		bank(x - 1.6, -38.0, 180)
		bank(x + 1.6, -38.0, 180)
	for q: Array in [[-7.4, 0.3], [8.4, 0.3], [-24.5, -10.6], [24.5, -10.6], [-12.0, -33.6], [13.0, -33.6], [-7.4, 36.0]]:
		eimer(q[0], q[1])
	# Straßencafé am Rand des Platzes
	o.put("CoffeeCart_01", -10.4, -4.6, G, 160)
	_menuetafel(o.put("standing_chalkboard_01", -11.9, -6.6, G, 200))
	for q: Array in [[-13.6, -4.2, 20], [-16.9, -3.6, 75], [-20.3, -4.4, -15]]:
		o.put("outdoor_table_chair_set_01", q[0], q[1], G, q[2])
		schirm(q[0] + 0.95, q[1] + 0.75)
	o.put("korean_public_payphone_01", 13.4, -13.8, G, 180)
	for m: Node in o.put("fire_hydrant", -13.6, -15.3, G, 0).find_children("*_aged*", "MeshInstance3D", true, false):
		m.free() # die Vorlage enthält zwei Hydranten nebeneinander
	o.put("utility_box_01", 17.0, -34.4, G, 0)
	for x: float in [-11.6, -6.4, 6.4, 11.6]: # Poller sichern die Übergänge
		for y: float in [-15.2, -30.8]:
			poller(x, y)
	for i in 6:
		poller(-2.6 + i * 1.3 * 0.98, -1.2)
	saeule(-12.6, -11.0, 0)
	saeule(33.8, -11.0, 1)
	saeule(6.2, -36.6, 2)


## Lichtpoller, 0,9 m hoch.
func poller(x: float, y: float) -> void:
	var c := CylinderMesh.new()
	c.top_radius = 0.075
	c.bottom_radius = 0.075
	c.height = 0.78
	c.radial_segments = 24
	_koerper(c, v(x, y, G + 0.39), StadtMaterials.get_mat("lack_anthrazit"))
	var r := CylinderMesh.new()
	r.top_radius = 0.068
	r.bottom_radius = 0.068
	r.height = 0.09
	r.radial_segments = 24
	_koerper(r, v(x, y, G + 0.825), _leuchte(Color(1.0, 0.80, 0.55), 0.0, 6.0))
	var k := CylinderMesh.new()
	k.top_radius = 0.075
	k.bottom_radius = 0.078
	k.height = 0.03
	k.radial_segments = 24
	_koerper(k, v(x, y, G + 0.885), StadtMaterials.get_mat("lack_anthrazit"))
	var s := CylinderShape3D.new()
	s.radius = 0.08
	s.height = 0.9
	o._static(s, v(x, y, G + 0.45))
	var l := OmniLight3D.new()
	l.position = v(x, y, G + 0.82)
	l.light_color = Color(1.0, 0.76, 0.48)
	l.omni_range = 3.6
	l.distance_fade_enabled = true
	l.distance_fade_begin = 45.0
	o.add_child(l)
	zeit.lampe(l, 0.9)


func _koerper(m: Mesh, p: Vector3, stoff: Material, weit := 90.0) -> MeshInstance3D:
	var g := MeshInstance3D.new()
	g.mesh = m
	g.position = p
	g.material_override = stoff
	g.visibility_range_end = weit
	o.add_child(g)
	return g


## Sonnenschirm: Mast, acht Stoffbahnen mit Volant, Kugelfuß.
func schirm(x: float, y: float) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 8
	var r := 1.45
	for i in n:
		var a := TAU * i / n
		var b := TAU * (i + 1) / n
		var spitze := Vector3(0, 2.72, 0)
		var p := Vector3(cos(a) * r, 2.18, sin(a) * r)
		var q := Vector3(cos(b) * r, 2.18, sin(b) * r)
		for teil: Array in [[spitze, q, p], [p, q, p - Vector3(0, 0.17, 0)], [q, q - Vector3(0, 0.17, 0), p - Vector3(0, 0.17, 0)]]:
			var nor := ((teil[2] - teil[0]) as Vector3).cross(teil[1] - teil[0]).normalized()
			for k: Vector3 in teil:
				st.set_normal(nor if nor.y > -0.01 else -nor)
				st.set_uv(Vector2(k.x, k.z + k.y))
				st.add_vertex(k)
	st.generate_tangents()
	var tuch := StandardMaterial3D.new()
	tuch.albedo_color = Color(0.80, 0.75, 0.64)
	tuch.roughness = 0.9
	tuch.cull_mode = BaseMaterial3D.CULL_DISABLED
	tuch.backlight_enabled = true
	tuch.backlight = Color(0.42, 0.36, 0.26)
	tuch.normal_enabled = true
	tuch.normal_texture = StadtMaterials.tex("rough_linen", "nor")
	tuch.uv1_scale = Vector3(3, 3, 1)
	var g := MeshInstance3D.new()
	g.mesh = st.commit()
	g.material_override = tuch
	g.position = v(x, y, G)
	o.add_child(g)
	var c := CylinderMesh.new()
	c.top_radius = 0.022
	c.bottom_radius = 0.022
	c.height = 2.76
	_koerper(c, v(x, y, G + 1.38), StadtMaterials.get_mat("eiche") if StadtMaterials.kennt("eiche") else StadtMaterials.get_mat("zink"))
	var f := CylinderMesh.new()
	f.top_radius = 0.24
	f.bottom_radius = 0.27
	f.height = 0.09
	_koerper(f, v(x, y, G + 0.045), StadtMaterials.get_mat("lack_anthrazit"))
	var s := CylinderShape3D.new()
	s.radius = 0.05
	s.height = 2.6
	o._static(s, v(x, y, 1.3))
	var l := OmniLight3D.new() # Lichterkette unter dem Schirm
	l.position = v(x, y, G + 2.05)
	l.light_color = Color(1.0, 0.72, 0.40)
	l.omni_range = 3.4
	o.add_child(l)
	zeit.lampe(l, 1.6)
	var kugel := SphereMesh.new()
	kugel.radius = 0.028
	kugel.height = 0.056
	kugel.radial_segments = 10
	kugel.rings = 6
	for i in n:
		var a := TAU * i / n
		_koerper(kugel, v(x, y, G) + Vector3(cos(a) * r * 0.62, 2.33, sin(a) * r * 0.62), _leuchte(Color(1.0, 0.72, 0.38), 0.0, 9.0), 45.0)


## Beleuchtete Werbesäule mit drei Plakaten.
func saeule(x: float, y: float, ab: int) -> void:
	var c := CylinderMesh.new()
	c.top_radius = 0.62
	c.bottom_radius = 0.62
	c.height = 0.42
	c.radial_segments = 48
	_koerper(c, v(x, y, G + 0.21), StadtMaterials.get_mat("lack_anthrazit"), 200.0)
	for z: float in [3.06, 0.44]:
		var k := CylinderMesh.new()
		k.top_radius = 0.66
		k.bottom_radius = 0.66
		k.height = 0.06
		k.radial_segments = 48
		_koerper(k, v(x, y, G + z), StadtMaterials.get_mat("zink"), 200.0)
	var dach := CylinderMesh.new()
	dach.top_radius = 0.10
	dach.bottom_radius = 0.70
	dach.height = 0.26
	dach.radial_segments = 48
	_koerper(dach, v(x, y, G + 3.22), StadtMaterials.get_mat("lack_anthrazit"), 200.0)
	for i in 3: # Plakate, jedes ein Drittel des Umfangs
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for j in 13:
			var a := TAU / 3.0 * (i + j / 12.0)
			for z in 2:
				st.set_normal(Vector3(sin(a), 0, cos(a)))
				st.set_uv(Vector2(j / 12.0, 1.0 - z))
				st.add_vertex(Vector3(sin(a) * 0.60, 0.47 + z * 2.56, cos(a) * 0.60))
		for j in 12:
			for k: int in [0, 1, 2, 2, 1, 3]:
				st.add_index(j * 2 + k)
		var m := StandardMaterial3D.new()
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.albedo_texture = load("res://assets/bilder/platz/plakat_%d.jpg" % ((i + ab) % 4 + 1))
		m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		m.roughness = 0.18
		m.emission_enabled = true
		m.emission_texture = m.albedo_texture
		m.emission = Color.BLACK
		m.emission_operator = BaseMaterial3D.EMISSION_OP_ADD
		zeit.gluehen(m, 0.0, 1.05)
		var g := MeshInstance3D.new()
		g.mesh = st.commit()
		g.material_override = m
		g.position = v(x, y, G)
		o.add_child(g)
	var s := CylinderShape3D.new()
	s.radius = 0.64
	s.height = 3.2
	o._static(s, v(x, y, 1.6))
	var l := OmniLight3D.new()
	l.position = v(x, y, 1.7)
	l.light_color = Color(1.0, 0.92, 0.80)
	l.omni_range = 5.0
	o.add_child(l)
	zeit.lampe(l, 0.8)


## Straßenlampen der Allee und des Platzes; Glas und Birne glühen, das Licht wirft in der Nähe Schatten.
func _lampen() -> void:
	var orte := []
	for x: float in [-51.5, -30.0, -14.0, 14.0, 30.0, 51.5]:
		orte.append([x, -15.1])
		orte.append([x, -31.0])
	for y: float in [6.7, 21.7, 36.5]:
		orte.append([-10.2, y])
		orte.append([11.0, y])
	for x: float in [-128.0, -105.0, -82.0, 82.0, 105.0, 128.0]:
		orte.append([x, -15.2])
		orte.append([x, -28.9])
	for q: Array in orte:
		var fern := absf(q[0]) > 60.0
		var wand := absf(q[0]) < 12.0 # am Becken stehen die Lampen dicht vor hellem Stein
		laterne(q[0], q[1], -0.06 if fern else G, not fern, -signf(q[0]) * 0.5 if wand else 0.0, 5.0 if wand else 9.0)


## Straßenlaterne mit Licht; versatz schiebt die Lichtquelle in x-Richtung von einer nahen Wand weg.
func laterne(x: float, y: float, z: float, schatten: bool, versatz: float, watt := 9.0) -> void:
	var h := o.put("street_lamp_01", x, y, z, 0, {"scale": 1.35, "far": true})
	for m: MeshInstance3D in h.find_children("*", "MeshInstance3D", true, false):
		m.layers = 1 << 9 # eigene Ebene: das Lampenlicht wirft keinen Schatten der Laterne selbst
		for i in m.mesh.get_surface_count():
			var stoff := m.mesh.surface_get_material(i) as BaseMaterial3D
			if stoff and (stoff.resource_name.ends_with("_bulb") or stoff.resource_name.ends_with("_glass")):
				m.set_surface_override_material(i, _lampenglas(stoff))
	var l := OmniLight3D.new()
	l.position = v(x + versatz, y, 4.55)
	l.light_color = Color(1.0, 0.74, 0.44)
	l.omni_range = 19.0
	l.omni_attenuation = 1.0
	l.light_size = 0.10
	l.shadow_enabled = schatten
	l.shadow_bias = 0.10
	l.shadow_normal_bias = 2.5
	l.shadow_caster_mask = 0xFFFFFFFF & ~(1 << 9)
	l.omni_shadow_mode = OmniLight3D.SHADOW_DUAL_PARABOLOID
	l.distance_fade_enabled = true
	l.distance_fade_begin = 130.0
	l.distance_fade_shadow = 20.0
	l.distance_fade_length = 20.0
	o.add_child(l)
	zeit.lampe(l, watt)


## Warmes Licht in den Hallen von Glasturm und Tour Étoile, damit das Erdgeschoss nachts nicht dunkel hinter der Scheibe liegt.
func _hallenlicht() -> void:
	for q: Vector3 in [Vector3(-30.0, 6.0, 3.0), Vector3(-30.0, 11.4, 3.2), Vector3(-34.6, 16.4, 3.0), Vector3(-25.4, 16.4, 3.0), Vector3(-37.2, 8.4, 2.6), Vector3(-22.8, 8.4, 2.6)]:
		var l := OmniLight3D.new()
		l.position = v(q.x, q.y, 4.4)
		l.light_color = Color(1.0, 0.83, 0.62)
		l.omni_range = 10.0
		l.light_specular = 0.0 # sonst steht jede Leuchte als heller Punkt im polierten Marmor
		l.distance_fade_enabled = true
		l.distance_fade_begin = 90.0
		o.add_child(l)
		zeit.lampe(l, q.z)
	for q: Vector2 in [Vector2(20.5, -5.0), Vector2(30.0, -9.5), Vector2(39.5, -5.0), Vector2(22.0, 7.0), Vector2(38.0, 7.0)]:
		var l := OmniLight3D.new()
		l.position = v(q.x, q.y, 3.9)
		l.light_color = Color(1.0, 0.82, 0.60)
		l.omni_range = 12.0
		l.distance_fade_enabled = true
		l.distance_fade_begin = 140.0
		o.add_child(l)
		zeit.lampe(l, 2.6)


## Lichterkette über der Dachterrasse der Tour Étoile, von Mast zu Mast an der Hauswand entlang.
func _terrasse() -> void:
	const Z := 118.55
	var kugel := SphereMesh.new()
	kugel.radius = 0.032
	kugel.height = 0.064
	kugel.radial_segments = 10
	kugel.rings = 6
	var mast := CylinderMesh.new()
	mast.top_radius = 0.022
	mast.bottom_radius = 0.028
	mast.height = 2.75
	var schnur := StadtMaterials.get_mat("lack_schwarz")
	for i in 5: # vier Felder zu 5,4 m
		var x := -30.0 - 10.8 + i * 5.4
		if i == 2: # hier steht das Aufzughaus im Weg
			x += 0.9
		_koerper(mast, v(x, 6.55, Z + 1.375), StadtMaterials.get_mat("lack_anthrazit"), 90.0)
		if i == 4:
			break
		var x1 := -30.0 - 10.8 + (i + 1) * 5.4 + (0.9 if i == 1 else 0.0)
		var vorher := Vector3.ZERO
		for k in 10:
			var t := k / 9.0
			var p := v(lerpf(x, x1, t), 6.55, Z + 2.72 - 0.42 * 4.0 * t * (1.0 - t))
			if k:
				var s := CylinderMesh.new()
				s.top_radius = 0.006
				s.bottom_radius = 0.006
				s.height = vorher.distance_to(p)
				s.radial_segments = 6
				var g := _koerper(s, (vorher + p) / 2.0, schnur, 40.0)
				g.quaternion = Quaternion(Vector3.UP, (p - vorher).normalized())
				_koerper(kugel, p - Vector3.UP * 0.05, _leuchte(Color(1.0, 0.72, 0.38), 0.0, 9.0), 120.0)
			vorher = p
		var l := OmniLight3D.new()
		l.position = v((x + x1) / 2.0, 7.0, Z + 2.2)
		l.light_color = Color(1.0, 0.74, 0.44)
		l.omni_range = 6.5
		l.distance_fade_enabled = true
		l.distance_fade_begin = 70.0
		o.add_child(l)
		zeit.lampe(l, 1.0)


var _glaeser := {}

func _lampenglas(vorlage: BaseMaterial3D) -> BaseMaterial3D:
	if not _glaeser.has(vorlage):
		var m := vorlage.duplicate() as BaseMaterial3D
		m.emission_enabled = true
		m.emission = Color(1.0, 0.72, 0.42)
		zeit.gluehen(m, 0.0, 14.0 if vorlage.resource_name.ends_with("_bulb") else 2.6)
		_glaeser[vorlage] = m
	return _glaeser[vorlage]


## Freistehende Leuchtbuchstaben am Kopf des Beckens.
func _schriftzug() -> void:
	var t := TextMesh.new()
	t.text = "SUNROCK CITY"
	t.font = load("res://assets/schrift/BebasNeue.ttf")
	t.font_size = 96
	t.pixel_size = 0.0125
	t.depth = 0.20
	t.curve_step = 0.6
	var g := MeshInstance3D.new()
	g.mesh = t
	var front := _leuchte(Color(1.0, 0.66, 0.34), 0.0, 0.9)
	g.material_override = front
	var a := t.get_aabb()
	g.position = v(0.5, 6.2, G + 0.16) - Vector3(a.get_center().x, a.position.y, 0)
	o.add_child(g)
	var kern := g.duplicate() as MeshInstance3D # dunkler Rücken und Kante
	kern.material_override = StadtMaterials.get_mat("lack_anthrazit")
	kern.scale = Vector3(1.0, 1.0, 0.70) # Rücken und Leuchtfront stoßen aneinander, ohne sich zu durchdringen
	kern.position += Vector3(0, 0, -0.03)
	g.scale = Vector3(1.0, 1.0, 0.30)
	g.position += Vector3(0, 0, 0.0702)
	o.add_child(kern)
	klotz(0.5 - a.size.x / 2.0 - 0.3, 5.9, -0.2, 0.5 + a.size.x / 2.0 + 0.3, 6.5, G + 0.16, pflaster("dunkel"))
	var s := BoxShape3D.new()
	s.size = Vector3(a.size.x, a.size.y, 0.25)
	o._static(s, v(0.5, 6.2, G + 0.16 + a.size.y / 2.0))
	var l := OmniLight3D.new()
	l.position = v(0.5, 5.2, 0.9)
	l.light_color = Color(1.0, 0.66, 0.36)
	l.omni_range = 7.0
	o.add_child(l)
	zeit.lampe(l, 2.2)


# --- Verkehr und Menschen -------------------------------------------------------------------------------
func _autos() -> void:
	var i := 0
	for q: Array in [[-55.0, 0], [-44.0, 1], [-38.4, 0], [-27.0, 2], [-16.0, 1], [16.0, 0], [21.5, 1], [32.8, 0], [38.4, 2], [55.0, 1]]:
		_parkt(q[0], -17.45, 1.0, q[1], i * 3 + 1)
		i += 1
	for q: Array in [[-55.0, 1], [-49.5, 0], [-32.8, 1], [-21.6, 0], [21.6, 2], [27.2, 0], [44.0, 1], [49.6, 0]]:
		_parkt(q[0], -28.4, -1.0, q[1], i * 5 + 2)
		i += 1
	for x in range(73, 140, 6): # vor den Nachbarblöcken, damit die Straße nicht nach dem Platz abbricht
		for s: float in [-1.0, 1.0]:
			if o.rng.randf() < 0.62:
				_parkt(x * s, -17.15, 1.0, o.rng.randi() % 3, o.rng.randi() % 11)
			if o.rng.randf() < 0.62:
				_parkt(x * s, -26.85, -1.0, o.rng.randi() % 3, o.rng.randi() % 11)
	verkehr = StadtStrassenVerkehr.new(StadtKueste.fahrwege(), o.player)
	o.add_child(verkehr)
	for w: Dictionary in verkehr.wagen:
		var a := w.node as StadtStrassenAuto
		a.beleuchten()
		zeit.lampen_geschaltet.connect(a.licht)


func _parkt(x: float, y: float, west: float, art: int, farbe: int) -> void:
	var a := StadtStrassenAuto.new(["bmw_e30", "skoda_octavia", "mercedes_sprinter"][art], farbe)
	a.position = v(x, y, FAHRBAHN)
	a.rotation.y = deg_to_rad(90.0 * west) # Rechtsverkehr: Nordseite schaut nach Westen
	o.add_child(a)
	var s := BoxShape3D.new()
	s.size = Vector3(a.laenge, a.hoehe, a.breite)
	o._static(s, a.position + Vector3(0, a.hoehe / 2.0, 0))


func _menschen() -> void:
	leute = StadtPassanten.new()
	o.add_child(leute)
	if "passanten" in ohne: # nur die Badegäste, spart Speicher in Prüfbildern
		return
	var L := func(p: Array) -> PackedVector3Array:
		var r := PackedVector3Array()
		for q: Array in p:
			r.append(v(q[0], q[1], q[2] if q.size() > 2 else G))
		return r
	var nord: PackedVector3Array = L.call([[-59, -12.6], [-26, -12.8], [-14, -12.9], [-4, -11.4], [4, -11.4], [14, -12.9], [26, -12.8], [59, -12.6]])
	var nord2: PackedVector3Array = L.call([[-58, -4.6], [-48, -5.2], [-36, -2.8], [-24, -5.6], [-12, -9.4], [0, -4.0], [12, -5.0], [24, -5.6], [36, -5.4], [58, -4.6]])
	var sued: PackedVector3Array = L.call([[-58, -34.6], [-20, -34.9], [0, -34.6], [20, -36.0], [30, -34.8], [58, -34.6]])
	var sued2: PackedVector3Array = L.call([[-40, -41.4], [-20, -41.6], [0, -42.4], [22, -41.6], [56, -41.4]])
	var hain: PackedVector3Array = L.call([[-5.0, -8.0], [-5.0, 3.5], [-4.9, 16], [-4.9, 27.5], [0.5, 29.5], [5.9, 27.5], [5.9, 16], [6.0, 3.5], [5.2, -8.0], [0.5, -9.6]])
	var quer: PackedVector3Array = L.call([[-5.6, -1.4], [-7.2, -7.0], [-9.0, -14.4], [-9.0, -16.6, FAHRBAHN], [-9.0, -29.4, FAHRBAHN], [-9.0, -31.6], [-7.0, -36.0], [2.2, -46.0], [2.2, -76.0]])
	var quer2: PackedVector3Array = L.call([[6.9, 0.6], [10.0, -8.6], [9.0, -14.4], [9.0, -16.6, FAHRBAHN], [9.0, -29.4, FAHRBAHN], [9.0, -31.6], [10.6, -40.6], [26.0, -43.0]])
	var deco: PackedVector3Array = L.call([[-30.0, -1.5], [-30.0, -9.5], [-14.0, -12.0], [-9.0, -14.4], [-9.0, -16.6, FAHRBAHN], [-9.0, -29.4, FAHRBAHN], [-9.0, -31.6], [-11.0, -35.0], [-26.0, -41.0], [-26.0, -44.0]])
	for q: Array in [["m_anzug", nord, 0.12, 0.5, 0, false], ["f_jeans", nord, 0.30, -0.45, 0, false], ["m_shirt", nord, 0.47, 0.45, 0, true], ["f_kostuem", nord, 0.62, -0.3, 0, false], ["m_blau", nord, 0.80, 0.4, 0, false],
			["f_rock", nord2, 0.15, 0.4, 0, false], ["m_pulli", nord2, 0.40, -0.4, 0, false], ["f_kleid", nord2, 0.58, 0.5, 0, false], ["m_hemd", nord2, 0.77, -0.3, 0, false],
			["m_sakko", sued, 0.20, 0.5, 0, false], ["f_sport", sued, 0.38, -0.5, 0, true], ["m_blau", sued, 0.55, 0.5, 2, false], ["f_alt", sued, 0.70, -0.5, 0, false], ["m_shirt", sued, 0.90, 0.3, 1, false],
			["f_jeans", sued2, 0.25, 0.4, 3, false], ["m_anzug", sued2, 0.60, -0.4, 1, true], ["f_kostuem", sued2, 0.85, 0.3, 1, false],
			["f_kleid", quer, 0.30, 0.45, 1, false], ["m_pulli", quer, 0.52, -0.45, 5, false], ["f_sport", quer, 0.80, 0.4, 3, false],
			["m_hemd", quer2, 0.20, 0.5, 5, false], ["f_rock", quer2, 0.45, -0.5, 5, false], ["m_sakko", deco, 0.35, 0.3, 4, false], ["m_anzug", deco, 0.75, -0.4, 0, false]]:
		leute.geht(q[0], q[1], q[2], false, q[3], q[4], q[5])
	for q: Array in [["f_jeans", 0.05, 0.95, 1, false], ["m_shirt", 0.055, 0.15, 3, false], ["m_hemd", 0.45, 0.2, 0, false], ["f_alt", 0.46, -0.6, 0, false], ["f_sport", 0.76, 0.0, 4, true]]: # Runde um das Becken, zwei Paare
		leute.geht(q[0], hain, q[1], true, q[2], q[3], q[4])
	# Gruppen im Gespräch, Leute auf Bänken, am Café und mit Telefon
	var steht := [["m_blau", "reden", 2.4, -7.4, 60, 3], ["f_kostuem", "zuhoeren", 3.7, -7.0, -100, 0], ["m_sakko", "stehen", 3.1, -8.5, 10, 0],
		["f_jeans", "handy", -11.7, -2.9, 40, 4], ["m_hemd", "reden", -9.0, -7.0, 110, 0], ["f_rock", "zuhoeren", -7.8, -6.7, -80, 0],
		["m_anzug", "handy", 20.6, -5.9, 200, 0], ["f_sport", "handy", -13.3, -10.2, 20, 5], ["m_shirt", "stehen", 11.7, -14.9, 180, 5],
		["m_sakko", "reden", 26.5, -40.4, 90, 5], ["f_kostuem", "stehen", 27.8, -40.3, -90, 4]]
	for q: Array in steht:
		leute.steht(q[0], q[1], v(q[2], q[3], G), q[4], q[5])
	var sitz := [["m_hemd", "sitzen", 0, -0.4, 1], ["f_jeans", "sitzen_handy", 1, 0.3, 2], ["m_shirt", "sitzen", 3, -0.35, 4], ["f_sport", "sitzen", 3, 0.4, 2], ["m_pulli", "sitzen_handy", 9, 0.0, 1], ["f_alt", "sitzen", 13, 0.3, 0]]
	for q: Array in sitz:
		var b: Array = _baenke[q[2]]
		var dreh := Basis(Vector3.UP, deg_to_rad(b[2]))
		leute.steht(q[0], q[1], v(b[0], b[1], G) + dreh * Vector3(q[3], 0.0, -0.10), b[2], q[4])
	if verkehr:
		leute.verkehr = verkehr
		verkehr.fussgaenger.assign(leute.leute.filter(func(w: Dictionary) -> bool: return w.weg.sample_baked(w.laenge * 0.5).y < -0.05).map(func(w: Dictionary) -> Node3D: return w.node))
