class_name StadtLeben
extends Node3D
## Belebt die Stadt rund um die Kamera mit festem Vorrat: Fußgänger auf den Gehwegen, Gäste auf Bänken und an Tischen, echtes Licht unter
## den nächsten Laternen. Wer zu weit weg ist, taucht außerhalb des Blickfeldes an anderer Stelle wieder auf.

const LAEUFER := 34
const GAESTE := 22
const LAMPEN := 26
const WEIT := 135.0 ## weiter entfernte Figuren werden umgesetzt
const NAH := 26.0 ## näher taucht niemand auf, auch nicht hinter dem Rücken
const WATT := 9.0

var s: StadtViertel
var leute: StadtPassanten
var zeit: StadtTageszeit
var verkehr: StadtStrassenVerkehr
var _laeufer: Array[Dictionary] = []
var _gaeste: Array[Dictionary] = [] ## {node, platz}
var _lampen: Array[OmniLight3D] = []
var _besetzt := {}
var _kurven := {}
var _runden: Array = [] ## [Mitte, Name der Runde]
var _raster := {} # Zelle -> Laternen
var _takt := 0.0
var _rng := RandomNumberGenerator.new()
var _ampel := 0.0


func _init(viertel: StadtViertel, passanten: StadtPassanten, uhr: StadtTageszeit, autos: StadtStrassenVerkehr) -> void:
	s = viertel
	leute = passanten
	zeit = uhr
	verkehr = autos
	name = "Leben"
	_rng.seed = 12


func _ready() -> void:
	for p in s.laternen:
		var k := Vector2i(floori(p.x / 60.0), floori(p.z / 60.0))
		if not _raster.has(k):
			_raster[k] = []
		_raster[k].append(p)
	for i in LAMPEN if not "lampen" in StadtPlatz.ohne else 0:
		var l := OmniLight3D.new()
		l.light_color = Color(1.0, 0.74, 0.44)
		l.omni_range = 19.0
		l.light_size = 0.10
		l.visible = false
		add_child(l)
		_lampen.append(l)
	if leute == null or "leute" in StadtPlatz.ohne or "passanten" in StadtPlatz.ohne:
		return
	for k: Vector2i in s.bloecke:
		var b: Dictionary = s.bloecke[k]
		if b.art in [StadtViertel.HAEUSER, StadtViertel.PARK, StadtViertel.TURM, StadtViertel.MARKT]:
			_runden.append([b.c, "%d,%d" % [k.x, k.y]])
			var oben := Vector2i(k.x, k.y + 60)
			if s.bloecke.has(oben) and s.bloecke[oben].art in [StadtViertel.HAEUSER, StadtViertel.PARK] and b.art != StadtViertel.MARKT: # über den Zebrastreifen in den Nachbarblock
				_runden.append([b.c + Vector2(0, 30), "%d,%d+" % [k.x, k.y]])
	for q: Array in s.pfade: # auf Markt und Parkwegen ist mehr los
		for i in 3:
			_runden.append(q)
	for i in LAEUFER:
		var w := leute.geht(StadtPassanten.ARTEN[i % 12], _runde(_runden[0][1]), 0.0, true, _rng.randf_range(0.2, 0.45), i, i % 7 == 3)
		w.warte = _wartet
		w.kreuzung = Vector2.ZERO
		w.node.visible = false
		w.node.position.y = -300.0
		_laeufer.append(w)
	for i in GAESTE:
		var haltung: String = ["sitzen", "sitzen_handy", "sitzen", "reden", "stehen", "zuhoeren", "sitzen", "handy"][i % 8]
		var n := leute.steht(StadtPassanten.ARTEN[(i * 5 + 3) % 12], haltung, Vector3(0, -300, 0), 0.0, i)
		n.visible = false
		_gaeste.append({"node": n, "haltung": haltung, "platz": -1})


