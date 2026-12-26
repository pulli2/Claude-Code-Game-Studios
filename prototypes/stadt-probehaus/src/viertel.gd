class_name StadtViertel
extends RefCounted
## Die Innenstadt rund um Sunrock Plaza: Fahrbahnen mit Parkstreifen und Zebrastreifen, Bordsteine, gemusterte Gehwege, Bauminseln, Laternen,
## Ampeln, Cafés, Fahrräder und parkende Autos an jedem Baufeld. Alles Wiederkehrende steht in Stapeln je Feld von ZELLE Metern.
## Plätze, Parks und Vorplätze baut src/viertel_plaetze.gd, Menschen und Lampenlicht verteilt src/stadtleben.gd.
## Maße in Stadtmetern: x zu den Bergen, y = -z, Höhen wie überall ab Hausboden.

enum {HAEUSER, TURM, PARK, MARKT, STADTPARK, FREMD}

const ZELLE := 40.0
const HB := 37.0 ## halbe Breite eines Baufeldes
const HB_MITTE := 29.5 ## neben der Plaza
const BAHN := 385.0 ## breite Querstraße mit Mittelstreifen, darüber fährt die Hochbahn
const BAHN_HALB := 10.0
const BAHNHALTE := [-53.0, 489.0, -593.0] ## Baufelder (y) mit Station: hier baut die Bahn ihre eigene Insel
const HT := 25.0 ## halbe Tiefe
const G := -0.06 ## Höhe des Gehwegs
const F := -0.15 ## Höhe der Fahrbahn
const F_ALLEE := -0.146
const UMLAUF := 44.0
const ALLEE := -22.0
const AUTOS := ["bmw_e30", "skoda_octavia", "skoda_octavia", "skoda_octavia", "mercedes_sprinter"]

## Teile der Stapel: Sichtweite, Schatten, Kollision [Maß, Mitte] und Quelle (viertel.glb, wenn nichts anderes steht)
const TEILE := {
	"ampel": {"weit": 420.0, "koll": [Vector3(0.2, 5.0, 0.2), Vector3(0, 2.5, 0)]},
	"fussampel": {"weit": 200.0, "koll": [Vector3(0.14, 2.8, 0.14), Vector3(0, 1.4, 0)]},
	"laterne": {"weit": 500.0, "modell": "street_lamp_01", "masse": 1.35, "koll": [Vector3(0.3, 5.0, 0.3), Vector3(0, 2.5, 0)]},
	"beetrahmen": {"weit": 320.0, "koll": [Vector3(2.2, 0.5, 1.9), Vector3(0, 0.05, 0)]},
	"podest": {"weit": 260.0, "koll": [Vector3(5.1, 0.2, 1.96), Vector3(0, 0.03, 0)]},
	"bank": {"weit": 160.0, "modell": "modular_street_seating", "nur": StadtPlatz.BANK, "koll": [Vector3(1.9, 0.5, 0.55), Vector3(0, 0.25, 0)]},
	"eimer": {"weit": 110.0, "koll": [Vector3(0.45, 0.92, 0.45), Vector3(0, 0.46, 0)]},
	"parkuhr": {"weit": 130.0, "koll": [Vector3(0.3, 1.7, 0.2), Vector3(0, 0.85, 0)]},
	"briefkasten": {"weit": 130.0, "koll": [Vector3(0.46, 1.3, 0.36), Vector3(0, 0.65, 0)]},
	"zeitung": {"weit": 130.0, "koll": [Vector3(1.0, 1.0, 0.42), Vector3(0, 0.5, 0)]},
	"hydrant": {"weit": 110.0, "modell": "fire_hydrant", "ohne": "_aged", "koll": [Vector3(0.35, 0.8, 0.35), Vector3(0, 0.4, 0)]},
	"kasten": {"weit": 130.0, "modell": "utility_box_01", "koll": [Vector3(0.7, 1.2, 0.4), Vector3(0, 0.6, 0)]},
	"haltestelle": {"weit": 260.0, "koll": [Vector3(4.0, 2.5, 0.25), Vector3(0, 1.25, -0.62)]},
	"kiosk": {"weit": 350.0, "koll": [Vector3(2.8, 3.0, 2.8), Vector3(0, 1.5, 0)]},
	"pergola": {"weit": 350.0},
	"brunnen": {"weit": 350.0, "koll": [Vector3(4.6, 0.7, 4.6), Vector3(0, 0.35, 0)]},
	"marktdach": {"weit": 320.0, "farben": true, "koll": [Vector3(3.2, 0.9, 1.4), Vector3(0, 0.45, 0.35)]},
	"sonnenschirm": {"weit": 260.0, "farben": true, "strand": true},
	"bistrotisch": {"weit": 100.0, "koll": [Vector3(0.6, 0.75, 0.6), Vector3(0, 0.37, 0)]},
	"kl_kuebel": {"weit": 130.0, "koll": [Vector3(0.5, 0.6, 0.5), Vector3(0, 0.3, 0)]},
	"fahrradbuegel": {"weit": 110.0},
	"gulli": {"weit": 90.0, "modell": "water_manhole_cover", "schatten": false},
	"blume": {"weit": 55.0, "schatten": false},
	"terrasse": {"weit": 130.0, "modell": "outdoor_table_chair_set_01"},
}

static var bereich := Vector3.ZERO ## für Prüfbilder: nur Baufelder um (x, y) mit Halbmesser z; 0 = ganze Stadt

var o: StadtZentrum
var rand: StadtRand
var plaetze: StadtViertelPlaetze
var rng := RandomNumberGenerator.new()
var bloecke := {} ## Vector2i Mitte -> {c, hb, art, muster}
var kanten := {} ## "laengs|x,y" -> {x, y, l, quer, seiten: {1: Block, -1: Block}}
var kreuzungen := {} ## Vector2i -> [Mitte, halbe Breite der Querstraße, der Längsstraße, Versatz der Ampel]
var pfade: Array = [] ## weitere Wege für Fußgänger: [Mitte, Curve3D, geschlossen]
var laternen: Array[Vector3] = []
var sitze: Array = [] ## [Ort, Grad, Haltung] für Gäste und Wartende
var fake: Dictionary
var _stapel := {} # "Teil|Zelle" -> [[Lage, Custom]]
var _huellen := {} # Zelle -> StaticBody3D
var _formen := {} # Vector3 -> BoxShape3D
var _wege := {}
static var _netze := {}


func _init(ort: StadtZentrum) -> void:
	o = ort
	rand = ort.rand
	rng.seed = 1977
	plaetze = StadtViertelPlaetze.new(self)


