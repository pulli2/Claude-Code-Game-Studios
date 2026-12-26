class_name LinienBau
extends Node3D
## Baut die Strecke aus src/bahnlinie.json: Schienen, Schwellen, Schotter, Stromschiene, Hochbahnträger mit Pfeilern, Rampen,
## Tröge und Tunnel. Bauform je Stützpunkt (Feld m): h Hochbahn, r Rampe, b auf dem Boden, w Trog, t Tunnel.
## In Querschnitten zählt x nach links der Fahrtrichtung und y ab Schienenoberkante.

const BREIT := 2.6 ## halbe Trägerbreite je Gleis
const BETT := -0.235
const UNTEN := -1.35 ## Unterkante des Trägers
const ERDE := -0.62 ## Planum unter dem Schotter
const NAH := 170.0
const FERN := 900.0
const KOPF_BREIT := 8.4

var netz: Dictionary
var bau: HaltBau
var stationen: Array = [] ## [Mitte, Richtung längs, Bahnsteig in Straßenhöhe]
var _boden: StaticBody3D
var _f := {} ## Material -> Felder eines Netzes
var _mitte := Vector3.ZERO


func aufbauen(o: StadtOrt, daten: Dictionary) -> void:
	netz = daten
	bau = HaltBau.new()
	add_child(bau)
	bau.load_from(o, "halt_strecke")
	_boden = StaticBody3D.new()
	add_child(_boden)
	for n: String in netz.stationen:
		if n != "hbf":
			var q: Dictionary = netz.stationen[n]
			stationen.append([Vector2(q.p[0], q.p[-1]), Vector2(cos(deg_to_rad(q.dreh)), -sin(deg_to_rad(q.dreh)))])
	var i := 0
	var da := {}
	for b: Dictionary in netz.bloecke:
		var hin := "%s %s" % [b.p[0], b.p[-1]]
		if not da.has("%s %s" % [b.p[-1], b.p[0]]): # am Endbahnhof liegen Hin- und Rückweg auf demselben Gleis
			_block(b, i)
		da[hin] = true
		i += 1
	_gleisenden()
	_pfeiler()
	_portale()
	_hauptbahnhof()


# --- Netze -----------------------------------------------------------------------------------------------------------------
func _feld(mat: String) -> Array:
	if not _f.has(mat):
		_f[mat] = [PackedVector3Array(), PackedVector3Array(), PackedVector2Array(), PackedInt32Array(), PackedFloat32Array()]
	return _f[mat]


## Zieht Querschnitte entlang der Lagen t[a..b]. profil(i) liefert die Punkte; ihre Zahl bleibt gleich. Außen ist links der Laufrichtung.
func _strang(t: Array[Transform3D], a: int, b: int, weg: PackedFloat32Array, profil: Callable, mat: String, quer := false) -> void:
	var f := _feld(mat)
	var alt: Array = []
	var n0 := 0
	for i in range(a, b + 1):
		var q: Array = profil.call(i)
		var links := -t[i].basis.x
		links = Vector3(links.x, 0, links.z).normalized()
		var vorn := -t[i].basis.z
		var o := t[i].origin - _mitte
		var basis_ := (f[0] as PackedVector3Array).size()
		var l := 0.0
		for k in q.size() - 1:
			var p0: Vector2 = q[k]
			var p1: Vector2 = q[k + 1]
			var nn := Vector2(-(p1.y - p0.y), p1.x - p0.x).normalized()
			var l1 := l + p0.distance_to(p1)
			for w: Array in [[p0, l], [p1, l1]]:
				f[0].append(o + links * w[0].x + Vector3.UP * w[0].y)
				f[1].append(links * nn.x + Vector3.UP * nn.y)
				f[2].append(Vector2(28.65 - w[0].x, weg[i]) if quer else Vector2(weg[i], w[1]))
				f[4].append_array([vorn.x, vorn.y, vorn.z, -1.0])
			l = l1
		if i > a:
			for k in q.size() - 1:
				var u := n0 + k * 2
				var v := basis_ + k * 2
				f[3].append_array([u, u + 1, v, u + 1, v + 1, v])
		n0 = basis_


