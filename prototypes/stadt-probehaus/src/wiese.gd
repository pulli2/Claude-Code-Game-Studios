class_name StadtWiese
extends RefCounted
## Gras aus echten Halmen: Büschel in Kacheln von 4 m, drei Detailstufen, weiter weg trägt die Bodentextur allein.
## StadtWiese.neu(Rect2(-10, -10, 20, 20), hoehe, dichte, "rasen"); hoehe(x, z) liefert m, dichte(x, z) 0 bis 1.

const KACHEL := 4.0
## Halmlänge von/bis in m, Halme je Büschel, Breite, Neigung, Anteil trocken, Rispen, Farbe unten, Farbe oben
const ART := {
	"rasen": {"lang": [0.045, 0.115], "zahl": 170, "breit": 0.0038, "neigung": 0.75, "trocken": 0.05, "rispen": 0.0, "unten": Color(0.11, 0.17, 0.06), "oben": Color(0.29, 0.41, 0.15)},
	"wiese": {"lang": [0.08, 0.30], "zahl": 120, "breit": 0.0042, "neigung": 0.62, "trocken": 0.12, "rispen": 0.035, "unten": Color(0.15, 0.20, 0.07), "oben": Color(0.38, 0.46, 0.20)},
	"trocken": {"lang": [0.08, 0.34], "zahl": 90, "breit": 0.0034, "neigung": 0.62, "trocken": 0.55, "rispen": 0.05, "unten": Color(0.30, 0.28, 0.13), "oben": Color(0.55, 0.52, 0.27)},
	"wald": {"lang": [0.06, 0.24], "zahl": 70, "breit": 0.0032, "neigung": 0.85, "trocken": 0.10, "rispen": 0.01, "unten": Color(0.14, 0.20, 0.07), "oben": Color(0.34, 0.44, 0.17)},
}
## Je Stufe: Sichtweite von/bis, Büschel je Quadratmeter, Anteil der Halme, Breitenfaktor, Glieder je Halm
const STUFEN := [[0.0, 11.0, 18.0, 1.0, 1.0, 3], [11.0, 30.0, 14.0, 0.26, 2.3, 1], [30.0, 75.0, 7.0, 0.16, 5.0, 1]]

static var _netze := {}
static var _flecken: Texture2D


static func neu(flaeche: Rect2, hoehe: Callable, dichte: Callable, art := "rasen", keim := 1) -> Node3D:
	var n := Node3D.new()
	n.name = "Gras_" + art
	var zufall := RandomNumberGenerator.new()
	zufall.seed = keim
	var stoff := _stoff(art)
	for kx in ceili(flaeche.size.x / KACHEL):
		for kz in ceili(flaeche.size.y / KACHEL):
			var ecke := flaeche.position + Vector2(kx, kz) * KACHEL
			var mitte := Vector3(ecke.x + KACHEL * 0.5, 0, ecke.y + KACHEL * 0.5)
			mitte.y = hoehe.call(mitte.x, mitte.z)
			for s in STUFEN.size():
				var lagen: Array[Transform3D] = []
				for i in int(KACHEL * KACHEL * STUFEN[s][2]):
					var x := ecke.x + zufall.randf() * KACHEL
					var z := ecke.y + zufall.randf() * KACHEL
					var d: float = dichte.call(x, z)
					if zufall.randf() >= d or not flaeche.has_point(Vector2(x, z)):
						continue
					var y: float = hoehe.call(x, z)
					var hang := Vector3(y - float(hoehe.call(x + 0.2, z)), 0.2, y - float(hoehe.call(x, z + 0.2))).normalized()
					var b := Basis(Quaternion(Vector3.UP, hang)) * Basis(Vector3.UP, zufall.randf() * TAU)
					var g := lerpf(0.55, 1.0, d) * zufall.randf_range(0.8, 1.2)
					lagen.append(Transform3D(b.scaled_local(Vector3(1.0, g, 1.0)), Vector3(x, y, z) - mitte))
				if lagen.is_empty():
					continue
				var mm := MultiMesh.new()
				mm.transform_format = MultiMesh.TRANSFORM_3D
				mm.use_custom_data = true
				mm.mesh = _netz(art, s)
				mm.instance_count = lagen.size()
				for i in lagen.size():
					mm.set_instance_transform(i, lagen[i])
					mm.set_instance_custom_data(i, Color(zufall.randf(), 0, 0))
				var m := MultiMeshInstance3D.new()
				m.multimesh = mm
				m.material_override = stoff
				m.position = mitte
				m.custom_aabb = AABB(Vector3(-2.3, -1.5, -2.3), Vector3(4.6, 3.4, 4.6)) # gleich je Stufe, damit sie am selben Punkt wechseln
				m.visibility_range_begin = STUFEN[s][0]
				m.visibility_range_end = STUFEN[s][1]
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
				n.add_child(m)
	return n


