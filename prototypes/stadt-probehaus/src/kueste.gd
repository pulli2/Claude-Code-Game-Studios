class_name StadtKueste
extends RefCounted
## Küste der Stadt (auf der Karte im Süden): Uferstraße, Promenade mit Palmen, Strand mit Meer, zwei bewachsene Landzungen und die Ebene
## bis zu den Bergen.
## Maße in Stadtmetern (x Ost, y Nord, z Höhe). Das Meer liegt bei -x, die Allee trifft bei y -22 auf die Promenade.

const FRONT := -171.5 ## Hausfront der Strandzeile
const STRASSE := [-187.5, -175.5] ## Bordsteine der Uferstraße
const PROMENADE := [-204.5, -187.5]
const NORD := 584.0 ## Ende von Straße und Promenade
const SUED := -568.0
const WASSER := -1.55
const FAHRBAHN := -0.132
const LANDZUNGEN := [[-320.0, 1010.0, 340.0, 320.0, 105.0], [-350.0, -960.0, 340.0, 260.0, 88.0]] ## Mitte x, y, Halbachsen, Höhe
const LAND_ENDE := 3400.0 ## so weit reichen Küste und Ebene längs der Küste
const LAND_OST := -0.10 ## Höhe der Ebene, wo die Berge anschließen
const BAHNHOF := [Vector2i(-105, 309), Vector2i(-105, -353)] ## frei gehaltene Baufelder für die zwei Strandstationen
const BODEN := -0.06 ## Höhe des Rasens neben dem Weg
const WEG_X := -195.1
const ZUGANG := [[-22.0, 13.0], [99.0, 5.0], [219.0, 5.0], [339.0, 5.0], [459.0, 5.0], [-143.0, 5.0], [-263.0, 5.0], [-383.0, 5.0], [-503.0, 5.0]] ## Durchgänge zum Strand: Mitte y, Breite
const TUERME := [14.0, 170.0, -200.0, -360.0, 370.0] ## Rettungstürme
const BAR := Vector2(-222.0, -40.0) ## Strandbar, 10,7 m längs der Küste, Front zum Meer
const HAEUSER := ["hotel", "brasserie", "wein", "apotheke", "uhren", "hotel", "friseur", "brasserie", "buch", "kino", "spielzeug", "wein", "blumen"]

static var _rausch: FastNoiseLite

var o: StadtOrt
var p: StadtPlatz
var rng := RandomNumberGenerator.new()


func _init(ort: StadtOrt, platz: StadtPlatz) -> void:
	o = ort
	p = platz
	rng.seed = 21
	_strasse()
	_promenade()
	_strand()
	_strandleben()
	_land()
	if not "gruen" in StadtPlatz.ohne:
		_palmen()
		_duenen()
		_felsen()
		_allee()
	if not "lampen" in StadtPlatz.ohne:
		_moebel()
	if not "autos" in StadtPlatz.ohne:
		_parker()
	if not "leute" in StadtPlatz.ohne and not "passanten" in StadtPlatz.ohne:
		_leute()


static func v(x: float, y: float, z: float) -> Vector3:
	return Vector3(x, z, -y)


static func rausch(x: float, y: float, f := 1.0) -> float:
	if _rausch == null:
		_rausch = FastNoiseLite.new()
		_rausch.frequency = 0.05
		_rausch.seed = 3
	return _rausch.get_noise_2d(x * f, y * f)


# --- Gelände ------------------------------------------------------------------------------------------
## x-Lage der Wasserlinie. An den Landzungen im Norden und Süden schwingt die Küste nach Westen aus.
static func bucht(y: float) -> float:
	return -250.0 - 300.0 * smoothstep(480.0, 1000.0, y) - 330.0 * smoothstep(-480.0, -1100.0, y) - 130.0 * smoothstep(1300.0, 3200.0, absf(y)) - 14.0 * sin(y * 0.006 + 0.4) * smoothstep(60.0, 260.0, absf(y))


static func ufer(y: float) -> float:
	return bucht(y) + 3.4 * rausch(y, 7.0, 0.55) + 1.1 * sin(y * 0.27 + 0.8) + 0.5 * sin(y * 0.71)


## Höhe über der Stadtebene, 0 = eben. Nur die zwei Landzungen beiderseits der Bucht ragen auf; die Berge ab x 2170 baut
## das Skigebiet (src/berge.gd). Wo es ansteigt, stehen keine Häuserblöcke.
static func huegel(x: float, y: float) -> float:
	var h := 0.0
	for q: Array in LANDZUNGEN:
		var r := Vector2((x - q[0]) / q[2], (y - q[1]) / q[3]).length()
		if r < 1.0:
			h = maxf(h, q[4] * pow(1.0 - r * r, 1.6))
	# Bewaldete Hügel schließen die Karte im Osten (y klein) und Westen ab
	var ost := smoothstep(lerpf(2690.0, 3010.0, smoothstep(300.0, 0.0, x)), 3300.0, -y + 90.0 * rausch(x, 5.0, 0.05))
	var west := smoothstep(2360.0, 2950.0, y + 90.0 * rausch(x, 15.0, 0.05))
	h = maxf(h, maxf(ost, west) * 130.0 * smoothstep(bucht(y) + 60.0, bucht(y) + 420.0, x))
	if h <= 0.0:
		return 0.0
	var grat := 1.0 - absf(rausch(x, y, 0.045)) * 1.7 # Kämme und Täler
	return h * (0.55 + 0.55 * grat) + minf(h, 30.0) * 0.22 * rausch(x, y, 0.22) + minf(h, 12.0) * 0.10 * rausch(x, y, 0.8)


## Höhe der Ebene hinter der Küste: knapp unter den Straßen, zu den Bergen hin auf -0,10 m.
static func ebene(x: float, y: float) -> float:
	return huegel(x, y) + lerpf(-0.20, LAND_OST, smoothstep(1350.0, 1700.0, x))


## Höhe von Strand und Küstenland westlich der Uferstraße.
static func land(x: float, y: float) -> float:
	var d := x - ufer(y)
	var h := WASSER + (maxf(d * 0.085, -6.0) if d < 0.0 else 1.62 * (1.0 - exp(-d * 0.045)))
	if d > 0.0 and absf(y) < 640.0 and x < PROMENADE[0]: # flache Dünen zwischen Strand und Promenade, frei an den Durchgängen
		var band := smoothstep(-227.0, -217.0, x) * smoothstep(-204.6, -208.5, x)
		if band > 0.0:
			h += band * _duene(y) * maxf(0.0, rausch(x, y, 1.0) + 0.42) * 1.35
		h += (rausch(x, y, 13.0) * 0.045 + rausch(x + 9.0, y, 29.0) * 0.030) * smoothstep(4.0, 8.0, d)
		h = lerpf(h, -0.15, smoothstep(-207.0, -204.6, x) * smoothstep(20.0, 30.0, d))
	h += rausch(x, y, 2.5) * 0.035
	var f := huegel(x, y)
	if f > 0.0:
		h += f * smoothstep(3.0, 85.0, d) + 2.2 * maxf(0.0, rausch(x, y, 0.9) + 0.2) * smoothstep(4.0, 16.0, d) * smoothstep(1.0, 20.0, f)
	return h


