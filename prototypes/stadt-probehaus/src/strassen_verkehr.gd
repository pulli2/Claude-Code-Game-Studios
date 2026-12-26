class_name StadtStrassenVerkehr
extends Node3D
## Verkehr auf den Fahrwegen aus strassen.json: Autos halten Abstand, bremsen vor der Spielfigur und gewähren Vorfahrt.
## Rundkurse (rund) haben kein Ende. Ihre Haltepunkte: [Station, [[Weg, von, bis, Mindestabstand, Höchstabstand, Zeitlücke], …]], dort wird gewartet, bis die Wege frei sind.

const SICHT := 70.0 ## so weit schaut ein Fahrer voraus
const LUECKE := 2.5 ## Abstand im Stand
const NAH := 450.0 ## weiter weg rechnet jeder Wagen nur jeden vierten Schritt

var wege := [] ## {punkte, laenge (aufsummiert), tempo, halt, vorrang}
var wagen := [] ## {node, weg, s, v, ziel, frei}
var spieler: Node3D
var fussgaenger: Array[Node3D] = [] ## auch vor diesen Figuren und abgestellten Fahrzeugen wird gebremst
var _im_weg := [] ## dieselben in eigenen Koordinaten, je Schritt neu: [Ort, halbe Länge, halbe Breite, Achse nach vorn, Geschwindigkeit]
var _koerper: Array[AnimatableBody3D] = []
var ampelzeit := 0.0 ## Uhr der Ampeln, läuft in src/stadtleben.gd
var genau := false ## alle Wagen in jedem Schritt rechnen, für Prüfläufe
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
		var rund: bool = d.get("rund", false) or d.get("kreis", false)
		if rund and p[0].distance_to(p[-1]) > 0.05: # letztes Stück zurück zum Anfang
			l.append(l[-1] + p[0].distance_to(p[-1]))
			p.append(p[0])
		var alt: bool = d.halt.size() > 0 and not rund
		var w := {"nr": wege.size(), "name": d.name, "punkte": p, "laenge": l, "tempo": float(d.tempo), "rund": rund, "halte": d.halt if rund else [], "halt": d.halt[0] if alt else -1.0, "vorrang": d.halt[1] if alt else "", "ampeln": [], "wagen": []}
		if rund or d.get("kurven", false):
			w.grenze = _grenzen(p, l)
		wege.append(w)
		var s := r.randf() * 60.0
		while s < l[-1] - 20.0:
			var art: String = ["bmw_e30", "skoda_octavia", "skoda_octavia", "mercedes_sprinter"][r.randi() % 4]
			if String(d.name).ends_with("_0") and r.randf() < 0.35:
				art = "mercedes_sprinter"
			var a := StadtStrassenAuto.new(art, r.randi() % 11, true)
			add_child(a)
			wagen.append({"node": a, "weg": w, "s": s, "v": w.tempo, "ziel": w.tempo * r.randf_range(0.90, 1.06), "frei": 1000.0, "vv": 0.0, "i": 0, "wartet": 0.0})
			w.wagen.append(wagen[-1])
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


## Höchsttempo je Punkt: in Kurven nach dem Radius, davor so, dass sanftes Bremsen reicht.
static func _grenzen(p: PackedVector3Array, l: PackedFloat32Array) -> PackedFloat32Array:
	var g := PackedFloat32Array()
	g.resize(p.size())
	g.fill(1000.0)
	for i in range(1, p.size() - 1):
		var w := (p[i] - p[i - 1]).angle_to(p[i + 1] - p[i])
		if w > 0.02:
			g[i] = sqrt(2.4 * minf(l[i] - l[i - 1], l[i + 1] - l[i]) / w)
	for i in range(p.size() - 2, -1, -1):
		g[i] = minf(g[i], sqrt(g[i + 1] * g[i + 1] + 3.2 * (l[i + 1] - l[i])))
	return g


## Punkt auf einem Fahrweg; w.i merkt sich das letzte Stück.
func _punkt(weg: Dictionary, s: float, ab: int) -> Array:
	var l: PackedFloat32Array = weg.laenge
	var p: PackedVector3Array = weg.punkte
	s = fposmod(s, l[-1]) if weg.rund else clampf(s, 0.0, l[-1] - 0.01)
	var i := ab
	if i >= l.size() - 1 or l[i] > s:
		i = maxi(l.bsearch(s) - 1, 0)
	while l[i + 1] < s:
		i += 1
	return [p[i].lerp(p[i + 1], (s - l[i]) / maxf(l[i + 1] - l[i], 0.001)), i]


