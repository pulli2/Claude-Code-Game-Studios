class_name StadtRand
extends RefCounted
## Stadtrand von Sunrock City: Um das dichte Zentrum liegen Häuser mit Gärten, weiter draußen einzelne Häuser zwischen Bäumen,
## dann Wiese und Wald bis zu Strand und Bergen. Maße in Stadtmetern (x zu den Bergen, y = -z). Lage der Orte:
## Karte und lage.md im Projektordner stadt/karte.

enum {DICHT, GARTEN, EINZELN, WIESE, FREI}

const MITTE := Vector2(330, 0)
const ENDE := [600.0, 850.0, 1200.0] ## Halbmesser: geschlossene Blöcke, Gärten, letzte Häuser
## Plätze für Bauten aus anderen Szenen [x0, y0, x1, y1, Bäume erlaubt]
const PLAETZE := {
	"hauptbahnhof": [930, -400, 1200, 360, false], "krankenhaus": [625, 159, 785, 279, false], "polizei": [465, -383, 545, -323, false],
	"feuerwehr": [225, 279, 305, 339, false], "wohnviertel": [490, 1270, 710, 1400, false], "bank": [225, -21, 305, 39, false], "supermarkt": [545, -203, 625, -143, false], "tankstelle": [625, -83, 705, -23, false], "ladepark": [705, -83, 785, -23, false], "schulviertel": [480, -680, 690, -510, false],
	"altbaustrasse": [445, 429, 565, 549, false], "militaer": [230, 1510, 590, 2030, false], "flughafen_berg": [1600, -1360, 2190, 2160, false],
	"flughafen_strand": [-420, -3180, 150, -1310, false], "strassennetz": [100, -3200, 2800, -1540, true],
}
## Farbfassungen wie im Wohnviertel: [Vorlage, Ersatzmaterialien, Wand, Dach, Holz] mit linearen Mitteltönen für das Fernmodell
const FASSUNG := [
	["klinker", {"ziegel_dunkel_a": "putz_weiss"}, Color(0.66, 0.63, 0.57), Color(0.158, 0.054, 0.023), Color(0.62, 0.27, 0.08)],
	["klinker", {"ziegel_dunkel_a": "putz_ocker", "kiefer": "lack_weiss"}, Color(0.55, 0.30, 0.075), Color(0.158, 0.054, 0.023), Color(0.71, 0.68, 0.59)],
	["klinker", {"ziegel_dunkel_a": "putz_rosa", "kiefer": "lack_creme"}, Color(0.53, 0.26, 0.21), Color(0.158, 0.054, 0.023), Color(0.60, 0.49, 0.30)],
	["klinker", {"ziegel_dunkel_a": "putz_weiss", "ziegel_ton": "schiefer_grau", "kiefer": "lack_anthrazit"}, Color(0.66, 0.63, 0.57), Color(0.087, 0.089, 0.087), Color(0.006, 0.006, 0.007)],
	["klinker", {"ziegel_dunkel_a": "ziegel_gelb_a"}, Color(0.38, 0.24, 0.13), Color(0.158, 0.054, 0.023), Color(0.62, 0.27, 0.08)],
	["klinker", {"ziegel_dunkel_a": "putz_blau", "kiefer": "lack_weiss"}, Color(0.13, 0.23, 0.33), Color(0.158, 0.054, 0.023), Color(0.71, 0.68, 0.59)],
	["flachdach", {}, Color(0.68, 0.66, 0.60), Color(0.1, 0.1, 0.1), Color(0.35, 0.13, 0.04)],
	["flachdach", {"putz_neu_weiss": "putz_rosa", "kiefer": "lack_creme", "laerche": "lack_creme", "laerche_hell": "lack_creme", "laerche_dunkel": "lack_creme"}, Color(0.53, 0.26, 0.21), Color(0.1, 0.1, 0.1), Color(0.60, 0.49, 0.30)],
	["flachdach", {"putz_neu_weiss": "putz_ocker"}, Color(0.55, 0.30, 0.075), Color(0.1, 0.1, 0.1), Color(0.35, 0.13, 0.04)],
	["flachdach", {"putz_neu_weiss": "putz_grau", "kiefer": "lack_weiss", "laerche": "lack_weiss", "laerche_hell": "lack_weiss", "laerche_dunkel": "lack_weiss"}, Color(0.17, 0.175, 0.18), Color(0.1, 0.1, 0.1), Color(0.71, 0.68, 0.59)],
]
const MASS := {"klinker": Vector2(10.4, 9.2), "flachdach": Vector2(14.0, 10.0)}
const BODEN := 0.24 ## Fußboden über dem Rasen der Gärten
const STRASSE := -0.15