static func _duene(y: float) -> float:
	var frei := 1.0
	for q: Array in ZUGANG:
		frei = minf(frei, smoothstep(q[1] * 0.5 + 0.5, q[1] * 0.5 + 8.0, absf(y - q[0])))
	frei = minf(frei, smoothstep(6.0, 13.0, absf(y - BAR.y)))
	return frei * smoothstep(-0.25, 0.15, rausch(y, 40.0, 0.25) + 0.12) * smoothstep(640.0, 560.0, absf(y))


## Netz aus nu x nv Feldern; ort(u, v) liefert den Punkt in Stadtmetern, farbe(x, y) die Mischung für den Shader.
func _netz(nu: int, nv: int, ort: Callable, farbe: Callable, stoff: Material, fest := false) -> MeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in nu + 1:
		for j in nv + 1:
			var q: Vector3 = ort.call(i / float(nu), j / float(nv))
			st.set_uv(Vector2(q.x, -q.y))
			st.set_color(farbe.call(q.x, q.y))
			st.add_vertex(v(q.x, q.y, q.z))
	for i in nu:
		for j in nv:
			var k := i * (nv + 1) + j
			for a: int in [k, k + nv + 1, k + 1, k + 1, k + nv + 1, k + nv + 2]:
				st.add_index(a)
	st.generate_normals()
	st.generate_tangents()
	var g := MeshInstance3D.new()
	g.mesh = st.commit()
	g.material_override = stoff
	g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	if fest:
		_fest(g.mesh)
	else:
		o.add_child(g)
	return g


func _fest(netz: Mesh) -> void:
	var form := netz.create_trimesh_shape()
	form.backface_collision = true
	o._static(form, Vector3.ZERO)


# --- Strand und Meer ----------------------------------------------------------------------------------
func _strand() -> void:
	var sand := StadtGelaende.sandstoff()
	var lage := func(x: float, y: float) -> Color: return Color(clampf((x - ufer(y) + 8.0) / 32.0, 0.0, 1.0), 0, 0)
	# [y von, y bis, Schritt längs, Felder quer]: vor der Allee fein, nach außen gröber
	for q: Array in [[-70.0, 30.0, 0.22, 230], [30.0, 130.0, 0.5, 130], [130.0, 250.0, 0.8, 90], [250.0, 420.0, 1.2, 64], [420.0, NORD, 1.6, 50], [-190.0, -70.0, 0.5, 130], [-330.0, -190.0, 0.9, 80], [SUED, -330.0, 1.5, 54]]:
		var ort := func(a: float, b: float) -> Vector3:
			var y := lerpf(q[0], q[1], a)
			var x := lerpf(bucht(y) - 34.0, PROMENADE[0] + 0.2, b)
			return Vector3(x, y, land(x, y))
		_netz(ceili((q[1] - q[0]) / q[2]), q[3], ort, lage, sand)
		_netz(ceili((q[1] - q[0]) / 1.5), 48, ort, lage, null, true) # gröberes Netz zum Laufen
	# Landzungen: Sandsaum, dahinter Gras und Buschland mit Hügeln
	var gruen := _bewuchs(Vector3(0.42, 0.50, 0.26), Vector3(1.05, 0.98, 0.86), "sand", 2.2)
	for q: Array in [[NORD, 1100.0, 5.0], [1100.0, 2100.0, 10.0], [2100.0, LAND_ENDE, 18.0], [-1100.0, SUED, 5.0], [-2100.0, -1100.0, 10.0], [-LAND_ENDE, -2100.0, 18.0]]:
		var saum := func(a: float, b: float) -> Vector3:
			var y := lerpf(q[0], q[1], a)
			var x := bucht(y) + lerpf(-34.0, 24.0, b)
			return Vector3(x, y, land(x, y))
		var hinter := func(a: float, b: float) -> Vector3:
			var y := lerpf(q[0], q[1], a)
			var x := lerpf(bucht(y) + 23.0, -134.0, pow(b, 1.25))
			return Vector3(x, y, lerpf(land(x, y) - 0.05, ebene(x, y) - 0.01, smoothstep(-190.0, -134.0, x)))
		var n := ceili((q[1] - q[0]) / q[2])
		var misch := func(x: float, y: float) -> Color:
			return Color(clampf(1.0 - smoothstep(26.0, 52.0, x - ufer(y) + 26.0 * rausch(x, y, 0.8)) + maxf(0.0, rausch(x, y, 0.5)) * 0.35, 0.0, 1.0), 0, 0)
		_netz(n, 24, saum, lage, sand)
		_netz(n, 60 if q[2] < 6.0 else 36, hinter, misch, gruen)
		if q[2] < 6.0:
			_netz(n, 14, saum, lage, null, true)
			_netz(n, 40, hinter, misch, null, true)
	# Meer: Uferlinie und Tiefe im Rahmen des Strandnetzes (x längs = Nord, z zur Landseite = Ost)
	var tiefe := func(l: float, z: float) -> float: return land(z, l) - WASSER + StadtGelaende.PEGEL
	var xs := PackedFloat32Array([0.0])
	while xs[-1] < 4200.0:
		var a := xs[-1]
		xs.append(a + (0.6 if a < 90.0 else 1.2 if a < 260.0 else 3.0 if a < 600.0 else 12.0 if a < 1500.0 else 250.0))
	var meer := StadtGelaende.meer(Rect2(-1900, -1400, 3800, 1400), tiefe, ufer, xs, 4300.0, bucht)
	meer.transform = Transform3D(Basis(Vector3.UP, PI / 2.0), Vector3(0, WASSER, 0))
	o.add_child(meer)
	# unsichtbare Grenze im hüfttiefen Wasser
	for y in range(-1100, 1100, 20):
		var a := Vector2(bucht(y) - 17.0, y)
		var b := Vector2(bucht(y + 20.0) - 17.0, y + 20.0)
		var s := BoxShape3D.new()
		s.size = Vector3(0.6, 8.0, a.distance_to(b) + 0.6)
		var m := (a + b) * 0.5
		o._static(s, v(m.x, m.y, 0.0), Basis(Vector3.UP, atan2(b.x - a.x, -(b.y - a.y))))


func _bewuchs(ton_a: Vector3, ton_b: Vector3, zweiter: String, mass: float) -> ShaderMaterial:
	var m := StadtGelaende.boden(Rect2(0, 0, 1, 1), 1.0, func(_x: float, _z: float) -> float: return 0.0, ["wiese", zweiter], [2.4, mass], [ton_a, ton_b])
	var stoff := m.material_override as ShaderMaterial
	m.free()
	return stoff


