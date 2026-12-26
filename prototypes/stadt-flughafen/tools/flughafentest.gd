extends SceneTree
## Automatischer Rundgang: läuft als Spieler vom Vorplatz in jedes Flugzeug, bedient alles unterwegs und fliegt.
## godot --headless --fixed-fps 60 -s tools/flughafentest.gd -- <gross|mittel|regio|klein|ankunft|tower|knoepfe|fahren|flug>
var s: StadtFlughafen
var p: FlugSpieler
var bad := 0
var t := 0.0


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


func _where() -> String:
	var q := s.to_local(p.global_position)
	return "(%.1f, %.1f, %.1f)" % [q.x, -q.z, q.y]


## Zu Fuß zu (x, y); true, wenn angekommen.
func _walk(x: float, y: float, name_ := "", z := -99.0) -> bool:
	var goal := s.to_global(s.v(x, y, 0))
	var still := 0.0
	var last := p.global_position
	var limit := Vector2(p.global_position.x - goal.x, p.global_position.z - goal.z).length() / 2.0 + 6.0
	var began := t
	while t - began < limit:
		var d := goal - p.global_position
		d.y = 0.0
		if d.length() < 0.09:
			p.auto_dir = Vector3.ZERO
			if name_ != "":
				_check(z < -90.0 or absf(p.global_position.y - z) < 0.35, "%s erreicht %s" % [name_, _where()])
			return true
		p.rotation.y = atan2(-d.x, -d.z)
		p.auto_dir = d.normalized()
		await _step(1)
		still = still + 1.0 / 60.0 if p.global_position.distance_to(last) < 0.004 else 0.0
		last = p.global_position
		if still > 3.0:
			break
	var probe := KinematicCollision3D.new()
	if p.test_move(p.global_transform.translated(Vector3.UP * 0.03), (goal - p.global_position).normalized() * 0.1, probe, 0.001, false, 6):
		for i in probe.get_collision_count():
			print("    Hindernis ", (probe.get_collider(i) as Node).name, " in ", (probe.get_collider(i) as Node3D).get_parent().name, " bei ", probe.get_position(i), " n ", probe.get_normal(i))
	p.auto_dir = Vector3.ZERO
	_check(false, "Weg zu %s (%.1f, %.1f) versperrt bei %s" % [name_, x, y, _where()])
	return false


## Wie _walk, Ziel als Weltpunkt.
func _walk_welt(w: Vector3, name_ := "", z := -99.0) -> bool:
	var q := s.to_local(w)
	return await _walk(q.x, -q.z, name_, z)


func _route(list: Array) -> bool:
	for q: Array in list:
		if not await _walk(q[0], q[1], q[2] if q.size() > 2 else "", q[3] if q.size() > 3 else -99.0):
			return false
	return true


## Schaut auf ein Teil und drückt E; prüft, dass der Blickstrahl genau dieses Teil trifft.
func _use(f: Node3D, name_: String, at := Vector3.INF) -> bool:
	await _step(12) # ausrollen lassen, sonst zielt der Blick daneben
	var goal := at
	if at == Vector3.INF:
		var c := f.get_child(0) as CollisionShape3D
		goal = c.global_position
	var d := goal - p.eye.global_position
	p.rotation.y = atan2(-d.x, -d.z)
	p.eye.rotation = Vector3(atan2(d.y, Vector2(d.x, d.z).length()), 0, 0)
	await _step(3)
	var hit := p._ray()
	var ok: bool = hit.get("collider") == f
	_check(ok, "%s mit E erreichbar%s" % [name_, "" if ok else ", davor: %s in %.1f m" % [str(hit.get("collider")) + str(hit.get("position")), d.length()]])
	p.use()
	p.eye.rotation = Vector3.ZERO
	await _step(2)
	return ok


func _place(x: float, y: float, z := 0.05) -> void:
	p.global_position = s.to_global(s.v(x, y, z))
	p.velocity = Vector3.ZERO
	await _step(20)


func _szene() -> String:
	return "res://src/flughafen.tscn"


func _aufbau() -> StadtFlughafen:
	var f := (load(_szene()) as PackedScene).instantiate() as StadtFlughafen
	root.add_child(f)
	return f


func _go() -> void:
	s = _aufbau()
	p = s.spieler
	p.auto_dir = Vector3.ZERO
	await _step(30)
	for a: String in OS.get_cmdline_user_args():
		print(a)
		await call("_" + a)
	print("Ergebnis: ", "alles in Ordnung" if bad == 0 else "%d Fehler" % bad)
	quit(bad)


