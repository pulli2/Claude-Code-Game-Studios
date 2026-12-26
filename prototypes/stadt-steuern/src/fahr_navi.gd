class_name FahrNavi
extends RefCounted
## Straßennetz als Graph über die Fahrwege des Verkehrs: kürzester Weg von irgendwo nach irgendwo.
## Dieselbe Route zeigt die Karte beim Selbstfahren und folgt der Wagen, wenn er allein fährt.

const SCHRITT := 20.0
const GLEICH := 1.3 ## so nah liegen zwei Fahrwege auf derselben Spur

## Orte zum Anwählen in Metern der Karte (x Nord, z Ost), siehe stadt/karte/lage.md
const ORTE := {
	"Sunrock Plaza": Vector2(0, 0), "Uferstraße": Vector2(-181, 568), "Hauptbahnhof": Vector2(960, 22), "Flughafen Strand": Vector2(130, 2030),
	"Flughafen Berg": Vector2(1560, -1500), "Militärstützpunkt": Vector2(785, -2260), "Skigebiet": Vector2(2472, -1120), "Skidorf": Vector2(2790, -870),
	"Aussichtspunkt": Vector2(2520, 712), "Dorf": Vector2(2080, 1650), "Steinbruch": Vector2(1850, 2700), "Raststätte": Vector2(1100, 2684), "Bauernhof": Vector2(930, 2470), # Anfahrten aus RingOrte.ZIELE
}

var verkehr: StadtStrassenVerkehr
var linien: Array[PackedVector2Array] = [] ## Fahrwege in der Karte (x, z), zum Zeichnen
var grenzen := Rect2()
var orte := PackedStringArray() ## die Orte aus ORTE, an denen hier eine Straße vorbeiführt
var ziel := Vector3.INF ## Punkt auf der Straße, in der Welt
var zielname := ""
var route := PackedVector3Array() ## Punkte in der Welt
var strecke := PackedInt64Array() ## dieselben Punkte im Graphen
var _netz := AStar3D.new() ## was der Verkehr fahren kann: Spur wechseln, an Einmündungen abbiegen
var _frei := AStar3D.new() ## für Selbstfahrer: dazu wenden
var _bogen := {} ## Vector2i(von, nach) -> Punkte zum Abbiegen, in der Welt
var _weg := PackedInt32Array() ## Punkt im Graphen -> Fahrweg
var _s := PackedFloat32Array() ## und Station darauf
var _nahe := {} ## Feld (40 m) -> Punkte
var _bei := 0 ## so weit ist die Route schon gefahren


func _init(v: StadtStrassenVerkehr) -> void:
	verkehr = v
	var t := v.global_transform
	var erste := PackedInt32Array()
	_netz.reserve_space(12000)
	for k in v.wege.size():
		var weg: Dictionary = v.wege[k]
		var lang: float = weg.laenge[-1]
		var n := maxi(2, roundi(lang / SCHRITT))
		var ab := _weg.size()
		erste.append(ab)
		var linie := PackedVector2Array()
		var i := 0
		for j in n + (0 if weg.rund else 1):
			var s := lang * j / n
			var q: Array = v._punkt(weg, s, i)
			i = q[1]
			var o: Vector3 = t * (q[0] as Vector3)
			var id := _weg.size()
			_netz.add_point(id, o, 1.0)
			_weg.append(k)
			_s.append(s)
			linie.append(Vector2(o.x, o.z))
			var f := _feld(o)
			if not _nahe.has(f):
				_nahe[f] = PackedInt32Array()
			_nahe[f].append(id)
			if j > 0:
				_netz.connect_points(id - 1, id, false)
		if weg.rund:
			_netz.connect_points(_weg.size() - 1, ab, false)
			linie.append(linie[0])
		linien.append(linie)
	grenzen = Rect2(linien[0][0], Vector2.ZERO)
	for l in linien:
		for p in l:
			grenzen = grenzen.expand(p)
	for id in _weg.size(): # wo zwei Wege auf derselben Spur liegen, darf man wechseln
		var o := _netz.get_point_position(id)
		var r := richtung(id)
		var beste := {} # Fahrweg -> [Vorsprung, Punkt]
		for q in _umher(o, 1):
			if _weg[q] == _weg[id]:
				continue
			var d := _netz.get_point_position(q) - o
			var vor := d.dot(r)
			if vor < 4.0 or vor > SCHRITT + 5.0 or absf(d.y) > 1.5 or richtung(q).dot(r) < 0.97:
				continue
			if absf(d.dot(r.cross(Vector3.UP))) < GLEICH and (not beste.has(_weg[q]) or vor < beste[_weg[q]][0]):
				beste[_weg[q]] = [vor, q]
		for b: Array in beste.values():
			_netz.connect_points(id, b[1], false)
	_abbiegen()
	for o: String in ORTE:
		var id := naechster(Vector3(ORTE[o].x, 0, ORTE[o].y), Vector3.ZERO, 280.0)
		if id >= 0 and Vector2(ort(id).x, ort(id).z).distance_to(ORTE[o]) < 260.0:
			orte.append(o)
	for id in _weg.size():
		_frei.add_point(id, ort(id))
	for id in _weg.size():
		for q in _netz.get_point_connections(id):
			_frei.connect_points(id, q, false)
		if _autobahn(id):
			continue
		for q in _umher(ort(id), 1): # wenden
			var d := ort(q) - ort(id)
			if not _autobahn(q) and d.length() < 14.0 and absf(d.y) < 1.0 and richtung(q).dot(richtung(id)) < -0.9:
				_frei.connect_points(id, q, false)


