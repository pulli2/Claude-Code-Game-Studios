class_name BahnGleis
extends Node3D
## Gleisanlage: acht Gleise, davon sechs durchgehend bis in die Tunnel. Verlauf, Schienen, Schwellen, Schotter, Fahrleitung,
## Signale, Tunnel und das Gelände ringsum. lage(gleis, s) liefert zu jedem Weg s (0 = Bahnhofsmitte, + nach Osten) die Gleisachse.

const GLEISE := {1: 28.65, 2: 33.15, 3: 46.45, 4: 50.95, 5: 64.25, 6: 69.5, 7: 74.5, 8: 79.5}
const PAARE := [[1, 2], [3, 4], [5, 6]]
const SOK := -0.76 ## Schienenoberkante
const ERDE := -1.08 ## Gelände
const X0 := 200.0 ## halbe Länge der Geraden
const YC := 478.0 ## Mittelpunkt der Bögen
const PORTAL := 0.70 ## Bogenwinkel am Tunnelmund
const THETA := 1.0 ## Bogenwinkel am Ende der Kurve
const ROHR := 420.0 ## gerade Tunnelröhre dahinter
const DRAHT := 5.5 ## Fahrdraht über Schienenoberkante
const JOCHE := [98.0, 146.0, 194.0]
const SIGNALE := [88.0, 262.0] ## Ausfahr- und Einfahrsignal, Weg ab Bahnhofsmitte

var bau: BahnhofBau ## Vorlagen aus bahnhof_gelaende
var signale := {} ## "gleis:richtung:art" -> {optik: [MeshInstance3D], halt}
var _boden: StaticBody3D


# --- Verlauf ------------------------------------------------------------------------------------------------
static func radius(y: float) -> float:
	return YC - y


## Halbe Gesamtlänge eines durchgehenden Gleises.
static func ende(y: float) -> float:
	return X0 + radius(y) * THETA + ROHR


static func mund(y: float) -> float:
	return X0 + radius(y) * PORTAL


## Gleisachse in Höhe z; -Z zeigt nach Osten (wachsendes s).
static func lage_y(y: float, s: float, z := SOK) -> Transform3D:
	var e := signf(s) if s != 0.0 else 1.0
	var t := absf(s)
	var r := radius(y)
	var p := Vector2(t, y)
	var a := 0.0
	if t > X0:
		a = minf((t - X0) / r, THETA)
		p = Vector2(X0 + r * sin(a), YC - r * cos(a))
		var rest := t - X0 - r * THETA
		if rest > 0.0:
			p += Vector2(cos(a), sin(a)) * rest
	var h := a * e
	return Transform3D(Basis(Vector3.UP, h - PI / 2.0), Vector3(p.x * e, z, -p.y))


static func lage(g: int, s: float) -> Transform3D:
	return lage_y(GLEISE[g], s)


## Punkt neben der Bezugslinie y: u ist der Weg auf der Bezugslinie y = 48.8 (gleicher Winkel für alle y).
static func punkt(u: float, y: float, z: float) -> Vector3:
	return lage_y(y, weg(u, y), z).origin


static func weg(u: float, y: float) -> float:
	var t := absf(u)
	if t <= X0:
		return u
	var r0 := radius(48.8)
	var a := (t - X0) / r0
	return signf(u) * (X0 + radius(y) * a if a <= THETA else X0 + radius(y) * THETA + (t - X0 - r0 * THETA))


# --- Aufbau ----------------------------------------------------------------------------------------------------
func aufbauen(gelaende: BahnhofBau) -> void:
	bau = gelaende
	_boden = StaticBody3D.new()
	add_child(_boden)
	for g: int in GLEISE:
		var y: float = GLEISE[g]
		var l := ende(y) if g < 7 else 0.0
		if g < 7:
			_schienen(y, -l, l)
			_schwellen(y, -mund(y) - 40.0, mund(y) + 40.0, "schwelle", [[-186.0, -139.0]] if g == 6 else [])
		elif g == 7:
			_schienen(y, -189.0, 189.0)
			_schwellen(y, -189.0, 189.0, "holzschwelle", [[-186.0, -84.0]])
		else:
			_schienen(y, -189.0, 148.0)
			_schwellen(y, -189.0, 117.4, "holzschwelle", [[-131.0, -84.0]])
	_weiche(6, 7, -185.0, -140.0)
	_weiche(7, 8, -130.0, -85.0)
	for q: Array in [[7, 189.0, 1.0], [7, -189.0, -1.0], [8, -189.0, -1.0], [8, 147.0, 1.0]]:
		var t := lage(q[0], q[1])
		_einzeln("prellbock", t * Transform3D(Basis(Vector3.UP, 0.0 if q[2] > 0 else PI), Vector3.ZERO))
		_kasten(t.translated_local(Vector3(0, 0.6, -0.6 * q[2])), Vector3(2.7, 1.6, 2.4))
	_schotter()
	_steine()
	_fahrleitung()
	_signale()
	_tunnel()
	_gelaende()
	_strecke()


