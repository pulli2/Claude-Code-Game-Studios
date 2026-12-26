class_name StadtFernhaus
extends RefCounted
## Leichte Fernmodelle der Altbauten für die Stadt hinter dem spielbaren Bereich. Vorder- und Rückseite tragen die gebackenen
## Fassaden der echten Häuser (tools/fernbacken.gd, tools/fernfassaden.py), Dächer, Gauben, Schornsteine und Brandwände sind
## einfache Geometrie nach denselben Maßen (blender/strasse.py, blender/house.py). Alles steht in einem Netz mit einem Material.

const D := 12.0
const ORDNER := "res://assets/textures/fernhaus/"
## W Breite, top Traufe, hoch Höhe des gebackenen Bildes, dach Form, a Dachneigung, g Gauben (Mitte x), s wiederholbares Geschoss
## [von, bis] für niedrigere und höhere Fassungen, ziegel Wand aus Ziegeln, n Häufigkeit in der Stadt
const HAUS := {
	"kino": {"W": 11.4, "top": 12.4, "hoch": 15.6, "dach": "flach", "attika": [[0.0, 0.98], [3.0, 1.78], [3.8, 2.48], [4.6, 3.08]], "n": 1},
	"baeckerei": {"W": 7.5, "top": 9.0, "hoch": 14.0, "dach": "giebel", "a": 1.25, "vor": 0.45, "s": [3.5, 6.3], "n": 5},
	"buch": {"W": 8.7, "top": 16.6, "hoch": 19.0, "dach": "trauf", "a": 1.1, "g": [1.7, 4.35, 7.0], "s": [7.6, 10.8], "ziegel": true, "n": 8},
	"wein": {"W": 10.0, "top": 17.5, "hoch": 20.6, "dach": "mansarde", "g": [2.0, 5.0, 8.0], "s": [8.1, 11.5], "n": 8},
	"blumen": {"W": 6.5, "top": 6.2, "hoch": 8.6, "dach": "trauf", "a": 0.85, "g": [3.25], "s": [3.4, 6.2], "n": 3},
	"friseur": {"W": 9.9, "top": 13.4, "hoch": 16.4, "dach": "flach", "attika": [[0.0, 0.8], [1.2, 1.0], [2.6, 1.6], [3.6, 2.3], [4.2, 2.6]], "n": 3},
	"hotel": {"W": 12.0, "top": 20.2, "hoch": 23.3, "dach": "mansarde", "g": [1.8, 4.6, 7.4, 10.2], "n": 2},
	"gemuese": {"W": 8.6, "top": 12.7, "hoch": 14.4, "dach": "trauf", "a": 0.8, "s": [3.9, 7.0], "ziegel": true, "n": 8},
	"schreiner": {"W": 9.5, "top": 15.4, "hoch": 16.6, "dach": "flach", "attika": [[0.0, 1.08]], "s": [4.6, 8.4], "ziegel": true, "n": 4},
	"brasserie": {"W": 12.0, "top": 14.1, "hoch": 17.2, "dach": "mansarde", "g": [2.2, 6.0, 9.8], "s": [4.3, 8.0], "n": 6},
	"uhren": {"W": 7.0, "top": 12.3, "hoch": 14.7, "dach": "trauf", "a": 1.0, "g": [2.2, 4.8], "s": [3.7, 6.7], "n": 8},
	"apotheke": {"W": 10.5, "top": 15.7, "hoch": 16.5, "dach": "flach", "attika": [[0.0, 0.68]], "s": [6.9, 9.9], "n": 3},
	"spielzeug": {"W": 9.0, "top": 10.3, "hoch": 16.4, "dach": "stufen", "a": 1.1, "vor": -0.3, "s": [4.0, 7.3], "ziegel": true, "n": 5},
	"gegen_0": {"W": 13.0, "top": 14.35, "hoch": 17.4, "dach": "mansarde", "g": [2.17, 6.5, 10.83], "s": [4.2, 7.6], "n": 8},
	"gegen_1": {"W": 14.6, "top": 14.35, "hoch": 17.4, "dach": "mansarde", "g": [2.43, 7.3, 12.17], "s": [4.2, 7.6], "ziegel": true, "n": 8},
	"gegen_2": {"W": 13.0, "top": 14.35, "hoch": 17.4, "dach": "mansarde", "g": [2.17, 6.5, 10.83], "s": [4.2, 7.6], "n": 8},
	"gegen_3": {"W": 14.6, "top": 14.35, "hoch": 17.4, "dach": "mansarde", "g": [2.43, 7.3, 12.17], "s": [4.2, 7.6], "n": 8},
	"gegen_4": {"W": 13.8, "top": 14.35, "hoch": 17.4, "dach": "mansarde", "g": [2.3, 6.9, 11.5], "s": [4.2, 7.6], "n": 8},
	"nachbar_r": {"W": 12.2, "top": 14.35, "hoch": 17.4, "dach": "mansarde", "g": [2.03, 6.1, 10.17], "s": [4.2, 7.6], "ziegel": true, "n": 8},
}
## Ebenen in dach_N.jpg; ZIEGELDACH bekommt je Haus Biberschwanz, Schiefer oder Pfannen
enum {ZIEGELDACH, SCHIEFER, BITUMEN, BRANDWAND, STEIN, ZINK, TON}