# --- Baufelder ------------------------------------------------------------------------------------------
## Meldet ein Baufeld an. c Mitte, art siehe oben.
func feld(c: Vector2, art: int) -> void:
	var g := raster(c.x)
	var mitte := absf(c.x) < 60.0
	var hb := HB_MITTE if mitte else HB - absf(verschub(g))
	var b := {"c": c, "hb": hb, "art": art, "muster": [0, 1, 2, 3, 0, 4, 1, 2, 3][posmod(roundi((c.x - 25.0) / 80.0) * 2 + roundi(c.y / 60.0) * 5, 9)]}
	if art == TURM or art == STADTPARK:
		b.muster = 0
	bloecke[Vector2i(c)] = b
	for s: float in [-1.0, 1.0]:
		var y := c.y + 30.0 * s
		if absf(y - ALLEE) < 2.0:
			y = ALLEE
		_kante(false, c.x if mitte else g, y, 65.0 if mitte else 80.0, -s, b)
		var x := g + 40.0 * s if not mitte else (0.0 if c.x * s < 0.0 else 65.0 * s)
		_kante(true, x, c.y, 50.0, -s, b)
	if not mitte: # damit der Stadtrand dieselben Straßen nicht noch einmal baut
		for s: float in [-1.0, 1.0]:
			rand._kanten["laengs|%d,%d" % [roundi(c.x), roundi(c.y + 30.0 * s)]] = true
			rand._kanten["quer|%d,%d" % [roundi(c.x + 40.0 * s), roundi(c.y)]] = true
			if absf(c.y + 30.0 * s - ALLEE) < 2.0:
				rand._kanten["laengs|%d,-21" % roundi(c.x)] = true
				rand._kanten["laengs|%d,-23" % roundi(c.x)] = true


## Rasterspalte, zu der ein Baufeld gehört.
static func raster(x: float) -> float:
	return 105.0 + 80.0 * roundf((x - 105.0) / 80.0) if x > 60.0 else x # links der Plaza gibt es nur die Spalte bei -105


## Neben der Bahnstraße rücken die Baufelder nach außen und sind um dasselbe Maß schmaler.
static func verschub(g: float) -> float:
	return signf(g - BAHN) * 3.5 if absf(g - BAHN) < 45.0 else 0.0


static func halbe(x: float) -> float:
	return BAHN_HALB if absf(x - BAHN) < 1.0 else 3.0


func _kante(quer: bool, x: float, y: float, l: float, seite: float, b: Dictionary) -> void:
	var k := "%d|%d,%d" % [int(quer), roundi(x), roundi(y)]
	if not kanten.has(k):
		kanten[k] = {"x": x, "y": y, "l": l, "quer": quer, "seiten": {}}
	kanten[k].seiten[int(seite)] = b


static func versatz(x: float, y: float) -> float:
	return fposmod((x + y * 1.7) * 0.31, UMLAUF)


## Dürfen Fahrzeuge fahren? quer = in Richtung y. Gleicher Plan wie src/shaders/ampel.gdshader.
static func gruen(zeit: float, ab: float, quer: bool) -> bool:
	return fposmod(zeit + ab + (UMLAUF * 0.5 if quer else 0.0), UMLAUF) < 18.0


static func im_bild(c: Vector2) -> bool:
	return bereich.z <= 0.0 or c.distance_to(Vector2(bereich.x, bereich.y)) < bereich.z


## Rundkurse durch die Innenstadt auf der rechten Spur. Alle laufen im Uhrzeigersinn: nur Rechtsabbieger, so kreuzen sich Wege allein an Ampeln.
## [x0, x1, y0, y1, im Uhrzeigersinn, mittlerer Wagenabstand].
static func fahrwege() -> Array:
	var r := []
	for q: Array in [[65.0, 225.0, -83.0, 99.0, true, 46.0], [-65.0, 65.0, -83.0, 99.0, true, 52.0], [225.0, 545.0, -143.0, 159.0, true, 74.0], [145.0, 465.0, -203.0, 219.0, true, 80.0]]:
		if bereich.z > 0.0 and not (absf(bereich.x) < 250.0 and q[0] < 100.0):
			continue
		var uhr: bool = q[4]
		var d := -1.5 if uhr else 1.5 # im Uhrzeigersinn liegt die rechte Spur innen
		var radius := 5.0 if uhr else 7.0
		var a := Vector2(q[0] - d, q[2] - d)
		var b := Vector2(q[1] + d, q[3] + d)
		var p := []
		for i in 4:
			var m := [Vector2(b.x - radius, a.y + radius), Vector2(b.x - radius, b.y - radius), Vector2(a.x + radius, b.y - radius), Vector2(a.x + radius, a.y + radius)][i] as Vector2
			for j in 9:
				p.append(m + Vector2.from_angle(deg_to_rad(-90.0 + 90.0 * i + 90.0 * j / 8.0)) * radius)
		if uhr:
			p.reverse()
		p.append(p[0])
		var punkte := []
		for i in p.size():
			punkte.append_array([p[i].x, p[i].y, F])
			if i < p.size() - 1:
				var n := roundi(p[i].distance_to(p[i + 1]) / 50.0)
				for j in range(1, n):
					var z: Vector2 = p[i].lerp(p[i + 1], j / float(n))
					punkte.append_array([z.x, z.y, F])
		r.append({"name": "rund%d" % r.size(), "punkte": punkte, "tempo": 9.5, "halt": [], "abstand": q[5], "kurven": true, "kreis": true})
	return r


# --- Aufbau ---------------------------------------------------------------------------------------------
## Erster Durchgang, noch vor den Bäumen des Zentrums: legt alle Teile fest; Bäume kommen in fernbaeume.
func plane(fernbaeume: Dictionary) -> void:
	fake = fernbaeume
	for k: String in kanten:
		var e: Dictionary = kanten[k]
		if _entfaellt(e):
			continue
		_strasse(e)
		var enden := [Vector2(e.x, e.y - 30.0), Vector2(e.x, e.y + 30.0)] if e.quer else [Vector2(e.x - e.l / 2.0, e.y), Vector2(e.x + e.l / 2.0, e.y)]
		if e.quer:
			for i in 2:
				if absf(enden[i].y - ALLEE) < 2.0:
					enden[i].y = ALLEE
		for p: Vector2 in enden:
			if absf(p.x) > 1.0 or absf(p.y) > 90.0:
				kreuzungen[Vector2i(p.round())] = [p, halbe(p.x), 6.0 if p.y == ALLEE else 5.0, versatz(p.x, p.y)]
		if not "lampen" in StadtPlatz.ohne or not e.quer:
			_ausstatten(e)
	for k: Vector2i in kreuzungen:
		_kreuzung(kreuzungen[k])
	for k: Vector2i in bloecke:
		_block(bloecke[k])


