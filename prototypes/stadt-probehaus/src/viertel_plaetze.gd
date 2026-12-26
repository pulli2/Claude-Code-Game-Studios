class_name StadtViertelPlaetze
extends RefCounted
## Marktplatz, Stadtpark, kleine Parks und Vorplätze der übrigen Hochhäuser. Wiederkehrende Teile kommen in die Stapel von StadtViertel,
## Böden und Einzelstücke stellt stelle() auf, sobald Uhr und Platz stehen. Maße in Stadtmetern wie in src/viertel.gd.

const G := StadtViertel.G
const OBST := ["apfel", "banane", "birne", "granatapfel", "gurke", "kartoffel", "kiwi", "limette", "moehre", "orange", "paprika_gelb", "paprika_gruen", "paprika_rot", "tomate", "zitrone", "zwiebel", "avocado", "kohl", "salat", "rotkohl"]
const BLUMEN := ["flower_gazania", "flower_ursinia", "flower_empodium"]
const PARK := Vector2(185.0, 39.0) ## Mitte des Stadtparks, er belegt zwei Baufelder
const TEICH := [Vector2(-9.0, -14.0), 11.5, 7.5] ## Mitte zum Park, Halbachsen

var s: StadtViertel
var o: StadtZentrum
var rng := RandomNumberGenerator.new()
var _spaeter: Array[Callable] = []
var _park_fertig := false


func _init(viertel: StadtViertel) -> void:
	s = viertel
	o = viertel.o
	rng.seed = 404


func baue(b: Dictionary) -> void:
	match b.art:
		StadtViertel.TURM: _vorplatz(b)
		StadtViertel.PARK: _park(b)
		StadtViertel.MARKT: _markt(b)
		StadtViertel.STADTPARK: _stadtpark()


## Einzelstücke, die Lampen und Materialien des Platzes brauchen.
func stelle(platz: StadtPlatz) -> void:
	for f in _spaeter:
		f.call(platz)
	_spaeter.clear()


func _lage(x: float, y: float, z := G, deg := 0.0) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, deg_to_rad(deg)), StadtPlatz.v(x, y, z))


func _boden(x0: float, y0: float, x1: float, y1: float, z: float, art: String) -> void:
	_spaeter.append(func(p: StadtPlatz) -> void: p.klotz(x0, y0, z - 0.25, x1, y1, z, StadtPlatz.pflaster(art) if art in ["platz", "weg", "dunkel"] else StadtViertelMaterial.get_mat(art), false))


func _baum(x: float, y: float, art := -1, groesse := 0.0) -> void:
	o._fernbaum(art if art >= 0 else o._baumart(x), x, y, s.fake, groesse if groesse > 0.0 else rng.randf_range(0.65, 0.95))


## Bank mit einem oder zwei Gästen; deg = Blickrichtung (0 = nach -y).
func _bank(x: float, y: float, deg: float, belegt := 0.5) -> void:
	var l := _lage(x, y, G, deg)
	s._lege("bank", l)
	for k: float in [-0.42, 0.42]:
		if rng.randf() < belegt * 0.7:
			s.sitze.append([l * Vector3(k, 0, -0.10), l.basis.get_euler().y, "sitzen_handy" if rng.randf() < 0.35 else "sitzen"])


func _laterne(x: float, y: float) -> void:
	s._laterne(_lage(x, y))


## Hochbeet aus dunklem Granit mit Sträuchern und Blumen.
func beet(x0: float, y0: float, x1: float, y1: float) -> void:
	_boden(x0, y0, x1, y1, 0.40, "dunkel")
	_boden(x0 + 0.30, y0 + 0.30, x1 - 0.30, y1 - 0.30, 0.415, "erde")
	s._huelle(StadtPlatz.v((x0 + x1) / 2.0, (y0 + y1) / 2.0, 0.15), Vector3(x1 - x0, 0.52, y1 - y0))
	bepflanze(x0 + 0.55, y0 + 0.55, x1 - 0.55, y1 - 0.55, 0.40)


func bepflanze(x0: float, y0: float, x1: float, y1: float, z: float) -> void:
	var x := x0
	while x <= x1:
		var y := y0
		while y <= y1:
			s._busch(["buchskugel", "lorbeer", "hartriegel", "buchskugel", "agave_blau"][rng.randi() % 5], x + rng.randf_range(-0.12, 0.12), y + rng.randf_range(-0.12, 0.12), z, rng.randf_range(0.34, 0.55))
			for i in 2:
				_blume(clampf(x + rng.randf_range(0.3, 0.6), x0 + 0.1, x1 - 0.1), clampf(y + rng.randf_range(-0.45, 0.45), y0 + 0.1, y1 - 0.1), z)
			y += 0.95
		x += 1.0