static var bahn: GDScript = load("res://src/bahntrasse.gd") if ResourceLoader.exists("res://src/bahntrasse.gd") else null ## Gleise der Bahnlinien aus prototypes/stadt-bahnhof
static var _stoff: ShaderMaterial
static var _belag: ShaderMaterial

var o: StadtZentrum
var rng := RandomNumberGenerator.new()
var felder := {} # Vector2i Ecke -> [Mitte, Art]
var _haeuser := {} # "Vorlage|Sektor" -> [[Lage, Fassung]]
var _teile := {} # "Name|Sektor" -> [Lage]
var _vorlage: Node3D
var _bebaut := {} # Felder mit einzelnen Häusern


## Was auf dem Baufeld mit der Mitte c steht.
static func art(c: Vector2) -> int:
	if bahn and bahn.feld(c):
		return FREI
	for n: String in PLAETZE:
		var p: Array = PLAETZE[n]
		if c.x > p[0] and c.x < p[2] and c.y > p[1] and c.y < p[3]:
			return FREI
	if StadtKueste.huegel(c.x - 36, c.y) > 0.5 or StadtKueste.huegel(c.x + 36, c.y) > 0.5:
		return WIESE
	var r := c.distance_to(MITTE) + 75.0 * StadtKueste.rausch(c.x, c.y, 0.07)
	return DICHT if r < ENDE[0] else GARTEN if r < ENDE[1] else EINZELN if r < ENDE[2] else WIESE


## Mitte des Baufeldes, in dem der Punkt liegt.
static func feld(x: float, y: float) -> Vector2:
	var j := roundf((y - 9.0) / 60.0) if y > -22.0 else roundf((y + 53.0) / 60.0)
	return Vector2(105.0 + 80.0 * roundf((x - 105.0) / 80.0), (9.0 if y > -22.0 else -53.0) + j * 60.0)


## Freie Wiese rund um den Punkt, halb = halbe Kantenlänge der Fläche. Straßen, Gärten, Häuser und Bauplätze bleiben ausgespart.
func wiese(x: float, y: float, halb: float) -> bool:
	if x < -128.0 or x > 2170.0 or not frei(x, y) or StadtKueste.huegel(x, y) > 0.3:
		return false
	for d: Vector2 in [Vector2.ZERO, Vector2(-halb, -halb), Vector2(halb, -halb), Vector2(-halb, halb), Vector2(halb, halb)]:
		var c := feld(x + d.x, y + d.y)
		var typ := art(c)
		if typ == DICHT or typ == GARTEN:
			return false
	for r: Rect2 in _bebaut.get(Vector2i(feld(x, y)), []): # Haus mit Garten und Zufahrt
		if r.grow(halb).has_point(Vector2(x, y)):
			return false
	for i in range(-1, 2): # Straßen liegen an den Rändern der Felder
		var c := feld(x, y + i * 60.0)
		for s: float in [-1.0, 1.0]:
			if absf(y - c.y - s * 30.0) < halb + 6.4 and absf(x - c.x) < 46.0 and _kanten.has("laengs|%d,%d" % [roundi(c.x), roundi(c.y + s * 30.0)]):
				return false
			if absf(x - c.x - s * 40.0) < halb + 5.4 and absf(y - c.y) < 34.0 and _kanten.has("quer|%d,%d" % [roundi(c.x + s * 40.0), roundi(c.y)]):
				return false
	return true


## Steht hier ein Bauplatz oder eine Straße, auf der keine Bäume wachsen dürfen?
static func frei(x: float, y: float) -> bool:
	if bahn and bahn.abstand(x, -y) < 9.0:
		return false
	for n: String in PLAETZE:
		var p: Array = PLAETZE[n]
		if not p[4] and x > p[0] - 8.0 and x < p[2] + 8.0 and y > p[1] - 8.0 and y < p[3] + 8.0:
			return false
	return true


