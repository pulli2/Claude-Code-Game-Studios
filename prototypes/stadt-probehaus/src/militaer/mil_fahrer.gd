class_name MilFahrer
extends RefCounted
## Fährt ein Militärfahrzeug allein eine Rundstrecke ab (Punkte in Weltkoordinaten, geschlossen). Bremst vor Kurven und
## Hindernissen, setzt nach Umwegen des Spielers am nächsten Punkt der Strecke wieder ein.

var strecke := PackedVector3Array()
var tempo := 7.0
var halten := false
var anfahrt := PackedVector3Array() ## Weg vom Stellplatz zur Strecke, einmal gefahren
var danach := 0 ## Punkt der Strecke, an dem die Anfahrt endet
var _i := -1
var _fest := 0.0
var _zurueck := 0.0
var _frei := true
var _takt := 0


func _init(punkte: PackedVector3Array, v := 7.0) -> void:
	strecke = punkte
	tempo = v


func neu_einfaedeln() -> void:
	anfahrt.clear()
	_i = -1


func lenken(f: MilFahrzeug, dt: float) -> void:
	if halten or strecke.size() < 2:
		f.gas = 0.0
		f.lenken = 0.0
		f.bremse = 0.7 if halten else 0.0
		return
	var hier := f.global_position
	var vor := -f.global_basis.z
	var nah := absf(f.tempo) * 0.5 + f.laenge * 0.4 + 1.5
	if anfahrt:
		var k := Wegsuche.naechster(anfahrt, 0, mini(8, anfahrt.size()), hier)
		while k < anfahrt.size() and Vector2(anfahrt[k].x - hier.x, anfahrt[k].z - hier.z).length() < nah:
			k += 1
		anfahrt = anfahrt.slice(k)
		_i = danach
	if _i < 0:
		var best := INF
		for k in strecke.size():
			var weg := strecke[k] - hier
			var d := weg.length() * (1.0 if weg.dot(vor) > 0.0 else 1.6)
			if d < best:
				best = d
				_i = k
	var blick := maxf(5.0, absf(f.tempo) * 0.9 + f.laenge * 0.45)
	var n := strecke.size()
	if anfahrt.is_empty(): # nie einem Punkt nachkreisen, an dem es schon vorbei ist
		_i = Wegsuche.naechster(strecke, _i, 10, hier)
	while Vector2(strecke[_i].x - hier.x, strecke[_i].z - hier.z).length() < blick:
		_i = (_i + 1) % n
	var ziel := (anfahrt[0] if anfahrt else strecke[_i]) - hier
	var w := vor.signed_angle_to(Vector3(ziel.x, 0, ziel.z), Vector3.UP) # + = links
	var weiter := strecke[(_i + 3) % n] - strecke[_i]
	if anfahrt.size() > 3:
		weiter = anfahrt[3] - anfahrt[0]
	var kurve := absf(ziel.signed_angle_to(weiter, Vector3.UP))
	_takt += 1
	if _takt % 6 == 0:
		_frei = _voraus_frei(f, vor)
	var v := tempo * (0.5 if anfahrt else 1.0) * clampf(1.15 - absf(w) * 0.9 - kurve * 0.35, 0.28, 1.0)
	f.lenken = clampf(-w * (2.2 if f.kette else 1.9), -1.0, 1.0)
	if not f.kette and absf(w) > 2.0 and _zurueck <= 0.0 and absf(f.tempo) < 2.5: # wenden in Zügen
		_zurueck = 2.0
	if _zurueck > 0.0:
		_zurueck -= dt
		f.gas = -0.5
		f.lenken = -f.lenken
		f.bremse = 0.0
		return
	if not _frei:
		f.gas = 0.0
		f.bremse = 1.0
		if f.kette:
			f.lenken = 0.0
		return
	f.bremse = 0.0 if f.tempo < v + 1.5 else 0.5
	f.gas = clampf(v / float(f.info.vmax), 0.05, 1.0) if f.tempo < v + 0.3 else 0.0
	# Festgefahren: kurz zurücksetzen
	_fest = _fest + dt if absf(f.tempo) < 0.25 else 0.0
	if _fest > 4.0:
		_fest = 0.0
		_zurueck = 2.2
		_i = -1


## Personen und Fahrzeuge vor dem Bug: Bremsweg plus Abstand.
func _voraus_frei(f: MilFahrzeug, vor: Vector3) -> bool:
	var weit := f.laenge * 0.5 + 3.0 + f.tempo * f.tempo / 9.0
	var welt := f.get_world_3d().direct_space_state
	for x: float in [-0.42, 0.0, 0.42]:
		var a := f.global_position + Vector3.UP * 1.1 + f.global_basis.x * x * float(f.info.breite)
		var q := PhysicsRayQueryParameters3D.create(a, a + vor * weit, 2 | 4 | 8, [f.get_rid()])
		if not welt.intersect_ray(q).is_empty():
			return false
	return true