## Straßen, die einem Platz gehören oder in fremden Grundstücken lägen.
func _entfaellt(e: Dictionary) -> bool:
	if e.seiten.size() == 2 and e.seiten.values().all(func(b: Dictionary) -> bool: return b.art == STADTPARK) and not e.quer:
		return true
	if not e.quer and absf(e.x) < 60.0 and e.y > 35.0 and e.y < 45.0: # Fußgängerzone hinter der Plaza
		_vor_haeusern(e, 1, 7.62, e.seiten[1])
		plaetze.gasse(e.x, e.y)
		return true
	var h: Array = StadtRand.PLAETZE.krankenhaus
	if e.x > h[0] + 5.0 and e.x < h[2] - 5.0 and e.y > h[1] + 5.0 and e.y < h[3] - 5.0:
		return true
	return e.quer and absf(e.x) < 1.0 and absf(e.y) < 90.0


func _block(b: Dictionary) -> void:
	var c: Vector2 = b.c
	if b.art == FREMD: # Grundstück mit eigenem Belag, 72 x 50 m: nur der Streifen zur schmaleren Querstraße fehlt
		_lege("saum", Transform3D(Basis.IDENTITY, StadtPlatz.v(c.x, c.y, 0)), Color(0, 0, 0))
		return
	if b.art == STADTPARK:
		plaetze.baue(b)
		return
	_lege("weg_mitte" if b.hb == HB_MITTE else "weg_feld" if b.hb == HB else "weg_bahn", Transform3D(Basis.IDENTITY, StadtPlatz.v(c.x, c.y, 0)), Color(b.muster / 8.0, 0, 0))
	_huelle(StadtPlatz.v(c.x, c.y, G - 0.25), Vector3(b.hb * 2.0, 0.5, HT * 2.0))
	match b.art:
		HAEUSER:
			for s: float in [-1.0, 1.0]: # Häuserzeilen, damit man nicht hindurchläuft
				_huelle(StadtPlatz.v(c.x, c.y + s * 16.0, 7.0), Vector3(b.hb * 2.0 - 5.5, 14.0, 12.0))
		_:
			plaetze.baue(b)


## Ecke des Gehwegs mit Radius 3 m; UV.x läuft an der Kante entlang, UV.y zählt von der Kante nach innen.
static func _wegnetz(hb: float, ht := HT, innen_auch := true) -> ArrayMesh:
	var r := 3.0
	var aussen: Array[Vector2] = []
	var innen: Array[Vector2] = []
	for i in 4:
		var m := Vector2([hb - r, -hb + r, -hb + r, hb - r][i], [ht - r, ht - r, -ht + r, -ht + r][i])
		for j in 9:
			var w := deg_to_rad(90.0 * i + 90.0 * j / 8.0)
			aussen.append(m + Vector2(cos(w), sin(w)) * r)
			innen.append(m)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var punkt := func(p: Vector2, h: float, n: Vector3, uv: Vector2) -> void:
		st.set_normal(n)
		st.set_uv(uv)
		st.add_vertex(Vector3(p.x, h, -p.y))
	var l := 0.0
	for i in aussen.size():
		var k := (i + 1) % aussen.size()
		var a := aussen[i]
		var b := aussen[k]
		var weit := a.distance_to(b)
		var n := Vector3((a - innen[i]).x, 0, -(a - innen[i]).y).normalized()
		var n2 := Vector3((b - innen[k]).x, 0, -(b - innen[k]).y).normalized()
		for q: Array in [[a, G - 0.25, n, Vector2(l, 0)], [b, G - 0.25, n2, Vector2(l + weit, 0)], [b, G, n2, Vector2(l + weit, 0)], [a, G - 0.25, n, Vector2(l, 0)], [b, G, n2, Vector2(l + weit, 0)], [a, G, n, Vector2(l, 0)]]:
			punkt.callv(q)
		# Streifen quer teilen, damit die UV an den Ecken nicht verzerrt
		for t in 4:
			var u0: float = [0.0, 0.16, 0.48, 1.5][t]
			var u1: float = [0.16, 0.48, 1.5, 3.0][t]
			var p := [a.lerp(innen[i], u0 / r), b.lerp(innen[k], u0 / r), b.lerp(innen[k], u1 / r), a.lerp(innen[i], u1 / r)]
			var uv := [Vector2(l, u0), Vector2(l + weit, u0), Vector2(l + weit, u1), Vector2(l, u1)]
			for q: int in [0, 1, 2, 0, 2, 3]:
				punkt.call(p[q], G, Vector3.UP, uv[q])
		l += weit
	var x := hb - r
	var y := ht - r
	var mitte := [Vector2(-x, -y), Vector2(x, -y), Vector2(x, y), Vector2(-x, y)]
	for q: int in [0, 1, 2, 0, 2, 3] if innen_auch else []:
		punkt.call(mitte[q], G, Vector3.UP, Vector2(mitte[q].x, 4.0))
	return _rechts(st)


## Dreht Dreiecke so, dass ihre Vorderseite zur Normalen zeigt.
static func _rechts(st: SurfaceTool) -> ArrayMesh:
	var a := st.commit_to_arrays()
	var p: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
	for i in range(0, p.size(), 3):
		if (p[i + 1] - p[i]).cross(p[i + 2] - p[i]).dot(n[i]) > 0.0:
			for f: int in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_TEX_UV]:
				var t = a[f][i + 1]
				a[f][i + 1] = a[f][i + 2]
				a[f][i + 2] = t
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return m


static func gehweg() -> ShaderMaterial:
	if not _netze.has("stoff_gehweg"):
		var m := ShaderMaterial.new()
		m.shader = load("res://src/shaders/gehweg.gdshader")
		m.set_shader_parameter("t_korn", StadtMaterials.tex("concrete_wall_008", "diff"))
		m.set_shader_parameter("t_korn_n", StadtMaterials.tex("concrete_wall_008", "nor"))
		m.set_shader_parameter("naesse", StadtPlatz.NAESSE * 0.9)
		m.set_shader_parameter("trocken", Vector3(0.0, 0.0, 330.0))
		_netze["stoff_gehweg"] = m
	return _netze["stoff_gehweg"]


# --- Straßen --------------------------------------------------------------------------------------------
func _strasse(e: Dictionary) -> void:
	var allee: bool = not e.quer and e.y == ALLEE
	if allee and absf(e.x) < 60.0:
		return
	var nord := _parkt_an(e, 1)
	var sued := _parkt_an(e, -1)
	var name := "strasse|%d|%d|%d|%d|%d|%d|%d" % [int(e.quer), int(e.l), int(allee), int(nord), int(sued), halbe(e.x if e.quer else e.x - e.l / 2.0), halbe(e.x if e.quer else e.x + e.l / 2.0)]
	_lege(name, Transform3D(Basis.IDENTITY, StadtPlatz.v(e.x, e.y, 0)), Color(0, 0, 0))


## Gibt es auf dieser Seite einen Parkstreifen? Seite 1 heißt: der Block liegt bei größerem y (oder x).
func _parkt_an(e: Dictionary, seite: int) -> bool:
	if e.quer or not e.seiten.has(seite):
		return false
	return e.seiten[seite].art != FREMD


