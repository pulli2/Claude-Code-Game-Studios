extends SceneTree
## Prüft den Flugverkehr ohne Bild: Pendeln zwischen zwei Flughäfen, Mitfliegen und Übernehmen mitten im Flug.
## godot --headless --fixed-fps 60 -s tools/flugverkehrtest.gd -- <pendeln|umland|uebernehmen> [minuten]
## Der zweite Flughafen ist hier nur ein Satz Punkte mit den Maßen des Strandflughafens.

## Gegenstelle ohne Gebäude: Bahn, Rollwege und zwei Gästestände in Weltkoordinaten des Flughafens Berg.
class Gegenstelle extends Node3D:
	var flotte: Array[Flugzeug] = []

	func bahn_welt() -> Dictionary:
		return {"pos": to_global(Vector3(-800, 0, -370)), "dir": global_basis.x, "len": 1600.0, "side": -1.0}

	func stand_anzahl() -> int:
		return 2

	func stand_art(i: int) -> String:
		return ["mittel", "regio"][i]

	func stand_welt(i: int) -> Transform3D:
		return global_transform * Transform3D(Basis.IDENTITY, Vector3(i * 60.0, 0, -80.0))

	func _w(p: Array) -> PackedVector3Array:
		var o := PackedVector3Array()
		for q: Vector2 in p:
			o.append(to_global(Vector3(q.x, 0, -q.y)))
		return o

	func rollweg_welt(i: int) -> PackedVector3Array:
		return _w([Vector2(i * 60.0, 150), Vector2(-100, 150), Vector2(-100, 250), Vector2(-780, 250), Vector2(-780, 370), Vector2(-710, 370)])

	func abrollweg_welt(i: int) -> PackedVector3Array:
		return _w([Vector2(630, 370), Vector2(700, 370), Vector2(700, 250), Vector2(150, 250), Vector2(150, 150), Vector2(i * 60.0, 150), Vector2(i * 60.0, 80)])


var s: StadtFlughafen
var p: FlugSpieler
var b: Node3D
var v: Flugverkehr
var t := 0.0
var bad := 0


func _init() -> void:
	_go.call_deferred()


func _check(ok: bool, text: String) -> void:
	print("  OK      " if ok else "  FEHLER  ", text)
	if not ok:
		bad += 1


func _step(n: int) -> void:
	for i in n:
		await physics_frame
		t += 1.0 / 60.0


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	if a[0] == "umland": # die echte Karte mit beiden Flughäfen
		var u := (load("res://src/umland.tscn") as PackedScene).instantiate() as StadtUmland
		root.add_child(u)
		await _step(5)
		s = u.flughafen_berg
		p = u.player
		v = u.flugverkehr
		await _pendeln(float(a[1]) if a.size() > 1 else 40.0)
		print("Ergebnis: ", "alles in Ordnung" if bad == 0 else "%d Fehler" % bad)
		quit(bad)
		return
	s = (load("res://src/flughafen.tscn") as PackedScene).instantiate()
	s.transform = StadtFlughafenBerg.lage()
	s.seite = 1.0
	s.aufsetz = 1200.0
	s.gleit = 0.08
	root.add_child(s)
	await _step(5)
	p = s.spieler
	var boden := StaticBody3D.new() # Umland der Gegenstelle
	var c := CollisionShape3D.new()
	c.shape = WorldBoundaryShape3D.new()
	boden.add_child(c)
	boden.position.y = -0.02
	root.add_child(boden)
	b = Gegenstelle.new()
	b.transform = Transform3D(Basis(Vector3.UP, PI / 2.0), Vector3(StadtFlughafenWelt.LAGE.x, 0, StadtFlughafenWelt.LAGE.y)) # wie in der Karte
	root.add_child(b)
	v = Flugverkehr.new([s, b] as Array[Node], p, 5.0)
	s.add_child(v)
	if a[0] == "pendeln":
		await _pendeln(float(a[1]) if a.size() > 1 else 32.0)
	else:
		await _uebernehmen()
	print("Ergebnis: ", "alles in Ordnung" if bad == 0 else "%d Fehler" % bad)
	quit(bad)


