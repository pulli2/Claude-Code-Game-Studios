class_name LinienWeg
extends RefCounted
## Fahrweg einer Linie aus src/bahnlinie.json: Teile aus Blöcken, dazu Halte und erlaubte Geschwindigkeit. Der Weg s zählt in
## Fahrtrichtung, Teil k beginnt bei k * TEIL. Am Ende eines Teils geht es im nächsten weiter: im Tunnel (Sprung) oder nach dem
## Wenden im Kopfbahnhof.

const TEIL := 100000.0
const V_MAX := 25.0 ## 90 km/h
const QUER := 1.15 ## Seitenbeschleunigung im Bogen
const BREMSE := 0.55

var name := ""
var titel := ""
var nummer := ""
var rund := false ## ein einziger geschlossener Umlauf
var wende := false ## an den Enden wird die Richtung gewechselt
var teile: Array[Dictionary] = []
var halte: Array[Dictionary] = [] ## {ort, s, seite (+1 rechts), gleis}, in Fahrtrichtung
var bloecke: Array[Dictionary] = [] ## {b (Nummer), a, e}: Block von Weg a bis e, in Fahrtrichtung


static func aus(n: String, d: Dictionary, netz: Dictionary) -> LinienWeg:
	var w := LinienWeg.new()
	w.name = n
	w.titel = d.titel
	w.nummer = d.nr
	w.rund = d.rund
	w.wende = d.wende
	for k in d.teile.size():
		w._teil(k, d.teile[k], netz.bloecke)
	w._halte(d.halte, netz.stationen)
	return w


func _teil(k: int, ids: Array, alle: Array) -> void:
	var p := PackedVector3Array()
	var s := PackedFloat32Array()
	var weg := 0.0
	for id: float in ids:
		var q: Array = alle[int(id)].p
		var a := weg
		for i in q.size():
			var r := Vector3(q[i][0], q[i][1], q[i][2])
			if i == 0 and not p.is_empty():
				continue
			if not p.is_empty():
				weg += r.distance_to(p[-1])
			p.append(r)
			s.append(weg)
		bloecke.append({"b": int(id), "a": k * TEIL + a, "e": k * TEIL + weg})
	# erlaubte Geschwindigkeit: im Bogen nach dem Halbmesser, davor rechtzeitig bremsen
	var v := PackedFloat32Array()
	v.resize(p.size())
	for i in p.size():
		var a := p[maxi(0, i - 3)]
		var b := p[i]
		var c := p[mini(p.size() - 1, i + 3)]
		var w := Vector2(b.x - a.x, b.z - a.z).angle_to(Vector2(c.x - b.x, c.z - b.z))
		var l := (a.distance_to(b) + b.distance_to(c)) / 2.0
		v[i] = V_MAX if absf(w) < 0.004 or l < 1.0 else clampf(sqrt(QUER * l / absf(w)), 9.0, V_MAX)
	for runde in (2 if rund else 1):
		for i in range(p.size() - 2, -1, -1):
			v[i] = minf(v[i], sqrt(v[i + 1] * v[i + 1] + 2.0 * BREMSE * (s[i + 1] - s[i])))
		if rund:
			v[-1] = minf(v[-1], v[0])
	teile.append({"p": p, "s": s, "l": weg, "v": v})


func _halte(namen: Array, orte: Dictionary) -> void:
	for k in teile.size():
		var p: PackedVector3Array = teile[k].p
		for n: String in namen:
			if halte.any(func(h: Dictionary) -> bool: return h.ort == n and floori(h.s / TEIL) == k):
				continue
			var o: Dictionary = orte[n]
			var m := Vector3(o.p[0], 0, o.p[-1])
			var laengs := Vector3.RIGHT.rotated(Vector3.UP, deg_to_rad(o.dreh))
			var quer := laengs.cross(Vector3.UP)
			for i in p.size() - 1:
				var a := (p[i] - m).dot(laengs)
				var b := (p[i + 1] - m).dot(laengs)
				var ab := absf((p[i] - m).dot(quer))
				if a * b > 0.0 or a == b or ab > (56.0 if n == "hbf" else 8.0):
					continue
				var u: float = a / (a - b)
				var s: float = k * TEIL + lerpf(teile[k].s[i], teile[k].s[i + 1], u)
				if halte.any(func(h: Dictionary) -> bool: return h.ort == n and absf(h.s - s) < 60.0):
					continue
				var vorn := (p[i + 1] - p[i]).normalized()
				var rechts := vorn.cross(Vector3.UP)
				var g := 0
				var seite := 1
				if n == "hbf": # Außenbahnsteige rechts der Fahrtrichtung
					var x := p[i].x
					g = 1 if x < 1041.0 else 2 if x < 1050.0 else 3 if x < 1058.7 else 4
				else:
					seite = -1 if rechts.dot(m - Vector3(p[i].x, 0, p[i].z)) < 0.0 else 1
					var lokal := (Vector3(p[i].x, 0, p[i].z) - m).rotated(Vector3.UP, -deg_to_rad(o.dreh))
					g = 1 if lokal.z < 0.0 else 2
				halte.append({"ort": n, "s": s, "seite": seite, "gleis": g})
				break
	halte.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.s < b.s)


