extends SceneTree
## Prüft Karte und Ziel: Routen zwischen allen Orten, dann eine Mitfahrt mit Ziel bis zum Halt.
## godot --headless --fixed-fps 60 -s tools/navitest.gd -- <strassen|umland> [von nach …]

var p: FahrSpieler
var bad := 0


func _init() -> void:
	_go.call_deferred()


func _check(ok: bool, text: String) -> void:
	print("  OK      " if ok else "  FEHLER  ", text)
	if not ok:
		bad += 1


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var s := (load("res://src/%s.tscn" % a[0]) as PackedScene).instantiate() as Node3D
	if a[0] == "strassen": # Lage in der Karte, sonst passen die Orte nicht
		s.position = Vector3(StadtStrassen.WELT.x, 0, StadtStrassen.WELT.y)
	root.add_child(s)
	for i in 5:
		await physics_frame
	p = s.player
	var t0 := Time.get_ticks_msec()
	var n := p.netz()
	print("Netz: %d Punkte in %d ms" % [n._weg.size(), Time.get_ticks_msec() - t0])
	var orte := {}
	for o in n.orte:
		orte[o] = FahrNavi.ORTE[o]
	print("%d Bögen zum Abbiegen, Orte: %s" % [n._bogen.size(), orte.keys()])
	for z: String in orte:
		var o: Vector2 = orte[z]
		var ab := n.waehle(Vector3(o.x, 0, o.y), z)
		_check(ab < 260.0, "%s: Straße %.0f m entfernt" % [z, ab])
		var fehlt := []
		for v: String in orte:
			if v == z:
				continue
			var q: Vector2 = orte[v]
			if not n.berechne(Vector3(q.x, 0, q.y), Vector3.ZERO, false) or n.route.size() < 2:
				fehlt.append(v)
			else:
				var l := n.stand(n.route[0]).x
				var luft := n.route[0].distance_to(n.ziel)
				if l > luft * 4.0 + 1500.0:
					print("    Umweg %s nach %s: %.1f km statt %.1f km Luftlinie" % [v, z, l / 1000.0, luft / 1000.0])
		_check(fehlt.is_empty(), "%s von überall erreichbar%s" % [z, "" if fehlt.is_empty() else ", nicht von " + str(fehlt)])
	var paare := a.slice(1) if a.size() > 2 else PackedStringArray(["Flughafen Strand", "Uferstraße", "Raststätte", "Bauernhof"])
	for i in range(0, paare.size() - 1, 2):
		await _fahrt(n, paare[i], paare[i + 1])
	print("Ergebnis: ", "alles in Ordnung" if bad == 0 else "%d Fehler" % bad)
	quit(bad)


func _fahrt(n: FahrNavi, von: String, nach: String) -> void:
	var o := Vector3(FahrNavi.ORTE[von].x, 0, FahrNavi.ORTE[von].y)
	p.global_position = o + Vector3.UP * 60.0
	var v := n.verkehr
	var w: Dictionary = {}
	var nah := INF
	for q: Dictionary in v.wagen:
		var d := (q.node as Node3D).global_position.distance_to(o)
		if d < nah and q.v > 5.0 and q.weg.nr >= 0:
			nah = d
			w = q
	print("%s nach %s, Wagen %.0f m entfernt" % [von, nach, nah])
	var f := FahrAuto.aus(w.node)
	p.einsteigen(f, 1)
	_check(p.karte.waehle(nach), "Route gefunden, %s" % FahrKarte.weit(n.stand(p.global_position).x))
	var ziel := n.ziel
	var soll := n.stand(p.global_position).x
	var t := 0.0
	var wege := {}
	var sprung := 0.0
	var war := f.auto.global_position
	while n.ziel.is_finite() and t < soll / 5.0 + 200.0:
		await physics_frame
		t += 1.0 / 60.0
		wege[f._spur.weg.name] = true
		sprung = maxf(sprung, f.auto.global_position.distance_to(war) - float(f._spur.v) / 60.0)
		war = f.auto.global_position
		if fmod(t, 60.0) < 0.02:
			print("    %4.0f s  Rest %s  %s  %.0f km/h" % [t, FahrKarte.weit(n.stand(p.global_position).x), f._spur.weg.name, float(f._spur.v) * 3.6])
	_check(not n.ziel.is_finite() and p.global_position.distance_to(ziel) < 40.0, "angekommen nach %.0f s, %.0f m vom Ziel, über %s" % [t, p.global_position.distance_to(ziel), wege.keys()])
	_check(sprung < 1.5, "kein Sprung beim Wechseln (%.2f m)" % sprung)
	_check(p.aussteigen(), "ausgestiegen")
	for i in 30:
		await physics_frame