# --- Netze entlang des Gleises -----------------------------------------------------------------------------------
## Wege, an denen Querschnitte sitzen: gerade weit, im Bogen eng.
static func _stufen(a: float, b: float, y: float) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	var s := a
	var bogen := X0 + radius(y) * THETA
	while s < b - 0.01:
		out.append(s)
		var t := absf(s + 0.01)
		var step := 5.0 if t > X0 and t < bogen else 60.0
		var n := s + step
		for k: float in [-bogen, -X0, X0, bogen]:
			if s < k - 0.01 and n > k:
				n = k
		s = n
	out.append(b)
	return out


## Zieht einen Querschnitt [quer (nach Norden +), Höhe] am Gleis entlang. Außenseite: links der Laufrichtung der Punkte.
func _strang(profil: Array, y: float, a: float, b: float, mat: String, stueck := 60.0, bahn := Callable(), schatten := false) -> void:
	var s0 := a
	while s0 < b - 0.01:
		var s1 := minf(b, s0 + stueck)
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var ring := _stufen(s0, s1, y) if not bahn.is_valid() else PackedFloat32Array(range(ceili((s1 - s0) / 1.5) + 1).map(func(i: int) -> float: return minf(s0 + i * 1.5, s1)))
		var mitte: Vector3 = (bahn.call(s0) if bahn.is_valid() else lage_y(y, s0)).origin
		var n := 0
		var laenge := 0.0
		for i in profil.size() - 1:
			var p: Vector2 = profil[i]
			var q: Vector2 = profil[i + 1]
			var nn := Vector2(-(q.y - p.y), q.x - p.x).normalized()
			var l2 := laenge + p.distance_to(q)
			for s: float in ring:
				var t: Transform3D = bahn.call(s) if bahn.is_valid() else lage_y(y, s)
				var links := -t.basis.x
				for w: Array in [[p, laenge], [q, l2]]:
					st.set_normal(links * nn.x + Vector3.UP * nn.y)
					st.set_tangent(Plane(-t.basis.z, -1.0))
					st.set_uv(Vector2(y + w[0].x, s) if mat == "schotter" else Vector2(s, w[1]))
					st.add_vertex(t.origin + links * w[0].x + Vector3.UP * w[0].y - mitte)
			for k in ring.size() - 1:
				var o := n + k * 2
				for v: int in [o, o + 1, o + 2, o + 1, o + 3, o + 2]:
					st.add_index(v)
			n += ring.size() * 2
			laenge = l2
		var m := MeshInstance3D.new()
		m.mesh = st.commit()
		m.position = mitte
		m.material_override = BahnMaterial.get_mat(mat)
		m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if schatten else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(m)
		s0 = s1


const KOPF := [Vector2(-0.036, -0.009), Vector2(-0.028, 0.0), Vector2(0.028, 0.0), Vector2(0.036, -0.009)]
const STEG_L := [Vector2(-0.075, -0.172), Vector2(-0.075, -0.161), Vector2(-0.012, -0.135), Vector2(-0.008, -0.050), Vector2(-0.036, -0.036), Vector2(-0.036, -0.009)]


func _schienen(y: float, a: float, b: float, bahn := Callable()) -> void:
	for e: float in [-0.7535, 0.7535]:
		var schieb := func(l: Array) -> Array: return l.map(func(p: Vector2) -> Vector2: return p + Vector2(e, 0.0))
		var rechts := STEG_L.map(func(p: Vector2) -> Vector2: return Vector2(-p.x, p.y))
		rechts.reverse()
		_strang(schieb.call(KOPF), y, a, b, "schiene_lauf", 90.0, bahn)
		_strang(schieb.call(STEG_L), y, a, b, "schiene_rost", 90.0, bahn, true)
		_strang(schieb.call(rechts), y, a, b, "schiene_rost", 90.0, bahn)