static var _stoff: ShaderMaterial
static var _netze := {}
static var _abend := 0.0

var st: SurfaceTool
var h: Dictionary
var nr := 0
var w := 0.0
var dz := 0.0 # Versatz der oberen Geschosse gegenüber dem gebackenen Bild


## Netz eines Hauses; stufe -1, 0, 1: ein Geschoss weniger, wie gebaut, eines mehr. fein = mit Gauben, Schornsteinen, Gesims.
static func netz(name: String, stufe := 0, fein := true) -> ArrayMesh:
	var key := "%s|%d|%s" % [name, stufe, fein]
	if not _netze.has(key):
		_netze[key] = StadtFernhaus.new()._bau(name, stufe if HAUS[name].has("s") else 0, fein)
	return _netze[key]


## Nur die Hofseite: schließt die hinten offenen Fassadenhäuser aus fern.glb, sobald man sie von oben sieht.
static func rueckwand(name: String, orte: Array, rng: RandomNumberGenerator) -> MultiMeshInstance3D:
	var key := "rueck|" + name
	if not _netze.has(key):
		_netze[key] = StadtFernhaus.new()._rueck(name)
	return _stapel_aus(_netze[key], orte, rng, true)


static func stoff() -> ShaderMaterial:
	if _stoff == null:
		_stoff = ShaderMaterial.new()
		_stoff.shader = load("res://src/shaders/fernhaus.gdshader")
		var farbe: Array[Image] = []
		var form: Array[Image] = []
		for i in HAUS.size() * 2:
			farbe.append((load("%sfarbe_%02d.jpg" % [ORDNER, i]) as Texture2D).get_image())
			form.append((load("%sform_%02d.png" % [ORDNER, i]) as Texture2D).get_image())
		_stoff.set_shader_parameter("t_farbe", _stapel(farbe))
		_stoff.set_shader_parameter("t_form", _stapel(form))
		var dach: Array[Image] = []
		for i in 7:
			dach.append((load("%sdach_%d.jpg" % [ORDNER, i]) as Texture2D).get_image())
		_stoff.set_shader_parameter("t_dach", _stapel(dach))
		_stoff.set_shader_parameter("abend", _abend)
	return _stoff


## Beleuchtete Fenster am Abend; ohne Wirkung, solange der Ort keine Fernhäuser zeigt.
static func abend(ja: bool) -> void:
	_abend = 1.0 if ja else 0.0
	if _stoff:
		_stoff.set_shader_parameter("abend", _abend)


## Anteil beleuchteter Fenster, stufenlos.
static func daemmerung(wert: float) -> void:
	_abend = wert
	if _stoff:
		_stoff.set_shader_parameter("abend", wert)


static func _stapel(bilder: Array[Image]) -> Texture2DArray:
	var t := Texture2DArray.new()
	t.create_from_images(bilder)
	return t