## Wegpunkte einer Runde um ein Baufeld, mit + um zwei Felder über die Straße dazwischen.
func _runde(n: String) -> PackedVector3Array:
	var k := Vector2i(int(n.get_slice(",", 0)), int(n.get_slice(",", 1).trim_suffix("+")))
	var b: Dictionary = s.bloecke[k]
	var c: Vector2 = b.c
	var x: float = b.hb - 1.75
	var y := StadtViertel.HT - 1.55
	var p: Array
	if n.ends_with("+"):
		var f := StadtViertel.F
		p = [[-x + 2, -y], [x - 2, -y], [x, -y + 2], [x - 0.3, 24], [x - 0.3, 25.3, f], [x - 0.3, 34.7, f], [x - 0.3, 36], [x, 58 + y], [x - 2, 60 + y], [-x + 2, 60 + y], [-x, 58 + y], [-x + 0.3, 36], [-x + 0.3, 34.7, f], [-x + 0.3, 25.3, f], [-x + 0.3, 24], [-x, -y + 2]]
	else:
		p = [[-x + 2, -y], [x - 2, -y], [x, -y + 2], [x, y - 2], [x - 2, y], [-x + 2, y], [-x, y - 2], [-x, -y + 2]]
	var r := PackedVector3Array()
	for q: Array in p:
		r.append(StadtPlatz.v(c.x + q[0], c.y + q[1], q[2] if q.size() > 2 else StadtViertel.G))
	return r


func _kurve(n: String) -> Curve3D:
	if not _kurven.has(n):
		var p := _runde(n)
		var c := Curve3D.new()
		c.bake_interval = 0.25
		for i in p.size() + 1:
			var a := p[i % p.size()]
			var vor := p[posmod(i - 1, p.size())]
			var nach := p[(i + 1) % p.size()]
			var t := (nach - vor).normalized() * minf(1.1, minf(a.distance_to(vor), a.distance_to(nach)) * 0.4)
			c.add_point(a, -t, t)
		_kurven[n] = c
	return _kurven[n]


## Wie viele Menschen unterwegs sind: mittags alle, nachts ein Viertel.
func _anteil() -> float:
	var h := zeit.stunde
	return 0.25 + 0.75 * smoothstep(5.5, 9.0, h) * (1.0 - smoothstep(20.5, 24.0, h))


func _process(dt: float) -> void:
	_ampel = fposmod(_ampel + dt, 4400.0)
	RenderingServer.global_shader_parameter_set("ampelzeit", _ampel)
	if verkehr:
		verkehr.ampelzeit = _ampel
	_takt -= dt
	if _takt > 0.0:
		return
	_takt = 0.2
	var cam := get_viewport().get_camera_3d()
	if cam:
		verteile(cam, 2)


## Setzt höchstens je Figuren um; für Standbilder mit großer Zahl aufrufen.
func verteile(cam: Camera3D, je: int) -> void:
	_licht(cam.global_position)
	var ort := cam.global_position
	var frei := je
	var soll := roundi(_laeufer.size() * _anteil())
	for i in _laeufer.size():
		var w := _laeufer[i]
		var n: Node3D = w.node
		var fern := not n.visible or n.position.distance_to(ort) > WEIT
		if i >= soll:
			if n.visible and fern or not n.visible:
				n.visible = false
				n.position.y = -300.0
			continue
		if not fern or frei <= 0:
			continue
		for versuch in 12:
			var r: Array = _runden[_rng.randi() % _runden.size()]
			if (r[0] as Vector2).distance_to(Vector2(ort.x, -ort.z)) > WEIT + 35.0:
				continue
			var c: Curve3D = r[1] if r[1] is Curve3D else _kurve(r[1])
			var l := c.get_baked_length()
			var x := _rng.randf() * l
			var p := c.sample_baked(x)
			if p.distance_to(ort) > WEIT - 10.0 or not _darf(cam, p, je):
				continue
			w.weg = c
			w.kreis = r.size() < 3 or bool(r[2])
			w.laenge = l
			w.s = x
			w.rueck = _rng.randf() < 0.5
			w.ist = 1.0
			n.visible = true
			leute._stelle(w, 1.0)
			var quert := r.size() < 3 and String(r[1]).ends_with("+")
			w.kreuzung = r[0] if quert else Vector2.INF # die Straße liegt auf der Mitte der Doppelrunde
			_quert(n, quert)
			frei -= 1
			break
	_setze_gaeste(cam, je)


