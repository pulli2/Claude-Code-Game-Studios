extends "res://tools/flughafentest.gd"
## Film: durch den Flughafen Berg an Bord der C-200, starten, fliegen; am Strand landen, aussteigen, hinausgehen.
## godot --fixed-fps 60 -s tools/film_flug.gd -- <ordner> <berg|strand> [szene …]   (--headless = Probe ohne Bilder)

const Filmer := preload("res://tools/filmer.gd")
const SCHRITT := 2.3 ## Gehtempo im Film (Vielfaches von auto_dir)

var f: Filmer
var am_strand := false
var nur: Array = []


func _step(n: int) -> void:
	for i in n:
		await physics_frame
		t += 1.0 / 60.0
		if f:
			await f.takt()


func _will(n: String) -> bool:
	return nur.is_empty() or n in nur


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	am_strand = a[1] == "strand"
	nur = a.slice(2)
	f = Filmer.new(self, a[0])
	s = (load("res://src/flughafen_strand.tscn" if am_strand else "res://src/flughafen.tscn") as PackedScene).instantiate() as StadtFlughafen
	root.add_child(s)
	p = s.spieler
	p.auto_dir = Vector3.ZERO
	f.einrichten(p)
	await _step(40)
	if am_strand:
		await _strand()
	else:
		await _berg()
	print("Ergebnis: ", "alles in Ordnung" if bad == 0 else "%d Fehler" % bad)
	OS.kill(OS.get_process_id())


## Wie im Test, aber mit weicher Kamera und zügigem Schritt.
func _walk(x: float, y: float, name_ := "", z := -99.0) -> bool:
	var goal := s.to_global(s.v(x, y, 0))
	var still := 0.0
	var last := p.global_position
	while true:
		var d := goal - p.global_position
		d.y = 0.0
		if d.length() < 0.16:
			if name_ != "":
				_check(z < -90.0 or absf(p.global_position.y - z) < 0.35, "%s erreicht %s" % [name_, _where()])
			return true
		p.rotation.y = lerp_angle(p.rotation.y, atan2(-d.x, -d.z), 0.05)
		p.auto_dir = d.normalized() * minf(SCHRITT, d.length() * 2.0 + 0.6)
		await _step(1)
		still = still + 1.0 / 60.0 if p.global_position.distance_to(last) < 0.004 else 0.0
		last = p.global_position
		if still > 2.0:
			break
	p.auto_dir = Vector3.ZERO
	_check(false, "Weg zu %s (%.1f, %.1f) versperrt bei %s" % [name_, x, y, _where()])
	return false


func _anhalten() -> void:
	p.auto_dir = Vector3.ZERO
	await _step(10)


## Schaut weich zu einem Punkt und drückt E; trifft der Blick von hinten nicht, meldet es die Probe.
func _use(teil: Node3D, name_: String, at := Vector3.INF) -> bool:
	await _anhalten()
	var goal := at if at.is_finite() else (teil.get_child(0) as Node3D).global_position
	for i in 24:
		var d := goal - (p.global_position + Vector3.UP * p.augenhoehe)
		p.rotation.y = lerp_angle(p.rotation.y, atan2(-d.x, -d.z), 0.16)
		p.eye.rotation.x = lerpf(p.eye.rotation.x, clampf(atan2(d.y, Vector2(d.x, d.z).length()), -0.5, 0.4), 0.16)
		await _step(1)
	var hit := p._ray()
	var ok: bool = hit.get("collider") == teil
	_check(ok, "%s von hinten mit E erreichbar%s" % [name_, "" if ok else ", getroffen: " + str(hit.get("collider"))])
	if ok:
		p.use()
	else:
		(teil as Movable).toggle()
	await _step(2)
	return ok


func _geradeaus() -> void:
	p.eye.rotation.x = -0.1


func _setz(x: float, y: float, z: float, blick: Vector2) -> void:
	p.auto_dir = Vector3.ZERO
	p.global_position = s.to_global(s.v(x, y, z))
	p.velocity = Vector3.ZERO
	var d := s.to_global(s.v(blick.x, blick.y, z)) - p.global_position
	p.rotation.y = atan2(-d.x, -d.z)
	_geradeaus()
	p.figur.ruecken(p.global_position)
	p.kamera.springen()
	await _step(20)