## Quader mit Bild in echter Größe; t ohne Streckung, Maße in m.
func _quader(mat: String, t: Transform3D, mass: Vector3) -> void:
	var f := _feld(mat)
	var h := mass / 2.0
	for k in 6:
		var n := Vector3.ZERO
		n[k / 2] = 1.0 if k % 2 == 0 else -1.0
		var u := Vector3.RIGHT if k / 2 == 2 or k / 2 == 1 and mass.x >= mass.z else Vector3.BACK
		var w := n.cross(u)
		var b := (f[0] as PackedVector3Array).size()
		for q: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
			var p := (n + u * q.x + w * q.y) * h
			f[0].append(t * p - _mitte)
			f[1].append(t.basis * n)
			f[2].append(Vector2(p.dot(u) + t.origin.x + t.origin.z, p.dot(w)))
			var tan := t.basis * u
			f[4].append_array([tan.x, tan.y, tan.z, 1.0])
		f[3].append_array([b, b + 2, b + 1, b, b + 3, b + 2])


func _fertig(sicht: Dictionary) -> void:
	for mat: String in _f:
		var f: Array = _f[mat]
		if (f[3] as PackedInt32Array).is_empty():
			continue
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = f[0]
		a[Mesh.ARRAY_NORMAL] = f[1]
		a[Mesh.ARRAY_TEX_UV] = f[2]
		a[Mesh.ARRAY_INDEX] = f[3]
		a[Mesh.ARRAY_TANGENT] = f[4]
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		var g := MeshInstance3D.new()
		g.mesh = m
		g.position = _mitte
		g.material_override = BahnMaterial.get_mat(mat)
		g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		g.visibility_range_end = sicht.get(mat, FERN * 3.0)
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if mat in ["halt_beton", "tunnel_wand", "sichtbeton"] else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(g)
	_f.clear()


func _stapel(n: String, lagen: Array, weit: float, schatten := false) -> void:
	if lagen.is_empty():
		return
	var g := BahnhofBau.stapel(bau.meshes[n], lagen.map(func(t: Transform3D) -> Transform3D: return Transform3D(t.basis, t.origin - _mitte)))
	g.position = _mitte
	g.visibility_range_end = weit
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if schatten else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(g)


# --- Ein Block -----------------------------------------------------------------------------------------------------------------
## Abstand zur nächsten Station: [längs, quer]
func _station(p: Vector3) -> Vector2:
	var best := Vector2(9999, 9999)
	for q: Array in stationen:
		var d := Vector2(p.x, p.z) - (q[0] as Vector2)
		var l := absf(d.dot(q[1]))
		var e := absf((q[1] as Vector2).cross(d))
		if maxf(l, e) < maxf(best.x, best.y):
			best = Vector2(l, e)
	return best


static func lagen(b: Dictionary) -> Array[Transform3D]:
	var t: Array[Transform3D] = []
	var p: Array = b.p
	for i in p.size():
		var a: Array = p[maxi(0, i - 1)]
		var c: Array = p[mini(p.size() - 1, i + 1)]
		if i == 0 and p.size() > 2: # Tangente am Rand aus drei Punkten, damit benachbarte Blöcke bündig anschließen
			a = [2.5 * p[0][0] - 2.0 * p[1][0] + 0.5 * p[2][0], 2.5 * p[0][1] - 2.0 * p[1][1] + 0.5 * p[2][1], 2.5 * p[0][2] - 2.0 * p[1][2] + 0.5 * p[2][2]]
		elif i == p.size() - 1 and p.size() > 2:
			c = [2.5 * p[i][0] - 2.0 * p[i - 1][0] + 0.5 * p[i - 2][0], 2.5 * p[i][1] - 2.0 * p[i - 1][1] + 0.5 * p[i - 2][1], 2.5 * p[i][2] - 2.0 * p[i - 1][2] + 0.5 * p[i - 2][2]]
			a = p[i]
		if i == 0 and p.size() > 2:
			c = p[0]
		t.append(Transform3D(Basis.looking_at(Vector3(c[0] - a[0], c[1] - a[1], c[2] - a[2]), Vector3.UP), Vector3(p[i][0], p[i][1], p[i][2])))
	return t