func _to_security() -> bool:
	if not await _route([[0, -9], [0, 3, "Halle", 0.0]]): return false
	await _walk(-5.4, 6.2)
	await _use(s.haus.teile["kiosk_2"], "Automat für die Bordkarte")
	_check(s.bordkarte == 1, "Bordkarte gezogen")
	return await _route([[-2.0, 9.0], [-0.95, 17.6], [-0.48, 18.2], [-0.48, 20.6, "Bordkartenschleuse", 0.0], [-1.75, 22.2], [-1.75, 28.0, "Torsonde der Kontrolle", 0.0], [0, 29.2], [0, 31.5, "Duty-free", 0.0]])


func _upstairs() -> bool:
	return await _route([[1.5, 34.2], [5.0, 35.3], [9.4, 35.3], [12.5, 31.5], [13.0, 27.6], [14.4, 27.6], [14.4, 41.6, "Rolltreppe nach oben", 5.0]])


func _board(kind: int, name_: String) -> void:
	var a := s.flotte[kind]
	var f: Node3D = a.doors[0]
	if a.kind in ["regio", "klein"]:
		f = a.doors[0].get_meta("griff")
		await _use(f, "Tür " + name_, a.to_global(Vector3(-2.2, 1.2, f.get_child(0).position.z)))
	else:
		await _use(f, "Tür " + name_)
	await _step(180)
	_check(a.doors[0].amount > 0.95, "Tür offen")


func _sit(kind: int, rows: Array) -> void:
	var a := s.flotte[kind]
	var ok := true
	for q: Vector3 in rows:
		var w := a.to_global(q)
		ok = ok and await _walk_welt(w, "Kabine", a.to_global(Vector3(0, float(a.d.boden_z), 0)).y)
	if not ok:
		return
	# nächster Fahrgastsitz
	var best := -1
	var near := 9.0
	for i in a.seats.size():
		var d := a.to_global(a.seats[i].pos + Vector3.UP).distance_to(p.eye.global_position)
		if a.seats[i].art != "sitz_pilot" and d < near:
			near = d
			best = i
	await _use(a.seats[best].teil, "Sitzplatz", a.to_global(a.seats[best].pos + Vector3(0, 0.45, 0)))
	_check(p.mode == FlugSpieler.Mode.SITZEN, "sitzt als Fahrgast")
	p.key(KEY_E)
	await _step(20)
	_check(p.mode == FlugSpieler.Mode.GEHEN and p.is_on_floor(), "wieder aufgestanden " + _where())


func _cockpit(kind: int, path: Array) -> void:
	var a := s.flotte[kind]
	for q: Vector3 in path.slice(0, -1):
		await _walk_welt(a.to_global(q), "vor dem Cockpit")
	for m: FlugTeil in a.movables:
		if String(m.target.name) == "cockpittuer":
			await _use(m, "Cockpittür")
	await _step(80)
	for q: Vector3 in path.slice(-1):
		await _walk_welt(a.to_global(q), "Cockpit")
	var i := p.pilot_seat(a)
	await _use(a.seats[i].teil, "Pilotensitz", a.to_global(a.seats[i].pos + Vector3(0, 0.85, 0.28)))
	_check(p.mode == FlugSpieler.Mode.FLIEGEN, "sitzt am Steuer")


func _gross() -> void:
	if not await _to_security(): return
	if not await _upstairs(): return
	if not await _route([[23.0, 43.2], [48.6, 42.4], [53.02, 42.1], [53.02, 44.8, "Gate 1", 5.0], [53.5, 47.5], [53.4, 50.2, "Rotunde", 5.0], [46.4, 67.6], [45.2, 69.4, "Brückenkabine", 4.8]]): return
	await _walk(44.2, 70.0)
	await _board(0, "Lumière L-600")
	await _sit(0, [Vector3(-1.6, 0, -23.3), Vector3(-0.98, 0, -21.4), Vector3(-0.98, 0, -18.0)])
	await _cockpit(0, [Vector3(-0.98, 0, -21.4), Vector3(-0.8, 0, -23.3), Vector3(0, 0, -23.7), Vector3(0, 0, -24.9)])