func _schwellen(y: float, a: float, b: float, art: String, frei: Array) -> void:
	var fern := BoxMesh.new()
	fern.size = Vector3(2.6, 0.03, 0.24)
	fern.material = BahnMaterial.get_mat("schwelle_beton" if art == "schwelle" else "schwelle_holz")
	var s := a
	while s < b:
		var nah := []
		var weit := []
		var mitte := lage_y(y, s + 18.0).origin
		for i in 60:
			var q := s + i * 0.6
			if q > b:
				break
			var zu := false
			for f: Array in frei:
				zu = zu or (q > f[0] and q < f[1])
			if zu:
				continue
			var t := lage_y(y, q)
			t.origin -= mitte
			nah.append(t)
			weit.append(t.translated_local(Vector3(0, -0.195, 0)))
		if not nah.is_empty():
			for v: Array in [[bau.meshes[art], nah, 0.0, 62.0], [fern, weit, 62.0, 420.0]]:
				var g := BahnhofBau.stapel(v[0], v[1])
				g.position = mitte
				g.visibility_range_begin = v[2]
				g.visibility_range_end = v[3]
				g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				add_child(g)
		s += 36.0


# --- Weichen --------------------------------------------------------------------------------------------------------
## Verbindung zweier paralleler Gleise als S-Bogen, mit langen Schwellen unter beiden Gleisen, Zungen und Radlenkern.
func _weiche(g0: int, g1: int, x0: float, x1: float) -> void:
	var y0: float = GLEISE[g0]
	var y1: float = GLEISE[g1]
	var bahn := func(s: float) -> Transform3D:
		var u := clampf((s - x0) / (x1 - x0), 0.0, 1.0)
		var y := lerpf(y0, y1, u * u * u * (u * (u * 6.0 - 15.0) + 10.0))
		var d := (y1 - y0) * 30.0 * u * u * (1.0 - u) * (1.0 - u) / (x1 - x0)
		return Transform3D(Basis(Vector3.UP, atan(d) - PI / 2.0), Vector3(s, SOK - 0.001, -y))
	_schienen(y0, x0 + 3.0, x1 - 3.0, bahn)
	for q: Array in [[y0, x0, 1.0], [y1, x1, -1.0]]: # Radlenker neben der durchgehenden Schiene
		for e: float in [-1.0, 1.0]:
			var xm: float = q[1] + q[2] * 17.0
			_strang([Vector2(e * 0.668 - 0.02, -0.12), Vector2(e * 0.668 - 0.02, 0.012), Vector2(e * 0.668 + 0.02, 0.012), Vector2(e * 0.668 + 0.02, -0.12)], q[0], xm - 2.2, xm + 2.2, "schiene_lauf")
	var holz := BoxMesh.new()
	holz.size = Vector3(0.26, 0.16, y1 - y0 + 2.6)
	holz.material = BahnMaterial.get_mat("schwelle_holz")
	var platte := BoxMesh.new()
	platte.size = Vector3(0.18, 0.016, 0.36)
	platte.material = BahnMaterial.get_mat("zug_dg_rost")
	var balken := []
	var platten := []
	for i in int((x1 - x0 + 2.0) / 0.6):
		var x := x0 - 1.0 + i * 0.6
		balken.append(Transform3D(Basis.IDENTITY, Vector3(x, SOK - 0.252, -(y0 + y1) / 2.0)))
		for y: float in [y0, y1]:
			for e: float in [-0.7535, 0.7535]:
				platten.append(Transform3D(Basis.IDENTITY, Vector3(x, SOK - 0.166, -y - e)))
	for v: Array in [[holz, balken], [platte, platten]]:
		var g := BahnhofBau.stapel(v[0], v[1])
		g.visibility_range_end = 300.0 if v[0] == holz else 60.0
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(g)
	_einzeln("weichenantrieb", Transform3D(Basis(Vector3.UP, -PI / 2.0), Vector3(x0 + 3.2, SOK, -y0)))
	_einzeln("weichenantrieb", Transform3D(Basis(Vector3.UP, PI / 2.0), Vector3(x1 - 3.2, SOK, -y1)))