func _block(b: Dictionary, nr: int) -> void:
	var t := lagen(b)
	var n := t.size()
	_mitte = t[n / 2].origin
	var weg := PackedFloat32Array([0.0])
	for i in range(1, n):
		weg.append(weg[-1] + t[i].origin.distance_to(t[i - 1].origin))
	var m: String = b.m
	var frei: Array = b.n # [links, rechts] bis zum Nachbargleis
	var tief := 0.003 * (nr % 5) if not (b.k as Array).is_empty() else 0.0
	# Schienen
	for e: float in [-0.7535, 0.7535]:
		var rechts := BahnGleis.STEG_L.map(func(p: Vector2) -> Vector2: return Vector2(-p.x + e, p.y))
		rechts.reverse()
		var links := BahnGleis.STEG_L.map(func(p: Vector2) -> Vector2: return p + Vector2(e, 0.0))
		var kopf := BahnGleis.KOPF.map(func(p: Vector2) -> Vector2: return p + Vector2(e, 0.0))
		_strang(t, 0, n - 1, weg, func(_i: int) -> Array: return kopf, "schiene_lauf")
		_strang(t, 0, n - 1, weg, func(_i: int) -> Array: return links, "schiene_rost")
		_strang(t, 0, n - 1, weg, func(_i: int) -> Array: return rechts, "schiene_rost")
	# Breite nach links und rechts je Stützpunkt; offen = dort endet der Träger mit eigener Kante
	var bl := PackedFloat32Array()
	var br := PackedFloat32Array()
	var ol: Array[bool] = []
	var or_: Array[bool] = []
	var steig: Array[bool] = []
	for i in n:
		var st := _station(t[i].origin)
		var am := st.x < 22.5 and st.y < 8.0
		steig.append(am)
		for s in 2:
			var d: float = frei[i][s]
			var zu := d >= 2.0 * BREIT or d < 3.6
			(bl if s == 0 else br).append((1.52 if am and s == 0 else BREIT) if zu else d / 2.0)
			(ol if s == 0 else or_).append(d >= 2.0 * BREIT)
	# zusammenhängende Abschnitte gleicher Bauform
	var a := 0
	while a < n - 1:
		var art := m[a]
		var e := a + 1
		while e < n - 1 and m[e] == art:
			e += 1
		_bauform(art, t, a, e, weg, b, bl, br, ol, or_, tief)
		a = e
	_ausstattung(t, weg, b, bl, br, ol, or_, steig)
	_fertig({"schiene_rost": 260.0, "schiene_lauf": 420.0, "stromschiene": 200.0, "stromdeckel": 260.0})