## Stapel gleicher Häuser. Jede Instanz bekommt eigene Zufallswerte für Anstrich, Dach und Alterung.
static func stapel(name: String, stufe: int, fein: bool, orte: Array, rng: RandomNumberGenerator, schatten: bool) -> MultiMeshInstance3D:
	return _stapel_aus(netz(name, stufe, fein), orte, rng, schatten)


static func _stapel_aus(mesh: Mesh, orte: Array, rng: RandomNumberGenerator, schatten: bool) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = mesh
	mm.instance_count = orte.size()
	for i in orte.size():
		mm.set_instance_transform(i, orte[i])
		mm.set_instance_custom_data(i, Color(rng.randf(), rng.randf(), rng.randf(), rng.randf()))
	var g := MultiMeshInstance3D.new()
	g.multimesh = mm
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if schatten else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	return g


## Zufälliges Haus nach Häufigkeit: [Name, Geschossstufe].
static func wahl(rng: RandomNumberGenerator, nicht := "") -> Array:
	var summe := 0
	for n: String in HAUS:
		summe += int(HAUS[n].n)
	while true:
		var z := rng.randi() % summe
		for n: String in HAUS:
			z -= int(HAUS[n].n)
			if z < 0:
				if n == nicht:
					break
				return [n, [-1, 0, 0, 1][rng.randi() % 4] if HAUS[n].has("s") else 0]
	return []


# --- Netz ------------------------------------------------------------------------------------------
# Koordinaten wie in Blender: x entlang der Fassade, y in die Tiefe, z hoch.
func _bau(name: String, stufe: int, fein: bool) -> ArrayMesh:
	h = HAUS[name]
	nr = HAUS.keys().find(name)
	w = h.W
	st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var top: float = h.top
	var teile := [[0.0, top, 0.0]] # [Bild von, Bild bis, Versatz]
	if stufe != 0:
		var a: float = h.s[0]
		var b: float = h.s[1]
		dz = (b - a) * stufe
		teile = [[0.0, a, 0.0], [b, top, dz]] if stufe < 0 else [[0.0, b, 0.0], [a, top, dz]]
	for t: Array in teile:
		if t[1] - t[0] > 0.01:
			_wand(t[0], t[1], t[2])
	match String(h.dach):
		"trauf": _trauf(fein)
		"mansarde": _mansarde(fein)
		"giebel", "stufen": _giebel(fein)
		"flach": _flach(fein)
	st.generate_tangents()
	st.set_material(stoff())
	return st.commit()


func _rueck(name: String) -> ArrayMesh:
	h = HAUS[name]
	nr = HAUS.keys().find(name)
	w = h.W
	st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var y := D - 0.02
	_bild([[w, y, 0], [0, y, 0], [0, y, h.top], [w, y, h.top]], 0.0, true)
	_kachel([_p(0.02, D - 0.45, 0), _p(w - 0.02, D - 0.45, 0), _p(w - 0.02, D - 0.45, h.top), _p(0.02, D - 0.45, h.top)], BRANDWAND) # Innenseite, damit nichts durchscheint
	st.generate_tangents()
	st.set_material(stoff())
	return st.commit()


func _p(x: float, y: float, z: float) -> Vector3:
	return Vector3(x, z, -y)


## Vieleck, von außen gesehen gegen den Uhrzeigersinn. uv je Ecke; ebene: Texturebene; art 0 gebacken, 1 Kachel.
func _viel(p: Array, uv: Array, ebene: int, art: int) -> void:
	var n: Vector3 = Vector3.ZERO
	for i in range(1, p.size() - 1):
		var a: Vector3 = p[0]
		n += ((p[i] as Vector3) - a).cross((p[i + 1] as Vector3) - a)
	n = n.normalized()
	for i in range(1, p.size() - 1):
		for k: int in [0, i + 1, i]:
			st.set_normal(n)
			st.set_uv(uv[k])
			st.set_uv2(Vector2(ebene, art))
			st.set_color(Color(1.0 if h.has("ziegel") else 0.0, 0, 0))
			st.add_vertex(p[k])