## Ebene bis zu den Bergen: Wiesen, Baumgruppen und lichte Wälder; zur Küste Pinien, landeinwärts Laub- und Nadelbäume.
func _land() -> void:
	var stoff := _bewuchs(Vector3(0.27, 0.50, 0.19), Vector3(0.24, 0.36, 0.15), "waldboden", 7.0)
	stoff.set_shader_parameter("a_mass", 5.0)
	var misch := func(x: float, y: float) -> Color: return Color(clampf(smoothstep(0.02, 0.25, _dicht(x, y)) * 0.8 + rausch(x, y, 0.4) * 0.22, 0.0, 1.0), 0, 0)
	for i in 8: # in Streifen, damit nur Sichtbares gezeichnet wird
		var a := lerpf(-LAND_ENDE, LAND_ENDE, i / 8.0)
		var ort := func(q: float, l: float) -> Vector3:
			var y := a + q * LAND_ENDE / 4.0
			var x := lerpf(-134.0, 2190.0, l)
			return Vector3(x, y, ebene(x, y))
		_netz(44, 116, ort, misch, stoff)
	if "gruen" in StadtPlatz.ohne:
		return
	var orte := {}
	var setze := func(nr: int, x: float, y: float, h: float, s: float) -> void:
		var k := "%d|%d,%d" % [nr, floori(x / 500.0), floori(y / 500.0)]
		if not orte.has(k):
			orte[k] = []
		orte[k].append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(s, s * rng.randf_range(0.9, 1.15), s)), v(x, y, h - 0.15 * s)))
	for i in 95000:
		var x := rng.randf_range(-130.0, 2180.0)
		var y := rng.randf_range(-LAND_ENDE, LAND_ENDE)
		if rng.randf() > 0.035 + smoothstep(0.02, 0.22, _dicht(x, y) + smoothstep(2.0, 30.0, huegel(x, y)) * 0.4) * 0.75 or not StadtRand.frei(x, y):
			continue
		if StadtRand.art(StadtRand.feld(x, y)) in [StadtRand.DICHT, StadtRand.GARTEN, StadtRand.EINZELN]:
			continue
		var nadel := smoothstep(700.0, 1900.0, x + 300.0 * rausch(x, y, 0.1))
		var nr := (6 if rng.randf() < 0.55 else 7) if rng.randf() < nadel else [5, 2, 0, 5, 1][rng.randi() % 5] as int
		setze.call(nr, x, y, ebene(x, y), rng.randf_range(0.8, 1.35))
	for i in 11000: # Küstenstreifen: Pinien und Kiefern
		var y := rng.randf_range(600.0, LAND_ENDE - 60.0) * (1.0 if i % 2 else -1.0)
		var x := rng.randf_range(bucht(y) + 34.0, -136.0)
		if absf(y) < 700.0 or not StadtRand.frei(x, y) or _dicht(x, y) + smoothstep(1.0, 20.0, huegel(x, y)) * 0.45 < 0.12:
			continue
		setze.call(5 if rng.randf() < 0.7 else 7, x, y, land(x, y), rng.randf_range(0.7, 1.15))
	for k: String in orte:
		o.add_child(StadtFernbaum.stapel(int(k.get_slice("|", 0)), orte[k], rng))


## Dichte des Waldes, ab etwa 0,1 stehen Bäume beisammen.
static func _dicht(x: float, y: float) -> float:
	return rausch(x + 500.0, y, 0.11) + rausch(x, y + 300.0, 0.34) * 0.45


# --- Straße -------------------------------------------------------------------------------------------
func _strasse() -> void:
	var m := (StadtStrassenMaterial.get_mat("fahrbahn") as ShaderMaterial).duplicate() as ShaderMaterial
	m.set_shader_parameter("naesse", StadtPlatz.NAESSE + 0.17)
	var spuren := [-179.6, -183.2]
	var belag := func(x: float, y: float, quer: bool) -> Color:
		var spur := 0.0
		for mitte: float in ([-24.9, -21.1] if quer else spuren):
			for s: float in [-0.76, 0.76]:
				spur = maxf(spur, 1.0 - smoothstep(0.12, 0.62, absf((y if quer else x) - mitte - s)))
		var rand := 0.0 if quer else 1.0 - smoothstep(0.0, 1.1, minf(x - STRASSE[0], STRASSE[1] - x))
		return Color(spur, 0.45 + 0.2 * rausch(x * 0.1, y, 0.5), rand)
	for i in 12:
		var a := lerpf(SUED, NORD, i / 12.0)
		var b := lerpf(SUED, NORD, (i + 1) / 12.0)
		_netz(32, 42, func(u: float, w: float) -> Vector3: return Vector3(lerpf(STRASSE[0], STRASSE[1], w), lerpf(a, b, u), FAHRBAHN), func(x: float, y: float) -> Color: return belag.call(x, y, false), m)
	_netz(42, 10, func(u: float, w: float) -> Vector3: return Vector3(lerpf(STRASSE[1], -150.0, w), lerpf(-28.0, -16.0, u), FAHRBAHN), func(x: float, y: float) -> Color: return belag.call(x, y, true), m)
	var t := BoxShape3D.new()
	t.size = Vector3(48.0, 0.5, NORD - SUED)
	o._static(t, v(-165.0, (NORD + SUED) / 2.0, FAHRBAHN - 0.25))
	# Bordsteine: seeseitig durchgehend, an Zebrastreifen abgesenkt
	var y := SUED
	while y < NORD:
		var tief := false
		for z: float in _zebras():
			tief = tief or absf(y + 0.5 - z) < 2.4
		o.box(STRASSE[0] - 0.16, y + 0.005, -0.5, STRASSE[0], minf(y + (0.99 if absf(y) < 130.0 else 19.99), NORD), -0.105 if tief else -0.02, "granit", false)
		y += 1.0 if absf(y) < 129.9 else 20.0
	# Markierung
	p._linien = SurfaceTool.new()
	p._linien.begin(Mesh.PRIMITIVE_TRIANGLES)
	y = SUED + 4.0
	while y < NORD - 4.0:
		var frei := y < -13.0 and y > -34.0
		for z: float in _zebras():
			frei = frei or absf(y + 1.5 - z) < 4.8
		if not frei:
			p._strich(-181.46, y, -181.34, y + 3.0)
		y += 6.0
	for z: float in _zebras():
		for i in 12:
			p._strich(-187.1 + i * 0.98, z - 1.8, -186.6 + i * 0.98, z + 1.8)
		p._strich(-181.3, z - 4.2, -177.7, z - 3.8)
		p._strich(-185.0, z + 3.8, -181.5, z + 4.2)
	for s: Array in [[-177.86, -177.74, STRASSE[1]], [-185.06, -184.94, STRASSE[0]]]: # Parkstreifen
		for q: Array in _parkfelder():
			p._strich(s[0], q[0], s[1], q[1])
			var k: float = q[0]
			while k <= q[1] + 0.1:
				p._strich(minf(s[0], s[2]), k - 0.05, maxf(s[1], s[2]), k + 0.05)
				k += 5.6
	var l := MeshInstance3D.new()
	l.mesh = p._linien.commit()
	l.material_override = StadtStrassenMaterial.get_mat("markierung")
	l.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	o.add_child(l)


func _zebras() -> Array:
	return [-11.0, -34.0, 99.0, -143.0, 219.0, -263.0]