func _bauform(art: String, t: Array[Transform3D], a: int, e: int, weg: PackedFloat32Array, b: Dictionary, bl: PackedFloat32Array, br: PackedFloat32Array, ol: Array[bool], or_: Array[bool], tief: float) -> void:
	var g: Array = b.g
	var y := func(i: int) -> float: return float(g[i]) - t[i].origin.y # Boden ab Schienenoberkante
	match art:
		"h", "r":
			_strang(t, a, e, weg, func(i: int) -> Array: return [Vector2(-minf(1.78, br[i]), BETT - tief), Vector2(minf(1.78, bl[i]), BETT - tief)], "schotter", true)
			var hoch := art == "h"
			_strang(t, a, e, weg, func(i: int) -> Array:
				var r := br[i]
				var l := bl[i]
				var ki := -0.10 - tief
				var ur := (UNTEN if hoch else (y.call(i) as float) - 0.4) - tief
				var kr := minf(1.75, r - 0.01)
				var kl := minf(1.75, l - 0.01)
				var cr := 0.8 if or_[i] and hoch else 0.0
				var cl := 0.8 if ol[i] and hoch else 0.0
				return [Vector2(-r, ki), Vector2(-kr, ki), Vector2(-kr, -0.32), Vector2(kl, -0.32), Vector2(kl, ki), Vector2(l, ki), Vector2(l, ur + cl * 0.5), Vector2(l - cl, ur), Vector2(-r + cr, ur), Vector2(-r, ur + cr * 0.5), Vector2(-r, ki)], "halt_beton")
		"b":
			_strang(t, a, e, weg, func(i: int) -> Array:
				var u := maxf(minf(y.call(i) - 0.06, -0.45), -1.3) if t[i].origin.x < 2200.0 else ERDE - 0.10
				var r := br[i] + (0.75 if or_[i] else 0.0)
				var l := bl[i] + (0.75 if ol[i] else 0.0)
				return [Vector2(-r, u), Vector2(-minf(br[i], 2.0), BETT - tief), Vector2(minf(bl[i], 2.0), BETT - tief), Vector2(l, u)], "schotter", true)
		"w":
			_strang(t, a, e, weg, func(i: int) -> Array: return [Vector2(-2.6, ERDE), Vector2(-2.0, BETT), Vector2(bl[i], BETT)], "schotter", true)
			_strang(t, a, e, weg, func(i: int) -> Array:
				var o := maxf(y.call(i) + 0.95, 0.3)
				return [Vector2(-2.95, minf(-0.8, y.call(i) - 0.2)), Vector2(-2.95, o), Vector2(-2.55, o), Vector2(-2.55, -0.8)], "halt_beton")
		"t":
			_strang(t, a, e, weg, func(i: int) -> Array: return [Vector2(-2.5, ERDE), Vector2(-2.0, BETT), Vector2(bl[i], BETT)], "schotter", true)
			_strang(t, a, e, weg, func(i: int) -> Array:
				var q := []
				for k in 10:
					var w := k / 9.0 * PI / 2.0
					q.append(Vector2(bl[i] - 4.7 * sin(w), 3.0 + 3.6 * cos(w)))
				q.append(Vector2(bl[i] - 4.7, -0.9))
				return q, "tunnel_wand")


## Lage auf dem Block beim Weg x.
static func _bei(t: Array[Transform3D], weg: PackedFloat32Array, x: float) -> Transform3D:
	var i := clampi(weg.bsearch(x) - 1, 0, t.size() - 2)
	return t[i].interpolate_with(t[i + 1], clampf((x - weg[i]) / (weg[i + 1] - weg[i]), 0.0, 1.0))


