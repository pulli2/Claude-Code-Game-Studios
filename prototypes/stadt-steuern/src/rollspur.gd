class_name Rollspur
extends RefCounted
## Weg am Boden, dem ein Flugzeug genau folgt: gerundete Ecken, langsamer in Kurven, Halt an einer Stelle oder vor einem Hindernis.

const SCHRITT := 1.0

var punkte := PackedVector3Array() ## alle SCHRITT Meter
var tempo := PackedFloat32Array() ## Höchsttempo an jedem Punkt (m/s)
var s := 0.0
var v := 0.0
var rueck := false ## rückwärts: das Heck zeigt in Fahrtrichtung
var halt := INF ## Haltepunkt in m, etwa vor der Startbahn
var hindernis := false
var kruemmung := 0.0 ## 1/m, positiv = links
var a_an := 0.7
var a_ab := 1.1


func _init(ecken: PackedVector3Array, radius: float, vmax: float, rueckwaerts := false) -> void:
	rueck = rueckwaerts
	punkte = runden(ecken, radius)
	var n := punkte.size()
	tempo.resize(n)
	for i in n:
		var k := absf(_kurve(i))
		tempo[i] = minf(vmax, sqrt(0.55 / k)) if k > 0.0005 else vmax
	tempo[n - 1] = 0.0
	for i in range(n - 2, -1, -1):
		tempo[i] = minf(tempo[i], sqrt(tempo[i + 1] * tempo[i + 1] + 2.0 * 0.45 * punkte[i].distance_to(punkte[i + 1])))


## Ersetzt jede Ecke durch einen Bogen und teilt den Weg in gleiche Schritte.
static func runden(p: PackedVector3Array, radius: float) -> PackedVector3Array:
	var q := PackedVector3Array()
	for e in p: # doppelte Punkte weglassen
		if q.is_empty() or q[-1].distance_to(e) > 0.05:
			q.append(e)
	var roh := PackedVector3Array([q[0]])
	for i in range(1, q.size() - 1):
		var a := q[i - 1] - q[i]
		var b := q[i + 1] - q[i]
		var winkel := PI - a.angle_to(b) # Richtungsänderung
		if winkel < 0.01:
			roh.append(q[i])
			continue
		var t := minf(radius * tan(minf(winkel, 3.0) / 2.0), minf(a.length(), b.length()) * 0.499)
		var r := t / tan(minf(winkel, 3.0) / 2.0)
		var von := q[i] + a.normalized() * t
		var nach := q[i] + b.normalized() * t
		var mitte := q[i] + (a.normalized() + b.normalized()).normalized() * Vector2(r, t).length()
		var n := maxi(2, ceili(r * winkel / SCHRITT))
		for k in n + 1:
			roh.append(mitte + (von - mitte).slerp(nach - mitte, float(k) / n))
	roh.append(q[-1])
	var out := PackedVector3Array([roh[0]])
	var rest := SCHRITT
	for i in roh.size() - 1:
		var l := roh[i].distance_to(roh[i + 1])
		var x := rest
		while x < l:
			out.append(roh[i].lerp(roh[i + 1], x / l))
			x += SCHRITT
		rest = x - l
	if out[-1].distance_to(roh[-1]) > 0.02:
		out.append(roh[-1])
	return out


func laenge() -> float:
	return (punkte.size() - 1) * SCHRITT if punkte.size() < 2 else (punkte.size() - 2) * SCHRITT + punkte[-2].distance_to(punkte[-1])


func _kurve(i: int) -> float:
	var w := 3
	if i < w or i + w >= punkte.size():
		return 0.0
	var a := punkte[i] - punkte[i - w]
	var b := punkte[i + w] - punkte[i]
	return a.signed_angle_to(b, Vector3.UP) / ((a.length() + b.length()) / 2.0)


func fertig() -> bool:
	return s >= laenge() - 0.02


## Steht am Haltepunkt.
func wartet() -> bool:
	return s >= halt - 0.3 and v < 0.05


func weiter(dt: float) -> void:
	var i := clampi(floori(s / SCHRITT), 0, tempo.size() - 1)
	var ziel := tempo[i]
	if halt < INF:
		ziel = minf(ziel, sqrt(maxf(0.0, 2.0 * 0.5 * (halt - 0.1 - s))))
	if hindernis:
		ziel = 0.0
	else:
		if s < laenge() - 0.02 and s < halt - 0.1:
			ziel = maxf(ziel, 0.25) # nicht kurz vor dem Ziel verhungern
	v = move_toward(v, ziel, dt * (a_an if ziel > v else a_ab))
	s = minf(s + v * dt, laenge())
	kruemmung = _kurve(i)


## Stelle und Richtung auf dem Weg.
func ort(x: float) -> Vector3:
	x = clampf(x, 0.0, laenge())
	var i := clampi(floori(x / SCHRITT), 0, punkte.size() - 2)
	var l := punkte[i].distance_to(punkte[i + 1])
	return punkte[i].lerp(punkte[i + 1], clampf((x - i * SCHRITT) / maxf(l, 0.001), 0.0, 1.0))


func richtung(x: float) -> Vector3:
	var d := ort(minf(x + 1.5, laenge())) - ort(maxf(x - 1.5, 0.0))
	d.y = 0.0
	return d.normalized() * (-1.0 if rueck else 1.0)