# --- Schotter ---------------------------------------------------------------------------------------------------------
func _schotter() -> void:
	const BETT := -0.205
	const TIEF := ERDE - SOK - 0.03
	for q: Array in [[28.65, 33.15, true], [46.45, 50.95, true], [64.25, 79.5, false]]:
		var y0: float = q[0]
		var y1: float = q[1]
		_strang([Vector2(-3.0, TIEF), Vector2(-2.2, BETT), Vector2(y1 - y0 + 2.2, BETT), Vector2(y1 - y0 + 3.0, TIEF)].map(func(p: Vector2) -> Vector2: return p), y0, -X0, X0, "schotter")
	for p: Array in PAARE:
		var y0: float = GLEISE[p[0]]
		var y1: float = GLEISE[p[1]]
		for e: float in [-1.0, 1.0]:
			var a := e * X0
			var b := e * (ende(y0) - 1.0)
			_strang([Vector2(-3.0, TIEF), Vector2(-2.2, BETT), Vector2(y1 - y0 + 2.2, BETT), Vector2(y1 - y0 + 3.0, TIEF)], y0, minf(a, b), maxf(a, b), "schotter")


## Einzelne Steine obenauf, nur nahe der Figur sichtbar: ein Feld von 10 m, an jedem Gleis wiederholt.
func _steine() -> void:
	var r := RandomNumberGenerator.new()
	r.seed = 3
	var netz := _stein(r)
	netz.surface_set_material(0, BahnMaterial.get_mat("stein_lose"))
	var lagen := []
	for i in 1500:
		var d := r.randf_range(-2.3, 2.3)
		if absf(absf(d) - 0.7535) < 0.11:
			continue
		var z := r.randf_range(-5.0, 5.0)
		var k := absf(fposmod(z + 0.3, 0.6) - 0.3) # auf den Schwellen liegen nur wenige
		if k < 0.13 and absf(d) < 1.35 and r.randf() < 0.96:
			continue
		var b := Basis.from_euler(Vector3(r.randf(), r.randf(), r.randf()) * TAU).scaled(Vector3.ONE * r.randf_range(0.022, 0.046))
		lagen.append(Transform3D(b, Vector3(d, -0.205 + r.randf_range(-0.012, 0.016), z)))
	var mm := BahnhofBau.stapel(netz, lagen).multimesh
	for g: int in GLEISE:
		for i in range(-19, 19):
			var m := MultiMeshInstance3D.new()
			m.multimesh = mm
			m.transform = lage(g, i * 10.0 + 5.0) * Transform3D(Basis(Vector3.UP, PI if (i + g) % 2 else 0.0), Vector3.ZERO)
			m.visibility_range_end = 19.0
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			add_child(m)


## Kantiger Schotterstein: verbeultes Oktaeder mit einer Unterteilung.
static func _stein(r: RandomNumberGenerator) -> ArrayMesh:
	var e := [Vector3.UP, Vector3.DOWN, Vector3.LEFT, Vector3.RIGHT, Vector3.FORWARD, Vector3.BACK].map(func(v: Vector3) -> Vector3: return v * r.randf_range(0.75, 1.2) + Vector3(r.randf(), r.randf(), r.randf()) * 0.35)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for f: Array in [[0, 2, 5], [0, 5, 3], [0, 3, 4], [0, 4, 2], [1, 5, 2], [1, 3, 5], [1, 4, 3], [1, 2, 4]]:
		var a: Vector3 = e[f[0]]
		var b: Vector3 = e[f[1]]
		var c: Vector3 = e[f[2]]
		var n := (c - a).cross(b - a).normalized()
		if n.dot(a + b + c) < 0.0:
			n = -n
			var t := b
			b = c
			c = t
		for p: Vector3 in [a, b, c]:
			st.set_normal(n)
			st.set_uv(Vector2(p.x, p.z))
			st.add_vertex(p)
	return st.commit()