## Fahrbahn und Markierung eines Straßenstücks von Kreuzungsmitte zu Kreuzungsmitte (Querstraßen: zwischen den Längsstraßen).
static func _strassennetz(name: String) -> ArrayMesh:
	var t := name.split("|")
	var quer := t[1] == "1"
	var allee := t[3] == "1"
	var l := float(t[2]) / 2.0
	var breit := quer and t[6] == "10" # Bahnstraße
	var halb := float(t[6]) if quer else 6.0 if allee else 5.0
	var spur := 7.3 if breit else 1.5 if not allee else 1.9
	var h := F_ALLEE if allee else F - 0.004 if quer else F
	var punkt := func(u: float, q: float, z: float) -> Vector3: return Vector3(q, z, -u) if quer else Vector3(u, z, -q)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_normal(Vector3.UP)
	var enden := {-1.0: l if quer else l - float(t[6]), 1.0: l if quer else l - float(t[7])} # hier beginnen die Kreuzungen
	var nq := 48 if breit else 24 if halb > 4.0 else 16
	var nu := roundi(l / 2.5)
	for i in nu + 1:
		var u := lerpf(-l, l, i / float(nu))
		var innen := 1.0 - smoothstep(enden[1.0 if u > 0.0 else -1.0] - 6.0, enden[1.0 if u > 0.0 else -1.0], absf(u))
		for j in nq + 1:
			var q := lerpf(-halb - 0.05, halb + 0.05, j / float(nq))
			var rolle := 0.0
			for s: float in [-0.76, 0.76]:
				rolle = maxf(rolle, 1.0 - smoothstep(0.12, 0.62, absf(absf(q) - spur - s)))
			st.set_color(Color(rolle * (0.35 + 0.65 * innen), 0.55 + 0.12 * sin(u * 0.21), (1.0 - smoothstep(0.0, 1.1, halb - absf(q))) * innen))
			st.set_uv(Vector2(u, q))
			st.add_vertex(punkt.call(u, q, h))
	for i in nu:
		for j in nq:
			var a := i * (nq + 1) + j
			for k: int in ([a, a + nq + 1, a + 1, a + 1, a + nq + 1, a + nq + 2] if quer else [a, a + 1, a + nq + 1, a + 1, a + nq + 2, a + nq + 1]):
				st.add_index(k)
	var netz := _gerade(st.commit())
	netz.surface_set_material(0, StadtRand.belag())
	st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_normal(Vector3.UP)
	var strich := func(u0: float, q0: float, u1: float, q1: float) -> void:
		for e: Array in [[u0, q0], [u1, q0], [u0, q1], [u0, q1], [u1, q0], [u1, q1]]:
			st.set_normal(Vector3.UP)
			st.set_uv(Vector2(e[0], e[1]))
			st.add_vertex(punkt.call(e[0], e[1], h + 0.004))
	for s: float in [-1.0, 1.0]:
		var zebra: float = enden[s] - 3.6 # Mitte des Übergangs
		var halt := zebra - 2.7
		var n := floori((halb * 2.0 - 0.5) / 1.0)
		for i in n:
			var q := -n / 2.0 + i + 0.25
			if breit and absf(q + 0.25) < 4.4: # Verkehrsinsel in der Mitte
				continue
			strich.call(s * zebra - 1.5, q, s * zebra + 1.5, q + 0.5)
		# Haltlinie auf der rechten Spur: nach +u fahrend liegt rechts bei -q (längs) oder +q (quer)
		var innen_q := 4.75 if breit else 0.12
		var rechts := s if quer else -s
		var weit := halb - 0.15 if quer else halb - 2.15
		strich.call(s * halt - 0.2, minf(rechts * innen_q, rechts * weit), s * halt + 0.2, maxf(rechts * innen_q, rechts * weit))
		if breit:
			continue
		strich.call(minf(s * (halt - 9.0), s * (halt - 0.2)), -0.06, maxf(s * (halt - 9.0), s * (halt - 0.2)), 0.06) # vor der Kreuzung durchgezogen
	var u: float = -(enden[-1.0] - 6.3) + 12.0
	while not breit and u + 3.0 < enden[1.0] - 16.3:
		strich.call(u, -0.06, u + 3.0, 0.06)
		u += 6.0
	for s: int in [1, -1]:
		if t[4 if s > 0 else 5] == "0":
			continue
		var kante := halb - 2.05
		for q0: Array in teilung(l * 2.0)[1]:
			var q := [maxf(q0[0], 10.0 - enden[-1.0] - (0.8 if l > 35.0 else 5.0)), minf(q0[1], enden[1.0] - 10.0 + (0.8 if l > 35.0 else 5.0))]
			strich.call(q[0], minf(s * kante, s * (kante + 0.10)), q[1], maxf(s * kante, s * (kante + 0.10)))
			for i in 4:
				var x := lerpf(q0[0], q0[1], i / 3.0)
				if x < q[0] - 0.1 or x > q[1] + 0.1:
					continue
				strich.call(x - 0.05, minf(s * kante, s * halb), x + 0.05, maxf(s * kante, s * halb))
	var linien := _gerade(st.commit())
	netz.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, linien.surface_get_arrays(0))
	netz.surface_set_material(1, StadtStrassenMaterial.get_mat("markierung"))
	return netz


## Asphalt unter der Kreuzung bis hinter die runden Ecken der Gehwege, knapp unter den Straßenstücken.
static func _kreuzungsnetz(hy: float, hx: float) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for q: Array in [[-1, -1], [1, -1], [-1, 1], [-1, 1], [1, -1], [1, 1]]:
		st.set_normal(Vector3.UP)
		st.set_color(Color(0.1, 0.55, 0.25))
		st.set_uv(Vector2(q[0] * (hx + 3.2), q[1] * (hy + 3.2)))
		st.add_vertex(Vector3(q[0] * (hx + 3.2), (F_ALLEE if hy > 5.5 else F) - 0.009, q[1] * (hy + 3.2)))
	var m := _gerade(st.commit())
	m.surface_set_material(0, StadtRand.belag())
	return m


## Sorgt dafür, dass alle Dreiecke eines ebenen Netzes nach oben zeigen.
static func _gerade(m: ArrayMesh) -> ArrayMesh:
	var a := m.surface_get_arrays(0)
	var p: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
	if ix.is_empty():
		for i in p.size():
			ix.append(i)
	for i in range(0, ix.size(), 3):
		if (p[ix[i + 1]] - p[ix[i]]).cross(p[ix[i + 2]] - p[ix[i]]).y > 0.0:
			var k := ix[i + 1]
			ix[i + 1] = ix[i + 2]
			ix[i + 2] = k
	a[Mesh.ARRAY_INDEX] = ix
	var neu := ArrayMesh.new()
	neu.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return neu


## Bauminseln [u] und Parkabschnitte [von, bis] zu je drei Plätzen entlang eines Straßenstücks.
static func teilung(l: float) -> Array:
	if l < 70.0:
		return [[-17.6, 0.0, 17.6], [[-16.4, -1.2], [1.2, 16.4]]]
	return [[-27.0, -9.0, 9.0, 27.0], [[-25.8, -10.2], [-7.8, 7.8], [10.2, 25.8]]]