func _blume(x: float, y: float, z: float) -> void:
	s._lege("blume|" + BLUMEN[rng.randi() % 3], Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * rng.randf_range(0.9, 1.3)), StadtPlatz.v(x, y, z)))


func _gruppe(x: float, y: float) -> void:
	var w := rng.randf() * TAU
	s.sitze.append([StadtPlatz.v(x, y, G), w, "reden"])
	s.sitze.append([StadtPlatz.v(x, y, G) + Vector3(sin(w), 0, cos(w)) * 1.05, w + PI, "zuhoeren"])


## Fußgängerzone hinter der Plaza: Baumreihe mit Bänken, Laternen und Pflanzkübeln auf dem Granitboden des Platzes.
func gasse(x0: float, y: float) -> void:
	var r := signf(x0)
	for i in 5:
		var x := x0 + r * (-14.0 + i * 9.5)
		_boden(x - 0.95, y - 0.95, x + 0.95, y + 0.95, StadtPlatz.G + 0.015, "corten")
		_boden(x - 0.88, y - 0.88, x + 0.88, y + 0.88, StadtPlatz.G + 0.020, "kies")
		_baum(x, y, i % 2, rng.randf_range(0.62, 0.74))
		if i == 4:
			break
		for s2: float in [-1.0, 1.0]: # Bänke Rücken an Rücken
			var l := _lage(x + r * 4.75, y + s2 * 0.42, StadtPlatz.G, 0.0 if s2 < 0.0 else 180.0)
			s._lege("bank", l)
			if rng.randf() < 0.7:
				s.sitze.append([l * Vector3(rng.randf_range(-0.4, 0.4), 0, -0.10), l.basis.get_euler().y, "sitzen_handy" if rng.randf() < 0.4 else "sitzen"])
		for k: float in [2.6, 6.9]:
			s._lege("kl_kuebel", _lage(x + r * k, y, StadtPlatz.G))
			s._busch(["buchskugel", "lorbeer"][i % 2], x + r * k, y, StadtPlatz.G + 0.45, 0.45)
		if i % 2 == 0:
			s._laterne(_lage(x + r * 4.75, y - 3.4, StadtPlatz.G))
			s._lege("eimer", _lage(x + r * 6.6, y - 3.4, StadtPlatz.G))
	_gruppe(x0 + r * 2.0, y + 3.0)


## Ein Weg für Fußgänger, Punkte zur Mitte c.
func _pfad(c: Vector2, punkte: PackedVector2Array, zu: bool) -> void:
	var k := Curve3D.new()
	k.bake_interval = 0.25
	for i in punkte.size() + int(zu):
		var p := punkte[i % punkte.size()] + c
		k.add_point(StadtPlatz.v(p.x, p.y, G + 0.02))
	s.pfade.append([c, k, zu])


