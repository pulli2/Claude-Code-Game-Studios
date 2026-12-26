extends "res://tools/flughafentest.gd"
## Rundgang durch den Flughafen am Strand, gleiche Bedienung wie flughafentest.gd.
## godot --headless --fixed-fps 60 -s tools/strandtest.gd -- <mittel|regio|klein|ankunft|tower|knoepfe|fahren|flug|stand>


func _szene() -> String:
	return "res://src/flughafen_strand.tscn"


func _to_security() -> bool:
	if not await _route([[2.6, -10.4], [0, -8], [0, 2.6, "Halle", 0.0]]): return false
	await _walk(-7.4, 4.72)
	await _use(s.haus.teile["kiosk_2"], "Automat für die Bordkarte")
	_check(s.bordkarte == 1, "Bordkarte gezogen")
	return await _route([[-7.6, 4.0], [-11.8, 4.0], [-12.0, 10.2], [-12.0, 13.4, "Bordkartenschleuse", 0.0], [-13.85, 14.4], [-13.85, 19.6, "Torsonde der Kontrolle", 0.0], [-14.6, 23.8]])


## Vom Gate zum Fuß der Treppe und hinauf bis vor die Tür.
func _treppe(i: int) -> bool:
	var a := s.flotte[i]
	var d: Dictionary = a.d.tueren[0]
	var mid := -(float(d.y0) + float(d.y1)) / 2.0
	var lauf := roundf(float(a.d.boden_z) / 0.19) * 0.27
	for q: Array in [[-1.42 - lauf - 1.4, "Fuß der Treppe"], [-1.42 - lauf * 0.5, "Mitte der Treppe"], [-0.8, "Podest"]]:
		var w := a.to_global(Vector3(float(d.x) + q[0], 0, mid))
		if not await _walk(w.x, -w.z, q[1]): return false
	return true


func _mittel() -> void:
	if not await _to_security(): return
	if not await _route([[-20.0, 25.4], [-23.4, 27.0], [-23.4, 30.4], [-23.4, 32.8, "Gate 1", 0.0], [-24.0, 35.4, "Terrasse", 0.0], [-24.0, 46.0, "Vorfeld", 0.0], [-26.4, 56.0]]): return
	if not await _treppe(0): return
	await _board(0, "Corail C-200")
	await _sit(0, [Vector3(-1.2, 0, -12.4), Vector3(0, 0, -11.4), Vector3(0, 0, -8.0)])
	await _cockpit(0, [Vector3(0, 0, -12.4), Vector3(0, 0, -13.4)])
	await _step(200)
	_check(not s._treppen.has(s.flotte[0]), "Treppe ist weg, Flugzeug abflugbereit")
	_check(s.startklar(s.flotte[0]), "startklar gemeldet")


func _regio() -> void:
	if not await _to_security(): return
	if not await _route([[-9.0, 25.6], [-0.6, 26.4], [-0.6, 32.8, "Gate 3", 0.0], [0.0, 35.4], [1.0, 48.0, "Vorfeld", 0.0], [4.2, 60.0]]): return
	var a := s.flotte[1]
	var d: Dictionary = a.d.tueren[0]
	var mid := -(float(d.y0) + float(d.y1)) / 2.0
	var vor := a.to_global(Vector3(-3.9, 0, mid))
	if not await _walk(vor.x, -vor.z, "vor der Tür"): return
	await _board(1, "Alizé R-50")
	for q: Vector3 in [Vector3(-3.6, 0, mid), Vector3(-1.1, 0, mid)]:
		if not await _walk(a.to_global(q).x, -a.to_global(q).z, "Flugzeugtreppe"): return
	await _sit(1, [Vector3(0, 0, -7.8), Vector3(0, 0, -5.0)])
	await _cockpit(1, [Vector3(0, 0, -8.1), Vector3(0, 0, -8.9)])


func _klein() -> void:
	if not await _to_security(): return
	if not await _route([[-9.0, 25.6], [-0.6, 26.4], [-0.6, 32.8, "Gate 3", 0.0], [0.0, 35.4], [17.0, 47.0, "Vorfeld", 0.0], [30.6, 53.0], [31.4, 68.0]]): return
	var a := s.flotte[2]
	var mid := -(float(a.d.tueren[0].y0) + float(a.d.tueren[0].y1)) / 2.0
	var vor := a.to_global(Vector3(-3.6, 0, mid))
	if not await _walk(vor.x, -vor.z, "vor der Tür"): return
	await _board(2, "Bourgogne B-9")
	await _use(a.doors[0].get_meta("griff"), "Einstieg", a.to_global(Vector3(-2.0, 1.2, mid)))
	_check(p.mode == FlugSpieler.Mode.FLIEGEN, "sitzt am Steuer")
	await _step(150)
	p.key(KEY_E)
	await _step(30)
	_check(p.mode == FlugSpieler.Mode.GEHEN and p.is_on_floor(), "ausgestiegen " + _where())