## Ampeln an Kreuzungen: [Mitte (x, z), halbe Breite in x, halbe Breite in z, Versatz]. Legt je Fahrweg die Haltepunkte fest.
func ampeln(kreuzungen: Array) -> void:
	for w: Dictionary in wege:
		var p: PackedVector3Array = w.punkte
		for i in p.size() - 1:
			var d := p[i + 1] - p[i]
			var quer := absf(d.z) > absf(d.x)
			if minf(absf(d.x), absf(d.z)) > 0.3 or d.length() < 0.5:
				continue
			for k: Array in kreuzungen:
				var m := Vector3(k[0].x, 0, k[0].y)
				var neben := absf(m.x - p[i].x) if quer else absf(m.z - p[i].z)
				if neben > 3.0:
					continue
				var bis := (m - p[i]).dot(d.normalized()) - (float(k[2]) if quer else float(k[1])) - 6.6
				if bis >= 0.0 and bis < d.length():
					w.ampeln.append([w.laenge[i] + bis, quer, k[3]])
		w.ampeln.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])


## Abstand der Wagenfront zur nächsten roten Ampel, sonst 1000.
func _rot(w: Dictionary) -> float:
	var s: float = w.s + (w.node as StadtStrassenAuto).laenge * 0.5
	for q: Array in w.weg.ampeln:
		var d: float = q[0] - s
		if d < -0.5:
			continue
		if d > 45.0:
			break
		if not StadtViertel.gruen(ampelzeit, q[2], q[1]) and d > w.v * w.v / 14.0 - 2.0:
			return maxf(d, 0.05)
		break
	return 1000.0


func _stelle(w: Dictionary) -> void:
	var a := w.node as StadtStrassenAuto
	var r := a.laenge * 0.3 # halber Radstand
	var h := _punkt(w.weg, w.s - r, w.i)
	w.i = h[1]
	var v: Vector3 = _punkt(w.weg, w.s + r, w.i)[0]
	var hinten: Vector3 = h[0]
	if v.distance_squared_to(hinten) > 0.01:
		a.transform = Transform3D(Basis.looking_at(v - hinten, Vector3.UP), (v + hinten) * 0.5 + (w.get("versatz", Vector3.ZERO) as Vector3)) # in eigenen Koordinaten, die Szene liegt in der großen Karte versetzt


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
	var ich := to_local(spieler.global_position) if spieler else Vector3(0, -999, 0)
	_sammle()
	for n in wagen.size():
		var w: Dictionary = wagen[n]
		var a := w.node as StadtStrassenAuto
		var schritt := dt
		var fern := ich - a.position
		if not genau and fern.x * fern.x + fern.z * fern.z > NAH * NAH:
			if (n + _takt) % 4 != 0:
				continue
			schritt = dt * 4.0
			if (n + _takt) % 8 == 0:
				_schau(w)
		elif (n + _takt) % 6 == 0:
			_schau(w)
		var vorn: float = w.frei
		var vv: float = w.vv
		var d := ich - a.position
		if not w.get("mit", false) and absf(d.x) < 40.0 and absf(d.z) < 40.0: # im eigenen Wagen sitzt die Figur nicht im Weg
			var f := -a.basis.z
			var voraus := d.dot(f)
			if voraus > a.laenge * 0.5 - 0.2 and absf(d.y) < 2.5 and absf(d.dot(a.basis.x)) < a.breite * 0.5 + 0.7 and voraus - a.laenge * 0.5 < vorn:
				vorn = voraus - a.laenge * 0.5 - 0.6
				vv = 0.0
			da.append([d.length_squared(), a])
		if (n + _takt) % 3 == 0:
			w.mensch = 1000.0
			w.mensch_v = 0.0
			var vor := -a.basis.z
			var quer := a.basis.x
			for m: Array in _im_weg:
				var e: Vector3 = m[0] - a.position
				var weit := e.dot(vor)
				if weit < 0.0 or weit > 90.0 or absf(e.y) > 3.0:
					continue
				var achse: Vector3 = m[3]
				var laengs := absf(achse.dot(vor))
				var neben := absf(achse.dot(quer))
				weit -= a.laenge * 0.5 + m[1] * laengs + m[2] * neben
				var platz: float = 1.9 if m[1] == 0.0 else 0.45 + m[1] * neben + m[2] * laengs
				if weit > -0.5 and weit < (35.0 if m[1] == 0.0 else SICHT) and absf(e.dot(quer)) < a.breite * 0.5 + platz and weit < w.mensch:
					w.mensch = weit - (1.6 if m[1] == 0.0 else 0.0)
					w.mensch_v = maxf((m[4] as Vector3).dot(vor), 0.0)
		if w.get("mensch", 1000.0) < vorn:
			vorn = maxf(w.mensch, 0.1)
			vv = w.mensch_v
		if not w.weg.ampeln.is_empty():
			var rot := _rot(w) + LUECKE - 0.4 # an der Haltlinie genau stehen
			if rot < vorn:
				vorn = rot
				vv = 0.0
		if w.get("anhalten", false):
			vorn = 0.1
			vv = 0.0
		# Folgeregel: freie Fahrt gegen Bremsweg
		var v: float = w.v
		var soll := LUECKE + maxf(0.0, v * 1.2 + v * (v - vv) / 6.5)
		if w.weg.has("danach") and w.s > w.weg.laenge[-1] - 4.0: # abgebogen
			wechsle(w, wege[w.weg.danach], w.weg.dort)
		var ziel: float = minf(w.ziel, w.get("deckel", INF))
		if w.weg.has("grenze"):
			var naechster: int = mini(int(w.i) + 1, w.weg.laenge.size() - 1)
			var g: float = w.weg.grenze[naechster]
			ziel = minf(ziel, sqrt(g * g + 3.2 * maxf(float(w.weg.laenge[naechster]) - float(w.s), 0.0)))
		var b := 1.6 * (1.0 - pow(v / ziel, 4.0) - pow(soll / maxf(vorn, 0.3), 2.0))
		v = maxf(0.0, v + clampf(b, -8.0, 1.6) * schritt)
		w.v = v
		w.wartet = w.wartet + schritt if v < 0.5 else 0.0
		w.frei += (vv - v) * schritt if vv != INF else 0.0
		w.s += v * schritt
		if w.weg.rund and w.s >= w.weg.laenge[-1]:
			w.s -= w.weg.laenge[-1]
			w.i = 0
		if not w.weg.rund and w.s > w.weg.laenge[-1] - 3.0: # hinter dem Horizont wieder an den Anfang, sobald dort Platz ist
			w.s = w.weg.laenge[-1] - 2.0
			var anfang: Vector3 = _punkt(w.weg, 3.0, 0)[0]
			var platz := spieler == null or ich.distance_to(anfang) > 90.0 # nicht vor den Augen der Spielfigur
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
		if w.has("versatz"):
			w.versatz = (w.versatz as Vector3).move_toward(Vector3.ZERO, v * schritt * 0.06)
			if w.versatz == Vector3.ZERO:
				w.erase("versatz")
		_stelle(w)
		a.rollen(v * schritt)
	da.sort_custom(func(x: Array, y: Array) -> bool: return x[0] < y[0])
	for i in _koerper.size():
		var b := _koerper[i]
		if i < da.size():
			var a := da[i][1] as StadtStrassenAuto
			((b.get_child(0) as CollisionShape3D).shape as BoxShape3D).size = Vector3(a.breite, a.hoehe - 0.15, a.laenge)
			b.global_transform = a.global_transform.translated_local(Vector3(0, a.hoehe * 0.5 + 0.1, 0))
		else:
			b.position = Vector3(i * 20.0, -500, 0)