## Kachelfläche mit Maßen in Metern: u entlang der ersten Kante, v abwärts.
func _kachel(p: Array, ebene: int) -> void:
	var a: Vector3 = p[0]
	var b: Vector3 = p[1]
	var c: Vector3 = p[2]
	var u := (b - a).normalized()
	var n := u.cross(c - b).normalized()
	var v := n.cross(u)
	var uv := []
	for q: Vector3 in p:
		uv.append(Vector2(q.dot(u), -q.dot(v)))
	_viel(p, uv, ebene, 1)


## Gebackene Fläche: Punkte [x, y, z]; das Bild gilt senkrecht zur Fassade, t = Versatz der Höhe gegenüber dem Bild.
func _bild(p: Array, t: float, hinten := false) -> void:
	var q := []
	var uv := []
	for c: Array in p:
		q.append(_p(c[0], c[1], c[2]))
		uv.append(Vector2(1.0 - c[0] / w if hinten else c[0] / w, 1.0 - (c[2] - t) / float(h.hoch)))
	_viel(q, uv, nr * 2 + (1 if hinten else 0), 0)


func _wand(a: float, b: float, t: float) -> void:
	var z0 := a + t
	var z1 := b + t
	_bild([[0, 0, z0], [w, 0, z0], [w, 0, z1], [0, 0, z1]], t)
	_bild([[w, D, z0], [0, D, z0], [0, D, z1], [w, D, z1]], t, true)
	_kachel([_p(w, 0, z0), _p(w, D, z0), _p(w, D, z1), _p(w, 0, z1)], BRANDWAND)
	_kachel([_p(0, D, z0), _p(0, 0, z0), _p(0, 0, z1), _p(0, D, z1)], BRANDWAND)


func _quader(x0: float, y0: float, z0: float, x1: float, y1: float, z1: float, ebene: int, oben: int, vorn := -1) -> void:
	if vorn != 0:
		_kachel([_p(x0, y0, z0), _p(x1, y0, z0), _p(x1, y0, z1), _p(x0, y0, z1)], ebene)
	_kachel([_p(x1, y0, z0), _p(x1, y1, z0), _p(x1, y1, z1), _p(x1, y0, z1)], ebene)
	_kachel([_p(x1, y1, z0), _p(x0, y1, z0), _p(x0, y1, z1), _p(x1, y1, z1)], ebene)
	_kachel([_p(x0, y1, z0), _p(x0, y0, z0), _p(x0, y0, z1), _p(x0, y1, z1)], ebene)
	_kachel([_p(x0, y0, z1), _p(x1, y0, z1), _p(x1, y1, z1), _p(x0, y1, z1)], oben)


func _schornstein(x: float, y: float, z0: float, z1: float) -> void:
	_quader(x - 0.55, y - 0.3, z0, x + 0.55, y + 0.3, z1, BRANDWAND, STEIN)
	_quader(x - 0.62, y - 0.37, z1, x + 0.62, y + 0.37, z1 + 0.14, STEIN, STEIN)
	for i in [-1, 0, 1]:
		_quader(x + i * 0.34 - 0.1, y - 0.1, z1 + 0.14, x + i * 0.34 + 0.1, y + 0.1, z1 + 0.5, TON, BITUMEN)


## Traufgesims: springt vor und wirft die Schattenkante unter das Dach.
func _gesims(z: float) -> void:
	var t := dz
	_bild([[0, -0.38, z - 0.34], [w, -0.38, z - 0.34], [w, -0.38, z], [0, -0.38, z]], t)
	_kachel([_p(0, 0, z - 0.5), _p(w, 0, z - 0.5), _p(w, -0.38, z - 0.34), _p(0, -0.38, z - 0.34)], STEIN)
	_kachel([_p(0, -0.38, z), _p(w, -0.38, z), _p(w, 0.05, z + 0.03), _p(0, 0.05, z + 0.03)], ZINK)
	for x: float in [0.0, w]:
		var q := [_p(x, 0, z - 0.5), _p(x, 0, z), _p(x, -0.38, z), _p(x, -0.38, z - 0.34)]
		if x == 0.0:
			q.reverse()
		_kachel(q, STEIN)