func _berg() -> void:
	var a := s.flotte[1]
	s.bordkarte = maxi(s.bordkarte, 2)
	if _will("f1_halle"):
		await _setz(3.0, -20.0, 0.05, Vector2(0, 0))
		await f.los("f1_halle")
		await _route([[0.3, -9], [0, 3, "Halle", 0.0], [-1.6, 9.0]])
		f.halt()
	if _will("f2_kontrolle"):
		await _setz(-0.48, 15.5, 0.05, Vector2(-0.48, 20))
		await f.los("f2_kontrolle")
		await _route([[-0.48, 20.6, "Bordkartenschleuse", 0.0], [-1.75, 22.2], [-1.75, 23.8], [-1.75, 28.0, "Torsonde", 0.0]])
		f.halt()
	await _setz(-2.2, 40.4, 5.05, Vector2(-2.48, 45))
	if _will("f3_einsteigen"):
		await f.los("f3_einsteigen")
		await _route([[-2.48, 44.8, "Gate 2", 5.0], [-2.1, 50.2, "Rotunde", 5.0], [-8.3, 62.4], [-9.4, 63.9, "Brückenkabine", 3.4], [-10.5, 64.5]])
		await _use(a.doors[0], "Flugzeugtür")
		await _step(90)
		_geradeaus()
		for q: Vector3 in [Vector3(-1.2, 0, -12.4), Vector3(0, 0, -12.4)]:
			await _walk_welt(a.to_global(q), "Kabine")
		for m: FlugTeil in a.movables:
			if String(m.target.name) == "cockpittuer":
				await _use(m, "Cockpittür")
		await _step(40)
		await _walk_welt(a.to_global(Vector3(0, 0, -13.4)), "Cockpit")
		var i := p.pilot_seat(a)
		await _use(a.seats[i].teil, "Pilotensitz", a.to_global(a.seats[i].pos + Vector3(0, 0.6, 0.1)))
	if p.fzg == null:
		p.sit(a, p.pilot_seat(a))
	_check(p.mode == FlugSpieler.Mode.FLIEGEN, "sitzt am Steuer")
	_check(p.outside, "Kamera steht hinter dem Flugzeug")
	await _step(45)
	f.halt()
	p.key(KEY_N)
	await _step(300)
	_check(absf(-s.to_local(a.global_position).z - s.bahn_y) < 1.0, "steht auf der Bahn")
	a.parked = false
	p.test = {"gas": 1.0}
	var auf := {}
	var zeit := 0
	var vr: float = a.d.flug.vr
	while a.airspeed() < vr - 14.0 and zeit < 3600:
		zeit += 1
		await _step(1)
	if _will("f4_start"):
		await f.los("f4_start")
	for i in 60 * 17:
		p.test = {"gas": 1.0, "stick": Vector2(0, 0.75 if a.airspeed() > vr and rad_to_deg(a.pitch()) < 10.0 else 0.0)}
		if a.height > 25.0 and a.gear_down:
			p.key(KEY_G)
		await _step(1)
	_check(not a.on_ground and a.height > 40.0, "von Hand gestartet, %.0f m hoch, %.0f m/s" % [a.height, a.airspeed()])
	f.halt()
	for i in 60 * 14:
		p.test = {"gas": 0.0, "stick": Vector2(0, 0.0)}
		await _step(1)
	if _will("f5_fliegen"):
		await f.los("f5_fliegen")
		for i in 60 * 8:
			p.test = {"stick": Vector2(0.55 if i < 90 else (-0.45 if i > 270 and i < 380 else 0.0), 0.1)}
			await _step(1)
		_check(a.height > 100.0 and not a.broken, "fliegt, %.0f m hoch" % a.height)
		f.halt()


func _strand() -> void:
	var a := s.flotte[0]
	p.sit(a, p.pilot_seat(a))
	await _step(480)
	p.key(KEY_N)
	await _step(330)
	p.key(KEY_T)
	var i := 0
	while a.autopilot and i < 60 * 800 and not (a.autopilot.phase >= Autopilot.Phase.FINAL and a.height < 75.0):
		i += 1
		await _step(1)
	print("Endanflug nach %d s, %.0f m hoch" % [i / 60, a.height])
	p._orbit = Vector2(0.5, 0.12)
	if _will("f6_landen"):
		await f.los("f6_landen")
	i = 0
	while a.autopilot and i < 60 * 24:
		i += 1
		await _step(1)
	_check(a.on_ground and not a.broken, "gelandet, Aufsetzen %.1f m/s" % a.touchdown)
	f.halt()
	while a.autopilot and i < 60 * 80:
		i += 1
		await _step(1)
	p.key(KEY_N)
	await _step(200)
	_check(s.at_stand(0), "am Stand")
	if _will("f7_aussteigen"):
		await f.los("f7_aussteigen")
	await _step(30)
	p.key(KEY_E)
	await _step(30)
	_check(p.mode == FlugSpieler.Mode.GEHEN, "aufgestanden " + _where())
	_geradeaus()
	for q: Vector3 in [Vector3(0, 0, -12.4), Vector3(-1.0, 0, -12.4)]:
		await _walk_welt(a.to_global(q), "Kabine")
	if a.doors[0].amount < 0.5:
		await _use(a.doors[0], "Flugzeugtür")
		await _step(100)
		_geradeaus()
	var d: Dictionary = a.d.tueren[0]
	var mid := -(float(d.y0) + float(d.y1)) / 2.0
	var lauf := roundf(float(a.d.boden_z) / 0.19) * 0.27
	for x: float in [-0.8, -1.42 - lauf * 0.5, -1.42 - lauf - 1.4]:
		await _walk_welt(a.to_global(Vector3(float(d.x) + x, 0, mid)), "Treppe")
	_check(p.global_position.y < s.global_position.y + 0.4, "unten auf dem Vorfeld " + _where())
	await _route([[-24.0, 46.0]])
	f.halt()
	if _will("f8_hinaus"):
		await _setz(17.0, 14.6, 0.05, Vector2(17, 5))
		await f.los("f8_hinaus")
		await _route([[17.0, 10.8, "Ausgang in die Halle", 0.0], [17.8, 5.0], [24.0, 2.6], [24.0, -6.0, "Vorfahrt", 0.0], [30.0, -9.5]])
		f.halt()