func teil(s: float) -> int:
	return clampi(floori((s + TEIL / 2.0) / TEIL), 0, teile.size() - 1)


func _stelle(t: Dictionary, x: float) -> int:
	return clampi((t.s as PackedFloat32Array).bsearch(x) - 1, 0, (t.s as PackedFloat32Array).size() - 2)


## Gleisachse auf Schienenoberkante; -Z zeigt in Fahrtrichtung.
func lage(s: float) -> Transform3D:
	var k := teil(s)
	var t := teile[k]
	var x := s - k * TEIL
	if rund:
		x = fposmod(x, t.l)
	var i := _stelle(t, x)
	var p: PackedVector3Array = t.p
	var l: float = t.s[i + 1] - t.s[i]
	var u: float = (x - float(t.s[i])) / l
	var n := p.size()
	var a := p[i]
	var b := p[i + 1]
	if u < 0.0 or u > 1.0: # über das Ende hinaus geradeaus
		return Transform3D(Basis.looking_at(b - a, Vector3.UP), a + (b - a) * u)
	# weiche Kurve durch die Stützpunkte
	var vor: Vector3 = p[i - 1] if i > 0 else (p[n - 2] if rund else a * 2.0 - b)
	var nach: Vector3 = p[i + 2] if i < n - 2 else (p[1] if rund else b * 2.0 - a)
	var ma := (b - vor) * l / (l + a.distance_to(vor))
	var mb := (nach - a) * l / (l + b.distance_to(nach))
	var u2 := u * u
	var u3 := u2 * u
	var o := a * (2.0 * u3 - 3.0 * u2 + 1.0) + ma * (u3 - 2.0 * u2 + u) + b * (3.0 * u2 - 2.0 * u3) + mb * (u3 - u2)
	var d := a * (6.0 * u2 - 6.0 * u) + ma * (3.0 * u2 - 4.0 * u + 1.0) + b * (6.0 * u - 6.0 * u2) + mb * (3.0 * u2 - 2.0 * u)
	return Transform3D(Basis.looking_at(d, Vector3.UP), o)


func tempo(s: float) -> float:
	var t := teile[teil(s)]
	var x := s - teil(s) * TEIL
	return t.v[_stelle(t, fposmod(x, t.l) if rund else x) + 1]


## Nächster Halt ab Weg s: [Halt, Entfernung]. ab: so weit darf er schon zurückliegen.
func naechster(s: float, ab := 0.5) -> Array:
	var k := teil(s)
	for h in halte:
		if h.s > s - ab and teil(h.s) == k:
			return [h, h.s - s]
	var rest: float = k * TEIL + teile[k].l - s
	var j := 0 if rund else (k + 1) % teile.size()
	for h in halte:
		if teil(h.s) == j:
			return [h, rest + h.s - j * TEIL]
	return [halte[0], INF]


## Entfernung in Fahrtrichtung von s zu einem Halt.
func bis(s: float, h: Dictionary) -> float:
	var k := teil(s)
	var j := teil(h.s)
	if j == k and h.s >= s - 1.0:
		return h.s - s
	var d: float = k * TEIL + teile[k].l - s
	var i := (k + 1) % teile.size()
	while i != j:
		d += teile[i].l
		i = (i + 1) % teile.size()
	return d + h.s - j * TEIL


## Stelle des Blocks unter s in der Liste bloecke.
func block(s: float) -> int:
	var k := teil(s)
	var x := k * TEIL + fposmod(s - k * TEIL, teile[k].l) if rund else s
	var letzter := 0
	for i in bloecke.size():
		if teil(bloecke[i].a) != k:
			continue
		letzter = i
		if x < bloecke[i].e:
			return i
	return letzter
