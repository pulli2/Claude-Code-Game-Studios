class_name StadtStrassenVerkehr
extends Node3D
## Verkehr auf den Fahrwegen aus strassen.json: Autos halten Abstand, bremsen vor der Spielfigur und warten an der Einmündung.

const SICHT := 70.0 ## so weit schaut ein Fahrer voraus
const LUECKE := 2.5 ## Abstand im Stand

var wege := [] ## {punkte, laenge (aufsummiert), tempo, halt, vorrang}
var wagen := [] ## {node, weg, s, v, ziel, frei}
var spieler: Node3D
var fussgaenger: Array[Node3D] = [] ## auch vor diesen Figuren wird gebremst
var _koerper: Array[AnimatableBody3D] = []
var _takt := 0
var _knoten := {} ## Feld -> Wagen, für die Suche nach dem Vordermann


func _init(daten: Array, ziel: Node3D) -> void:
	add_to_group("strassenverkehr")
	spieler = ziel
	var r := RandomNumberGenerator.new()
	r.seed = 8
	for d: Dictionary in daten:
		var p := PackedVector3Array()
		for i in range(0, d.punkte.size(), 3):
			p.append(Vector3(d.punkte[i], d.punkte[i + 2], -d.punkte[i + 1]))
		var l := PackedFloat32Array([0.0])
		for i in range(1, p.size()):
			l.append(l[i - 1] + p[i].distance_to(p[i - 1]))
		var w := {"name": d.name, "punkte": p, "laenge": l, "tempo": float(d.tempo), "halt": d.halt[0] if d.halt.size() else -1.0, "vorrang": d.halt[1] if d.halt.size() else ""}
		wege.append(w)
		var s := r.randf() * 60.0
		while s < l[-1] - 20.0:
			var art: String = ["bmw_e30", "skoda_octavia", "skoda_octavia", "mercedes_sprinter"][r.randi() % 4]
			if String(d.name).ends_with("_0") and r.randf() < 0.35:
				art = "mercedes_sprinter"
			var a := StadtStrassenAuto.new(art, r.randi() % 11, true)
			add_child(a)
			wagen.append({"node": a, "weg": w, "s": s, "v": w.tempo, "ziel": w.tempo * r.randf_range(0.90, 1.06), "frei": 1000.0, "vv": 0.0, "i": 0})
			s += float(d.abstand) * r.randf_range(0.45, 1.55)
	for i in 10:
		var b := AnimatableBody3D.new()
		b.sync_to_physics = false
		var c := CollisionShape3D.new()
		c.shape = BoxShape3D.new()
		b.add_child(c)
		add_child(b)
		b.position = Vector3(0, -500, 0)
		_koerper.append(b)
	for w: Dictionary in wagen:
		_stelle(w)


## Punkt auf einem Fahrweg; w.i merkt sich das letzte Stück.
func _punkt(weg: Dictionary, s: float, ab: int) -> Array:
	var l: PackedFloat32Array = weg.laenge
	var p: PackedVector3Array = weg.punkte
	s = clampf(s, 0.0, l[-1] - 0.01)
	var i := ab
	if i >= l.size() - 1 or l[i] > s:
		i = maxi(l.bsearch(s) - 1, 0)
	while l[i + 1] < s:
		i += 1
	return [p[i].lerp(p[i + 1], (s - l[i]) / maxf(l[i + 1] - l[i], 0.001)), i]


func _stelle(w: Dictionary) -> void:
	var a := w.node as StadtStrassenAuto
	var r := a.laenge * 0.3 # halber Radstand
	var h := _punkt(w.weg, w.s - r, w.i)
	w.i = h[1]
	var v: Vector3 = _punkt(w.weg, w.s + r, w.i)[0]
	var hinten: Vector3 = h[0]
	if v.distance_squared_to(hinten) > 0.01:
		a.look_at_from_position((v + hinten) * 0.5, v + (v - hinten), Vector3.UP)