# --- Ausstattung ----------------------------------------------------------------------------------------
## Lage neben einer Längsstraße: u entlang x, q Abstand von der Straßenmitte zur Seite s. Vorn (-z im Modell: +y) ... deg 0 schaut zur Straße.
func _an(e: Dictionary, s: int, u: float, q: float, z: float, deg := 0.0) -> Transform3D:
	# Modelle schauen mit der Front nach +z (Blender -y). Auf der Nordseite (s = 1) liegt die Straße bei +z.
	return Transform3D(Basis(Vector3.UP, deg_to_rad(deg) + (0.0 if s > 0 else PI)), StadtPlatz.v(e.x + u * s, e.y + s * q, z))


func _ausstatten(e: Dictionary) -> void:
	if e.quer:
		_querstrasse(e)
		return
	var allee: bool = e.y == ALLEE
	if allee and absf(e.x) < 60.0:
		return
	var halb := 6.0 if allee else 5.0
	var f := F_ALLEE if allee else F
	for s: int in e.seiten:
		var b: Dictionary = e.seiten[s]
		if b.art == FREMD:
			continue
		var park := halb - 1.02
		var weg := halb + 0.55 # Zone für Laternen und Möbel, vom Straßenmittelpunkt
		var haus := halb + 2.62 # vor den Fassaden
		var teil := teilung(e.l)
		var frei := func(u: float) -> bool: return halbe(e.x + signf(u * s) * e.l / 2.0) < 4.0 or absf(u) < 20.8 # Platz für den Übergang an der Bahnstraße
		for u: float in teil[0]:
			if not frei.call(u):
				continue
			_lege("beetrahmen", _an(e, s, u, park, f))
			var lage := _an(e, s, u, park, 0.0).origin
			o._fernbaum(o._baumart(e.x), lage.x, -lage.z, fake, rng.randf_range(0.60, 0.82))
			for i in 5:
				_busch(["lorbeer", "buchskugel", "hartriegel", "agave_blau", "buchskugel"][rng.randi() % 5], lage.x + [-0.8, 0.75, -0.7, 0.8, 0.1][i], -lage.z + [-0.6, -0.55, 0.6, 0.6, -0.68][i], 0.05, rng.randf_range(0.38, 0.55))
		var podeste := 0
		var plaetze_ := 0
		for q: Array in teil[1]:
			for i in 3:
				var u: float = lerpf(q[0], q[1], (i + 0.5) / 3.0)
				if not frei.call(u):
					continue
				plaetze_ += 1
				var z := rng.randf()
				if b.art == HAEUSER and podeste == 0 and z < 0.12 and not allee:
					podeste += 1
					_podest(e, s, u, park, f)
				elif z < 0.20:
					_raeder(e, s, u, park, f)
				elif z < 0.86 and not "autos" in StadtPlatz.ohne:
					_auto(_an(e, s, u + rng.randf_range(-0.25, 0.25), park + rng.randf_range(-0.05, 0.10), f, 90.0))
		for u: float in ([-15.0, 15.0] if e.l < 70.0 else [-18.0, 18.0]) if not allee else [-18.0, 0.0, 18.0]:
			_laterne(_an(e, s, u, weg - 0.05, G))
		_lege("parkuhr", _an(e, s, 1.6, weg - 0.1, G, 180.0))
		for u: float in [-21.5, 12.0]:
			if absf(u) < e.l / 2.0 - 14.0:
				_lege("eimer", _an(e, s, u, weg - 0.1, G))
		for i in 2:
			var u: float = [-13.0, 7.2][i]
			if rng.randf() < 0.55:
				_lege("bank", _an(e, s, u, weg + 0.02, G, 180.0))
				var sitz := _an(e, s, u, weg + 0.02, G, 180.0)
				sitze.append([sitz * Vector3(rng.randf_range(-0.4, 0.4), 0, -0.10), sitz.basis.get_euler().y, "sitzen_handy" if rng.randf() < 0.4 else "sitzen"])
		var klein: String = ["hydrant", "briefkasten", "zeitung", "kasten", ""][rng.randi() % 5]
		if klein != "":
			_lege(klein, _an(e, s, 24.0 if e.l > 70.0 else 9.0, weg - 0.05, G, 180.0))
		if rng.randf() < 0.5:
			_lege("gulli", _an(e, s, rng.randf_range(-20, 20), 1.5, f + 0.004))
		if b.art == HAEUSER:
			_vor_haeusern(e, s, haus, b)
		if allee and absf(e.x) > 60.0 and s == 1 or (b.art in [PARK, STADTPARK] and s == -1):
			pass


## Vor den Fassaden: Cafétische, Aufsteller, Kübel.
func _vor_haeusern(e: Dictionary, s: int, haus: float, b: Dictionary) -> void:
	var mitte: float = (b.c.x - e.x) * s
	var u: float = mitte - b.hb + 6.0
	while u < mitte + b.hb - 7.0:
		var z := rng.randf()
		if z < 0.20: # Café: Reihe kleiner Tische an der Hauswand
			var stuhl: String = ["schalenstuhl_sitz_senf", "schalenstuhl_sitz_tuerkis", "schalenstuhl_sitz_koralle", "schalenstuhl_sitz_petrol"][rng.randi() % 4]
			for i in 3:
				var t := u + i * 1.95
				_lege("bistrotisch", _an(e, s, t, haus, G))
				for k: float in [-1.0, 1.0]:
					var l := _an(e, s, t + k * 0.62, haus, G, 90.0 * k + rng.randf_range(-14, 14))
					_lege(stuhl, l)
					if rng.randf() < 0.5:
						sitze.append([l.origin, l.basis.get_euler().y, "sitzen"])
			_lege(["aufsteller_sp_brot", "aufsteller_sp_saft", "aufsteller_sp_beeren", "aufsteller_sp_ernte"][rng.randi() % 4], _an(e, s, u - 1.5, haus - 0.25, G, 60.0))
			u += 8.0
		elif z < 0.55:
			for k: float in [-0.95, 0.95]:
				var l := _an(e, s, u + k, haus + 0.05, G)
				_lege("kl_kuebel", l)
				_busch("buchskugel" if rng.randf() < 0.6 else "lorbeer", l.origin.x, -l.origin.z, G + 0.45, 0.42)
			u += 6.5
		elif z < 0.68:
			_lege(["aufsteller_sp_brot", "aufsteller_sp_saft", "aufsteller_sp_beeren", "aufsteller_sp_ernte"][rng.randi() % 4], _an(e, s, u, haus - 0.2, G, 90.0 * (1 if rng.randf() < 0.5 else -1)))
			u += 5.0
		else:
			u += 5.5