func _init(ort: StadtZentrum) -> void:
	o = ort
	rng.seed = 77
	_vorlage = (load("res://assets/haus/wohnhaus.glb") as PackedScene).instantiate() as Node3D
	o._dress(_vorlage, false)
	o.tree_exiting.connect(_vorlage.free)


func merke(c: Vector2, typ: int) -> void:
	felder[Vector2i(c)] = [c, typ]


## Baut alle gemerkten Felder. fake: Sammler des Zentrums für Fernbäume.
func baue(fake: Dictionary) -> void:
	var einzeln: Array[Vector2] = []
	for k: Vector2i in felder:
		var c: Vector2 = felder[k][0]
		match felder[k][1]:
			GARTEN:
				_garten(c, fake)
				strassen(c)
			EINZELN:
				# nach außen hin immer seltener
				if rng.randf() < 0.80 * smoothstep(ENDE[2] + 40.0, ENDE[1] - 60.0, c.distance_to(MITTE)):
					_einzeln(c, fake)
					einzeln.append(c)
	_zufahrten(einzeln)
	_stelle_teile()
	_stelle_haeuser()


func _teil(name: String, lage: Transform3D) -> void:
	var k := "%s|%d,%d" % [name, floori(lage.origin.x / 400.0), floori(lage.origin.z / 400.0)]
	if not _teile.has(k):
		_teile[k] = []
	_teile[k].append(lage)


## Haus mit der Front zur Straße; vorn = 1: Straße bei kleinerem y, -1: bei größerem. x, y linke vordere Ecke in Stadtmetern.
func _haus(nr: int, x: float, y: float, vorn: float) -> void:
	var f: Array = FASSUNG[nr]
	var w: float = MASS[f[0]].x
	var lage := Transform3D(Basis.IDENTITY, StadtKueste.v(x, y, BODEN)) if vorn > 0 else Transform3D(Basis(Vector3.UP, PI), StadtKueste.v(x + w, y, BODEN))
	if rng.randf() < 0.5:
		lage = lage * Transform3D(Basis.IDENTITY, Vector3(w, 0, 0)) * Transform3D(Basis.from_scale(Vector3(-1, 1, 1)))
	var k := "%s|%d,%d" % [f[0], floori(x / 400.0), floori(y / 400.0)]
	if not _haeuser.has(k):
		_haeuser[k] = []
	_haeuser[k].append([lage, nr])
	var s := BoxShape3D.new()
	s.size = Vector3(w, 6.0, MASS[f[0]].y)
	o._static(s, StadtKueste.v(x + w / 2.0, y + vorn * s.size.z / 2.0, 3.0))