## Parkfelder entlang der Uferstraße zwischen den Querstraßen, je acht Plätze.
func _parkfelder() -> Array:
	var r := []
	for j in range(-9, 10):
		var a := 9.0 + 60.0 * j - 22.0 if j >= 0 else -53.0 + 60.0 * (j + 1) - 22.0
		if j == 0:
			a += 11.2
		var ende := a + 44.8 if j != 0 and j != -1 else a + 33.6
		if ende < NORD - 6.0 and a > SUED + 6.0:
			r.append([a, ende])
	return r


## Fahrwege für den Verkehr des Platzes: Uferstraße mit Abbiegern in die Allee; die Enden liegen in Querstraßen hinter Häusern.
static func fahrwege() -> Array:
	var bogen := func(mx: float, my: float, r: float, von: float, bis: float) -> Array:
		var q := []
		for i in 9:
			var w := deg_to_rad(lerpf(von, bis, i / 8.0))
			q.append_array([mx + cos(w) * r, my + sin(w) * r, FAHRBAHN])
		return q
	var linie := func(x0: float, y0: float, x1: float, y1: float) -> Array:
		var q := []
		var n := maxi(1, roundi(Vector2(x0, y0).distance_to(Vector2(x1, y1)) / 50.0))
		for i in n:
			q.append_array([lerpf(x0, x1, i / float(n)), lerpf(y0, y1, i / float(n)), FAHRBAHN])
		return q
	var west: Array = linie.call(700.0, -21.1, -172.0, -21.1)
	west += bogen.call(-172.0, -13.5, 7.6, -90.0, -180.0)
	west += linie.call(-179.6, -13.0, -179.6, 569.4)
	west += bogen.call(-172.0, 569.4, 7.6, 180.0, 90.0)
	west += linie.call(-171.0, 577.0, -60.0, 577.0)
	var ost: Array = linie.call(-60.0, -561.0, -172.0, -561.0)
	ost += bogen.call(-172.0, -553.4, 7.6, -90.0, -180.0)
	ost += linie.call(-179.6, -553.0, -179.6, -32.5)
	ost += bogen.call(-172.0, -32.5, 7.6, 180.0, 90.0)
	ost += linie.call(-171.0, -24.9, 700.0, -24.9)
	var sued: Array = linie.call(-60.0, 581.0, -175.2, 581.0)
	sued += bogen.call(-175.2, 573.0, 8.0, 90.0, 180.0)
	sued += linie.call(-183.2, 572.0, -183.2, -557.0)
	sued += bogen.call(-175.2, -557.0, 8.0, 180.0, 270.0)
	sued += linie.call(-174.0, -565.0, -60.0, -565.0)
	var r := []
	for q: Array in [["west", west, 58.0], ["ost", ost, 58.0], ["ufer", sued, 64.0]]:
		r.append({"name": q[0], "punkte": q[1], "tempo": 11.5, "halt": [], "abstand": q[2], "kurven": true})
	return r


func _parker() -> void:
	var i := 0
	for q: Array in _parkfelder():
		var y: float = q[0] + 2.8
		while y < q[1]:
			for s: int in [0, 1]:
				if rng.randf() < (0.72 if absf(y) < 260.0 else 0.5):
					i += 1
					var a := StadtStrassenAuto.new(["bmw_e30", "skoda_octavia", "skoda_octavia", "mercedes_sprinter"][rng.randi() % 4], i * 5 + s)
					a.position = v([-176.75, -186.25][s], y, FAHRBAHN)
					a.rotation.y = PI * s
					o.add_child(a)
					var form := BoxShape3D.new()
					form.size = Vector3(a.breite, a.hoehe, a.laenge)
					o._static(form, a.position + Vector3(0, a.hoehe / 2.0, 0))
			y += 5.6


# --- Promenade ----------------------------------------------------------------------------------------
## Abschnitte zwischen den Durchgängen: [y von, y bis]
func _abschnitte() -> Array:
	var z := ZUGANG.duplicate()
	z.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	var r := []
	var y := SUED
	for q: Array in z:
		r.append([y, q[0] - q[1] / 2.0])
		y = q[0] + q[1] / 2.0
	r.append([y, NORD])
	return r


static func _beet(x: float, y: float) -> float:
	var k := 0.0
	var i := roundf((y - 4.0) / 9.0) # Palmen alle 9 m
	var a := Vector2((x + 190.0) / 1.15, (y - 4.0 - i * 9.0) / 2.9)
	var b := Vector2((x + 201.2) / 1.45, (y + 0.5 - roundf((y + 0.5) / 9.0) * 9.0) / 3.3)
	k = maxf(1.0 - smoothstep(0.75, 1.15, a.length() + rausch(x, y, 9.0) * 0.18), 1.0 - smoothstep(0.75, 1.15, b.length() + rausch(x + 5.0, y, 9.0) * 0.18))
	return k


func _promenade() -> void:
	var platte := StadtPlatz.pflaster("weg")
	var h := func(x: float, z: float) -> float: return BODEN + 0.055 + rausch(x, z, 2.0) * 0.025
	var misch := func(x: float, z: float) -> float: return _beet(x, -z)
	for q: Array in _abschnitte():
		var a: float = q[0]
		var b: float = q[1]
		var nah := minf(absf(a + 22.0), absf(b + 22.0)) < 20.0
		for r: Array in [[-191.97, STRASSE[0] - 0.16], [-204.12, -198.23]]:
			var feld := Rect2(r[0], -b, r[1] - r[0], b - a)
			o.add_child(StadtGelaende.boden(feld, 0.4 if nah else 0.8, h, ["wiese", "erde"], [1.8, 1.6], [Vector3(0.24, 0.40, 0.17), Vector3(0.40, 0.42, 0.44)], misch))
			if nah and not "gruen" in StadtPlatz.ohne:
				var gras := Rect2(r[0] + 0.05, maxf(-b, -140.0), r[1] - r[0] - 0.1, minf(b, 140.0) - maxf(a, -140.0))
				o.add_child(StadtWiese.neu(gras, h, func(x: float, z: float) -> float: return (1.0 - _beet(x, -z) * 1.3) * (0.86 + rausch(x, z, 3.0) * 0.5), "rasen"))
		var teile := ceili((b - a) / 40.0)
		for i in teile:
			var l := (b - a) / teile
			var weg := StadtGelaende.weg(6.0, l, i + 1)
			weg.position = v(WEG_X, a + (i + 0.5) * l, BODEN + 0.012)
			o.add_child(weg)
		_mauer(a, b)
	for q: Array in ZUGANG: # gepflasterte Durchgänge mit flacher Stufe zum Sand
		p.klotz(PROMENADE[0] - 0.1, q[0] - q[1] / 2.0, -0.6, STRASSE[0] - 0.16, q[0] + q[1] / 2.0, -0.012, platte, false)
		o.box(PROMENADE[0] - 0.45, q[0] - q[1] / 2.0, -0.6, PROMENADE[0] - 0.1, q[0] + q[1] / 2.0, -0.006, "granit", false)
	for z: float in _zebras():
		if absf(z + 22.0) > 7.0 and absf(z + 22.0) < 20.0: # vom Zebrastreifen über den Grünstreifen auf den Weg
			p.klotz(-192.0, z - 1.9, -0.4, STRASSE[0] - 0.16, z + 1.9, 0.02, platte, false)
	var t := BoxShape3D.new()
	t.size = Vector3(PROMENADE[1] - PROMENADE[0], 0.6, NORD - SUED)
	o._static(t, v((PROMENADE[0] + PROMENADE[1]) / 2.0, (NORD + SUED) / 2.0, -0.32))