func _ausstattung(t: Array[Transform3D], weg: PackedFloat32Array, b: Dictionary, bl: PackedFloat32Array, br: PackedFloat32Array, ol: Array[bool], or_: Array[bool], steig: Array[bool]) -> void:
	var m: String = b.m
	var frei: Array = b.n
	var l := weg[-1]
	var stelle := func(x: float) -> int: return clampi(weg.bsearch(x) - 1, 0, t.size() - 2)
	# Schwellen
	var nah := []
	var weit := []
	var k := maxi(1, roundi(l / 0.6))
	for i in k:
		var q := _bei(t, weg, (i + 0.5) * l / k)
		nah.append(q)
		weit.append(q.translated_local(Vector3(0, -0.195, 0)))
	_stapel("schwelle", nah, 58.0)
	var fern := BoxMesh.new()
	fern.size = Vector3(2.5, 0.03, 0.24)
	fern.material = BahnMaterial.get_mat("schwelle_beton")
	var g := BahnhofBau.stapel(fern, weit.map(func(q: Transform3D) -> Transform3D: return Transform3D(q.basis, q.origin - _mitte)))
	g.position = _mitte
	g.visibility_range_begin = 58.0
	g.visibility_range_end = 330.0
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(g)
	# Stromschiene rechts, nicht in Weichen; am Hauptbahnhof liegt der Bahnsteig rechts, dort links
	var halter := []
	var a := 0
	var n := t.size()
	while a < n - 1:
		var e := a
		while e < n - 1 and _strom(t[e].origin, frei[e]) != 0 and _strom(t[e].origin, frei[e]) == _strom(t[a].origin, frei[a]):
			e += 1
		if e == a:
			a += 1
			continue
		var s := -1.44 * _strom(t[a].origin, frei[a])
		_strang(t, a, e, weg, func(_i: int) -> Array: return [Vector2(s - 0.04, 0.055), Vector2(s - 0.04, 0.155), Vector2(s + 0.04, 0.155), Vector2(s + 0.04, 0.055), Vector2(s - 0.04, 0.055)], "stromschiene")
		_strang(t, a, e, weg, func(_i: int) -> Array: return [Vector2(s - 0.13, 0.20), Vector2(s - 0.13, 0.235), Vector2(s + 0.13, 0.235), Vector2(s + 0.13, 0.20), Vector2(s - 0.13, 0.20)], "stromdeckel")
		var x := weg[a] + 1.0
		while x < weg[e] - 0.3:
			halter.append(_bei(t, weg, x) * Transform3D(Basis(Vector3.UP, -PI / 2.0 if s < 0.0 else PI / 2.0), Vector3.ZERO))
			x += 3.0
		a = e
	_stapel("halter", halter, 46.0)
	# Brüstung an den freien Trägerkanten, Zaun auf dem Boden
	var glas := []
	var zaun := []
	var d := 1.0
	while d < l:
		var i: int = stelle.call(d)
		var q := _bei(t, weg, d - 1.0)
		for s in 2:
			var offen: bool = (ol if s == 0 else or_)[i] and (ol if s == 0 else or_)[i + 1]
			if not offen or s == 0 and (steig[i] or steig[i + 1]):
				continue
			var quer: float = -(bl[i] - 0.10) if s == 0 else br[i] - 0.10
			if m[i] in "hr":
				glas.append(q * Transform3D(Basis(Vector3.UP, PI / 2.0), Vector3(quer, -0.10, 0)))
		d += 2.0
	d = 0.0
	while d < l - 1.0:
		var i: int = stelle.call(d)
		var q := _bei(t, weg, d)
		if m[i] in "bw" and or_[i] and _zaun(q.origin):
			var hoehe: float = float(b.g[i]) - q.origin.y + (0.0 if m[i] == "b" else 0.95)
			zaun.append(q * Transform3D(Basis(Vector3.UP, PI / 2.0), Vector3(3.6 if m[i] == "b" else 2.75, hoehe, 0)))
		d += 2.5
	_stapel("bruestung", glas, 260.0)
	_stapel("zaun", zaun, 200.0)
	# Tunnellampen
	var x := 6.0
	var lampen := []
	while x < l:
		var i: int = stelle.call(x)
		if m[i] == "t":
			lampen.append(_bei(t, weg, x))
		x += 12.0
	_tunnellampen(lampen, bl)
	# Boden zum Betreten: ein Kasten je zwölf Meter
	for i in range(0, n - 1, 3):
		var e := mini(i + 3, n - 1)
		if m[i] == "t":
			continue
		var p := t[i].origin
		var q := t[e].origin
		var c := CollisionShape3D.new()
		var s := BoxShape3D.new()
		var br_ := bl[i] + br[i]
		s.size = Vector3(br_, 1.0, p.distance_to(q) + 0.05)
		c.shape = s
		var bs := Basis.looking_at(q - p, Vector3.UP)
		c.transform = Transform3D(bs, (p + q) / 2.0 + bs.x * (br[i] - bl[i]) / 2.0 + Vector3.UP * (BETT - 0.5))
		_boden.add_child(c)