## Lage von allem, vor dem gebremst wird. Sitzt die Spielfigur in einem Fahrzeug, zählt dieses in ganzer Länge.
func _sammle() -> void:
	_im_weg.clear()
	var alle := fussgaenger.duplicate()
	var eigenes := spieler.get("fzg") as Node3D if spieler else null
	if eigenes and not eigenes in alle and not wagen.any(func(w: Dictionary) -> bool: return w.get("mit", false)):
		alle.append(eigenes)
	var hin := global_transform.affine_inverse()
	for m: Variant in alle:
		if not is_instance_valid(m) or not m.is_inside_tree():
			continue
		var t: Transform3D = hin * (m as Node3D).global_transform
		var lang: Variant = m.get("laenge")
		var v: Variant = m.get("tempo")
		_im_weg.append([t.origin, float(lang) * 0.5 if lang else 0.0, float(m.get("breite") if m.get("breite") else 2.4) * 0.5, -t.basis.z.normalized(), hin.basis * v if v is Vector3 else Vector3.ZERO])


## Nimmt einen Wagen aus dem Verkehr, weil ihn jemand selbst fährt. Gibt sein Tempo zurück.
func nimm(a: StadtStrassenAuto) -> float:
	for w: Dictionary in wagen:
		if w.node == a:
			wagen.erase(w)
			w.weg.wagen.erase(w)
			_knoten.clear()
			return w.v
	return 0.0