# --- Fahrleitung ---------------------------------------------------------------------------------------------------------
func _fahrleitung() -> void:
	var joch := []
	var hang := []
	var maste := []
	for x: float in JOCHE:
		for e: float in [-1.0, 1.0]:
			joch.append(Transform3D(Basis.IDENTITY, Vector3(x * e, ERDE, 0)))
	var stuetzen := {} # Gleis -> Wege
	for g in range(1, 7):
		var y: float = GLEISE[g]
		var l := [-194.0, -146.0, -98.0, -54.0, -18.0, 18.0, 54.0, 98.0, 146.0, 194.0]
		for s: float in l:
			var seite := 1.0 if roundi(s) % 4 == 0 else -1.0
			if absf(s) > 60.0:
				hang.append(lage(g, s).translated_local(Vector3(0, DRAHT, 0)) * Transform3D(Basis(Vector3.UP, 0.0 if seite > 0 else PI), Vector3.ZERO))
			elif g < 6:
				hang.append(lage(g, s).translated_local(Vector3(0, DRAHT, 0)) * Transform3D(Basis(Vector3.UP, 0.0 if seite > 0 else PI), Vector3.ZERO))
		for e: float in [-1.0, 1.0]:
			var n := 8
			var aussen: bool = g % 2 == 1
			for i in n:
				var u := X0 + radius(48.8) * PORTAL * (i + 0.72) / n
				var s := weg(u * e, y)
				var t := lage_y(y, s, ERDE)
				# Mast steht 3,1 m neben dem Gleis auf der freien Seite des Gleispaars
				var nord := not aussen
				var dreh := (0.0 if nord else PI)
				maste.append(t * Transform3D(Basis(Vector3.UP, PI + dreh), Vector3(-3.1 if nord else 3.1, 0, 0)))
				l.append(s)
			for i in 60:
				l.append(e * (mund(y) + 12.0 + i * 28.0))
		l = l.filter(func(s: float) -> bool: return absf(s) < ende(y))
		l.sort()
		stuetzen[g] = l
	_stapel("querjoch", joch, 0.0)
	_stapel("haengesaeule", hang, 260.0)
	_stapel("mast", maste, 0.0)
	for t: Transform3D in maste:
		_kasten(t.translated(Vector3.UP * 2.0), Vector3(0.36, 4.0, 0.36))
	for t: Transform3D in joch:
		for y: float in [25.6, 39.8, 57.6, 82.6]:
			_kasten(t.translated(Vector3(0, 2.0, -y)), Vector3(0.6, 4.0, 0.6))
	# Drähte: Fahrdraht gerade, Tragseil durchhängend, Hänger dazwischen
	for g: int in stuetzen:
		var y: float = GLEISE[g]
		var l: Array = stuetzen[g]
		for i in l.size() - 1:
			var a := lage_y(y, l[i]).translated_local(Vector3(0, DRAHT, 0))
			var b := lage_y(y, l[i + 1]).translated_local(Vector3(0, DRAHT, 0))
			var rohr := absf(l[i]) > mund(y) + 5.0 and absf(l[i + 1]) > mund(y) + 5.0
			var za := (Vector3.RIGHT if i % 2 else Vector3.LEFT) * 0.16
			var pa := a * za
			var pb := b * -za
			var hoch := 0.42 if rohr else 1.25
			var punkte := []
			for k in 9:
				var u := k / 8.0
				punkte.append(pa.lerp(pb, u) + Vector3.UP * (hoch - 4.0 * u * (1.0 - u) * minf(0.62, pa.distance_to(pb) * 0.013) * (0.3 if rohr else 1.0)))
			var st := SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			_draht(st, [pa, pb], 0.0075)
			_draht(st, punkte, 0.0065)
			for k in range(1, 8):
				_draht(st, [punkte[k], pa.lerp(pb, k / 8.0)], 0.003)
			var m := MeshInstance3D.new()
			m.mesh = st.commit()
			m.material_override = BahnMaterial.get_mat("fahrdraht")
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			m.visibility_range_end = 230.0
			add_child(m)


static func _draht(st: SurfaceTool, p: Array, r: float) -> void:
	for i in p.size() - 1:
		var a: Vector3 = p[i]
		var b: Vector3 = p[i + 1]
		var d := (b - a).normalized()
		var x := d.cross(Vector3.UP if absf(d.y) < 0.9 else Vector3.RIGHT).normalized()
		var y := x.cross(d)
		for k in 3:
			var w0 := TAU * k / 3.0
			var w1 := TAU * (k + 1) / 3.0
			var n0 := x * cos(w0) + y * sin(w0)
			var n1 := x * cos(w1) + y * sin(w1)
			for q: Array in [[a, n0], [b, n0], [a, n1], [a, n1], [b, n0], [b, n1]]:
				st.set_normal(q[1])
				st.add_vertex(q[0] + q[1] * r)