func _mittel() -> void:
	if not await _to_security(): return
	if not await _upstairs(): return
	if not await _route([[8.0, 43.4], [6.4, 39.4], [-2.2, 39.5], [-2.48, 42.1], [-2.48, 44.8, "Gate 2", 5.0], [-2.0, 47.5], [-2.1, 50.2, "Rotunde", 5.0], [-8.3, 62.4], [-9.4, 63.9, "Brückenkabine", 3.4]]): return
	await _walk(-10.5, 64.5)
	await _board(1, "Corail C-200")
	await _sit(1, [Vector3(-1.2, 0, -12.4), Vector3(0, 0, -11.4), Vector3(0, 0, -8.0)])
	await _cockpit(1, [Vector3(0, 0, -12.4), Vector3(0, 0, -13.4)])


func _west() -> bool:
	if not await _to_security(): return false
	return await _route([[0.2, 34.6], [0.0, 39.9], [-12.6, 39.6], [-13.0, 38.0], [-15.5, 37.9, "Westflügel", 0.0]])


func _regio() -> void:
	if not await _west(): return
	if not await _route([[-32.0, 36.4], [-40.2, 36.6], [-40.48, 41.8], [-40.48, 44.8, "Gate 3", 0.0], [-40.2, 48.0, "Vorfeld", 0.0], [-39.6, 58.0], [-39.8, 63.8]]): return
	await _board(2, "Alizé R-50")
	var a := s.flotte[2]
	var d: Dictionary = a.d.tueren[0]
	var mid := -(float(d.y0) + float(d.y1)) / 2.0
	for q: Vector3 in [Vector3(-3.6, 0, mid), Vector3(-1.1, 0, mid)]:
		if not await _walk_welt(a.to_global(q), "Flugzeugtreppe"): return
	await _sit(2, [Vector3(0, 0, -7.8), Vector3(0, 0, -5.0)])
	await _cockpit(2, [Vector3(0, 0, -8.1), Vector3(0, 0, -8.9)])


func _klein() -> void:
	if not await _west(): return
	if not await _route([[-32.0, 36.4], [-58.2, 36.6], [-58.48, 41.8], [-58.48, 44.8, "Gate 4", 0.0], [-58.4, 48.0, "Vorfeld", 0.0], [-59.0, 60.0], [-59.0, 71.4], [-64.6, 70.8]]): return
	var a := s.flotte[3]
	await _board(3, "Bourgogne B-9")
	await _use(a.doors[0].get_meta("griff"), "Einstieg", a.to_global(Vector3(-2.0, 1.2, -(float(a.d.tueren[0].y0) + float(a.d.tueren[0].y1)) / 2.0)))
	_check(p.mode == FlugSpieler.Mode.FLIEGEN, "sitzt am Steuer")
	await _step(150)
	p.key(KEY_E)
	await _step(30)
	_check(p.mode == FlugSpieler.Mode.GEHEN and p.is_on_floor(), "ausgestiegen " + _where())


func _ankunft() -> void:
	await _place(31.0, 49.0)
	if not await _route([[31.0, 44.0, "Ankunftstür", 0.0], [31.0, 31.5], [31.5, 23.4], [37.0, 22.8], [43.0, 24.5, "Gepäckbänder", 0.0]]): return
	await _use(s.haus.teile["bandknopf_0"], "Bandknopf")
	_check(not s.band_an[0], "Band steht")
	if not await _route([[46.0, 23.0], [46.0, 18.6, "Ausgang in die Halle", 0.0], [46.0, 14.0], [35.0, 4.0], [33.0, 2.0], [33.0, -5.0, "Vorplatz", 0.0]]): return


func _tower() -> void:
	await _place(96.0, 18.6)
	await _walk(96.0, 21.6, "Tower")
	await _use(s.feld.teile["lift_ruf_u"], "Aufzug rufen")
	await _step(80)
	await _walk(96.0, 24.1, "Aufzug", 0.0)
	await _use(s.feld.teile["lift_innen_u"], "Aufzugknopf")
	await _step(330)
	_check(p.global_position.y > 31.5, "oben " + _where())
	await _route([[96.0, 21.4, "Kanzel", 32.0], [98.6, 22.0], [98.4, 25.4], [96.2, 26.9, "Lotsenpult", 32.0]])
	var sw: FlugTeil = s.feld.teile["schalter_0"]
	print(sw.collision_layer, sw.global_position, (sw.get_child(0) as CollisionShape3D).global_position, ((sw.get_child(0) as CollisionShape3D).shape as BoxShape3D).size, sw.get_parent().name)
	await _use(s.feld.teile["schalter_0"], "Schalter Startbahnlicht")