# --- Vorplätze der Hochhäuser ---------------------------------------------------------------------------
func _vorplatz(b: Dictionary) -> void:
	var c: Vector2 = b.c
	var t: Array = o.FAR_TOWERS.filter(func(q: Array) -> bool: return Vector2(q[1], q[2]).distance_to(c) < 12.0)[0]
	var halb: float = {"deco": 19.0, "glas": 19.5, "kontor": 15.5, "wohnturm": 13.6}[t[0]]
	var tief: float = {"deco": 38.0, "glas": 38.0, "kontor": 22.0, "wohnturm": 15.0}[t[0]]
	var vorn := -1.0 if t[3] == 0.0 else 1.0 # Seite des Eingangs
	var hinten := c.y + vorn * 18.0 - vorn * tief
	s._huelle(StadtPlatz.v(c.x, (c.y + vorn * 18.0 + hinten) / 2.0, 20.0), Vector3(halb * 2.0 - 1.0, 40.0, tief - 1.0))
	var h: float = b.hb - 3.0
	_boden(c.x - h, c.y - 22.0, c.x + h, c.y + 22.0, G + 0.012, "platz")
	for r: float in [-1.0, 1.0]:
		var x0 := c.x + r * (halb + 3.2)
		var x1 := c.x + r * (h - 1.0)
		var mitte := (x0 + x1) / 2.0
		beet(minf(x0, x1) + 1.0, c.y - 19.5, maxf(x0, x1) - 1.0, c.y - 16.5)
		beet(minf(x0, x1) + 1.0, c.y + 16.5, maxf(x0, x1) - 1.0, c.y + 19.5)
		if absf(x1 - x0) > 13.0: # breite Seite: Brunnen oder Pergola zwischen Baumreihen
			s._lege("brunnen" if r * vorn > 0.0 else "pergola", _lage(mitte, c.y, G + 0.01, 0.0 if r * vorn > 0.0 else 90.0))
			if r * vorn < 0.0:
				s.sitze.append([_lage(mitte, c.y, G, 90.0) * Vector3(1.0, 0.0, -0.95), PI / 2.0, "sitzen"])
		else:
			s._lege("kiosk", _lage(mitte, c.y + vorn * 6.0, G + 0.01, 0.0 if vorn < 0.0 else 180.0))
		for y: float in [-12.0, -6.5, 6.5, 12.0]:
			for x: float in [x0 + r * 1.2, x1 - r * 1.0]:
				_scheibe(x, c.y + y)
				_baum(x, c.y + y, o._baumart(c.x), rng.randf_range(0.58, 0.72))
			_bank(mitte, c.y + y + signf(y) * 2.0, 0.0 if y > 0.0 else 180.0)
		_laterne(mitte - 3.2, c.y - 9.5)
		_laterne(mitte + 3.2, c.y + 9.5)
		s._lege("eimer", _lage(mitte + 2.0, c.y + 14.4))
		_gruppe(mitte + rng.randf_range(-2, 2), c.y + vorn * 14.6)
	for x: float in [-12.0, -7.0, 7.0, 12.0]: # Reihe vor dem Eingang
		s._lege("kl_kuebel", _lage(c.x + x, c.y + vorn * 20.2, G + 0.01))
		s._busch("buchskugel", c.x + x, c.y + vorn * 20.2, G + 0.46, 0.45)
	if tief < 30.0: # hinter dem schmalen Turm bleibt Platz für einen Garten
		var y0 := minf(hinten - vorn * 3.0, c.y - vorn * 21.0)
		var y1 := maxf(hinten - vorn * 3.0, c.y - vorn * 21.0)
		beet(c.x - halb + 2.0, y0 + 1.0, c.x - 2.5, y0 + 4.0)
		beet(c.x + 2.5, y0 + 1.0, c.x + halb - 2.0, y0 + 4.0)
		for x: float in [-9.0, -3.0, 3.0, 9.0]:
			_scheibe(c.x + x, y1 - 3.5)
			_baum(c.x + x, y1 - 3.5, o._baumart(c.x), 0.62)
			_bank(c.x + x + 3.0 if x < 5.0 else c.x + x - 9.0, y1 - 1.6, 0.0)


func _scheibe(x: float, y: float) -> void:
	_boden(x - 0.95, y - 0.95, x + 0.95, y + 0.95, G + 0.035, "corten")
	_boden(x - 0.88, y - 0.88, x + 0.88, y + 0.88, G + 0.040, "kies")