## Steht die Person am Zebrastreifen und zeigt ihre Ampel Rot oder gleich Rot?
func _wartet(w: Dictionary, f: Vector3) -> bool:
	var m: Vector2 = w.kreuzung
	if not m.is_finite():
		return false
	var p := (w.node as Node3D).position
	var y := -p.z - m.y
	if absf(y) < 5.2 or absf(y) > 6.6 or f.z * y < 0.3: # nur kurz vor dem Bordstein, mit Blick zur Straße
		return false
	var ab := StadtViertel.versatz(StadtViertel.raster(m.x) + (40.0 if p.x > m.x else -40.0), m.y) if absf(m.x) > 60.0 else StadtViertel.versatz(signf(m.x) * 65.0 if absf(p.x) > absf(m.x) else 0.0, m.y)
	return not (StadtViertel.gruen(_ampel, ab, true) and StadtViertel.gruen(_ampel + 7.0, ab, true))


func _quert(n: Node3D, ja: bool) -> void:
	if verkehr:
		if ja and not n in verkehr.fussgaenger:
			verkehr.fussgaenger.append(n)
		elif not ja:
			verkehr.fussgaenger.erase(n)


## Auftauchen nur, wo es niemand sieht: weit weg oder außerhalb des Bildes. Beim ersten Füllen (je groß) überall.
func _darf(cam: Camera3D, p: Vector3, je: int) -> bool:
	if je > 20:
		return p.distance_to(cam.global_position) > 3.0
	return p.distance_to(cam.global_position) > NAH and (not cam.is_position_in_frustum(p + Vector3.UP) or p.distance_to(cam.global_position) > 105.0)


func _setze_gaeste(cam: Camera3D, je: int) -> void:
	var ort := cam.global_position
	var soll := roundi(_gaeste.size() * _anteil())
	var frei := je
	var nahe: Array[int] = []
	for i in _gaeste.size():
		var g := _gaeste[i]
		var weg: bool = g.platz >= 0 and (s.sitze[g.platz][0] as Vector3).distance_to(ort) > 95.0
		if weg or (i >= soll and g.platz >= 0 and not cam.is_position_in_frustum(g.node.position)):
			_besetzt.erase(g.platz)
			g.platz = -1
			g.node.visible = false
			g.node.position.y = -300.0
		if g.platz >= 0 or i >= soll or frei <= 0:
			continue
		if nahe.is_empty():
			for k in s.sitze.size():
				if not _besetzt.has(k) and absf(s.sitze[k][0].x - ort.x) < 85.0 and absf(s.sitze[k][0].z - ort.z) < 85.0:
					nahe.append(k)
			if nahe.is_empty():
				return
			nahe.sort_custom(func(a: int, b: int) -> bool: return s.sitze[a][0].distance_squared_to(ort) < s.sitze[b][0].distance_squared_to(ort))
		for k in nahe:
			var q: Array = s.sitze[k]
			if _besetzt.has(k) or q[2] != g.haltung or not _darf(cam, q[0], je):
				continue
			_besetzt[k] = true
			g.platz = k
			g.node.position = q[0]
			g.node.rotation.y = q[1]
			g.node.visible = true
			frei -= 1
			break


## Echte Lampen unter die nächsten Laternen; sie blenden mit der Entfernung aus, dahinter übernimmt der Lichtschein am Boden.
func _licht(ort: Vector3) -> void:
	var an := smoothstep(5.0, 0.5, zeit.hoehe)
	StadtViertel.lichtkreis().set_shader_parameter("staerke", an * 0.10)
	if an < 0.01:
		for l in _lampen:
			l.visible = false
		return
	var nahe: Array[Vector3] = []
	var k := Vector2i(floori(ort.x / 60.0), floori(ort.z / 60.0))
	for i in range(-2, 3):
		for j in range(-2, 3):
			for p: Vector3 in _raster.get(k + Vector2i(i, j), []):
				nahe.append(p)
	nahe.sort_custom(func(a: Vector3, b: Vector3) -> bool: return a.distance_squared_to(ort) < b.distance_squared_to(ort))
	var grenze := nahe[_lampen.size()].distance_to(ort) if nahe.size() > _lampen.size() else 130.0
	var offen: Array[OmniLight3D] = []
	var gewollt := {}
	for p in nahe.slice(0, _lampen.size()):
		gewollt[p] = true
	for l in _lampen:
		if gewollt.has(l.position):
			gewollt.erase(l.position)
		else:
			offen.append(l)
	for p: Vector3 in gewollt:
		(offen.pop_back() as OmniLight3D).position = p
	for l in offen:
		l.position.y = -400.0
	for l in _lampen:
		l.light_energy = WATT * an * (1.0 - smoothstep(grenze * 0.72, grenze, l.position.distance_to(ort)))
		l.visible = l.light_energy > 0.02