## Sitzmauer zum Strand: verputzter Sockel mit Granitabdeckung, Fugen alle 2 m.
func _mauer(a: float, b: float) -> void:
	var x: float = PROMENADE[0]
	o.box(x + 0.05, a, -0.8, x + 0.35, b, 0.36, "putz_neu_weiss", true)
	var platten := []
	var n := maxi(1, roundi((b - a) / 2.0))
	for i in n:
		platten.append(Transform3D(Basis.from_scale(Vector3(1, 1, (b - a) / n / 2.0)), v(x + 0.2, a + (i + 0.5) * (b - a) / n, 0.40)))
	var stein := BoxMesh.new()
	stein.size = Vector3(0.44, 0.08, 1.992)
	stein.material = StadtMaterials.get_mat("granit")
	(o as StadtZentrum)._instances(stein, platten, Transform3D.IDENTITY, 1.0, true)


func _stamm(x: float, y: float, z: float, r := 0.24) -> void:
	var s := CylinderShape3D.new()
	s.height = 3.0
	s.radius = r
	o._static(s, v(x, y, z + 1.4))


## Pflanze mit weiten Stufen: am Strand steht nichts davor.
func pflanze(art: String, x: float, y: float, z: float, s := 1.0, nah := 16.0, mittel := 60.0, ende := 0.0) -> void:
	var n := StadtPflanzen.neu(art)
	n.transform = Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * s), v(x, y, z))
	StadtPflanzen.sparsam(n, art, nah, mittel, ende)
	o.add_child(n)


func _frei(y: float, rand := 0.8) -> bool:
	for q: Array in ZUGANG:
		if absf(y - q[0]) < q[1] / 2.0 + rand:
			return false
	for z: float in _zebras():
		if absf(y - z) < 2.1 + rand:
			return false
	return y > SUED + 2.0 and y < NORD - 2.0


func _palmen() -> void:
	for i in range(-64, 66): # Reihe an der Straße: Fächerpalmen, am Strand Dattel- und Kokospalmen
		var y := 4.0 + i * 9.0
		var nah := absf(y + 22.0) < 150.0
		if _frei(y):
			pflanze("faecherpalme_a" if posmod(i, 3) else "faecherpalme_b", -190.0, y, BODEN - 0.02, rng.randf_range(0.94, 1.08))
			_stamm(-190.0, y, 0.0)
		for k in 3 if nah else 1:
			var yy: float = y + [2.0, -2.0, 1.3][k]
			if _frei(yy):
				pflanze(["zwergpalme", "agave_blau", "agave_bunt"][posmod(i + k, 3)], -190.0 + rng.randf_range(-0.6, 0.6), yy, BODEN, rng.randf_range(0.6, 0.85), 7.0, 22.0, 260.0)
		y -= 4.5
		if _frei(y, 1.2):
			var art: String = ["dattelpalme", "kokospalme_a", "kokospalme_c", "dattelpalme", "kokospalme_b"][posmod(i, 5)]
			pflanze(art, -201.2, y, BODEN - 0.05, rng.randf_range(0.88, 1.05))
			_stamm(-201.2, y, 0.0, 0.3)
		for k in 4 if nah else 1:
			var yy: float = y + [2.2, -2.3, 1.2, -1.2][k]
			if _frei(yy):
				pflanze(["agave_blau", "zwergpalme", "strandhafer_b", "agave_bunt"][posmod(i + k, 4)], -201.2 + rng.randf_range(-1.0, 1.0), yy, BODEN, rng.randf_range(0.7, 1.0), 7.0, 22.0, 260.0)
	# Gruppen auf dem Strand
	for q: Array in [[-44, 3], [-62, 2], [6, 3], [24, 2], [58, 3], [118, 3], [150, 2], [196, 3], [262, 3], [310, 2], [372, 3], [430, 3], [512, 3], [-98, 3], [-122, 2], [-176, 3], [-220, 3], [-292, 3], [-340, 2], [-420, 3], [-466, 3], [-530, 3]]:
		for i in q[1]:
			var y: float = q[0] + rng.randf_range(-5.0, 5.0)
			var x := rng.randf_range(-221.0, -209.0)
			var s := rng.randf_range(0.85, 1.12)
			var art: String = "kokospalme_" + ["a", "b", "c"][rng.randi() % 3]
			if _an_bar(x, y, 1.5):
				continue
			pflanze(art, x, y, land(x, y) - 0.10, s)
			_stamm(x, y, 0.0)


## Strandhafer, trockenes Gras und Agaven auf den Dünen; Spülsaum mit Muscheln und Steinchen.
func _duenen() -> void:
	var dichte := func(x: float, y: float) -> float:
		return _duene(y) * smoothstep(-226.0, -218.0, x) * smoothstep(-205.2, -207.5, x) * clampf((rausch(x, y, 1.0) + 0.12) * 3.0, 0.0, 1.0)
	for i in 5200:
		var y := rng.randf_range(-170.0, 150.0) if i % 3 else rng.randf_range(-540.0, 560.0)
		var x := rng.randf_range(-226.0, -205.5)
		if rng.randf() < float(dichte.call(x, y)) * 0.62:
			pflanze("strandhafer_" + ["a", "b", "c"][rng.randi() % 3], x, y, land(x, y) - 0.02, rng.randf_range(0.65, 1.15), 7.0, 24.0, 170.0)
	var h := func(x: float, z: float) -> float: return land(x, -z)
	o.add_child(StadtWiese.neu(Rect2(-226, -100, 21, 200), h, func(x: float, z: float) -> float: return float(dichte.call(x, -z)) * 0.32, "trocken"))
	for i in 700:
		var y := rng.randf_range(-75.0, 35.0)
		var x := ufer(y) + rng.randfn(4.7, 0.9)
		pflanze(["klein_kiesel_a", "klein_kiesel_b", "klein_kiesel_c", "klein_kiesel_a", "klein_kiesel_c", "klein_muschel"][rng.randi() % 6], x, y, land(x, y) - 0.004, rng.randf_range(0.25, 0.9), 5.0, 14.0, 45.0)
	for i in 14:
		var y := rng.randf_range(-80.0, 50.0)
		var x := ufer(y) + rng.randf_range(5.0, 11.0)
		pflanze("klein_ast_" + ["a", "b", "c"][i % 3], x, y, land(x, y) - 0.02, rng.randf_range(0.5, 1.0), 6.0, 20.0, 90.0)