## Seite der Stromschiene: +1 rechts, -1 links, 0 keine (Weichen).
static func _strom(p: Vector3, frei: Array) -> int:
	if absf(p.z - 22.0) < 90.0 and p.x > 1030.0 and p.x < 1070.0: # Hauptbahnhof: Fahrleitung und Bahnsteige rechts
		return -1
	return 0 if float(frei[1]) < 4.2 or float(frei[0]) < 3.6 else 1


## Zäune stehen an der Strecke, nicht im Bahnhof und nicht im Hochgebirge.
func _zaun(p: Vector3) -> bool:
	if p.x > 2200.0:
		return false
	return absf(p.z - 22.0) > 222.0 or p.x > 1100.0 or p.x < 1000.0


func _tunnellampen(l: Array, _bl: PackedFloat32Array) -> void:
	if l.is_empty():
		return
	var netz_ := BoxMesh.new()
	netz_.size = Vector3(0.10, 0.14, 0.9)
	netz_.material = BahnMaterial.get_mat("leucht_linie")
	var g := BahnhofBau.stapel(netz_, l.map(func(q: Transform3D) -> Transform3D: return (q * Transform3D(Basis.IDENTITY, Vector3(2.38, 2.6, 0))).translated(-_mitte)))
	g.position = _mitte
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(g)
	for i in range(0, l.size(), 2):
		var o := OmniLight3D.new()
		o.position = (l[i] as Transform3D) * Vector3(1.9, 2.8, 0)
		o.light_color = Color(1.0, 0.84, 0.62)
		o.light_energy = 1.3
		o.omni_range = 13.0
		o.distance_fade_enabled = true
		o.distance_fade_begin = 70.0
		o.distance_fade_length = 20.0
		add_child(o)


# --- Pfeiler ---------------------------------------------------------------------------------------------------------------------
## Prellbock und Abschlussmauer, wo die Hochbahn aufhört.
func _gleisenden() -> void:
	var enden := {}
	for b: Dictionary in netz.bloecke:
		for i: int in [0, -1]:
			var k := str(b.p[i])
			enden[k] = [b, i]
	for k: String in enden:
		var b: Dictionary = enden[k][0]
		var i: int = enden[k][1]
		var gegen: Array = b.p[1 if i == 0 else -2]
		var ort_ := Vector3(b.p[i][0], b.p[i][1], b.p[i][2])
		var raus := (ort_ - Vector3(gegen[0], gegen[1], gegen[2])).normalized()
		# Hin- und Rückweg enden im selben Punkt, von derselben Seite
		var frei: bool = (b.m as String)[i] == "h"
		for c: Dictionary in netz.bloecke:
			for j: int in [0, -1]:
				if str(c.p[j]) == k:
					var g: Array = c.p[1 if j == 0 else -2]
					frei = frei and (ort_ - Vector3(g[0], g[1], g[2])).normalized().dot(raus) > 0.9
		if not frei:
			continue
		var t := Transform3D(Basis(raus.cross(Vector3.UP).normalized(), Vector3.UP, -raus), ort_)
		_mitte = ort_
		_quader("halt_beton", t * Transform3D(Basis.IDENTITY, Vector3(0, (0.95 + UNTEN) / 2.0, 0.15)), Vector3(BREIT * 2.0, 0.95 - UNTEN, 0.3))
		_kasten(t * Transform3D(Basis.IDENTITY, Vector3(0, 1.0, 0.15)), Vector3(BREIT * 2.0, 3.0, 0.3))
		_fertig({})
		var m := MeshInstance3D.new()
		m.mesh = bau.meshes.prellbock
		m.transform = t * Transform3D(Basis.IDENTITY, Vector3(0, 0, 3.2))
		add_child(m)
		print_verbose("Gleisende ", ort_)