## Grundstücke zu beiden Seiten des Feldes: Vorgarten mit Mauer und Einfahrt, Haus, Garten mit Bäumen.
func _garten(c: Vector2, fake: Dictionary) -> void:
	_teil("gehweg", Transform3D(Basis.IDENTITY, StadtKueste.v(c.x, c.y, 0)))
	_teil("rasen", Transform3D(Basis.IDENTITY, StadtKueste.v(c.x, c.y, 0)))
	for vorn: float in [1.0, -1.0]:
		var x := c.x - 34.0
		for i in 3:
			var breit := 22.6
			var y := c.y - vorn * 15.6
			var leer := rng.randf() < 0.10
			var zufahrt := x + (3.2 if rng.randf() < 0.5 else breit - 3.2)
			if not leer:
				var nr := rng.randi() % FASSUNG.size()
				var w: float = MASS[FASSUNG[nr][0]].x
				_haus(nr, clampf(x + (breit - w) * 0.5 + rng.randf_range(-1.5, 1.5), x + 1.0, x + breit - w - 1.0), y + vorn * rng.randf_range(0.0, 1.2), vorn)
				_teil("zufahrt", Transform3D(Basis.IDENTITY, StadtKueste.v(zufahrt, c.y - vorn * 19.7, 0)))
			var u := x + 0.1
			while u < x + breit - 1.0: # Mauer zur Straße, an der Einfahrt offen
				if leer or absf(u + 1.4 - zufahrt) > 3.0:
					_teil("mauer", Transform3D(Basis.IDENTITY, StadtKueste.v(u + 1.4, c.y - vorn * 22.6, 0)))
				u += 2.8
			if leer: # kleiner Obstgarten statt nackter Fläche
				for t in 5:
					o._fernbaum([0, 1, 2, 5][rng.randi() % 4], x + 2.6 + t * 4.3 + rng.randf_range(-0.8, 0.8), c.y - vorn * (9.0 + 7.0 * (t % 2) + rng.randf_range(-1.0, 1.0)), fake, rng.randf_range(0.4, 0.6))
			for t in 5: # Sträucher hinter der Mauer, vor dem Haus bleibt die Einfahrt frei
				var u2 := x + 2.0 + t * 4.6 + rng.randf_range(-0.9, 0.9)
				if absf(u2 - zufahrt) > 2.8:
					o.pflanze(["buchskugel", "lorbeer", "hartriegel", "hasel", "agave_blau"][rng.randi() % 5], u2, c.y - vorn * rng.randf_range(20.8, 21.6), -0.04, rng.randf() * 360.0, rng.randf_range(0.6, 0.95))
			for t in rng.randi_range(2, 4): # Garten hinten
				o._fernbaum(_gartenbaum(c.x), x + rng.randf_range(2.0, breit - 2.0), c.y - vorn * rng.randf_range(0.8, 3.4), fake, rng.randf_range(0.42, 0.75))
			if rng.randf() < 0.55:
				o._fernbaum(_gartenbaum(c.x), x + (1.8 if zufahrt > x + 11.0 else breit - 1.8), c.y - vorn * 19.6, fake, rng.randf_range(0.4, 0.65))
			x += breit
		for i in 4: # Straßenbäume auf dem Gehweg
			if rng.randf() < 0.6:
				o._fernbaum(o._baumart(c.x), c.x - 29.0 + i * 19.0 + rng.randf_range(-1.5, 1.5), c.y - vorn * 23.7, fake, rng.randf_range(0.6, 0.85))
	for i in 24: # Mauer zwischen den hinteren Gärten
		_teil("mauer", Transform3D(Basis.IDENTITY, StadtKueste.v(c.x - 32.6 + i * 2.8, c.y, 0)))
	var s := BoxShape3D.new()
	s.size = Vector3(68.0, 1.3, 0.22)
	o._static(s, StadtKueste.v(c.x, c.y, 0.6))


func _gartenbaum(x: float) -> int:
	if rng.randf() < 0.75 * smoothstep(260.0, -60.0, x):
		return 3 + rng.randi() % 2
	return [0, 1, 5, 5, 2][rng.randi() % 5]


## Ein bis zwei Häuser auf einer Wiese, umgeben von Baumgruppen.
func _einzeln(c: Vector2, fake: Dictionary) -> void:
	var zahl := 2 if rng.randf() < 0.35 else 1
	for i in zahl:
		var nr := rng.randi() % FASSUNG.size()
		var x := c.x + (-30.0 + i * 34.0 if zahl == 2 else rng.randf_range(-22.0, 8.0))
		_haus(nr, x, c.y - 9.0 + rng.randf_range(-2.0, 3.0), 1.0)
		_teil("weg", Transform3D(Basis.IDENTITY, StadtKueste.v(x + 5.0, c.y - 17.5, 0)))
		_hausgarten(c, x, MASS[FASSUNG[nr][0]].x)
	var stehen: Array[Vector2] = []
	for i in rng.randi_range(9, 16):
		var w := rng.randf() * TAU
		var p := c + Vector2(cos(w) * 33.0, sin(w) * 21.0) * rng.randf_range(0.8, 1.05)
		if p.y < c.y - 6.0 and absf(p.x - c.x) < 28.0:
			continue
		if stehen.any(func(q: Vector2) -> bool: return q.distance_to(p) < 5.0): # Kronen wachsen nicht ineinander
			continue
		stehen.append(p)
		o._fernbaum(_gartenbaum(p.x), p.x, p.y, fake, rng.randf_range(0.55, 1.0))