# --- Signale ----------------------------------------------------------------------------------------------------------------
func _signale() -> void:
	for g in range(1, 7):
		var y: float = GLEISE[g]
		for e: float in [-1.0, 1.0]: # e = Fahrtrichtung
			for k: int in [0, 1]:
				var s: float = SIGNALE[0] * e if k == 0 else -SIGNALE[1] * e
				var t := lage_y(y, s, ERDE)
				# rechts in Fahrtrichtung, Front dem Zug entgegen
				var b := t * Transform3D(Basis(Vector3.UP, PI if e < 0 else 0.0), Vector3.ZERO)
				var quer := 2.25 if (g % 2 == 0) == (e < 0) else 2.25
				var p := b.translated_local(Vector3(quer, 0, 0))
				_einzeln("signal", p)
				_kasten(p.translated(Vector3.UP * 2.0), Vector3(0.4, 4.0, 0.4))
				var l := []
				for i in 3:
					var o := MeshInstance3D.new()
					o.mesh = bau.meshes.optik
					o.material_override = BahnMaterial.get_mat("signal_optik")
					o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
					o.transform = p.translated_local(Vector3(0, 4.95 - i * 0.30, 0.20))
					add_child(o)
					l.append(o)
				signale["%d:%d:%s" % [g, int(e), "aus" if k == 0 else "ein"]] = {"optik": l, "halt": true}
	for k: String in signale:
		stellen(k, true)


## Signal auf Halt (rot) oder Fahrt (grün).
func stellen(k: String, halt: bool) -> void:
	var s: Dictionary = signale[k]
	s.halt = halt
	(s.optik[0] as MeshInstance3D).material_override = BahnMaterial.get_mat("signal_optik" if halt else "signal_gruen")
	(s.optik[1] as MeshInstance3D).material_override = BahnMaterial.get_mat("signal_rot" if halt else "signal_optik")


# --- Tunnel --------------------------------------------------------------------------------------------------------------------
func _tunnel() -> void:
	const R := 5.29 # Stichbogen aus Breite 9,8 und Stich 3,3
	for e: float in [-1.0, 1.0]:
		var t := lage_y(48.8, e * mund(48.8), ERDE)
		_einzeln("portal_o" if e > 0 else "portal_w", t * Transform3D(Basis(Vector3.UP, PI if e < 0 else 0.0), Vector3.ZERO))
		for p: Array in PAARE:
			var y0: float = GLEISE[p[0]]
			var y1: float = GLEISE[p[1]]
			var ym := (y0 + y1) / 2.0
			var h := ERDE - SOK
			var a := e * (mund(ym) + 0.6)
			var b := e * (ende(ym) - 1.0)
			var profil := [Vector2(4.9, h - 0.3), Vector2(4.9, h + 4.7)]
			var w := asin(4.9 / R)
			for i in range(1, 12):
				var q := w - 2.0 * w * i / 12.0
				profil.append(Vector2(R * sin(q), h + 8.0 - R + R * cos(q)))
			profil.append_array([Vector2(-4.9, h + 4.7), Vector2(-4.9, h - 0.3)])
			_strang(profil, ym, minf(a, b), maxf(a, b), "tunnel_wand", 70.0, Callable(), true)
			_strang([Vector2(-4.95, h - 0.02), Vector2(4.95, h - 0.02)], ym, minf(a, b), maxf(a, b), "tunnel_wand", 70.0)
			var lampen := []
			var s := mund(ym) + 14.0
			while s < ende(ym) - 6.0:
				for sx: float in [-1.0, 1.0]:
					lampen.append(lage_y(ym, e * s, ERDE) * Transform3D(Basis(Vector3.UP, 0.0 if sx < 0 else PI), Vector3(sx * 4.80, 3.4, 0)))
				s += 16.0
			var g := BahnhofBau.stapel(bau.meshes.tunnellampe, lampen)
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(g)
		# schwarzer Abschluss am Ende jeder Röhre
		for p: Array in PAARE:
			var ym: float = (GLEISE[p[0]] + GLEISE[p[1]]) / 2.0
			var m := MeshInstance3D.new()
			var q := QuadMesh.new()
			q.size = Vector2(10, 9)
			m.mesh = q
			m.material_override = BahnMaterial.get_mat("signal_schwarz")
			m.transform = lage_y(ym, e * (ende(ym) - 1.5), SOK) * Transform3D(Basis(Vector3.UP, 0.0 if e > 0 else PI), Vector3(0, 4, 0))
			add_child(m)


# --- Gelände ---------------------------------------------------------------------------------------------------------------------
const VORNE := -70.0 ## südliche Kante des modellierten Geländes
var _rausch := FastNoiseLite.new()