func _trauf(fein: bool) -> void:
	var top: float = h.top + dz
	var a: float = h.a
	var zr := top + (D / 2 + 0.35) * a
	_kachel([_p(0, -0.35, top), _p(w, -0.35, top), _p(w, D / 2, zr), _p(0, D / 2, zr)], ZIEGELDACH)
	_kachel([_p(w, D + 0.35, top), _p(0, D + 0.35, top), _p(0, D / 2, zr), _p(w, D / 2, zr)], ZIEGELDACH)
	_kachel([_p(w, -0.35, top), _p(w, D + 0.35, top), _p(w, D / 2, zr)], BRANDWAND)
	_kachel([_p(0, D + 0.35, top), _p(0, -0.35, top), _p(0, D / 2, zr)], BRANDWAND)
	if not fein:
		return
	_kachel([_p(0, 0, top - 0.16), _p(w, 0, top - 0.16), _p(w, -0.35, top), _p(0, -0.35, top)], STEIN)
	_quader(0, D / 2 - 0.12, zr - 0.1, w, D / 2 + 0.12, zr + 0.1, TON, TON)
	_schornstein(w * 0.28, D * 0.42, zr - 1.4, zr + 0.8)
	if w > 8.0:
		_schornstein(w * 0.78, D * 0.58, zr - 1.4, zr + 0.8)
	for x: float in h.get("g", []): # Schleppgauben
		var z0 := top + 0.55
		var yg := 0.55 / a - 0.1
		var zt := z0 + 1.15
		var ye := (zt + 0.35 - top) / a - 0.35
		_bild([[x - 0.62, yg, z0 - 0.3], [x + 0.62, yg, z0 - 0.3], [x + 0.62, yg, zt], [x - 0.62, yg, zt]], dz)
		_kachel([_p(x + 0.62, yg, z0 - 0.3), _p(x + 0.62, ye, zt + 0.3), _p(x + 0.62, yg, zt)], SCHIEFER)
		_kachel([_p(x - 0.62, yg, z0 - 0.3), _p(x - 0.62, yg, zt), _p(x - 0.62, ye, zt + 0.3)], SCHIEFER)
		_kachel([_p(x - 0.76, yg - 0.22, zt + 0.02), _p(x + 0.76, yg - 0.22, zt + 0.02), _p(x + 0.76, ye + 0.1, zt + 0.42), _p(x - 0.76, ye + 0.1, zt + 0.42)], ZIEGELDACH)