## Hecke um Rasen und Haus, Sträucher und Kugeln an der Hausfront; innen kurzer Rasen statt hoher Wiese.
func _hausgarten(c: Vector2, x: float, w: float) -> void:
	var garten := Rect2(x - 4.2, c.y - 14.4, w + 8.4, 31.0)
	var k := Vector2i(c)
	if not _bebaut.has(k):
		_bebaut[k] = []
	_bebaut[k].append_array([garten, Rect2(x + 2.5, c.y - 26.0, 5.0, 14.0)])
	var g := StadtKueste.ebene(x, c.y) - 0.03
	var y0 := garten.position.y
	var y1 := garten.end.y
	var h := rng.randf_range(1.0, 1.5)
	o.hedge(garten.position.x, y0, x + 2.2, y0, h, g)
	o.hedge(x + 7.8, y0, garten.end.x, y0, h, g)
	o.hedge(garten.position.x, y0 + 0.6, garten.position.x, y1, h, g)
	o.hedge(garten.end.x, y0 + 0.6, garten.end.x, y1, h, g)
	for i in 5:
		var u := rng.randf_range(garten.position.x + 1.2, garten.end.x - 1.2)
		if absf(u - x - 5.0) > 2.2:
			o.pflanze(["buchskugel", "lorbeer", "hartriegel", "buchskugel", "hasel"][rng.randi() % 5], u, y0 + rng.randf_range(1.0, 1.6), g, rng.randf() * 360.0, rng.randf_range(0.6, 0.95))


# --- Straßen ------------------------------------------------------------------------------------------
## Straßen an allen vier Seiten eines Feldes; doppelte Kanten zählen einmal.
func strassen(c: Vector2) -> void:
	for d: float in [-30.0, 30.0]:
		_kante("laengs", c.x, c.y + d)
	for d: float in [-40.0, 40.0]:
		_kante("quer", c.x + d, c.y)


var _kanten := {}


func _kante(name: String, x: float, y: float) -> void:
	var k := "%s|%d,%d" % [name, roundi(x), roundi(y)]
	if _kanten.has(k):
		return
	_kanten[k] = true
	var h: Array = PLAETZE.krankenhaus # das Klinikgelände liegt über vier Feldern, die Straßen dazwischen entfallen
	if x > h[0] + 5.0 and x < h[2] - 5.0 and y > h[1] + 5.0 and y < h[3] - 5.0:
		return
	if name == "laengs" and absf(y + 22.0) < 2.0: # die Allee ist breiter und gehört zu den Feldern auf beiden Seiten
		_kanten["laengs|%d,-21" % roundi(x)] = true
		_kanten["laengs|%d,-23" % roundi(x)] = true
		if absf(x) < 110.0: # im Zentrum baut sie src/platz.gd
			return
		name = "allee"
		y = -22.0
	_teil(name, Transform3D(Basis.IDENTITY, StadtKueste.v(x, y, 0)))


## Einzelne Häuser hängen an der Längsstraße unterhalb ihres Feldes, die bis zur Stadt durchläuft.
func _zufahrten(einzeln: Array[Vector2]) -> void:
	for c in einzeln:
		var x := c.x
		while absf(x - MITTE.x) > 60.0:
			var f: Array = felder.get(Vector2i(int(x), int(c.y)), [])
			if f.is_empty() or f[1] == GARTEN or f[1] == FREI:
				break
			_kante("laengs", x, c.y - 30.0)
			x -= signf(x - MITTE.x) * 80.0
		if absf(c.y) > 900.0: # oberhalb und unterhalb der Stadt führt eine Querstraße zurück
			var y := c.y
			while absf(y) > 300.0:
				var f: Array = felder.get(Vector2i(int(c.x), int(y)), [])
				if f.is_empty() or f[1] == GARTEN or f[1] == FREI:
					break
				_kante("quer", c.x - 40.0, y - 30.0 * signf(y))
				y -= signf(y) * 60.0