func _autobahn(id: int) -> bool:
	return String(verkehr.wege[_weg[id]].name).begins_with("a_")


## Wo der Verkehr Vorfahrt gewährt, liegt eine Einmündung: dort verbindet ein Bogen die kreuzenden Fahrwege.
func _abbiegen() -> void:
	var t := verkehr.global_transform
	for weg: Dictionary in verkehr.wege:
		for h: Array in weg.halte:
			if (h[1] as Array).is_empty():
				continue
			var mitte: Vector3 = t * (verkehr._punkt(weg, float(h[0]) + 6.0, 0)[0] as Vector3)
			var da := Array(_umher(mitte, 1)).filter(func(id: int) -> bool: return ort(id).distance_to(mitte) < 48.0 and not _autobahn(id))
			for a: int in da:
				for b: int in da:
					if _weg[a] == _weg[b] or _netz.are_points_connected(a, b, false):
						continue
					var u := richtung(a)
					var w := richtung(b)
					var d := ort(b) - ort(a)
					if absf(d.y) > 1.0 or absf(u.dot(w)) > 0.8:
						continue
					var nenner := u.x * w.z - u.z * w.x
					var vor := (d.x * w.z - d.z * w.x) / nenner # bis zum Schnittpunkt der beiden Spuren
					var nach := (d.x * u.z - d.z * u.x) / nenner # und von ihm weiter bis b (negativ gezählt)
					if vor < 8.0 or vor > 28.0 or -nach < 8.0 or -nach > 28.0:
						continue
					var x := ort(a) + u * vor
					if x.distance_to(mitte) > 24.0:
						continue
					x.y = (ort(a).y + ort(b).y) / 2.0
					_bogen[Vector2i(a, b)] = Rollspur.runden(PackedVector3Array([ort(a), x, ort(b)]), 7.5)
					_netz.connect_points(a, b, false)


func _feld(o: Vector3) -> Vector2i:
	return Vector2i(floori(o.x / 40.0), floori(o.z / 40.0))


func _umher(o: Vector3, weit: int) -> PackedInt32Array:
	var out := PackedInt32Array()
	var f := _feld(o)
	for i in range(-weit, weit + 1):
		for j in range(-weit, weit + 1):
			out.append_array(_nahe.get(f + Vector2i(i, j), PackedInt32Array()))
	return out


func ort(id: int) -> Vector3:
	return _netz.get_point_position(id)


## Fahrtrichtung an einem Punkt.
func richtung(id: int) -> Vector3:
	var n := id + 1
	if n >= _weg.size() or _weg[n] != _weg[id]:
		return (ort(id) - ort(id - 1)).normalized()
	return (ort(n) - ort(id)).normalized()