## Weiches Rauschen für Farbflecken, auch von Boden und Pflaster benutzt.
static func flecken() -> Texture2D:
	if _flecken == null:
		var r := FastNoiseLite.new()
		r.frequency = 0.014
		r.fractal_octaves = 4
		var b := r.get_seamless_image(512, 512)
		b.generate_mipmaps()
		_flecken = ImageTexture.create_from_image(b)
	return _flecken


static func _stoff(art: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://src/shaders/halm.gdshader")
	m.set_shader_parameter("unten", ART[art]["unten"])
	m.set_shader_parameter("oben", ART[art]["oben"])
	m.set_shader_parameter("flecken", flecken())
	return m


static func _netz(art: String, stufe: int) -> ArrayMesh:
	var name := "%s%d" % [art, stufe]
	if _netze.has(name):
		return _netze[name]
	var o: Dictionary = ART[art]
	var zufall := RandomNumberGenerator.new()
	zufall.seed = 11
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var zahl := int(float(o["zahl"]) * STUFEN[stufe][3])
	var glieder: int = STUFEN[stufe][5]
	var ecken := 0
	for i in zahl:
		var fuss := Vector2.from_angle(zufall.randf() * TAU) * sqrt(zufall.randf()) * 0.20
		var rispe := zufall.randf() < float(o["rispen"])
		var lang := lerpf(o["lang"][0], o["lang"][1], pow(zufall.randf(), 0.8)) * (1.45 if rispe else 1.0)
		var breit: float = o["breit"] * STUFEN[stufe][4] * zufall.randf_range(0.7, 1.25) * (0.5 if rispe else 1.0)
		var weg := Vector2.from_angle(zufall.randf() * TAU)
		var kipp := zufall.randf_range(0.15, 1.0) * float(o["neigung"]) * (0.35 if rispe else 1.0)
		var quer := Vector3(-weg.y, 0, weg.x)
		var ton := zufall.randf()
		var duerr := 1.0 if rispe or zufall.randf() < float(o["trocken"]) else 0.4
		var phase := zufall.randf()
		var p := Vector3(fuss.x, -0.006, fuss.y)
		for g in glieder + 1:
			var t := float(g) / glieder
			var winkel := kipp * (0.35 + 1.15 * t)
			var richtung := Vector3(weg.x * sin(winkel), cos(winkel), weg.y * sin(winkel))
			var nor := quer.cross(richtung).normalized()
			var b := breit * (1.0 - 0.55 * t) * 0.5
			for seite in ([-1, 1] if g < glieder else [0]):
				st.set_color(Color(t, ton, duerr, phase))
				st.set_normal((nor + quer * seite * 0.35).normalized())
				st.add_vertex(p + quer * b * seite)
			p += richtung * lang / glieder
		for g in glieder:
			var k := ecken + g * 2
			if g < glieder - 1:
				for q: int in [k, k + 1, k + 2, k + 1, k + 3, k + 2]:
					st.add_index(q)
			else:
				for q: int in [k, k + 1, k + 2]:
					st.add_index(q)
		ecken += glieder * 2 + 1
		if rispe and stufe < 2: # Ähre aus schmalen Rauten
			for j in 9:
				var hoch := p - Vector3(weg.x * 0.05, 1, weg.y * 0.05).normalized() * (0.055 * j / 9.0)
				var raus := Vector3.UP.rotated(Vector3.RIGHT, 0.6).rotated(Vector3.UP, j * 2.4)
				var s := raus.cross(Vector3.UP).normalized() * 0.0022 * (1.0 + 0.8 * stufe)
				for v: Vector3 in [hoch, hoch + raus * 0.007 + s, hoch + raus * 0.016, hoch + raus * 0.007 - s]:
					st.set_color(Color(0.9, ton, 1.0, phase))
					st.set_normal(raus)
					st.add_vertex(v)
				for q in [0, 1, 2, 0, 2, 3]:
					st.add_index(ecken + q)
				ecken += 4
	_netze[name] = st.commit()
	return _netze[name]