# --- Aufstellen ---------------------------------------------------------------------------------------
func _stelle_teile() -> void:
	var formen := {
		"gehweg": [[-36, -25, -0.4, 36, 25, -0.06, "gehweg"]],
		"rasen": [[-34, -23, -0.3, 34, 23, -0.03, "rasen"]],
		"zufahrt": [[-1.6, -4.3, -0.2, 1.6, 4.3, -0.015, "pflaster"]],
		"weg": [[-1.6, -7.6, -0.5, 1.6, 8.0, -0.12, "kies"]],
		"mauer": [[-1.4, -0.10, -0.2, 1.4, 0.10, 0.92, "stuck"], [-1.4, -0.15, 0.92, 1.4, 0.15, 0.99, "stein_hell"]],
		"laengs": [[-40, -6.6, -0.6, 40, 6.6, STRASSE - 0.018, "bankett"]],
		"allee": [[-40, -7.6, -0.6, 40, 7.6, STRASSE - 0.018, "bankett"]],
		"stich": [],
		"quer": [[-5.6, -25, -0.6, 5.6, 25, STRASSE - 0.022, "bankett"]],
	}
	var into_was := o.into
	for name: String in formen:
		var netze: Array[Mesh] = []
		o.into = Node3D.new()
		for q: Array in formen[name]:
			o.box(q[0], q[1], q[2], q[3], q[4], q[5], "kies" if q[6] == "bankett" else q[6], false)
			if q[6] == "bankett":
				(o.into.get_child(-1) as MeshInstance3D).material_override = _bankett(q[3] if name == "quer" else q[4], name != "quer")
		for m: MeshInstance3D in o.into.get_children():
			m.mesh.surface_set_material(0, _wiese() if name == "rasen" else m.material_override)
			netze.append(m.mesh)
		o.into.free()
		if name == "laengs":
			netze.append_array(_strassennetze(40.0, 5.0, STRASSE, true, 33.0))
		elif name == "allee":
			netze.append_array(_strassennetze(40.0, 6.0, STRASSE + 0.004, true, 33.0))
		elif name == "stich": # von der Querstraße zur Uferstraße
			netze.append_array(_strassennetze(13.25, 5.0, StadtKueste.FAHRBAHN - 0.001, true, 9.0))
		elif name == "quer":
			netze.append_array(_strassennetze(25.0, 4.0, STRASSE - 0.004, false, 18.0))
		for k: String in _teile:
			if k.get_slice("|", 0) == name:
				for netz in netze:
					o._instances(netz, _teile[k], Transform3D.IDENTITY, 1.0, name == "mauer")
				if name == "mauer":
					o.get_child(-1).visibility_range_end = 700.0
					o.get_child(-2).visibility_range_end = 700.0
	o.into = into_was


## Gemeinsamer Asphalt aller Nebenstraßen, rund um den Platz so feucht wie Allee und Uferstraße, nach außen trocken.
static func belag() -> ShaderMaterial:
	if _belag == null:
		_belag = (StadtStrassenMaterial.get_mat("fahrbahn") as ShaderMaterial).duplicate() as ShaderMaterial
		_belag.set_shader_parameter("naesse", StadtPlatz.NAESSE + 0.17)
		_belag.set_shader_parameter("trocken", Vector3(0.0, 0.0, 330.0))
	return _belag


## Seitenstraßen der Strandzeile zwischen Querstraße und Uferstraße.
func stiche() -> void:
	for j in range(-24, 25):
		var y := 39.0 + j * 60.0 if j >= 0 else -23.0 + j * 60.0
		if y > StadtKueste.SUED + 5.0 and y < StadtKueste.NORD - 5.0:
			_kante("stich", -162.25, y)