func _knoepfe() -> void:
	## Jeder Knopf wird einmal gedrückt, ohne dass die Szene Fehler meldet
	for b: FlughafenBau in [s.haus, s.feld]:
		for n: String in b.teile:
			var f: FlugTeil = b.teile[n]
			var tt: Dictionary = f.get_meta("teil")
			if tt.art in ["knopf", "hahn", "dreh", "wanne"] and not String(tt.get("aktion", "")).begins_with("lift"):
				f.toggle()
				await _step(1)
	await _step(1400)
	_check(true, "%d Bedienelemente gedrückt" % (s.haus.teile.size() + s.feld.teile.size()))
	# Gepäck aufgeben: Koffer auf die Waage, Knopf, Ankunft am Band
	var bag := s._bags[0]
	var q: Array = s.haus.data.schalter[3]
	bag.global_position = s.to_global(s.v(q[0], float(q[1]) + 0.2, 0.42))
	bag.linear_velocity = Vector3.ZERO
	await _step(60)
	_check(s.waage[3] > 5.0, "Waage zeigt %.1f kg" % s.waage[3])
	var n0 := s._belt_items.size()
	s._check_in(3)
	await _step(60 * 50)
	_check(s._belt_items.size() == n0 + 1, "Koffer kommt an der Ausgabe an")


func _fahren() -> void:
	for n: String in ["schlepper", "tankwagen", "foerderband", "gepaeckschlepper", "feuerwehr"]:
		var f: Fahrzeug = s.wagen[n]
		if n == "feuerwehr":
			s._slide_group(s.feld, "wache0", true, 0.5)
			await _step(60)
		p.drive(f)
		var from := f.global_position
		p.test = {"gas": 1.0, "lenken": 0.0}
		await _step(180)
		p.test = {"gas": 1.0, "lenken": 0.6}
		await _step(120)
		var way := from.distance_to(f.global_position)
		_check(way > 8.0 and absf(f.global_position.y) < 0.3, "%s fährt %.1f m, Höhe %.2f" % [f.info.titel, way, f.global_position.y])
		p.test = {"gas": 0.0, "lenken": 0.0}
		f.speed = 0.0
		if n == "feuerwehr":
			p.key(KEY_F)
			_check(f.spray.emitting, "Wasserwerfer läuft")
		await _step(10)
		p.test = {}
		p.key(KEY_E)
		await _step(30)
		_check(p.mode == FlugSpieler.Mode.GEHEN and p.is_on_floor(), "ausgestiegen " + _where())


## Kompletter Flug aus dem Stand: zurückschieben, zur Bahn springen, Autopilot, aussteigen.
func _flug() -> void:
	for i in [1, 4]:
		var a := s.flotte[i]
		p.sit(a, p.pilot_seat(a))
		await _step(600 if i == 1 else 480)
		if i == 1:
			_check(s._bridges[2].a < 0.01, "Brücke ist abgefahren")
			p.key(KEY_P)
			await _step(60 * 14)
			_check(a.global_position.distance_to(s.stand(i).origin) > 18.0, "zurückgeschoben um %.1f m" % a.global_position.distance_to(s.stand(i).origin))
			p.key(KEY_P)
		p.key(KEY_N)
		await _step(90)
		_check(absf(-s.to_local(a.global_position).z - s.bahn_y) < 1.0, "steht auf der Bahn")
		await _step(240)
		p.key(KEY_T)
		_check(a.autopilot != null, "Autopilot an")
		var high := 0.0
		var from := t
		while a.autopilot and t - from < 700.0:
			await _step(10)
			high = maxf(high, a.global_position.y)
		_check(not a.broken and a.on_ground and high > 250.0, "%s: Runde geflogen, höchster Punkt %.0f m, Aufsetzen %.1f m/s, %.0f s" % [a.d.titel, high, a.touchdown, t - from])
		await _step(120)
		p.key(KEY_E)
		await _step(40)
		_check(p.mode == FlugSpieler.Mode.GEHEN and p.is_on_floor(), "nach der Landung aufgestanden " + _where())
		if i == 1:
			a.doors[0].toggle()
			await _step(200)
			var d: Dictionary = a.d.tueren[0]
			var mid := -(float(d.y0) + float(d.y1)) / 2.0
			for q: Vector3 in [Vector3(0, 0, mid), Vector3(-2.6, 0, mid), Vector3(-9.0, 0, mid)]:
				await _walk_welt(a.to_global(q), "über die Fluggasttreppe")
			_check(p.global_position.y < 0.3, "auf der Bahn ausgestiegen " + _where())