func _ankunft() -> void:
	await _place(24.0, 47.0)
	if not await _route([[24.0, 32.6, "Ankunftstür", 0.0], [22.8, 30.6]]): return
	var k: Node3D = s.haus.teile["bandknopf_0"]
	print("Bandknopf ", s.to_local(k.global_position))
	if not await _route([[21.4, 27.0], [21.4, 24.0], [19.4, 18.2], [17.0, 15.4], [17.0, 10.8, "Ausgang in die Halle", 0.0], [17.8, 5.0], [24.0, 2.6], [24.0, -6.0, "Vorfahrt", 0.0], [40.0, -10.6], [88.0, -6.0], [101.0, -6.0], [110.0, -13.0], [118.0, -30.0], [130.0, -48.0], [149.0, -64.2, "Weg zur Station", 0.0]]): return


func _hof() -> void:
	await _place(-4.0, 27.6)
	await _route([[2.0, 27.0], [2.6, 23.0, "Palmenhof", 0.0], [2.6, 21.0], [2.4, 15.2, "Palmenhof vorn", 0.0]])
	await _place(4.0, 10.8)
	await _route([[7.4, 10.8], [7.4, 13.8, "Autovermietung", 0.0], [10.0, 10.8], [16.0, 11.0], [19.6, 9.2], [20.8, 9.2], [23.4, 9.0, "Surfladen", 0.0], [23.5, 5.0]])
	await _place(-10.0, 26.0)
	await _route([[-20.0, 24.0], [-25.7, 23.8], [-25.8, 19.0], [-22.4, 18.4, "Playa Bar", 0.0]])
	await _place(3.4, 26.8)
	await _route([[4.6, 27.6], [9.2, 28.9, "Andenkenladen", 0.0], [9.8, 26.2]])


func _tower() -> void:
	await _place(64.0, 12.2)
	await _walk(64.0, 15.6, "Tower")
	await _use(s.feld.teile["lift_ruf_u"], "Aufzug rufen")
	await _step(80)
	await _walk(64.0, 18.1, "Aufzug", 0.0)
	await _use(s.feld.teile["lift_innen_u"], "Aufzugknopf")
	await _step(330)
	_check(p.global_position.y > 23.5, "oben " + _where())
	await _route([[64.0, 15.4, "Kanzel", 24.0], [66.6, 16.0], [66.4, 19.4], [64.2, 20.9, "Lotsenpult", 24.0]])
	await _use(s.feld.teile["schalter_0"], "Schalter Startbahnlicht")


## Alle Flugzeuge: zur Bahn springen, Autopilot, zurück; danach Schnittstelle für den Verkehr zwischen beiden Flughäfen.
func _flug() -> void:
	for i in [0, 2]:
		var a := s.flotte[i]
		p.sit(a, p.pilot_seat(a))
		await _step(480)
		p.key(KEY_N)
		await _step(330)
		_check(absf(-a.global_position.z - s.bahn_y) < 1.0, "steht auf der Bahn")
		p.key(KEY_T)
		var high := 0.0
		var from := t
		while a.autopilot and t - from < 800.0:
			await _step(10)
			high = maxf(high, a.global_position.y)
		_check(not a.broken and a.on_ground and high > 250.0, "%s: Runde geflogen, höchster Punkt %.0f m, Aufsetzen %.1f m/s, %.0f s, Ort %s" % [a.d.titel, high, a.touchdown, t - from, a.global_position])
		p.key(KEY_N)
		await _step(120)
		_check(s.at_stand(i), "zurück am Stand")
		p.key(KEY_E)
		await _step(40)
		_check(p.mode == FlugSpieler.Mode.GEHEN and p.is_on_floor(), "aufgestanden " + _where())


func _stand() -> void:
	_check(s.stand_anzahl() == 6 and s.flotte.size() == 4, "6 Stände, 4 Flugzeuge")
	for i in s.stand_anzahl():
		var w := s.rollweg_welt(i)
		var r := s.abrollweg_welt(i)
		_check(s.stand_art(i) != "" and w.size() > 10 and r.size() > 10 and r[-1].distance_to(s.stand_welt(i).origin) < 1.0, "Stand %d %s: Rollweg %d Punkte, Abrollweg endet am Stand" % [i, s.stand_art(i), w.size()])