func _pendeln(minuten: float) -> void:
	var war := {}
	var flug := {} # Flugzeug -> abgeschlossene Flüge
	var nah := INF
	var tief := INF
	var zuletzt := {}
	while t < minuten * 60.0:
		await _step(30)
		for f: Flugzeug in v.dienst:
			var d: Dictionary = v.dienst[f]
			var l := (f.autopilot as Linienpilot).lage if f.autopilot is Linienpilot else -1
			if war.get(f, -1) != l:
				war[f] = l
				zuletzt[f] = t
				var ort := "Berg" if d.ort == s else ("Strand" if d.ort == b else "Luft")
				print("%6.0f s  %-14s %-22s %s  h %4.0f  v %3.0f  (%5.0f, %5.0f)" % [t, f.titel, Linienpilot.TEXT[l] if l >= 0 else "steht", ort, f.height, f.airspeed(), f.global_position.x, f.global_position.z])
				if l == -1 and flug.has(f):
					flug[f] += 1
					var ab := f.global_position.distance_to(d.ort.stand_welt(d.platz).origin)
					await _step(90)
					ab = f.global_position.distance_to(d.ort.stand_welt(d.platz).origin)
					_check(ab < 1.0, "%s steht am Stand (%.2f m daneben)" % [f.titel, ab])
				elif l == Linienpilot.Lage.STRECKE and not flug.has(f):
					flug[f] = 0
			elif l >= 0 and t - float(zuletzt[f]) > 520.0:
				_check(false, "%s hängt in %s bei %s" % [f.titel, Linienpilot.TEXT[l], f.global_position])
				zuletzt[f] = t
			var o := f.global_position
			if not f.on_ground and (o.z < -2300.0 and o.z > -3500.0 and o.x > -600.0 or o.z > 2700.0 and o.z < 3400.0 and o.x > 100.0): # Hügel am Kartenrand
				tief = minf(tief, o.y - (165.0 if absf(o.z) > 2900.0 else 132.0))
			_check(not f.broken, f.titel + " heil") if f.broken else null
			for g: Flugzeug in v.dienst:
				if g != f and g.get_instance_id() > f.get_instance_id():
					nah = minf(nah, f.global_position.distance_to(g.global_position))
	print("Flüge: ", flug.keys().map(func(f: Flugzeug) -> String: return "%s %d" % [f.titel, flug[f]]))
	_check(flug.values().reduce(func(x: int, y: int) -> int: return x + y, 0) >= 3, "mindestens drei Flüge abgeschlossen")
	_check(tief > 0.0, "Abstand zu den Baumwipfeln der Hügel %.0f m" % tief)
	_check(nah > 15.0, "kleinster Abstand zweier Flugzeuge %.0f m" % nah)


## Als Fahrgast einsteigen, in der Luft ans Steuer, abgeben, in der Runde landen.
func _uebernehmen() -> void:
	var f: Flugzeug = s.flotte.filter(func(q: Flugzeug) -> bool: return q.kind == "regio")[0]
	for q: Flugzeug in v.dienst:
		if q != f:
			v.dienst[q].uhr = 1e9
	var i := f.plaetze.find_custom(func(q: Dictionary) -> bool: return q.art != "fahrer")
	p.einsteigen(f, i)
	_check(p.mode == FahrSpieler.Mode.SITZEN and p.plane == f, "sitzt als Fahrgast")
	await _bis(func() -> bool: return f.height > 250.0, 500.0, "allein abgehoben")
	_check(f.autopilot is Linienpilot, "Linienpilot fliegt")
	p.umschalten()
	await _step(60)
	_check(p.mode == FahrSpieler.Mode.FLIEGEN and f.autopilot == null, "steuert selbst, Lage %.0f Grad, Höhe %.0f m" % [rad_to_deg(f.bank()), f.height])
	p.test = {"stick": Vector2(0.6, 0.0), "gas": 0.0}
	await _step(240)
	_check(absf(rad_to_deg(f.bank())) > 10.0, "Knüppel wirkt, Querlage %.0f Grad" % rad_to_deg(f.bank()))
	p.test = {}
	p.umschalten()
	await _step(60)
	_check(p.mode == FahrSpieler.Mode.SITZEN and f.autopilot is Linienpilot, "abgegeben, fliegt allein weiter")
	await _bis(func() -> bool: return f.autopilot == null, 900.0, "gelandet und eingeparkt")
	await _step(120)
	_check(p.aussteigen(), "ausgestiegen")
	await _step(60)
	_check(p.mode == FahrSpieler.Mode.GEHEN and p.is_on_floor(), "steht wieder auf eigenen Füßen %s" % p.global_position)


func _bis(gut: Callable, sekunden: float, text: String) -> void:
	var ende := t + sekunden
	while t < ende and not gut.call():
		await _step(10)
	_check(gut.call(), "%s nach %.0f s" % [text, t])