## Fahrbahn mit Rollspuren und staubigen Rändern und dazu die gestrichelte Mittellinie, die vor Kreuzungen endet.
static func _strassennetze(lang: float, halb: float, hoehe: float, laengs: bool, linie: float) -> Array[Mesh]:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_normal(Vector3.UP)
	var punkt := func(u: float, q: float, h: float) -> Vector3: return Vector3(u, h, q) if laengs else Vector3(q, h, -u)
	var teile := roundi(lang / 5.0)
	var breite := 24
	for i in teile + 1:
		var u := lerpf(-lang, lang, i / float(teile))
		for j in breite + 1:
			var q := lerpf(-halb, halb, j / float(breite))
			var spur := maxf(1.0 - smoothstep(0.12, 0.62, absf(absf(q) - halb * 0.5 - 0.76)), 1.0 - smoothstep(0.12, 0.62, absf(absf(q) - halb * 0.5 + 0.76)))
			# zu den Kreuzungen hin laufen Spur und Randstaub aus
			var innen := 1.0 - smoothstep(linie, linie + 3.0, absf(u))
			st.set_color(Color(spur * innen, 0.62, (1.0 - smoothstep(0.0, 1.0, halb - absf(q))) * innen))
			st.add_vertex(punkt.call(u, q, hoehe))
	for i in teile:
		for j in breite:
			var a := i * (breite + 1) + j
			for k: int in ([a, a + breite + 1, a + 1, a + 1, a + breite + 1, a + breite + 2]):
				st.add_index(k)
	var decke := st.commit()
	decke.surface_set_material(0, belag())
	st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_normal(Vector3.UP)
	var x := -linie
	while x + 3.0 <= linie:
		for e: Array in [[x, -0.06], [x + 3.0, -0.06], [x, 0.06], [x, 0.06], [x + 3.0, -0.06], [x + 3.0, 0.06]]:
			st.add_vertex(punkt.call(e[0], e[1], hoehe + 0.004))
		x += 6.0
	var strich := st.commit()
	strich.surface_set_material(0, StadtStrassenMaterial.get_mat("markierung"))
	return [decke, strich]


## Schotterrand der Landstraße, der unregelmäßig in die Wiese ausläuft. halb: Abstand der Außenkante von der Straßenmitte.
static func _bankett(halb: float, laengs: bool) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://src/shaders/bankett.gdshader")
	m.set_shader_parameter("halb", halb)
	m.set_shader_parameter("laengs", laengs)
	var kies := StadtMaterials.get_mat("kies") as BaseMaterial3D
	m.set_shader_parameter("farbe", kies.albedo_texture)
	m.set_shader_parameter("normale", kies.normal_texture)
	m.set_shader_parameter("flecken", StadtWiese.flecken())
	return m


static func _wiese() -> ShaderMaterial:
	var g := StadtGelaende.boden(Rect2(0, 0, 1, 1), 1.0, func(_x: float, _z: float) -> float: return 0.0, ["erde", "wiese"], [1.8, 1.8], [Vector3(0.40, 0.46, 0.36), Vector3(0.27, 0.50, 0.20)]) # ohne Eckfarben gilt überall der zweite Belag
	var m := g.material_override as ShaderMaterial
	g.free()
	return m


static func stoff() -> ShaderMaterial:
	if _stoff == null:
		_stoff = ShaderMaterial.new()
		_stoff.shader = load("res://src/shaders/fernvilla.gdshader")
		for i in 3:
			var toene := PackedVector3Array()
			for f: Array in FASSUNG:
				toene.append(Vector3(f[2 + i].r, f[2 + i].g, f[2 + i].b))
			_stoff.set_shader_parameter(["wand", "dach", "holz"][i], toene)
	return _stoff


## Beleuchtete Fenster am Abend, 0 bis 1.
static func daemmerung(wert: float) -> void:
	if _stoff:
		_stoff.set_shader_parameter("abend", wert)


func _stelle_haeuser() -> void:
	var fern := (load("res://assets/haus/fernvilla.glb") as PackedScene).instantiate() as Node3D
	for k: String in _haeuser:
		var name := k.get_slice("|", 0)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = (fern.find_child("fern_" + name, true, false) as MeshInstance3D).mesh
		mm.mesh.surface_set_material(0, stoff())
		mm.instance_count = _haeuser[k].size()
		for i in mm.instance_count:
			var h: Array = _haeuser[k][i]
			mm.set_instance_transform(i, h[0])
			mm.set_instance_custom_data(i, Color((h[1] + 0.5) / 10.0, rng.randf(), rng.randf(), 0.0))
			StadtNah.melde(mm, i, h[0], 125.0, "villa%d" % h[1], _echt.bind(h[1]))
		var g := MultiMeshInstance3D.new()
		g.multimesh = mm
		g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		o.add_child(g)
	fern.free()


## Echtes Haus in der Farbfassung nr für die Nähe; die Kollision steht schon in _haus.
func _echt(nr: int) -> Node3D:
	var h := o.copy_house(_vorlage.find_child(FASSUNG[nr][0], true, false), Transform3D.IDENTITY, FASSUNG[nr][1])
	o.remove_child(h)
	return h