# --- Kleine Parks ---------------------------------------------------------------------------------------
func _park(b: Dictionary) -> void:
	var c: Vector2 = b.c
	var h: float = b.hb - 3.0
	var rund := 7.5
	var weg := func(x: float, y: float) -> float: # Abstand zu Wegkreuz und Rondell
		var p := Vector2(x, y) - c
		var schraeg := absf(p.x * 22.0 - p.y * h) / Vector2(h, 22.0).length()
		var gegen := absf(p.x * 22.0 + p.y * h) / Vector2(h, 22.0).length()
		return minf(minf(schraeg, gegen) - 1.5, absf(p.length() - 0.0) - rund)
	_wiese(Rect2(c.x - h, -c.y - 22.0, h * 2.0, 44.0), weg, func(_x: float, _z: float) -> float: return G + 0.025, c.length() < 460.0)
	var mitte: String = ["brunnen", "kiosk", "brunnen", "pergola"][posmod(roundi(c.x / 80.0 + c.y / 60.0), 4)]
	s._lege(mitte, _lage(c.x, c.y, G + 0.02))
	for i in 6:
		var w := TAU * (i + 0.5) / 6.0
		if absf(sin(w)) < 0.9 or true:
			var p := c + Vector2(cos(w), sin(w)) * (rund - 0.9)
			if float(weg.call(p.x * 1.0, p.y)) < 0.0 and absf(absf(fposmod(w, PI) - PI / 2.0) - deg_to_rad(57.0)) > 0.22:
				_bank(p.x, p.y, rad_to_deg(w) - 90.0, 0.8)
	var stehen: Array[Vector2] = []
	for i in 70:
		var p := c + Vector2(rng.randf_range(-h + 2.0, h - 2.0), rng.randf_range(-20.0, 20.0))
		if float(weg.call(p.x, p.y)) < 1.4 or stehen.any(func(q: Vector2) -> bool: return q.distance_to(p) < 6.2):
			continue
		stehen.append(p)
		_baum(p.x, p.y, [0, 1, 2, 2, o._baumart(c.x)][rng.randi() % 5], rng.randf_range(0.7, 1.05))
		if stehen.size() > 17:
			break
	for q: Vector2 in [Vector2(0, 14.5), Vector2(0, -14.5), Vector2(20, 0), Vector2(-20, 0)]: # Blumeninseln
		var p := c + q
		for i in 26:
			var w := i * 2.39996
			var r := 0.42 * sqrt(i)
			if i < 9:
				s._busch(["lorbeer", "buchskugel", "hartriegel"][i % 3], p.x + cos(w) * r, p.y + sin(w) * r * 0.8, G, rng.randf_range(0.35, 0.6))
			else:
				_blume(p.x + cos(w) * r, p.y + sin(w) * r * 0.8, G + 0.02)
	for q: Vector2 in [Vector2(-0.62, -0.62), Vector2(0.62, 0.62), Vector2(-0.62, 0.62), Vector2(0.62, -0.62), Vector2(0.27, 0.0), Vector2(-0.27, 0.0)]:
		var p := c + Vector2(q.x * h, q.y * 22.0 + (2.1 if q.y != 0.0 else 0.0))
		_laterne(p.x, p.y)
	_gruppe(c.x + 4.0, c.y - 4.5)


## Rasen mit Kieswegen; weg(x, y) < 0 ist Weg. Halme nur nahe der Plaza, sonst trägt die Textur.
func _wiese(feld: Rect2, weg: Callable, hoehe: Callable, halme: bool) -> void:
	var misch := func(x: float, z: float) -> float: return 1.0 - smoothstep(-0.18, 0.22, float(weg.call(x, -z)) + 0.12 * StadtKueste.rausch(x, z, 1.2))
	_spaeter.append(func(_p: StadtPlatz) -> void:
		o.add_child(StadtGelaende.boden(feld, 0.5, hoehe, ["wiese", "kies"], [1.8, 1.5], [Vector3(0.24, 0.40, 0.17), Vector3(0.80, 0.72, 0.60)], misch))
		if halme and not "gruen" in StadtPlatz.ohne:
			o.add_child(StadtWiese.neu(feld, hoehe, func(x: float, z: float) -> float: return (1.0 - float(misch.call(x, z)) * 1.4) * (0.80 + StadtKueste.rausch(x, z, 3.0) * 0.4), "rasen")))


# --- Marktplatz -----------------------------------------------------------------------------------------
func _markt(b: Dictionary) -> void:
	var c: Vector2 = b.c
	var h: float = b.hb - 3.0
	_boden(c.x - h, c.y - 22.0, c.x + h, c.y + 22.0, G + 0.012, "platz")
	s._lege("brunnen", _lage(c.x, c.y, G + 0.01))
	for i in 6:
		var w := TAU * i / 6.0 + 0.52
		_bank(c.x + cos(w) * 4.3, c.y + sin(w) * 4.3, rad_to_deg(w) + 90.0, 0.8)
	var stand := 0
	for y: float in [-15.5, -8.6, 8.6, 15.5]: # vier Reihen, je zwei schauen auf eine Gasse
		for x: float in [-19.5, -13.5, -7.5, 7.5, 13.5, 19.5]:
			_stand(c.x + x + rng.randf_range(-0.2, 0.2), c.y + y, 180.0 if y in [-15.5, 8.6] else 0.0, stand)
			stand += 1
	for x: float in [-23.5, 23.5]:
		for y: float in [-19.0, 0.0, 19.0]:
			_scheibe(c.x + x, c.y + y)
			_baum(c.x + x, c.y + y, 0, 0.7)
		_laterne(c.x + x, c.y - 9.0)
		_laterne(c.x + x, c.y + 9.0)
		s._lege("eimer", _lage(c.x + x, c.y + 5.0))
	s._lege("kiosk", _lage(c.x + 15.0, c.y, G + 0.01, 90.0))
	for i in 3: # Kaffeewagen mit Tischen
		var p := Vector2(c.x - 12.0 - i * 2.6, c.y + (0.9 if i % 2 else -0.9))
		s._lege("bistrotisch", _lage(p.x, p.y, G + 0.01))
		for k: float in [-1.0, 1.0]:
			var l := _lage(p.x + k * 0.62, p.y, G + 0.01, -90.0 * -k)
			s._lege("schalenstuhl_sitz_koralle", l)
			s.sitze.append([l.origin, l.basis.get_euler().y, "sitzen"])
		s._lege("sonnenschirm|%d" % (i + 1), _lage(p.x + 0.1, p.y + 0.95, G + 0.45))
	_spaeter.append(func(_p: StadtPlatz) -> void: o.put("CoffeeCart_01", c.x - 9.0, c.y, G + 0.01, 90))
	for q: Array in [[-21.2, -12.0], [-21.2, 12.0], [-21.5, 5.2]]: # Rundwege zwischen den Ständen
		var a := Vector2(q[0], minf(q[1] - 0.6, q[1] + 0.6))
		var kurz := absf(q[1]) == 12.0
		_pfad(c, PackedVector2Array([a, Vector2(-a.x, a.y), Vector2(-a.x, a.y + 1.2), Vector2(a.x, a.y + 1.2)] if kurz else [Vector2(-22, -5.4), Vector2(22, -5.4), Vector2(22, 5.4), Vector2(-22, 5.4)]), true)
	_lichterketten(c)