## Straßencafé auf einem Holzdeck im Parkstreifen.
func _podest(e: Dictionary, s: int, u: float, park: float, f: float) -> void:
	_lege("podest", _an(e, s, u, park, f + 0.02))
	var farbe := rng.randi() % 5
	for k: float in [-1.15, 1.15]:
		var m := _an(e, s, u + k, park + 0.22, f + 0.15)
		_lege("bistrotisch", m)
		for w: float in [-90.0, 90.0]:
			var l := _an(e, s, u + k + (0.60 if w > 0.0 else -0.60), park + 0.22, f + 0.15, w + rng.randf_range(-12, 12))
			_lege("schalenstuhl_sitz_" + ["senf", "tuerkis", "koralle", "petrol", "tuerkis"][farbe], l)
			if rng.randf() < 0.75:
				sitze.append([l.origin, l.basis.get_euler().y, "sitzen"])
	_lege("sonnenschirm|%d" % farbe, _an(e, s, u, park - 0.02, f + 0.13))
	for i in 7: # Pflanzen in den Kästen zur Straße
		var p := _an(e, s, u - 2.25 + i * 0.75, park - 0.80, 0)
		_busch(["buchskugel", "lorbeer", "hartriegel"][i % 3], p.origin.x, -p.origin.z, f + 0.62, rng.randf_range(0.32, 0.42))


## Abgestellte Räder an Bügeln auf einem Parkplatz.
func _raeder(e: Dictionary, s: int, u: float, park: float, f: float) -> void:
	for i in 5:
		var x := u - 1.9 + i * 0.95
		_lege("fahrradbuegel", _an(e, s, x, park, f, 90.0))
		for k: float in [-0.22, 0.22]:
			if rng.randf() < 0.55:
				var l := _an(e, s, x + k, park + rng.randf_range(-0.1, 0.1), f, 180.0 if rng.randf() < 0.3 else 0.0)
				l.basis = l.basis * Basis(Vector3.BACK, rng.randf_range(0.02, 0.07))
				_lege("fahrrad_rad_" + ["blau", "gruen", "rot", "weiss", "orange"][rng.randi() % 5], l)


func _querstrasse(e: Dictionary) -> void:
	for s: int in e.seiten:
		var b: Dictionary = e.seiten[s]
		if b.art == FREMD:
			continue
		var ort := func(y: float, tief: float) -> Vector2: return Vector2(e.x + s * (halbe(e.x) + tief), e.y + y)
		for y: float in [-9.0 * s, 13.0 * s]:
			var p: Vector2 = ort.call(y, 0.5)
			_laterne(Transform3D(Basis.IDENTITY, StadtPlatz.v(p.x, p.y, G)))
		var p: Vector2 = ort.call(2.5 * s, 0.42)
		_lege("eimer", Transform3D(Basis.IDENTITY, StadtPlatz.v(p.x, p.y, G)))
		if rng.randf() < 0.5: # Räder längs am Bordstein
			for i in rng.randi_range(2, 4):
				var r: Vector2 = ort.call(-4.0 * s + i * 1.9, 0.42)
				_lege("fahrrad_rad_" + ["blau", "gruen", "rot", "weiss", "orange"][rng.randi() % 5], Transform3D(Basis(Vector3.BACK, 0.05), StadtPlatz.v(r.x, r.y, G)))
	if halbe(e.x) > 4.0 and not e.y in BAHNHALTE:
		_mittelstreifen(e)
	if rng.randf() < 0.4:
		_lege("gulli", Transform3D(Basis.IDENTITY, StadtPlatz.v(e.x + halbe(e.x) - 1.5, e.y + rng.randf_range(-15, 15), F)))


## Bepflanzter Streifen unter der Hochbahn, 9,2 m breit; die Pfeiler der Bahn stehen mitten darin.
func _mittelstreifen(e: Dictionary) -> void:
	_lege("streifen", Transform3D(Basis.IDENTITY, StadtPlatz.v(e.x, e.y, F)))
	_huelle(StadtPlatz.v(e.x, e.y, F + 0.02), Vector3(9.2, 0.16, 36.0))
	for i in 17:
		for x: float in [-3.4, -2.3, 2.3, 3.4]:
			if rng.randf() < 0.8:
				_busch(["lorbeer", "buchskugel", "hartriegel", "agave_blau"][rng.randi() % 4], e.x + x + rng.randf_range(-0.3, 0.3), e.y - 16.8 + i * 2.1 + rng.randf_range(-0.4, 0.4), F + 0.08, rng.randf_range(0.4, 0.7))


func _kreuzung(k: Array) -> void:
	var m: Vector2 = k[0]
	var hx: float = k[1]
	var hy: float = k[2]
	_lege("kreuz|%d|%d" % [int(hy), int(hx)], Transform3D(Basis.IDENTITY, StadtPlatz.v(m.x, m.y, 0)))
	for w in 4: # Fahrtrichtung: 0 nach +y, 1 nach -x, 2 nach -y, 3 nach +x (Drehung um w * 90 Grad)
		var quer := w % 2 == 0
		var vor := Vector2(0, 1).rotated(w * PI / 2.0)
		var rechts := vor.rotated(-PI / 2.0)
		var p := m - vor * ((hy if quer else hx) + 6.6) + rechts * ((hx if quer else hy) + 0.55)
		if _gehweg_bei(p):
			_lege("ampel", Transform3D(Basis(Vector3.UP, w * PI / 2.0), StadtPlatz.v(p.x, p.y, G)), Color(1.0 if quer else 0.0, k[3], 0))
		# Fußgängersignal: der Übergang quert die Straße in Richtung vor
		for r: float in [-1.0, 1.0]:
			var q := m + vor * ((hy if quer else hx) + 0.45) + rechts * r * ((hx if quer else hy) + 3.6 + 1.75)
			if _gehweg_bei(q):
				_lege("fussampel", Transform3D(Basis(Vector3.UP, w * PI / 2.0), StadtPlatz.v(q.x, q.y, G)), Color(1.0 if quer else 0.0, k[3], 0))


func _gehweg_bei(p: Vector2) -> bool:
	for k: Vector2i in bloecke:
		var b: Dictionary = bloecke[k]
		if absf(p.x - b.c.x) < b.hb and absf(p.y - b.c.y) < HT:
			return true
	return false


func _laterne(t: Transform3D) -> void:
	_lege("laterne", t)
	laternen.append(t.origin + Vector3(0, 4.6, 0))
	_lege("lichtkreis", Transform3D(Basis.IDENTITY, Vector3(t.origin.x, G + 0.02, t.origin.z)))


func _busch(art: String, x: float, y: float, z: float, s: float) -> void:
	_lege("busch|" + art, Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * s), StadtPlatz.v(x, y, z)))


func _auto(t: Transform3D) -> void:
	var modell: String = AUTOS[rng.randi() % AUTOS.size()]
	_lege("auto|" + modell, t, Color(0, 0, 0, rng.randi() % 11))