# --- Strandleben --------------------------------------------------------------------------------------
## Tuchfarben von Liege, Schirm und Handtuch: [a, b]
const TUCH := [["stoff_weiss", "stoff_blau"], ["stoff_weiss", "stoff_ziegel"], ["leinen_natur", "stoff_taube"], ["stoff_weiss", "stoff_senf"], ["leinen_natur", "stoff_salbei"]]

static var _moebelnetze := {}


## Netz aus assets/haus/strand.glb (blender/strandmoebel.py) oder strandbar.glb (blender/strandbar.py), farben ersetzt die Platzhalter stoff_a, stoff_b, anstrich und dach.
static func moebel(name: String, farben: Dictionary) -> ArrayMesh:
	var key := name + str(farben)
	if not _moebelnetze.has(key):
		var s := (load("res://assets/haus/strandbar.glb" if name == "strandbar" else "res://assets/haus/strand.glb") as PackedScene).instantiate()
		var m := (s.find_child(name, true, false) as MeshInstance3D).mesh.duplicate() as ArrayMesh
		s.free()
		for i in m.get_surface_count():
			var n := m.surface_get_material(i).resource_name
			n = farben.get(n, n)
			var stoff := StadtMaterials.get_mat(n)
			if name != "rettungsturm" and stoff is BaseMaterial3D:
				stoff = stoff.duplicate()
				(stoff as BaseMaterial3D).cull_mode = BaseMaterial3D.CULL_DISABLED
			m.surface_set_material(i, stoff)
		_moebelnetze[key] = m
	return _moebelnetze[key]


func _stelle(name: String, farben: Dictionary, lage: Transform3D, weit: float) -> MeshInstance3D:
	var g := MeshInstance3D.new()
	g.mesh = moebel(name, farben)
	g.transform = lage
	g.visibility_range_end = weit
	g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	o.add_child(g)
	return g


## Rettungsturm nördlich der Allee, Liegen mit Schirmen in lockeren Reihen, Handtücher näher am Wasser.
func _strandleben() -> void:
	var leute: StadtStrandleute = null
	if not "leute" in StadtPlatz.ohne:
		leute = StadtStrandleute.new(p.leute)
		o.add_child(leute)
		p.zeit.lampen_geschaltet.connect(leute.feierabend)
	for q: Array in [[14.0, "emaille_mint", "lack_creme"], [170.0, "lack_ocker", "lack_petrol"], [-200.0, "lack_rosa", "lack_petrol"], [-360.0, "lack_gelb", "lack_petrol"], [370.0, "lack_taube", "lack_rosa"]]:
		var x := ufer(q[0]) + 17.0
		var t := _stelle("rettungsturm", {"anstrich": q[1], "dach": q[2]}, Transform3D(Basis(Vector3.UP, -PI / 2.0), v(x, q[0], land(x, q[0]))), 700.0)
		var form := t.mesh.create_trimesh_shape()
		form.backface_collision = true
		o._static(form, t.position, t.basis)
	for q: Array in [[-13.0, 6, 0], [-46.0, 7, 1], [38.0, 6, 2], [66.0, 5, 3], [-86.0, 6, 4], [124.0, 6, 0], [-158.0, 6, 2], [226.0, 6, 1]]: # Reihen von Schirmen, je zwei Liegen
		var f := {"stoff_a": TUCH[q[2]][0], "stoff_b": TUCH[q[2]][1]}
		for i in q[1]:
			for reihe in 2:
				var y: float = q[0] - i * 4.4 + rng.randf_range(-0.2, 0.2)
				var x := ufer(y) + 21.5 + reihe * 4.6 + rng.randf_range(-0.15, 0.15)
				if rng.randf() < 0.12 or _an_bar(x, y, 2.4):
					continue
				var kipp := Basis(Vector3.UP, rng.randf() * TAU) * Basis(Vector3.RIGHT, rng.randf_range(0.0, 0.05))
				_stelle("sonnenschirm", f, Transform3D(kipp, v(x, y, land(x, y))), 420.0)
				_stamm(x, y, land(x, y), 0.05)
				for s: float in [-1.0, 1.0]:
					if rng.randf() < 0.1:
						continue
					var yy := y + s * rng.randf_range(0.72, 0.85)
					var xx := x - 0.35 + rng.randf_range(-0.12, 0.12)
					var h := land(xx, yy)
					var lage := Transform3D(Basis(Vector3.UP, PI / 2.0 + PI + rng.randf_range(-0.07, 0.07)), v(xx, yy, h - 0.025))
					_stelle("liege", f, lage, 200.0)
					if leute and rng.randf() < 0.42 and absf(y) < 130.0:
						leute.liegt(lage)
					var form := BoxShape3D.new()
					form.size = Vector3(0.68, 0.40, 1.95)
					o._static(form, lage.origin + Vector3(0, 0.2, 0), lage.basis)
	_strandbar(leute)
	for i in 34:
		var y := rng.randf_range(-130.0, 100.0)
		var x := ufer(y) + rng.randf_range(10.0, 15.5)
		if absf(y - 1.0) < 5.0: # hier wird Ball gespielt
			continue
		var am_turm := false
		for t: float in TUERME: # Turm und seine Rampe frei halten
			am_turm = am_turm or (y > t - 11.0 and y < t + 4.0 and x > ufer(y) + 11.0)
		if am_turm:
			continue
		var c: Array = TUCH[rng.randi() % TUCH.size()]
		var lage := Transform3D(Basis(Vector3.UP, -PI / 2.0 + rng.randf_range(-0.5, 0.5)), v(x, y, land(x, y) + 0.004)) # Kopf zum Land
		_stelle("handtuch", {"stoff_a": c[1], "stoff_b": c[0]}, lage, 90.0)
		if leute and i % 5 != 4:
			leute.auf_tuch(lage, i % 3)
	if leute and not "badende" in StadtPlatz.ohne:
		_badende(leute)


## Schwimmer, Leute im Wasser, Ballspiel und Spaziergänger am Wassersaum.
func _badende(leute: StadtStrandleute) -> void:
	for q: Array in [["sm_blau", -22.0, -8.0, 4.0, 16.0, true, 0.1, false], ["sf_marine", -17.0, -34.0, 3.0, 9.0, false, 0.3, true], ["sm_gelb", -19.0, 22.0, 4.0, 11.0, false, 0.7, false],
			["sf_koralle", -24.0, -62.0, 4.0, 20.0, true, 0.5, true], ["sf_gruen", -16.5, 48.0, 2.5, 7.0, false, 0.2, false], ["sm_rot", -30.0, 6.0, 5.0, 30.0, true, 0.8, true], ["sf_marine", -18.0, 84.0, 3.0, 9.0, false, 0.4, false]]:
		leute.schwimmt(q[0], ufer(q[2]) + q[1], q[2], q[3], q[4], q[5], q[6], q[7])
	for q: Array in [["reden", -9.0, -21.0, -8.0, -22.4, "sm_gelb"], ["zuhoeren", -8.2, -22.6, -9.2, -21.0, "sf_gruen"], ["umschauen", -6.0, 11.0, -60.0, 4.0, "sm_rot"], ["stehen", -11.0, -47.0, -60.0, -52.0, "sm_blau"],
			["reden", -7.4, 35.0, -8.4, 36.2, "sf_koralle"], ["stehen", -8.6, 36.4, -7.4, 35.0, "sm_blau"], ["umschauen", -2.0, -3.0, -50.0, -6.0, "sf_marine"], ["reden", 7.2, -28.0, 8.2, -28.9, "sf_alt"], ["zuhoeren", 8.3, -29.0, 7.2, -28.0, "sm_alt"]]:
		leute.steht(q[0], ufer(q[2]) + q[1], q[2], Vector2(ufer(q[2]) + q[3], q[4]), q[5])
	leute.ballspiel(ufer(0.0) + 9.5, 1.0, 2.9)
	var saum := PackedVector3Array()
	for i in 45:
		var y := -150.0 + i * 6.0
		saum.append(v(ufer(y) + 3.4, y, land(ufer(y) + 3.4, y)))
	for q: Array in [["sf_marine", 0.40, 0.5], ["sm_blau", 0.403, -0.3], ["sf_alt", 0.55, -0.5], ["sm_alt", 0.553, 0.4], ["sf_koralle", 0.66, 0.6], ["sm_gelb", 0.30, -0.6], ["sf_gruen", 0.80, 0.2]]:
		leute.spaziert(p.leute.geht(q[0], saum, q[1], false, q[2]).node)