## Ein Marktstand mit gefüllten Kisten. deg 0: Front nach -y.
func _stand(x: float, y: float, deg: float, nr: int) -> void:
	var l := _lage(x, y, G + 0.01, deg)
	s._lege("marktdach|%d" % (nr % 5), l)
	var lebensmittel := nr % 6 == 4
	var neig := Basis(Vector3.RIGHT, atan2(0.24, 1.15))
	for i in 4:
		for j in 2:
			var p := Vector3(-1.17 + i * 0.78, 0.0, 0.44 + (0.29 if j == 0 else -0.29)) # Modell: +z ist vorn
			p.y = 0.80 + (0.44 - p.z) * 0.209
			var k := l * Transform3D(neig, p)
			if lebensmittel:
				for n in 4:
					var brot: bool = i < 2
					var teil: String = ["brot_laib", "brot_kasten", "brot_stange", "brot_laib"][(i + j) % 4] if brot else "kaese_%d" % ((i + j + n) % 5)
					s._lege(teil, k * Transform3D(Basis(Vector3.UP, rng.randf_range(-0.15, 0.15)), Vector3((n % 2 - 0.5) * 0.34, 0.02, (n / 2 - 0.5) * 0.24)))
				continue
			s._lege("kiste_kiste_gruen_60" if (i + nr) % 2 else "kiste_kiste_schwarz_60", k * Transform3D(Basis.IDENTITY, Vector3(0, 0.02, 0)))
			var obst: String = OBST[(nr * 7 + i * 2 + j * 5) % OBST.size()]
			var gross := obst in ["kohl", "salat", "rotkohl", "banane"]
			var nx := 3 if gross else 6
			var nz := 2 if gross else 4
			for lagen in 1 if gross else 2:
				for a in nx:
					for d in nz:
						if lagen == 1 and (a in [0, nx - 1] or rng.randf() < 0.3):
							continue
						var t := Transform3D(Basis.from_euler(Vector3(rng.randf_range(-0.5, 0.5), rng.randf() * TAU, rng.randf_range(-0.5, 0.5)) * (Vector3(0.2, 1, 0.2) if gross else Vector3.ONE)),
							Vector3(((a + 0.5) / nx - 0.5) * 0.52 + rng.randf_range(-0.008, 0.008), (0.10 if gross else 0.115) + lagen * 0.055, ((d + 0.5) / nz - 0.5) * 0.33 + rng.randf_range(-0.008, 0.008)))
						s._lege("obst_" + obst, k * t)
	s.sitze.append([l * Vector3(rng.randf_range(-0.7, 0.7), 0, -0.85), l.basis.get_euler().y, "reden" if nr % 2 else "stehen"]) # Verkäufer
	if nr % 3 != 1:
		s.sitze.append([l * Vector3(rng.randf_range(-1.0, 1.0), 0, 1.65), l.basis.get_euler().y + PI, ["zuhoeren", "stehen", "handy"][nr % 3]])
	for i in 2: # leere Kisten und Paletten hinter dem Stand
		s._lege("kiste_kiste_gruen_60", l * Transform3D(Basis(Vector3.UP, PI / 2.0 + rng.randf_range(-0.1, 0.1)), Vector3(-1.2, 0.02 + i * 0.19, -0.75)))
	s._lege("euro_palette" if nr % 4 == 0 else "aufsteller_sp_ernte", l * Transform3D(Basis(Vector3.UP, 0.3), Vector3(1.9, 0, -1.5 if nr % 4 == 0 else 1.3)))