func _pfeiler() -> void:
	var felder := {} # Pfeiler in Feldern von 200 m, damit nur Sichtbares gezeichnet wird
	for q: Array in netz.bau.pfeiler:
		var f := Vector2i(floori(q[0] / 200.0), floori(q[1] / 200.0))
		if not felder.has(f):
			felder[f] = {"kopf": [], "schaft": [], "fuss": [], "balken": []}
		var z: Dictionary = felder[f]
		var o: float = float(q[2]) + UNTEN - 0.08
		var b := Basis(Vector3.UP, deg_to_rad(q[4]))
		var t := Transform3D(b, Vector3(q[0], o, q[1]))
		var einer: bool = q[6].size() == 1
		if einer:
			z.kopf.append(t * Transform3D(Basis.from_scale(Vector3(1, 1, float(q[5]) / KOPF_BREIT)), Vector3.ZERO))
		else:
			z.balken.append([t * Transform3D(Basis.IDENTITY, Vector3(0, -0.575, 0)), Vector3(1.5, 1.15, float(q[5]))])
		for i in q[6].size():
			var quer: float = -float(q[6][i]) # der Plan zählt nach links, Godot +Z liegt rechts
			var grund: float = q[7][i]
			var oben := o - (1.5 if einer else 1.1)
			var h := oben - grund + 0.3
			var dick := 1.0 if einer else 0.72
			if h > 14.0:
				dick *= 1.35
			z.schaft.append(t * Transform3D(Basis.from_scale(Vector3(dick, h, dick)), Vector3(0, oben - o, quer)))
			z.fuss.append(Transform3D(b.scaled_local(Vector3(dick, 1, dick)), Vector3(0, 0, 0)).translated(t * Vector3(0, 0, quer) + Vector3.UP * (grund - o)))
			_kasten(Transform3D(b, t * Vector3(0, 0, quer) + Vector3.UP * (oben - h / 2.0 - o)), Vector3(1.6 * dick, h, 2.1 * dick))
	for f: Vector2i in felder:
		_mitte = Vector3((f.x + 0.5) * 200.0, 0, (f.y + 0.5) * 200.0)
		for q: Array in felder[f].balken:
			_quader("halt_beton", q[0], q[1])
		_fertig({})
		for n: String in ["kopf", "schaft", "fuss"]:
			_stapel(n, felder[f][n], 420.0 if n == "fuss" else FERN * 3.0, n != "fuss")


func _kasten(t: Transform3D, size: Vector3) -> void:
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = size
	c.shape = s
	c.transform = t
	_boden.add_child(c)


# --- Portale und Hauptbahnhof ------------------------------------------------------------------------------------------------------
func _portale() -> void:
	for q: Array in netz.bau.portale: # x, Schiene, z, Richtung in den Berg
		var b := Basis.looking_at(Vector3(q[3], 0, q[4]), Vector3.UP) * Basis(Vector3.UP, PI / 2.0) # Modell: Blick nach -x, der Berg liegt bei +x
		var m := MeshInstance3D.new()
		m.mesh = bau.meshes.portal
		m.transform = Transform3D(b, Vector3(q[0], q[1], q[2]))
		add_child(m)
		for e: float in [-1.0, 1.0]:
			_kasten(m.transform * Transform3D(Basis.IDENTITY, Vector3(0.6, 3.6, e * 6.6)), Vector3(1.2, 9.0, 3.8))
	# schwarzer Abschluss am Ende jeder Röhre
	for l: Dictionary in netz.linien.values():
		if l.rund or l.wende:
			continue
		for teil: Array in l.teile:
			for ende in 2:
				var t := lagen(netz.bloecke[int(teil[-ende])])
				var q := t[-1 if ende else 0]
				var m := MeshInstance3D.new()
				var f := QuadMesh.new()
				f.size = Vector2(7, 9)
				m.mesh = f
				m.material_override = BahnMaterial.get_mat("signal_schwarz")
				m.transform = q * Transform3D(Basis(Vector3.UP, 0.0 if ende else PI), Vector3(0, 3, 0.05 if ende else -0.05))
				add_child(m)