# --- Stapel ---------------------------------------------------------------------------------------------
func _lege(teil: String, lage: Transform3D, wert := Color(0, 0, 0)) -> void:
	var z := 120.0 if teil.begins_with("auto") or teil.begins_with("strasse") or teil.begins_with("kreuz") or teil.begins_with("weg_") or teil == "lichtkreis" else ZELLE
	var k := "%s@%d,%d" % [teil, floori(lage.origin.x / z), floori(lage.origin.z / z)]
	if not _stapel.has(k):
		_stapel[k] = []
	_stapel[k].append([lage, wert])
	var d: Dictionary = TEILE.get(teil.get_slice("|", 0), {})
	if d.has("koll"):
		_huelle(lage * (d.koll[1] as Vector3), d.koll[0], lage.basis.orthonormalized())


## Kollision als Quader; alle Quader eines Feldes teilen sich einen Körper.
func _huelle(mitte: Vector3, mass: Vector3, dreh := Basis.IDENTITY) -> void:
	var k := Vector2i(floori(mitte.x / 80.0), floori(mitte.z / 80.0))
	if not _huellen.has(k):
		var n := StaticBody3D.new()
		n.position = Vector3((k.x + 0.5) * 80.0, 0, (k.y + 0.5) * 80.0)
		_huellen[k] = n
	if not _formen.has(mass):
		_formen[mass] = BoxShape3D.new()
		(_formen[mass] as BoxShape3D).size = mass
	var b: StaticBody3D = _huellen[k]
	var e := b.create_shape_owner(b)
	b.shape_owner_set_transform(e, Transform3D(dreh, mitte - b.position))
	b.shape_owner_add_shape(e, _formen[mass])


## Zweiter Durchgang, wenn Uhr und Platz stehen: stellt alle Stapel auf.
func stelle(zeit: StadtTageszeit) -> void:
	StadtViertelMaterial.zeit = zeit
	for k: Vector2i in _huellen:
		o.add_child(_huellen[k])
	for k: String in _stapel:
		var teil := k.get_slice("@", 0)
		var art := teil.get_slice("|", 0)
		if art == "auto":
			_stelle_autos(teil.get_slice("|", 1), _stapel[k])
			continue
		if art == "busch":
			var stufen := StadtPflanzen.netze(teil.get_slice("|", 1))
			_mm(stufen[1], _stapel[k], 40.0, true, 0.0)
			_mm(_kugel_fern(stufen[2]) if teil.ends_with("buchskugel") else stufen[2], _stapel[k], 220.0, false, 40.0)
			continue
		var d: Dictionary = TEILE.get(art, {"weit": 0.0, "schatten": false} if art in ["strasse", "weg_feld", "weg_mitte", "weg_bahn", "weg_park", "saum", "kreuz", "streifen"] else {"weit": 0.0, "schatten": false} if art == "lichtkreis" else {"weit": 110.0})
		_mm(netz(teil), _stapel[k], d.weit, d.get("schatten", true), 0.0)
	_stapel.clear()


## Buchskugel für die Ferne: wenige große Blätter; der Kern wird blattgrün, sonst sieht sie wie ein schwarzer Ball aus.
static func _kugel_fern(netz_: ArrayMesh) -> Mesh:
	if not _netze.has("kugel_fern"):
		var m := StadtPflanzen._duenn(netz_).duplicate() as ArrayMesh
		for i in m.get_surface_count():
			if m.surface_get_array_len(i) <= 1000:
				var gruen_ := StandardMaterial3D.new()
				gruen_.albedo_color = Color(0.13, 0.22, 0.06)
				gruen_.roughness = 0.9
				m.surface_set_material(i, gruen_)
		_netze["kugel_fern"] = m
	return _netze["kugel_fern"]


func _mm(mesh: Mesh, lagen: Array, weit: float, schatten: bool, ab: float) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = mesh
	mm.instance_count = lagen.size()
	for i in lagen.size():
		mm.set_instance_transform(i, lagen[i][0])
		mm.set_instance_custom_data(i, lagen[i][1])
	var g := MultiMeshInstance3D.new()
	g.multimesh = mm
	g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if schatten else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	g.visibility_range_begin = ab
	g.visibility_range_end = weit
	g.lod_bias = 0.7
	o.add_child(g)
	return g


func _stelle_autos(modell: String, lagen: Array) -> void:
	var farben: Array = StadtStrassenAuto.TRANSPORTER if modell == "mercedes_sprinter" else StadtStrassenAuto.FARBEN
	var bau := StadtStrassenAuto.bauteile(modell)
	var key := "auto|" + modell
	if not _netze.has(key):
		var m := (bau.fern as Mesh).duplicate() as Mesh
		var stoff := ShaderMaterial.new()
		stoff.shader = load("res://src/shaders/fernauto_stapel.gdshader")
		m.surface_set_material(0, stoff)
		_netze[key] = m
	var liste := lagen.map(func(q: Array) -> Array: return [q[0], (farben[int(q[1].a) % farben.size()] as Color).srgb_to_linear()])
	var g := _mm(_netze[key], liste, 900.0, true, 0.0)
	for i in lagen.size():
		var farbe := int(lagen[i][1].a) % farben.size()
		StadtNah.melde(g.multimesh, i, lagen[i][0], 50.0, "%s|%d" % [key, farbe], _auto_nah.bind(modell, farbe))
		_huelle_auto(lagen[i][0], bau.masse)


func _huelle_auto(t: Transform3D, masse: Vector3) -> void:
	var k := Vector2i(floori(t.origin.x / 80.0), floori(t.origin.z / 80.0))
	var neu := not _huellen.has(k)
	_huelle(t.origin + Vector3(0, masse.y / 2.0, 0), masse, t.basis)
	if neu:
		o.add_child(_huellen[k])


static func _auto_nah(modell: String, farbe: int) -> Node3D:
	return StadtStrassenAuto.new(modell, farbe)


# --- Netze ----------------------------------------------------------------------------------------------
static var _quelle: Node3D

static func netz(teil: String) -> Mesh:
	if _netze.has(teil):
		return _netze[teil]
	var art := teil.get_slice("|", 0)
	var m: Mesh
	match art:
		"strasse":
			m = _strassennetz(teil)
		"streifen":
			m = _streifennetz()
		"weg_feld", "weg_mitte", "weg_bahn", "weg_park":
			m = _wegnetz(HB_MITTE if art == "weg_mitte" else HB - 3.5 if art == "weg_bahn" else HB, 55.0 if art == "weg_park" else HT, art != "weg_park")
			m.surface_set_material(0, gehweg())
		"kreuz":
			m = _kreuzungsnetz(float(teil.get_slice("|", 1)), float(teil.get_slice("|", 2)))
		"saum":
			m = _saumnetz()
		"lichtkreis":
			var p := PlaneMesh.new()
			p.size = Vector2(17, 17)
			p.material = lichtkreis()
			m = p
		"eimer":
			m = _eimernetz()
		"blume":
			m = _modellnetz(art, {"modell": teil.get_slice("|", 1)})
		_:
			var d: Dictionary = TEILE.get(art, {})
			if d.has("modell"):
				m = _modellnetz(art, d)
			elif d.has("strand"):
				m = _faerbe((load("res://assets/haus/strand.glb") as PackedScene).instantiate(), art, StadtKueste.TUCH[int(teil.get_slice("|", 1))])
			else:
				if _quelle == null:
					_quelle = (load("res://assets/haus/viertel.glb") as PackedScene).instantiate() as Node3D
				m = _faerbe(_quelle, art, StadtKueste.TUCH[int(teil.get_slice("|", 1))] if d.has("farben") else [])
	_netze[teil] = m
	return m