func _lichterketten(c: Vector2) -> void:
	_spaeter.append(func(p: StadtPlatz) -> void:
		var kugel := SphereMesh.new()
		kugel.radius = 0.035
		kugel.height = 0.07
		kugel.radial_segments = 8
		kugel.rings = 5
		var birnen: Array[Transform3D] = []
		for y: float in [-12.0, 12.0]:
			for i in 5:
				var a := Vector2(-22.0 + i * 11.0, y)
				var mast := CylinderMesh.new()
				mast.top_radius = 0.035
				mast.bottom_radius = 0.05
				mast.height = 4.6
				p._koerper(mast, StadtPlatz.v(c.x + a.x, c.y + a.y, G + 2.3), StadtMaterials.get_mat("lack_anthrazit"), 220.0)
				s._huelle(StadtPlatz.v(c.x + a.x, c.y + a.y, 2.0), Vector3(0.12, 4.0, 0.12))
				if i == 4:
					continue
				var vorher := Vector3.ZERO
				for k in 17:
					var t := k / 16.0
					var q := StadtPlatz.v(c.x + a.x + t * 11.0, c.y + a.y, 4.5 - 0.75 * 4.0 * t * (1.0 - t))
					if k:
						var seil := CylinderMesh.new()
						seil.top_radius = 0.008
						seil.bottom_radius = 0.008
						seil.height = vorher.distance_to(q)
						seil.radial_segments = 5
						var g := p._koerper(seil, (vorher + q) / 2.0, StadtMaterials.get_mat("lack_schwarz"), 60.0)
						g.quaternion = Quaternion(Vector3.UP, (q - vorher).normalized())
						birnen.append(Transform3D(Basis.IDENTITY, q - Vector3.UP * 0.06))
					vorher = q
				var l := OmniLight3D.new()
				l.position = StadtPlatz.v(c.x + a.x + 5.5, c.y + a.y, 3.5)
				l.light_color = Color(1.0, 0.73, 0.42)
				l.omni_range = 11.0
				l.distance_fade_enabled = true
				l.distance_fade_begin = 110.0
				o.add_child(l)
				p.zeit.lampe(l, 2.4)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = kugel
		mm.instance_count = birnen.size()
		for i in birnen.size():
			mm.set_instance_transform(i, birnen[i])
		var n := MultiMeshInstance3D.new()
		n.multimesh = mm
		n.material_override = p._leuchte(Color(1.0, 0.72, 0.38), 0.0, 9.0)
		n.visibility_range_end = 260.0
		o.add_child(n))