func _mansarde(fein: bool) -> void:
	var z0: float = h.top + dz
	var z1 := z0 + 2.75
	var r := 0.95
	_bild([[0, 0, z0], [w, 0, z0], [w, r, z1], [0, r, z1]], dz)
	_bild([[w, D, z0], [0, D, z0], [0, D - r, z1], [w, D - r, z1]], dz, true)
	_kachel([_p(0, r, z1), _p(w, r, z1), _p(w, D / 2, z1 + 0.55), _p(0, D / 2, z1 + 0.55)], BITUMEN)
	_kachel([_p(w, D - r, z1), _p(0, D - r, z1), _p(0, D / 2, z1 + 0.55), _p(w, D / 2, z1 + 0.55)], BITUMEN)
	var k := 0.3 if fein else 0.0 # Brandwände ragen über das Dach
	var profil := [[0.0, z0], [D, z0], [D - r + k * 0.6, z1 + k], [D / 2, z1 + 0.55 + k], [r - k * 0.6, z1 + k]]
	for s in 2:
		var x := 0.0 if s == 0 else w
		var xi := 0.32 if s == 0 else w - 0.32
		var a := []
		for q: Array in profil:
			a.append(_p(x, q[0], q[1]))
		if s == 0:
			a.reverse()
		_kachel(a, BRANDWAND)
		if fein:
			for i: int in [1, 2, 3, 4]:
				var q: Array = profil[i]
				var n: Array = profil[(i + 1) % 5]
				var f := [_p(maxf(x, xi), q[0], q[1]), _p(maxf(x, xi), n[0], n[1]), _p(minf(x, xi), n[0], n[1]), _p(minf(x, xi), q[0], q[1])]
				_kachel(f, ZINK)
			var b := []
			for q: Array in profil:
				b.append(_p(xi, q[0], q[1]))
			if s == 1:
				b.reverse()
			_kachel(b, BRANDWAND)
	if not fein:
		return
	_gesims(z0)
	_schornstein(w * 0.3, D * 0.45, z1, z1 + 1.75)
	_schornstein(w * 0.72, D * 0.55, z1, z1 + 1.75)
	for x: float in h.g:
		var a := x - 0.75
		var b := x + 0.75
		_bild([[a, 0.06, z0 + 0.1], [b, 0.06, z0 + 0.1], [b, 0.06, z0 + 2.1], [a, 0.06, z0 + 2.1]], dz)
		_kachel([_p(b, 0.06, z0 + 0.1), _p(b, 1.0, z0 + 2.1), _p(b, 0.06, z0 + 2.1)], SCHIEFER)
		_kachel([_p(a, 0.06, z0 + 0.1), _p(a, 0.06, z0 + 2.1), _p(a, 1.0, z0 + 2.1)], SCHIEFER)
		var bogen := [[-0.85, 2.1], [-0.55, 2.42], [0.0, 2.57], [0.55, 2.42], [0.85, 2.1]]
		for i in 4:
			var l: Array = bogen[i]
			var m: Array = bogen[i + 1]
			_kachel([_p(x + l[0], -0.05, z0 + l[1]), _p(x + m[0], -0.05, z0 + m[1]), _p(x + m[0], 1.7, z0 + m[1]), _p(x + l[0], 1.7, z0 + l[1])], ZINK)
		_bild([[a - 0.1, -0.05, z0 + 2.1], [b + 0.1, -0.05, z0 + 2.1], [x + 0.55, -0.05, z0 + 2.42], [x, -0.05, z0 + 2.57], [x - 0.55, -0.05, z0 + 2.42]], dz)


func _giebel(fein: bool) -> void:
	var top: float = h.top + dz
	var zr: float = top + w / 2 * float(h.a)
	var stufen: bool = h.dach == "stufen"
	var y0: float = -float(h.vor)
	var ab := 0.2 if stufen else 0.0
	if stufen:
		var n := 5
		var sx := w / 2 / 5.6
		var sz: float = (zr + 0.9 - top) / n
		for i in n: # Stufen als liegende Streifen
			var a := i * sx
			var z := top + i * sz
			_bild([[a, 0, z], [w - a, 0, z], [w - a, 0, z + sz], [a, 0, z + sz]], dz)
			_kachel([_p(w - a, 0.36, z), _p(a, 0.36, z), _p(a, 0.36, z + sz), _p(w - a, 0.36, z + sz)], BRANDWAND)
			_kachel([_p(w - a, 0, z), _p(w - a, 0.36, z), _p(w - a, 0.36, z + sz), _p(w - a, 0, z + sz)], STEIN)
			_kachel([_p(a, 0.36, z), _p(a, 0, z), _p(a, 0, z + sz), _p(a, 0.36, z + sz)], STEIN)
			_kachel([_p(a, -0.05, z + sz), _p(w - a, -0.05, z + sz), _p(w - a, 0.4, z + sz), _p(a, 0.4, z + sz)], STEIN)
	else:
		_bild([[0, 0, top], [w, 0, top], [w / 2, 0, zr]], dz)
	_kachel([_p(w, D, top), _p(0, D, top), _p(w / 2, D, zr - ab)], BRANDWAND)
	var ue := 0.0 if stufen else 0.3
	var zu := top - ue * float(h.a) - ab
	_kachel([_p(w + ue, y0, zu), _p(w + ue, D + 0.25, zu), _p(w / 2, D + 0.25, zr - ab), _p(w / 2, y0, zr - ab)], ZIEGELDACH)
	_kachel([_p(-ue, D + 0.25, zu), _p(-ue, y0, zu), _p(w / 2, y0, zr - ab), _p(w / 2, D + 0.25, zr - ab)], ZIEGELDACH)
	if fein:
		_schornstein(w * 0.7, D * 0.6, top + 1.2, zr + 0.7)