static func lichtkreis() -> ShaderMaterial:
	if not _netze.has("stoff_licht"):
		var s := ShaderMaterial.new()
		s.shader = load("res://src/shaders/lichtkreis.gdshader")
		_netze["stoff_licht"] = s
	return _netze["stoff_licht"]


## Netz aus einer Modelldatei mit den Materialien der Stadt; tuch ersetzt stoff_a und stoff_b.
static func _faerbe(s: Node, name: String, tuch: Array) -> Mesh:
	var g := s.find_child(name, true, false) as MeshInstance3D
	if g == null:
		push_error("Teil fehlt in viertel.glb: " + name)
		return BoxMesh.new()
	var m := g.mesh.duplicate() as Mesh
	for i in m.get_surface_count():
		var n := m.surface_get_material(i).resource_name if m.surface_get_material(i) else ""
		if n in ["stoff_a", "stoff_b"]:
			var stoff := StadtMaterials.get_mat(tuch[0 if n == "stoff_a" else 1]).duplicate() as Material
			if stoff is BaseMaterial3D:
				(stoff as BaseMaterial3D).cull_mode = BaseMaterial3D.CULL_DISABLED
			m.surface_set_material(i, stoff)
		else:
			m.surface_set_material(i, StadtViertelMaterial.get_mat(n))
	return m


## Ein Poly-Haven-Modell als ein Netz, Fußpunkt in der Mitte unten.
static func _modellnetz(art: String, d: Dictionary) -> Mesh:
	var s := (load("res://assets/models/%s/%s.gltf" % [d.modell, d.modell]) as PackedScene).instantiate() as Node3D
	var teile := []
	var box := AABB()
	for m: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
		var n := String(m.name)
		if m.mesh == null or (d.has("ohne") and n.contains(d.ohne)) or (d.has("nur") and not (d.nur as Array).any(func(k: String) -> bool: return n.ends_with(k))):
			continue
		var t := m.transform
		var p := m.get_parent()
		while p != s and p is Node3D:
			t = (p as Node3D).transform * t
			p = p.get_parent()
		var b := t * m.mesh.get_aabb()
		box = b if teile.is_empty() else box.merge(b)
		teile.append([m.mesh, t])
	var k: float = d.get("masse", 1.0)
	var lage := Transform3D(Basis.from_scale(Vector3.ONE * k), Vector3(-box.get_center().x, -box.position.y, -box.get_center().z) * k)
	for q: Array in teile:
		q[1] = lage * (q[1] as Transform3D)
	var out := StadtStrassenAuto._vereint(teile, true)
	for i in out.get_surface_count():
		var stoff := out.surface_get_material(i) as BaseMaterial3D
		if art == "laterne" and stoff and (stoff.resource_name.ends_with("_bulb") or stoff.resource_name.ends_with("_glass")):
			var l := stoff.duplicate() as BaseMaterial3D
			l.emission_enabled = true
			l.emission = Color(1.0, 0.72, 0.42)
			StadtViertelMaterial.zeit.gluehen(l, 0.0, 14.0 if stoff.resource_name.ends_with("_bulb") else 2.6)
			out.surface_set_material(i, l)
	s.free()
	return out


## Mittelstreifen: Granitkante rundum, innen Rindenmulch.
static func _streifennetz() -> Mesh:
	var teile := []
	for q: Array in [[Vector3(0.2, 0.26, 36.0), Vector3(-4.5, -0.01, 0), "granit"], [Vector3(0.2, 0.26, 36.0), Vector3(4.5, -0.01, 0), "granit"], [Vector3(8.8, 0.26, 0.2), Vector3(0, -0.01, 17.9), "granit"], [Vector3(8.8, 0.26, 0.2), Vector3(0, -0.01, -17.9), "granit"], [Vector3(8.8, 0.2, 35.6), Vector3(0, -0.02, 0), "erde"]]:
		var b := BoxMesh.new()
		b.size = q[0]
		b.material = StadtMaterials.get_mat(q[2])
		teile.append([b, Transform3D(Basis.IDENTITY, q[1])])
	return StadtStrassenAuto._vereint(teile, false)


## Papierkorb wie auf dem Platz: Stahlzylinder mit Holzlatten und Deckelring.
static func _eimernetz() -> Mesh:
	var teile := []
	var stahl := StadtMaterials.get_mat("lack_anthrazit")
	for q: Array in [[0.215, 0.80, 0.44], [0.255, 0.035, 0.05], [0.262, 0.05, 0.845], [0.20, 0.045, 0.892]]:
		var c := CylinderMesh.new()
		c.top_radius = q[0]
		c.bottom_radius = q[0]
		c.height = q[1]
		c.radial_segments = 24
		c.rings = 1
		c.material = stahl
		teile.append([c, Transform3D(Basis.IDENTITY, Vector3(0, q[2], 0))])
	var latte := BoxMesh.new()
	latte.size = Vector3(0.058, 0.74, 0.020)
	latte.material = StadtMaterials.get_mat("laerche_dunkel")
	for i in 22:
		var b := Basis(Vector3.UP, TAU * i / 22.0)
		teile.append([latte, Transform3D(b, b.z * 0.238 + Vector3(0, 0.445, 0))])
	return StadtStrassenAuto._vereint(teile, false)


## Zwei Streifen Gehweg, x 36 bis 37 beiderseits eines fremden Grundstücks.
static func _saumnetz() -> Mesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for s: float in [-1.0, 1.0]:
		for q: Array in [[Vector3(s * 37, G, 25), Vector3(s * 37, G, -25), Vector3(s * 35.9, G, -25), Vector3(s * 35.9, G, 25), Vector3.UP], [Vector3(s * 37, G - 0.2, 25), Vector3(s * 37, G - 0.2, -25), Vector3(s * 37, G, -25), Vector3(s * 37, G, 25), Vector3(s, 0, 0)]]:
			for i: int in [0, 1, 2, 0, 2, 3]:
				st.set_normal(q[4])
				st.set_uv(Vector2(q[i].z, absf(s * 37 - q[i].x)))
				st.add_vertex(q[i])
	var m := _rechts(st)
	m.surface_set_material(0, gehweg())
	return m