## Reiht einen Wagen auf dem nächsten Fahrweg ein; leer, wenn keiner in der Nähe in diese Richtung führt.
func reihe_ein(a: StadtStrassenAuto, v: float, hoechstens := 9.0) -> Dictionary:
	var best := hoechstens
	var out := {}
	var hier := to_local(a.global_position)
	var vor := (global_basis.inverse() * -a.global_basis.z).normalized()
	for weg: Dictionary in wege:
		var p: PackedVector3Array = weg.punkte
		for i in p.size() - 1:
			var q := Geometry3D.get_closest_point_to_segment(hier, p[i], p[i + 1])
			var d := q.distance_to(hier)
			if d < best and (p[i + 1] - p[i]).normalized().dot(vor) > 0.35:
				best = d
				out = {"node": a, "weg": weg, "s": float(weg.laenge[i]) + p[i].distance_to(q), "v": v, "ziel": weg.tempo, "frei": 1000.0, "vv": 0.0, "i": i, "wartet": 0.0}
	if out:
		wagen.append(out)
		out.weg.wagen.append(out)
	return out


## Lässt einen Wagen über einen Bogen auf einen kreuzenden Fahrweg abbiegen. false, solange dort jemand kommt.
func biege(w: Dictionary, bogen: PackedVector3Array, nach: int, s: float) -> bool:
	if _belegt([[nach, s - 8.0, s + 4.0, 7.0, 9999.0, 4.0]], w):
		return false
	var l := PackedFloat32Array([0.0])
	for i in range(1, bogen.size()):
		l.append(l[-1] + bogen[i].distance_to(bogen[i - 1]))
	w.weg.wagen.erase(w)
	w.weg = {"nr": -1, "name": "bogen", "punkte": bogen, "laenge": l, "tempo": 7.0, "rund": false, "halte": [], "halt": -1.0, "vorrang": "", "ampeln": [], "wagen": [w],
		"grenze": _grenzen(bogen, l), "danach": nach, "dort": s}
	w.s = 0.0
	w.i = 0
	w.ziel = 7.0
	return true


## Setzt einen Wagen auf einen anderen Fahrweg, der hier auf derselben Spur liegt. s: Station in der Nähe.
func wechsle(w: Dictionary, weg: Dictionary, s: float, hoechstens := 1.3) -> bool:
	var hier: Vector3 = _punkt(w.weg, w.s, w.i)[0]
	var lang: float = weg.laenge[-1]
	var best := hoechstens
	var neu := -1.0
	var x := -50.0
	while x < 30.0:
		var d: float = (_punkt(weg, s + x, 0)[0] as Vector3).distance_to(hier)
		if d < best:
			best = d
			neu = s + x
		x += 0.25
	if neu == -1.0:
		return false
	w.weg.wagen.erase(w)
	w.weg = weg
	w.s = fposmod(neu, lang) if weg.rund else neu
	w.i = 0
	w.ziel = weg.tempo
	weg.wagen.append(w)
	w.versatz = hier - (_punkt(weg, w.s, 0)[0] as Vector3) # die Spuren weichen etwas ab: weich hinüberziehen
	return true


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
	if w.weg.rund:
		var lang: float = w.weg.laenge[-1]
		for o: Dictionary in w.weg.wagen: # Vordermann auf demselben Weg, auch um die Kurve herum
			if o != w:
				var l := fposmod(o.s - w.s, lang) - (a.laenge + (o.node as StadtStrassenAuto).laenge) * 0.5
				if l < best and l < SICHT:
					best = maxf(l, 0.1)
					vv = o.v
		for g: Array in w.weg.halte:
			var bis := fposmod(float(g[0]) - w.s, lang)
			if bis < 60.0 and bis < best and w.v * w.v < 12.0 * bis + 1.0 and _belegt(g[1], w):
				best = maxf(bis - 0.5, 0.1)
				vv = 0.0
	w.frei = best
	w.vv = vv


## Kommt auf einem der Wege mit Vorfahrt ein Wagen, oder steht dort noch einer? auf: [[Weg, von, bis, Mindestabstand], …]
func _belegt(auf: Array, wer: Dictionary) -> bool:
	var mut := clampf(1.15 - float(wer.wartet) / 60.0, 0.75, 1.0) # wer lange steht, nimmt auch eine kleinere Lücke
	for k: Array in auf:
		var weg: Dictionary = wege[int(k[0])]
		var lang: float = weg.laenge[-1]
		var g: float = minf(weg.grenze[_punkt(weg, float(k[1]), 0)[1]], weg.tempo) * 1.1 # so schnell sind sie dort höchstens
		for o: Dictionary in weg.wagen:
			if fposmod(float(k[1]) - o.s, lang) < minf(maxf(minf(o.v, maxf(g, o.v * 0.65)) * float(k[5]) * mut, float(k[3])), float(k[4])) or fposmod(o.s - float(k[1]), lang) < float(k[2]) - float(k[1]) + 4.0:
				return true
	return false