func _flach(fein: bool) -> void:
	var top: float = h.top + dz
	var form: Array = h.attika
	for i in form.size(): # symmetrisch gestufte Attika: [Abstand vom Rand, Höhe]
		var a: float = form[i][0]
		var z0: float = top + (float(form[i - 1][1]) if i else 0.0)
		var z1: float = top + float(form[i][1])
		_bild([[a, 0, z0], [w - a, 0, z0], [w - a, 0, z1], [a, 0, z1]], dz)
		_kachel([_p(w - a, 0.3, z0), _p(a, 0.3, z0), _p(a, 0.3, z1), _p(w - a, 0.3, z1)], BRANDWAND)
		_kachel([_p(w - a, 0, z0), _p(w - a, 0.3, z0), _p(w - a, 0.3, z1), _p(w - a, 0, z1)], STEIN)
		_kachel([_p(a, 0.3, z0), _p(a, 0, z0), _p(a, 0, z1), _p(a, 0.3, z1)], STEIN)
		_kachel([_p(a, -0.06, z1), _p(w - a, -0.06, z1), _p(w - a, 0.34, z1), _p(a, 0.34, z1)], STEIN)
	_kachel([_p(0, 0.3, top + 0.06), _p(w, 0.3, top + 0.06), _p(w, D, top + 0.06), _p(0, D, top + 0.06)], BITUMEN)
	if not fein:
		return
	for q: Array in [[0.0, 0.3, 0.25, D], [w - 0.25, 0.3, w, D], [0.25, D - 0.25, w - 0.25, D]]:
		_quader(q[0], q[1], top, q[2], q[3], top + 0.47, BRANDWAND, ZINK)
	_quader(w * 0.55, D * 0.5, top, w * 0.55 + 2.4, D * 0.5 + 2.6, top + 2.3, BRANDWAND, BITUMEN)
	_schornstein(w * 0.25, D * 0.55, top, top + 1.6)
	# Dachtechnik wie bei den nahen Häusern: Lüfter mit Kanal, Entlüftungsrohre, Lichtkuppeln, Antenne
	var x0 := w * 0.18
	_quader(x0, D * 0.3, top + 0.2, x0 + 1.5, D * 0.3 + 1.0, top + 1.15, ZINK, ZINK)
	_quader(x0 + 1.5, D * 0.3 + 0.3, top + 0.35, w * 0.55 + 0.4, D * 0.3 + 0.7, top + 0.75, ZINK, ZINK)
	_quader(w * 0.55, D * 0.3 + 0.3, top + 0.35, w * 0.55 + 0.4, D * 0.5, top + 0.75, ZINK, ZINK)
	for q: Array in [[0.4, 0.8], [0.47, 0.8], [0.8, 0.35], [0.12, 0.7]]:
		_quader(w * q[0] - 0.07, D * q[1] - 0.07, top, w * q[0] + 0.07, D * q[1] + 0.07, top + 0.75, ZINK, ZINK)
		_quader(w * q[0] - 0.13, D * q[1] - 0.13, top + 0.75, w * q[0] + 0.13, D * q[1] + 0.13, top + 0.83, ZINK, ZINK)
	for q: Array in [[0.35, 0.62], [0.82, 0.25]]:
		_quader(w * q[0] - 0.55, D * q[1] - 0.55, top, w * q[0] + 0.55, D * q[1] + 0.55, top + 0.32, STEIN, STEIN)
		_quader(w * q[0] - 0.45, D * q[1] - 0.45, top + 0.32, w * q[0] + 0.45, D * q[1] + 0.45, top + 0.44, ZINK, ZINK)
	var ax := w * 0.55 + 0.4
	var ay := D * 0.5 + 0.4
	_quader(ax - 0.025, ay - 0.025, top + 2.3, ax + 0.025, ay + 0.025, top + 5.1, ZINK, ZINK)
	for i in 4:
		_quader(ax - 0.5 + i * 0.06, ay - 0.015, top + 3.9 + i * 0.3, ax + 0.5 - i * 0.06, ay + 0.015, top + 3.93 + i * 0.3, ZINK, ZINK)