# --- Stadtpark ------------------------------------------------------------------------------------------
## 74 x 110 m an der Allee: Teich mit Findlingen, geschwungene Kieswege, Blumenrondell, Pergola, Kiosk, Picknickwiese.
func _stadtpark() -> void:
	if _park_fertig:
		return
	_park_fertig = true
	var c := PARK
	var wege: Array[Curve2D] = []
	for z: Array in [[[-34, -52], [-20, -30], [-26, -8], [-12, 8], [-22, 30], [-33, 52]], [[33, -52], [22, -34], [12, -26], [16, -6], [4, 6], [14, 26], [32, 52]], [[-34, 8], [-12, 8], [4, 6], [20, 12], [34, 6]], [[-22, 30], [-6, 27], [14, 26], [34, 30]], [[0, -52], [3, -36], [12, -26]]]:
		var k := Curve2D.new()
		k.bake_interval = 0.5
		for i in z.size():
			var vor := Vector2(z[maxi(i - 1, 0)][0], z[maxi(i - 1, 0)][1])
			var nach := Vector2(z[mini(i + 1, z.size() - 1)][0], z[mini(i + 1, z.size() - 1)][1])
			var t := (nach - vor) * 0.19
			k.add_point(Vector2(z[i][0], z[i][1]), -t, t)
		wege.append(k)
	for k in wege:
		var alle := k.get_baked_points()
		var punkte := PackedVector2Array()
		var brunnen := Vector2(4, 6)
		var innen := false
		for q in alle: # um den Brunnen herum statt mitten hindurch
			if q.distance_to(brunnen) < 3.9:
				innen = true
				continue
			if innen and not punkte.is_empty():
				var von := (punkte[-1] - brunnen).angle()
				var dreh := angle_difference(von, (q - brunnen).angle())
				for i in range(1, 12):
					punkte.append(brunnen + Vector2.from_angle(von + dreh * i / 12.0) * 3.9)
			innen = false
			punkte.append(q)
		_pfad(c, punkte, false)
	var weg := func(x: float, y: float) -> float:
		var p := Vector2(x, y) - c
		var d := (p - Vector2(4, 6)).length() - 6.2 # Rondell
		for k in wege:
			d = minf(d, k.get_closest_point(p).distance_to(p) - 1.55)
		return d
	var teich := func(x: float, y: float) -> float: # 1 am Ufer, kleiner = Wasser
		var p := Vector2(x, y) - c - (TEICH[0] as Vector2)
		return Vector2(p.x / TEICH[1], p.y / TEICH[2]).length() + 0.10 * sin(atan2(p.y, p.x) * 3.0 + 0.6) + 0.05 * sin(atan2(p.y, p.x) * 5.0)
	# Die Kurven sind teuer: Abstände einmal im Raster rechnen
	var nx := 149
	var ny := 221
	var raster := PackedFloat32Array()
	raster.resize(nx * ny)
	for j in ny:
		for i in nx:
			raster[j * nx + i] = weg.call(c.x - 37.0 + i * 0.5, c.y - 55.0 + j * 0.5)
	var schnell := func(x: float, y: float) -> float:
		var u := clampf((x - c.x + 37.0) * 2.0, 0.0, nx - 1.001)
		var w := clampf((y - c.y + 55.0) * 2.0, 0.0, ny - 1.001)
		var i := int(u)
		var j := int(w)
		return lerpf(lerpf(raster[j * nx + i], raster[j * nx + i + 1], u - i), lerpf(raster[(j + 1) * nx + i], raster[(j + 1) * nx + i + 1], u - i), w - j)
	var hoehe := func(x: float, z: float) -> float:
		var e: float = teich.call(x, -z)
		return G + 0.03 - 0.75 * smoothstep(1.08, 0.72, e)
	s._lege("weg_park", Transform3D(Basis.IDENTITY, StadtPlatz.v(c.x, c.y, 0)), Color(0.125 * 2.0, 0, 0))
	s._huelle(StadtPlatz.v(c.x, c.y, G - 0.25), Vector3(74.0, 0.5, 110.0))
	_wiese(Rect2(c.x - 34.0, -c.y - 52.0, 68.0, 104.0), schnell, hoehe, true)
	var tm := c + (TEICH[0] as Vector2)
	_spaeter.append(func(_p: StadtPlatz) -> void:
		var w := MeshInstance3D.new()
		var pm := PlaneMesh.new()
		pm.size = Vector2(27, 19)
		w.mesh = pm
		var m := StadtMaterials.water(0.0).duplicate() as ShaderMaterial
		m.set_shader_parameter("cover", 0.93)
		m.set_shader_parameter("tint", Color(0.016, 0.045, 0.034))
		m.set_shader_parameter("repeat", Vector2(9.0, 6.0))
		w.material_override = m
		w.position = StadtPlatz.v(tm.x, tm.y, G - 0.07)
		w.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		o.add_child(w))
	for i in 7: # Wasser nicht betretbar
		var x := -9.0 + i * 3.0
		s._huelle(StadtPlatz.v(tm.x + x, tm.y, 0.3), Vector3(3.0, 1.0, 13.4 * sqrt(maxf(1.0 - pow(x / 11.0, 2.0), 0.1))))
	for i in 34: # Findlinge und Schilf am Ufer
		var w := TAU * i / 34.0 + rng.randf_range(-0.06, 0.06)
		var r := 1.0
		while float(teich.call(tm.x + cos(w) * r, tm.y + sin(w) * r)) < 1.0 and r < 20.0:
			r += 0.1
		var p := tm + Vector2(cos(w), sin(w)) * r
		if i % 3 == 0:
			s._busch("fels_findling_" + ["a", "b", "c"][i / 3 % 3], p.x, p.y, G - 0.25, rng.randf_range(0.45, 0.95))
		else:
			for k in 3:
				s._busch("strandhafer_" + ["a", "b", "c"][k], p.x + rng.randf_range(-0.6, 0.6), p.y + rng.randf_range(-0.6, 0.6), G - 0.10, rng.randf_range(0.8, 1.3))
	# Rondell mit Brunnen und Bänken
	var mitte := c + Vector2(4, 6)
	s._lege("brunnen", _lage(mitte.x, mitte.y, G + 0.02))
	for i in 5:
		var w := TAU * i / 5.0 + 0.95
		_bank(mitte.x + cos(w) * 5.4, mitte.y + sin(w) * 5.4, rad_to_deg(w) - 90.0, 0.9)
	s._lege("pergola", _lage(c.x - 27.0, c.y + 14.5, G + 0.03, 90.0))
	s._lege("kiosk", _lage(c.x + 26.0, c.y + 19.0, G + 0.02, 0.0))
	for i in 4:
		var p := c + Vector2(19.0 + i * 3.0, 15.0 + (i % 2) * 1.3)
		s._lege("bistrotisch", _lage(p.x, p.y, G + 0.03))
		for k: float in [-1.0, 1.0]:
			var l := _lage(p.x + k * 0.62, p.y, G + 0.03, 90.0 * k)
			s._lege("schalenstuhl_sitz_senf", l)
			if rng.randf() < 0.7:
				s.sitze.append([l.origin, l.basis.get_euler().y, "sitzen"])
	_spaeter.append(func(_p: StadtPlatz) -> void:
		for q: Vector3 in [Vector3(-2, 38, 20), Vector3(5, 42, 80), Vector3(-9, 41, -30), Vector3(25, -14, 10), Vector3(27, -20, 95)]:
			o.put("wooden_picnic_table", c.x + q.x, c.y + q.y, G + 0.02, q.z))
	# Bänke und Laternen entlang der Wege
	for k in wege:
		var l := k.get_baked_length()
		var d := 7.0
		var n := 0
		while d < l - 5.0:
			var p := k.sample_baked(d)
			var r := (k.sample_baked(d + 0.5) - p).normalized()
			var quer := r.orthogonal() * (1.0 if n % 2 else -1.0)
			var e := c + p + quer * 2.05
			if float(teich.call(e.x, e.y)) > 1.15 and float(schnell.call(e.x, e.y)) > 0.35 and e.distance_to(mitte) > 7.5:
				if n % 2 == 0:
					_laterne(e.x, e.y)
				else:
					_bank(e.x, e.y, rad_to_deg(atan2(quer.x, quer.y)) + 0.0, 0.7)
					if float(schnell.call(e.x + r.x * 1.6, e.y + r.y * 1.6)) > 0.35:
						s._lege("eimer", _lage(e.x + r.x * 1.6, e.y + r.y * 1.6))
			d += 9.0
			n += 1
	# Bäume in Gruppen, Blumeninseln
	var stehen: Array[Vector2] = []
	for i in 260:
		var p := c + Vector2(rng.randf_range(-32.5, 32.5), rng.randf_range(-50.5, 50.5))
		if float(schnell.call(p.x, p.y)) < 1.6 or float(teich.call(p.x, p.y)) < 1.35 or p.distance_to(c + Vector2(1, 40)) < 9.0 or p.distance_to(c + Vector2(26, 17)) < 6.0 or p.distance_to(c + Vector2(-27, 14.5)) < 5.5:
			continue
		if StadtKueste.rausch(p.x, p.y, 0.7) < -0.12 or stehen.any(func(q: Vector2) -> bool: return q.distance_to(p) < 6.0):
			continue
		stehen.append(p)
		_baum(p.x, p.y, [2, 0, 1, 2, 5][rng.randi() % 5], rng.randf_range(0.72, 1.12))
		if stehen.size() > 46:
			break
	for q: Vector2 in [Vector2(-19, 0), Vector2(11, 14), Vector2(-14, 20), Vector2(24, -4), Vector2(-28, -34), Vector2(9, -42), Vector2(20, 38), Vector2(-26, 41)]:
		var p := c + q
		for i in 44:
			var w := i * 2.39996
			var r := 0.40 * sqrt(i)
			var e := p + Vector2(cos(w) * r * 1.3, sin(w) * r)
			if float(schnell.call(e.x, e.y)) < 0.3:
				continue
			if i < 10:
				s._busch(["lorbeer", "hartriegel", "buchskugel", "hasel"][i % 4], e.x, e.y, G, rng.randf_range(0.35, 0.65))
			else:
				_blume(e.x, e.y, G + 0.03)
	for q: Vector2 in [Vector2(-3, -34), Vector2(-20, 24), Vector2(10, 33)]:
		_gruppe(c.x + q.x, c.y + q.y)