## Nächster Punkt des Netzes; mit Kurs nur einer, der ungefähr dorthin führt.
func naechster(o: Vector3, kurs := Vector3.ZERO, weit := 200.0) -> int:
	var best := -1
	var nah := INF
	for id in _umher(o, ceili(weit / 40.0)):
		var d := ort(id) - o
		var l := d.length() + absf(d.y) * 3.0
		if kurs != Vector3.ZERO:
			l += (1.0 - richtung(id).dot(kurs)) * 30.0 + maxf(0.0, -d.dot(kurs)) # lieber voraus und in Fahrtrichtung
		if l < nah:
			nah = l
			best = id
	return best


## Legt das Ziel auf die nächste Straße. Liefert den Abstand dorthin, INF, wenn keine in der Nähe ist.
func waehle(wo: Vector3, name_ := "Markierung") -> float:
	var best := -1
	for weit: float in [120.0, 480.0, 1200.0]:
		best = naechster(wo, Vector3.ZERO, weit)
		if best >= 0:
			break
	if best < 0:
		return INF
	ziel = ort(best)
	zielname = name_
	route.clear()
	strecke.clear()
	return Vector2(wo.x - ziel.x, wo.z - ziel.z).length()


func loesche() -> void:
	ziel = Vector3.INF
	zielname = ""
	route.clear()
	strecke.clear()


## Neue Route von hier. Beide Fahrtrichtungen am Ziel zählen, die kürzere gewinnt.
func berechne(von: Vector3, kurs: Vector3, selbst := true) -> bool:
	var netz := _frei if selbst else _netz
	route.clear()
	strecke.clear()
	_bei = 0
	if not ziel.is_finite():
		return false
	var a := naechster(von, kurs)
	if a < 0:
		return false
	var kurz := INF
	var gesehen := {}
	for b in _umher(ziel, 1):
		if ort(b).distance_to(ziel) > 25.0 or gesehen.has(_weg[b]):
			continue
		gesehen[_weg[b]] = true
		var w := netz.get_id_path(a, b)
		if w.is_empty() or w[-1] != b:
			continue
		var l := 0.0
		for i in range(1, w.size()):
			l += ort(w[i]).distance_to(ort(w[i - 1]))
		if l < kurz:
			kurz = l
			strecke = w
	for id in strecke:
		route.append(ort(id))
	return not strecke.is_empty()


## Rückt auf der Route vor. Liefert [Rest in m, Abstand zur Route].
func stand(o: Vector3) -> Vector2:
	if route.size() < 2:
		return Vector2(o.distance_to(ziel) if ziel.is_finite() else INF, INF)
	var best := INF
	var bei := _bei
	for i in range(_bei, mini(_bei + 12, route.size())):
		var d := route[i].distance_to(o)
		if d < best:
			best = d
			bei = i
	_bei = bei
	var rest := 0.0
	for i in range(bei + 1, route.size()):
		rest += route[i].distance_to(route[i - 1])
	return Vector2(rest, best)


func offen() -> PackedVector3Array:
	return route.slice(_bei)


## Führt einen Wagen des Verkehrs über die Route: wechselt an gemeinsamen Stücken den Fahrweg und biegt an Einmündungen ab.
## true = am Ziel.
func fuehre(w: Dictionary) -> bool:
	if strecke.is_empty():
		return false
	var o := (w.node as Node3D).global_position
	stand(o)
	w.erase("deckel")
	w.erase("anhalten")
	if w.weg.has("danach"):
		return false
	if _bei >= strecke.size() - 1 or route[-1].distance_to(o) < 14.0:
		return true
	for i in range(maxi(_bei - 1, 0), mini(_bei + 5, strecke.size() - 1)):
		var k := _weg[strecke[i + 1]]
		if k == w.weg.nr or _weg[strecke[i]] != w.weg.nr:
			continue
		var bogen: PackedVector3Array = _bogen.get(Vector2i(strecke[i], strecke[i + 1]), PackedVector3Array())
		if bogen.is_empty():
			if i < _bei + 3:
				verkehr.wechsle(w, verkehr.wege[k], _s[strecke[i + 1]], GLEICH)
			break
		var bis := fposmod(_s[strecke[i]] - float(w.s) + 20.0, float(w.weg.laenge[-1])) - 20.0
		w.deckel = sqrt(36.0 + 3.0 * maxf(bis, 0.0))
		if bis < 0.4 and not verkehr.biege(w, verkehr.global_transform.affine_inverse() * bogen, k, _s[strecke[i + 1]]):
			w.anhalten = true
		break
	return false