static func _an_bar(x: float, y: float, rand: float) -> bool:
	return absf(y - BAR.y) < 5.4 + rand and x > BAR.x - 6.4 - rand and x < BAR.x + 3.2 + rand


## Bar aus blender/strandbar.py mit einfachen Kollisionskörpern, Wirt und Gästen.
func _strandbar(leute: StadtStrandleute) -> void:
	var lage := Transform3D(Basis(Vector3.UP, -PI / 2.0), v(BAR.x, BAR.y, land(BAR.x, BAR.y) + 0.36))
	_stelle("strandbar", {"anstrich": "lack_petrol"}, lage, 900.0)
	var klotz := func(x0: float, y0: float, z0: float, x1: float, y1: float, z1: float) -> void: # Achsen wie im Blender-Skript
		var q := BoxShape3D.new()
		q.size = Vector3(x1 - x0, z1 - z0, y1 - y0)
		o._static(q, lage * Vector3((x0 + x1) / 2.0, (z0 + z1) / 2.0, -(y0 + y1) / 2.0), lage.basis)
	klotz.call(-5.3, -3.3, -0.5, 5.3, 2.9, 0.0)
	klotz.call(-2.75, -0.95, 0.0, 2.75, -0.15, 1.12)
	klotz.call(-2.75, -0.15, 0.0, -2.2, 1.25, 1.12)
	klotz.call(2.2, -0.15, 0.0, 2.75, 1.25, 1.12)
	klotz.call(-3.2, 2.40, 0.0, 3.2, 2.52, 2.5)
	klotz.call(-2.5, 1.82, 0.0, 2.98, 2.4, 0.92)
	klotz.call(-5.3, -3.28, 0.0, -1.15, -3.16, 0.95)
	klotz.call(1.15, -3.28, 0.0, 5.3, -3.16, 0.95)
	klotz.call(1.65, -2.75, 0.0, 2.35, -2.1, 1.1)
	for x: float in [-3.25, 3.25]:
		for y: float in [-1.95, 2.45]:
			klotz.call(x - 0.08, y - 0.08, 0.0, x + 0.08, y + 0.08, 2.5)
	for x: float in [-4.25, 4.25]:
		for y: float in [-1.75, 0.75]:
			klotz.call(x - 0.36, y - 0.36, 0.0, x + 0.36, y + 0.36, 0.74)
	var rampe := BoxShape3D.new()
	rampe.size = Vector3(2.0, 0.06, 2.95)
	o._static(rampe, lage * Vector3(0, -0.285, 4.72), lage.basis * Basis(Vector3.RIGHT, atan2(0.52, 2.75)))
	# Korblampen über der Theke und Lichterketten über dem Deck
	for q: Array in [[-1.6, -0.75, 1.92, 2.2, 5.0], [1.6, -0.75, 1.92, 2.2, 5.0], [-4.3, -1.6, 2.3, 1.5, 4.5], [4.3, -1.6, 2.3, 1.5, 4.5], [0.0, -2.9, 2.9, 1.5, 5.0]]:
		var l := OmniLight3D.new()
		l.position = lage * Vector3(q[0], q[2], -q[1])
		l.light_color = Color(1.0, 0.74, 0.44)
		l.omni_range = q[4]
		l.distance_fade_enabled = true
		l.distance_fade_begin = 90.0
		o.add_child(l)
		p.zeit.lampe(l, q[3])
	if leute == null or "bargaeste" in StadtPlatz.ohne:
		return
	var grad := rad_to_deg(lage.basis.get_euler().y)
	for q: Array in [["m_hemd", "reden", 0.35, 0.55, 0.0, 0.0, 0], ["f_kleid", "sitzen", 0.38, -1.36, 0.315, 180.0, 0], ["m_shirt", "sitzen", 1.22, -1.40, 0.315, 172.0, 3], ["f_jeans", "sitzen_handy", -2.05, -1.40, 0.315, 185.0, 5], ["m_pulli", "sitzen", 3.20, 0.7, 0.315, -90.0, 1]]:
		p.leute.steht(q[0], q[1], lage * Vector3(q[2], q[4], -q[3]), grad + q[5], q[6])


func _felsen() -> void:
	var fels := func(art: String, x: float, y: float, s: float) -> void:
		pflanze(art, x, y, land(x, y) - 0.28 * s, s, 24.0, 90.0)
		var k := SphereShape3D.new()
		k.radius = 0.9 * s
		o._static(k, v(x, y, land(x, y)))
	for q: Array in [[62.0, 9], [-104.0, 8], [286.0, 8], [-330.0, 8]]: # niedrige Felsgruppen im Wasser
		for i in q[1]:
			var y: float = q[0] + rng.randfn(0.0, 3.4)
			fels.call(["fels_kueste", "fels_findling_a", "fels_block_a", "fels_findling_c"][i % 4], ufer(y) + rng.randf_range(-9.0, 3.0), y, rng.randf_range(0.7, 1.5))
	for i in 150: # Fuß der Landzungen
		var y := rng.randf_range(700.0, 1450.0) * (1.0 if i % 2 else -1.0)
		var d := rng.randf_range(-7.0, 16.0)
		pflanze(["fels_kueste", "fels_block_a", "fels_block_b", "fels_findling_a"][i % 4], ufer(y) + d, y, land(ufer(y) + d, y) - 0.4, rng.randf_range(1.6, 4.0), 30.0, 120.0)
	for i in 46: # Pinien und Palmen am Fuß der Hügel, wo man noch hinlaufen kann
		var y := rng.randf_range(592.0, 720.0) * (1.0 if i % 2 else -0.98)
		var x := rng.randf_range(bucht(y) + 34.0, -150.0)
		pflanze(["pinie_a", "pinie_b", "kokospalme_a", "faecherpalme_b", "pinie_b"][rng.randi() % 5], x, y, land(x, y) - 0.12, rng.randf_range(0.85, 1.15))