## Geländehöhe; u ist der Weg auf der Bezugslinie, y die Querlage. `hinter`: Seite des Tunnelmunds bei Gleichstand.
func hoehe(u: float, y: float, hinter := false) -> float:
	var sp := mund(48.8)
	var t := absf(u)
	var p := punkt(u, y, 0)
	var n := _rausch.get_noise_2d(p.x, p.z)
	var k := smoothstep(sp - 150.0, sp, t)
	var nord := 24.0 * smoothstep(130.0, 300.0, y) + 6.0 * smoothstep(110.0, 160.0, y) + n * 7.0 * smoothstep(115.0, 170.0, y) - 0.6
	var berg := 11.0 + 20.0 * smoothstep(sp, sp + 160.0, t) + 16.0 * smoothstep(80.0, 250.0, y) + n * 6.0 * smoothstep(sp, sp + 40.0, t)
	berg *= smoothstep(-66.0, 6.0, y)
	var ziel := lerpf(-0.2 if y < 60.0 else nord, berg, k)
	if t > sp + 0.01 or (hinter and t > sp - 0.01):
		return maxf(ziel, 10.4 if y > 17.0 and y < 81.0 else ziel)
	var c0 := lerpf(25.4, 18.4, smoothstep(210.0, sp, t))
	var c1 := lerpf(108.0, 79.2, smoothstep(200.0, 330.0, t))
	if t < 84.0:
		c0 = 12.0
	var d := maxf(c0 - y, y - c1)
	if d <= 0.0:
		return ERDE
	if t < 84.0 and y < 60.0:
		return ERDE if y > 1.0 else -0.2
	return clampf(ERDE + d * 0.72, minf(ziel, ERDE), maxf(ziel, ERDE)) if ziel > ERDE else ziel


func _gelaende() -> void:
	_rausch.seed = 4
	_rausch.frequency = 0.008
	var sp := mund(48.8)
	var us := PackedFloat32Array()
	var u := 0.0
	while u < X0 - 0.1:
		us.append(u)
		u = 84.0 if u < 84.0 and u + 14.0 > 84.0 else u + 14.0
	us.append(X0)
	for i in range(1, 27):
		us.append(X0 + (sp - X0) * i / 26.0)
	for i in range(1, 9):
		us.append(sp + 11.0 * i * (1.0 + i * 0.12))
	var ys := PackedFloat32Array([VORNE])
	for q: Array in [[-10.0, 12.0], [1.0, 5.5], [1.2, 1.0], [12.0, 5.4], [30.0, 1.9], [78.0, 12.0], [110.0, 2.7], [170.0, 6.0], [340.0, 17.0]]:
		var a := ys[-1]
		var n := maxi(1, roundi((q[0] - a) / q[1]))
		for i in range(1, n + 1):
			ys.append(lerpf(a, q[0], i / float(n)))
	for e: float in [-1.0, 1.0]:
		var teile := [us.slice(0, us.find(sp) + 1), us.slice(us.find(sp))]
		for h: int in [0, 1]:
			var zeile: PackedFloat32Array = teile[h]
			var pts := []
			for q: float in zeile:
				var l := PackedVector3Array()
				l.append(Vector3(clampf(punkt(q * e, VORNE, 0).x, -1500.0, 1500.0), -0.2, 2600.0))
				for y: float in ys:
					l.append(punkt(q * e, y, hoehe(q * e, y, h == 1)))
				l.append(Vector3(0, 62.0, -760.0))
				pts.append(l)
			_netz(pts, zeile, ys, e, h == 1)
		# Böschung neben den Portalflügeln: schließt den Sprung zwischen Einschnitt und Berg
		var stirn := SurfaceTool.new()
		stirn.begin(Mesh.PRIMITIVE_TRIANGLES)
		for j in ys.size() - 1:
			if ys[j] > 17.2 and ys[j] < 80.0:
				continue
			var q := [punkt(sp * e, ys[j], hoehe(sp * e, ys[j])), punkt(sp * e, ys[j], hoehe(sp * e, ys[j], true)), punkt(sp * e, ys[j + 1], hoehe(sp * e, ys[j + 1], true)), punkt(sp * e, ys[j + 1], hoehe(sp * e, ys[j + 1]))]
			for k: int in ([0, 1, 2, 0, 2, 3] if e < 0 else [0, 2, 1, 0, 3, 2]):
				stirn.set_normal(Vector3.UP)
				stirn.set_color(Color(0, 0.6, 0))
				stirn.add_vertex(q[k])
		var sm := MeshInstance3D.new()
		sm.mesh = stirn.commit()
		sm.material_override = BahnMaterial.get_mat("gelaende")
		add_child(sm)
	# weite Ebene im Süden
	var m := MeshInstance3D.new()
	var pl := PlaneMesh.new()
	pl.size = Vector2(16000, 16000)
	m.mesh = pl
	m.position = Vector3(0, -1.6, 0)
	m.material_override = BahnMaterial.get_mat("gelaende")
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)