## Gleisbett zwischen den Bahnsteigen und die Gleise, auf denen noch keine Linie fährt.
func _hauptbahnhof() -> void:
	var t: Array[Transform3D] = []
	var weg := PackedFloat32Array()
	var l: Array = netz.bau.loecher[0]
	for i in 43:
		var z := lerpf(l[3], l[1], i / 42.0)
		t.append(Transform3D(Basis.IDENTITY, Vector3(1010, -0.76, z)))
		weg.append(i * (float(l[3]) - float(l[1])) / 42.0)
	_mitte = t[21].origin
	_strang(t, 0, 42, weg, func(_i: int) -> Array: return [Vector2(-80.0, -0.40), Vector2(-18.0, -0.40)], "schotter", true)
	# Einfassung: hält das Gelände rund um das tiefer liegende Gleisfeld
	for x: float in [float(l[0]) + 0.15, float(l[2]) - 0.15]:
		for i in 14:
			var z := lerpf(l[1], l[3], (i + 0.5) / 14.0)
			_quader("halt_beton", Transform3D(Basis.IDENTITY, Vector3(x, -0.85, z)), Vector3(0.3, 1.5, (float(l[3]) - float(l[1])) / 14.0))
	for z: float in [float(l[1]) + 0.15, float(l[3]) - 0.15]:
		for i in 4:
			var b := (float(l[2]) - float(l[0])) / 4.0
			_quader("halt_beton", Transform3D(Basis.IDENTITY, Vector3(float(l[0]) + (i + 0.5) * b, -0.85, z)), Vector3(b, 1.5, 0.3))
	_kasten(Transform3D(Basis.IDENTITY, Vector3((float(l[0]) + float(l[2])) / 2.0, -1.66, (float(l[1]) + float(l[3])) / 2.0)), Vector3(float(l[2]) - float(l[0]), 1.0, float(l[3]) - float(l[1])))
	for y: float in [BahnGleis.GLEISE[5], BahnGleis.GLEISE[6]]:
		var q: Array[Transform3D] = []
		for i in 43:
			q.append(Transform3D(Basis.IDENTITY, Vector3(1010.0 + y, -0.76, 232.0 - i * 10.0)))
		for e: float in [-0.7535, 0.7535]:
			var rechts := BahnGleis.STEG_L.map(func(p: Vector2) -> Vector2: return Vector2(-p.x + e, p.y))
			rechts.reverse()
			var links := BahnGleis.STEG_L.map(func(p: Vector2) -> Vector2: return p + Vector2(e, 0.0))
			var kopf := BahnGleis.KOPF.map(func(p: Vector2) -> Vector2: return p + Vector2(e, 0.0))
			_strang(q, 0, 42, weg, func(_i: int) -> Array: return kopf, "schiene_lauf")
			_strang(q, 0, 42, weg, func(_i: int) -> Array: return links, "schiene_rost")
			_strang(q, 0, 42, weg, func(_i: int) -> Array: return rechts, "schiene_rost")
		_strang(q, 0, 42, weg, func(_i: int) -> Array: return [Vector2(-2.6, -0.36), Vector2(-1.9, BETT), Vector2(1.9, BETT), Vector2(2.6, -0.36)], "schotter", true)
		var schwellen := []
		for i in 700:
			schwellen.append(Transform3D(Basis.IDENTITY, Vector3(1010.0 + y, -0.76, 232.0 - i * 0.6)))
		for i in 7:
			_stapel("schwelle", schwellen.slice(i * 100, i * 100 + 100), 90.0)
		for z: float in [230.0, -186.0]:
			var m := MeshInstance3D.new()
			m.mesh = bau.meshes.prellbock
			m.transform = Transform3D(Basis(Vector3.UP, PI / 2.0 * 0.0 + (PI if z > 0.0 else 0.0)), Vector3(1010.0 + y, -0.76, z))
			add_child(m)
	_fertig({"schiene_rost": 260.0, "schiene_lauf": 420.0})