## Palmen an der Allee vor der Küste und an den Zeilen der Strandstraße, nach Osten Ahorn.
func _allee() -> void:
	for x: float in [-74.0, -93.5, -116.5, -137.0, -152.5, -166.0]:
		for y: float in [-14.7, -29.4]:
			_scheibe(x, y)
			pflanze("faecherpalme_a" if int(x + y) % 3 else "faecherpalme_b", x, y, -0.05, rng.randf_range(0.92, 1.06))
			_stamm(x, y, 0.0)
	o.baumart = "ahorn"
	for x: float in [76.0, 93.5, 116.5, 134.0]:
		for y: float in [-14.7, -29.4]:
			_scheibe(x, y)
			o.tree(x, y, x * 37.0, -0.05, 0.5)
	for j in range(-9, 10):
		var y0 := 9.0 + 60.0 * j if j >= 0 else -53.0 + 60.0 * (j + 1)
		for d: float in [-18.0, 0.0, 18.0]:
			if y0 + d > SUED + 12.0 and y0 + d < NORD - 12.0:
				_scheibe(-174.4, y0 + d)
				pflanze("faecherpalme_b", -174.4, y0 + d, -0.09, rng.randf_range(0.8, 0.95))
				_stamm(-174.4, y0 + d, 0.0)


func _scheibe(x: float, y: float) -> void:
	p.klotz(x - 0.6, y - 0.6, -0.3, x + 0.6, y + 0.6, -0.045, StadtStrassenMaterial.get_mat("baumscheibe"), false)


func _moebel() -> void:
	for i in range(-7, 8):
		var y := -22.0 + i * 27.0 + (4.5 if i else 9.0)
		if _frei(y, 0.4):
			p.laterne(-191.2, y, 0.0, false, 0.0)
		var feld := posmod(y + 16.0, 60.0) if y > -16.0 else posmod(y + 28.0, 60.0) # Lage im Baufeld, ab 50 beginnt die Querstraße
		var hier := y - (feld - 47.5 if feld > 47.5 else 0.0) + (2.5 - feld if feld < 2.5 else 0.0)
		p.laterne(-174.9 if i else -160.0, hier if i else -15.2, -0.06, false, 0.0)
	for i in range(-22, 24):
		var y := 4.0 + i * 9.0 + 4.5
		if _frei(y, 1.6) and _frei(y - 1.6, 0.6):
			p.bank(-198.8, y, 90.0)
			if posmod(i, 3) == 0:
				p.eimer(-198.9, y + 1.9)


func _leute() -> void:
	var weg := PackedVector3Array()
	for y: float in [-215.0, -120.0, -60.0, -20.0, 40.0, 110.0, 190.0]:
		weg.append(v(WEG_X, y, -0.012))
	var i := 0
	for q: Array in [["f_sport", 0.42, 1.4, true], ["m_shirt", 0.45, -0.9, false], ["f_kleid", 0.455, -1.7, false], ["m_hemd", 0.52, 0.8, false], ["f_jeans", 0.56, -0.5, true], ["m_pulli", 0.33, 1.1, false], ["f_rock", 0.66, 0.4, false], ["m_shirt", 0.74, -1.2, false], ["f_alt", 0.25, -0.7, false], ["f_sport", 0.60, 1.7, false]]:
		p.leute.geht(q[0], weg, q[1], false, q[2], i, q[3])
		i += 1
	var quer := PackedVector3Array([v(-62.0, -12.9, -0.02), v(-68.0, -13.9, -0.06), v(-140.0, -13.9, -0.06), v(-145.0, -13.9, FAHRBAHN), v(-150.0, -13.7, -0.06), v(-173.5, -11.0, -0.06), v(-176.5, -11.0, FAHRBAHN), v(-187.0, -11.0, FAHRBAHN), v(-189.5, -11.0, 0.02), v(-194.5, -13.0, -0.01), v(-196.0, -24.0, -0.01), v(-203.8, -24.0, -0.01), v(-207.0, -24.0, -0.15), v(-226.0, -26.0, -0.33)])
	for q: Array in [["f_kleid", 0.70, 0.4, 3], ["m_shirt", 0.35, -0.4, 4], ["f_jeans", 0.93, 0.5, 5]]:
		var w: Dictionary = p.leute.geht(q[0], quer, q[1], false, q[2], q[3])
		if p.verkehr:
			p.verkehr.fussgaenger.append(w.node)


## Hauszeile am Strand mit Front nach Westen. echt(name, Lage) setzt die Fassade der Altbaustraße, fern(Eintrag, Lage) ein Fernmodell.
static func zeile(ort: StadtOrt, info: Dictionary, echt: Callable, fern: Callable, zufall: RandomNumberGenerator) -> void:
	var nr := 0
	for j in range(-9, 10):
		var y0 := 9.0 + 60.0 * j if j >= 0 else -53.0 + 60.0 * (j + 1)
		ort.box(STRASSE[1], y0 - 25, -0.5, -149.0, y0 + 25, -0.06, "gehweg", true)
		for q: Array in [[STRASSE[1], y0 - 25, STRASSE[1] + 0.16, y0 + 25], [STRASSE[1], y0 - 25, -149, y0 - 24.84], [STRASSE[1], y0 + 24.84, -149, y0 + 25]]:
			ort.box(q[0], q[1], -0.5, q[2], q[3], -0.045, "granit", false)
		var unten := y0 - (20.0 if y0 == 9.0 else 24.0) # an der Allee breiterer Gehweg
		var oben := y0 + (19.6 if y0 == -53.0 else 23.4)
		ort.box(-159.4, unten + 1, -0.3, -151.0, oben - 0.4, -0.02, "pflaster", false)
		ort.box(-151.0, unten + 1, -0.3, -150.7, oben - 0.4, 2.0, "hofmauer", true)
		ort.box(-151.05, unten + 1, 2.0, -150.65, oben - 0.4, 2.08, "granit", false)
		var nah := absf(y0 + 22.0) < 215.0
		var y := oben
		while true:
			var n: String = HAEUSER[nr % HAEUSER.size()]
			if n == "wein" and y == oben: # dessen Regenrohr und Hoftür ragen 0,6 m über den Giebel hinaus, passt nicht an die Ecke
				n = "uhren"
			var w: float = info[n].W if nah else StadtFernhaus.HAUS[n].W
			if y - w < unten:
				var passt := ""
				for m: String in ["hotel", "wein", "uhren", "blumen"]:
					if y - float(info[m].W) >= unten:
						passt = m
						break
				if passt == "":
					break
				n = passt
				w = info[n].W
			var f := Transform3D(Basis(Vector3.UP, -PI / 2.0), v(FRONT, y, 0))
			if nah:
				echt.call(n, f)
			else:
				fern.call([n, zufall.randi_range(0, 1)], f)
			var k := BoxShape3D.new()
			k.size = Vector3(12.0, 12.0, w)
			ort._static(k, v(FRONT + 6.0, y - w / 2.0, 6.0))
			y -= w
			nr += 1