func _netz(pts: Array, us: PackedFloat32Array, ys: PackedFloat32Array, e: float, fels: bool) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var w: int = pts[0].size()
	for i in pts.size():
		for j in w:
			var y := ys[clampi(j - 1, 0, ys.size() - 1)]
			var a: Vector3 = pts[i][maxi(j - 1, 0)]
			var b: Vector3 = pts[i][mini(j + 1, w - 1)]
			var c: Vector3 = pts[maxi(i - 1, 0)][j]
			var d: Vector3 = pts[mini(i + 1, pts.size() - 1)][j]
			var n := (b - a).cross(d - c) * e
			n = n.normalized() if n.length() > 0.001 else Vector3.UP
			if n.y < 0.0:
				n = -n
			var p: Vector3 = pts[i][j]
			var flach := p.y < -0.7 and y > 0.0
			st.set_normal(n)
			st.set_color(Color(1.0 if flach else 0.0, smoothstep(1.0, 5.0, p.y), 0.0))
			st.add_vertex(p)
	for i in pts.size() - 1:
		for j in w - 1:
			var o := i * w + j
			var l := [o, o + 1, o + w, o + 1, o + w + 1, o + w] if e > 0 else [o, o + w, o + 1, o + 1, o + w, o + w + 1]
			for k: int in l:
				st.add_index(k)
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	m.material_override = BahnMaterial.get_mat("gelaende")
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if fels else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)
	var c := CollisionShape3D.new()
	var s := m.mesh.create_trimesh_shape()
	s.backface_collision = true
	c.shape = s
	_boden.add_child(c)


# --- Strecke: Kleinteile und Bewuchs --------------------------------------------------------------------------------------------------
func _strecke() -> void:
	var sperr := []
	for q: Array in [[7, 170.0, 1.0], [7, -132.0, -1.0], [8, 108.0, 1.0], [8, -84.0, -1.0], [6, -190.0, 1.0]]:
		sperr.append(lage_y(GLEISE[q[0]], q[1], ERDE) * Transform3D(Basis(Vector3.UP, 0.0 if q[2] > 0 else PI), Vector3(2.1, 0, 0)))
	_stapel("sperrsignal", sperr, 180.0)
	var schacht := []
	var tafeln := []
	for e: float in [-1.0, 1.0]:
		for i in 70:
			var u := e * (92.0 + i * 2.0)
			schacht.append(lage_y(36.6, u, ERDE + 0.02))
		for i in 6:
			tafeln.append(lage_y(36.2, e * (100.0 + i * 100.0), ERDE) * Transform3D(Basis(Vector3.UP, PI if e < 0 else 0.0), Vector3.ZERO))
	_stapel("kabelschacht", schacht, 90.0)
	_stapel("kmtafel", tafeln, 140.0)
	var zaun := []
	var x := -186.0
	while x < 186.0:
		zaun.append(Transform3D(Basis.IDENTITY, Vector3(x, ERDE, -107.0)))
		x += 3.0
	_stapel("zaunfeld", zaun, 170.0)
	_kasten(Transform3D(Basis.IDENTITY, Vector3(0, 0, -107.0)), Vector3(376, 3.4, 0.2))


# --- Hilfen ------------------------------------------------------------------------------------------------------------------------------
func _einzeln(n: String, t: Transform3D) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = bau.meshes[n]
	m.transform = t
	m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	add_child(m)
	return m


func _stapel(n: String, lagen: Array, weite: float) -> void:
	var felder := {}
	for t: Transform3D in lagen:
		var k := Vector2i(floori(t.origin.x / 60.0), floori(t.origin.z / 60.0))
		if not felder.has(k):
			felder[k] = []
		felder[k].append(t)
	for k: Vector2i in felder:
		var g := BahnhofBau.stapel(bau.meshes[n], felder[k])
		g.visibility_range_end = weite
		add_child(g)


func _kasten(t: Transform3D, size: Vector3) -> void:
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = size
	c.shape = s
	c.transform = t
	_boden.add_child(c)