func _physics_process(dt: float) -> void:
	_takt += 1
	var da := []
	if _takt % 4 == 0:
		_knoten.clear()
		for w: Dictionary in wagen:
			var q: Vector3 = w.node.position
			var k := Vector2i(floori(q.x / 40.0), floori(q.z / 40.0))
			if not _knoten.has(k):
				_knoten[k] = []
			_knoten[k].append(w)
	var ich := spieler.global_position if spieler else Vector3(0, -999, 0)
	for n in wagen.size():
		var w: Dictionary = wagen[n]
		var a := w.node as StadtStrassenAuto
		if (n + _takt) % 6 == 0:
			_schau(w)
		var vorn: float = w.frei
		var vv: float = w.vv
		var d := ich - a.position
		if not w.get("mit", false) and absf(d.x) < 40.0 and absf(d.z) < 40.0: # im eigenen Wagen sitzt die Figur nicht im Weg
			var f := -a.basis.z
			var voraus := d.dot(f)
			if voraus > 0.0 and absf(d.y) < 2.5 and absf(d.dot(a.basis.x)) < a.breite * 0.5 + 0.7 and voraus - a.laenge * 0.5 < vorn:
				vorn = voraus - a.laenge * 0.5 - 0.6
				vv = 0.0
			da.append([d.length_squared(), a])
		if (n + _takt) % 3 == 0:
			w.mensch = 1000.0
			for m in fussgaenger:
				var e := m.position - a.position
				var weit := e.dot(-a.basis.z) - a.laenge * 0.5
				if weit > 0.0 and weit < 35.0 and absf(e.dot(a.basis.x)) < a.breite * 0.5 + 1.9:
					w.mensch = minf(w.mensch, weit - 1.6)
		if w.get("mensch", 1000.0) < vorn:
			vorn = maxf(w.mensch, 0.1)
			vv = 0.0
		if w.get("anhalten", false):
			vorn = 0.1
			vv = 0.0
		# Folgeregel: freie Fahrt gegen Bremsweg
		var v: float = w.v
		var soll := LUECKE + maxf(0.0, v * 1.2 + v * (v - vv) / 6.5)
		var b := 1.6 * (1.0 - pow(v / float(w.ziel), 4.0) - pow(soll / maxf(vorn, 0.3), 2.0))
		v = maxf(0.0, v + clampf(b, -8.0, 1.6) * dt)
		w.v = v
		w.frei += (vv - v) * dt if vv != INF else 0.0
		w.s += v * dt
		if w.s > w.weg.laenge[-1] - 3.0: # hinter dem Horizont wieder an den Anfang, sobald dort Platz ist
			w.s = w.weg.laenge[-1] - 2.0
			var anfang: Vector3 = w.weg.punkte[1]
			var platz := true
			for o: Dictionary in wagen:
				if o != w and (o.node as Node3D).position.distance_squared_to(anfang) < 900.0:
					platz = false
					break
			a.visible = platz
			if not platz:
				w.v = 0.0
				a.position = Vector3(0, -400.0 - n, 0)
				continue
			w.s = 3.0
			w.i = 0
			w.v = w.ziel
			w.frei = 1000.0
		_stelle(w)
		a.rollen(v * dt)
	da.sort_custom(func(x: Array, y: Array) -> bool: return x[0] < y[0])
	for i in _koerper.size():
		var b := _koerper[i]
		if i < da.size():
			var a := da[i][1] as StadtStrassenAuto
			((b.get_child(0) as CollisionShape3D).shape as BoxShape3D).size = Vector3(a.breite, a.hoehe - 0.15, a.laenge)
			b.global_transform = a.global_transform.translated_local(Vector3(0, a.hoehe * 0.5 + 0.1, 0))
		else:
			b.position = Vector3(i * 20.0, -500, 0)


## Nimmt einen Wagen aus dem Verkehr, weil ihn jemand selbst fährt. Gibt sein Tempo zurück.
func nimm(a: StadtStrassenAuto) -> float:
	for w: Dictionary in wagen:
		if w.node == a:
			var v: float = w.v
			wagen.erase(w)
			_knoten.clear()
			return v
	return 0.0


## Reiht einen Wagen auf dem nächsten Fahrweg ein; leer, wenn keiner in der Nähe in diese Richtung führt.
func reihe_ein(a: StadtStrassenAuto, v: float, hoechstens := 9.0) -> Dictionary:
	var best := hoechstens
	var out := {}
	for weg: Dictionary in wege:
		var p: PackedVector3Array = weg.punkte
		for i in p.size() - 1:
			var q := Geometry3D.get_closest_point_to_segment(a.global_position, p[i], p[i + 1])
			var d := q.distance_to(a.global_position)
			if d < best and (p[i + 1] - p[i]).normalized().dot(-a.global_basis.z) > 0.35:
				best = d
				out = {"node": a, "weg": weg, "s": float(weg.laenge[i]) + p[i].distance_to(q), "v": v, "ziel": weg.tempo, "frei": 1000.0, "vv": 0.0, "i": i}
	if out:
		wagen.append(out)
	return out


## Sucht den Vordermann und prüft an der Einmündung, ob frei ist.
func _schau(w: Dictionary) -> void:
	var a := w.node as StadtStrassenAuto
	var f := -a.basis.z
	var best := 1000.0
	var vv := 0.0
	var k0 := Vector2i(floori(a.position.x / 40.0), floori(a.position.z / 40.0))
	for i in range(-2, 3):
		for j in range(-2, 3):
			for o: Dictionary in _knoten.get(k0 + Vector2i(i, j), []):
				if o == w:
					continue
				var b := o.node as StadtStrassenAuto
				var d := b.position - a.position
				var voraus := d.dot(f)
				if voraus <= 0.0 or voraus > SICHT or absf(d.y) > 3.0 or absf(d.dot(a.basis.x)) > 1.7 or f.dot(-b.basis.z) < 0.2:
					continue
				var l := voraus - (a.laenge + b.laenge) * 0.5
				if l < best:
					best = l
					vv = o.v
	var h: float = w.weg.halt
	if h > 0.0 and w.s < h and h - w.s < 45.0:
		var wo: Vector3 = _punkt(w.weg, h + 9.0, 0)[0]
		for o: Dictionary in wagen:
			if not String(o.weg.name).begins_with(w.weg.vorrang):
				continue
			var zu: Vector3 = wo - o.node.position
			var bis := zu.dot(-o.node.basis.z)
			if bis > -6.0 and bis < 75.0 and zu.length() < 80.0:
				if h - w.s < best:
					best = maxf(h - w.s - 0.5, 0.1)
					vv = 0.0
				break
	w.frei = best
	w.vv = vv
