extends SceneTree
## Automatischer Flugtest ohne Bild: jede Maschine fliegt mit dem Autopiloten eine Platzrunde; dazu Handflug mit Überziehen.
## godot --headless --fixed-fps 60 -s tools/flugtest.gd -- <flugzeug> [hand]
var plane: Flugzeug
var t := 0.0
var bad := 0


func _init() -> void:
	_go.call_deferred()


func _ground() -> void:
	var b := StaticBody3D.new()
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = Vector3(60000, 10, 60000)
	c.shape = s
	c.position.y = -5.0
	b.add_child(c)
	root.add_child(b)


func _say(n: String) -> void:
	print("%6.1f s  %-13s x %6.0f z %7.0f  h %5.1f  v %5.1f  vs %5.1f  Nick %5.1f  Quer %6.1f  Schub %.2f  Kl %.2f  g %.2f" % [t, n, plane.position.x, plane.position.z, plane.height, plane.airspeed(), plane.linear_velocity.y, rad_to_deg(plane.pitch()), rad_to_deg(plane.bank()), plane.throttle, plane.ctl.klappen, plane.load_factor])


func _check(ok: bool, text: String) -> void:
	print("  OK  " if ok else "  FEHLER  ", text)
	if not ok:
		bad += 1


func _start(kind: String) -> void:
	plane = Flugzeug.new()
	plane.setup(kind)
	root.add_child(plane)
	plane.set_live(true)
	for i in plane.running.size():
		plane.start_engine(i, true)


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	_ground()
	_start(a[0])
	if a.size() > 1:
		await _hand()
	else:
		await _circuit()
	print("Ergebnis ", a[0], ": ", "alles in Ordnung" if bad == 0 else "%d Fehler" % bad)
	quit(bad)


func _step(n: int) -> void:
	for i in n:
		await physics_frame
		t += 1.0 / Engine.physics_ticks_per_second


func _circuit() -> void:
	await _step(120)
	_say("Stand")
	_check(plane.airspeed() < 0.05 and absf(plane.position.y) < 0.05, "steht ruhig (v %.3f, y %.3f)" % [plane.airspeed(), plane.position.y])
	var ap := Autopilot.new(Vector3(0, 0, 60), Vector3.FORWARD, 3200.0)
	ap.phase_changed.connect(func(p: int) -> void: _say(Autopilot.NAMES[p]))
	plane.autopilot = ap
	var most := 0.0
	var lift_off := -1.0
	var land := 0.0
	var bank := 0.0
	var g := Vector2(1, 1)
	while t < 1100.0 and ap.phase != Autopilot.Phase.DONE and not plane.broken:
		await _step(6)
		most = maxf(most, plane.height)
		if lift_off < 0.0 and not plane.on_ground:
			lift_off = 60.0 - plane.position.z
		if not plane.on_ground:
			bank = maxf(bank, absf(rad_to_deg(plane.bank())))
			g = Vector2(minf(g.x, plane.load_factor), maxf(g.y, plane.load_factor))
		if ap.phase == Autopilot.Phase.FLARE and land == 0.0 and plane.on_ground:
			land = -plane.position.z
		if int(t * 10) % 300 == 0:
			_say("")
	_say("Ende")
	_check(ap.phase == Autopilot.Phase.DONE and not plane.broken, "Platzrunde beendet")
	_check(lift_off > 0.0 and lift_off < 2600.0, "Startstrecke %.0f m" % lift_off)
	_check(plane.touchdown > 0.0 and plane.touchdown < 2.6, "Aufsetzen mit %.2f m/s" % plane.touchdown)
	_check(absf(plane.position.x) < 12.0, "Ablage von der Mittellinie %.1f m" % plane.position.x)
	_check(-plane.position.z < 3100.0 and -plane.position.z > 0.0, "steht nach %.0f m auf der Bahn" % -plane.position.z)
	_check(bank < 40.0 and g.x > 0.4 and g.y < 1.9, "größte Querneigung %.0f Grad, Last %.2f bis %.2f g" % [bank, g.x, g.y])


## Handflug wie mit der Tastatur: starten, Kurve, loslassen, überziehen, abfangen.
func _hand() -> void:
	await _step(60)
	plane.flap_goal = 0.35
	plane.throttle = 1.0
	while plane.airspeed() < plane.d.flug.vr and t < 90.0:
		await _step(1)
	_say("Rotieren")
	plane.stick.y = 1.0
	while rad_to_deg(plane.pitch()) < 10.0 and t < 120.0:
		await _step(1)
	plane.stick.y = 0.0
	await _step(600)
	_say("Steigen")
	_check(plane.height > 25.0, "steigt nach dem Loslassen weiter (%.0f m)" % plane.height)
	plane.gear_down = false
	plane.flap_goal = 0.0
	await _step(1500)
	_say("Reiseflug")
	plane.throttle = 0.6
	plane.stick.y = -1.0
	while plane.pitch() > deg_to_rad(4.0) and t < 300.0:
		await _step(1)
	plane.stick = Vector2(1, 0)
	while plane.bank() < deg_to_rad(28.0) and t < 300.0:
		await _step(1)
	plane.stick = Vector2.ZERO
	var h0 := plane.heading()
	await _step(600)
	_say("Kurve")
	_check(absf(rad_to_deg(plane.bank()) - 28.0) < 7.0, "hält die Querneigung (%.0f Grad)" % rad_to_deg(plane.bank()))
	_check(fposmod(plane.heading() - h0, 360.0) > 8.0 and fposmod(plane.heading() - h0, 360.0) < 180.0, "Rechtskurve %.0f Grad in 10 s" % fposmod(plane.heading() - h0, 360.0))
	_check(absf(rad_to_deg(plane.model.beta)) < 4.0, "kein Schieben (%.1f Grad)" % rad_to_deg(plane.model.beta))
	plane.stick = Vector2(-1, 0)
	while plane.bank() > 0.05:
		await _step(1)
	plane.stick = Vector2.ZERO
	await _step(300)
	_say("Gerade")
	_check(absf(rad_to_deg(plane.bank())) < 4.0, "fliegt wieder gerade")
	plane.throttle = 0.0
	plane.stick.y = 0.6
	var s := 0.0
	var v := 0.0
	for i in 4000:
		await _step(1)
		s = maxf(s, plane.model.stall)
		if plane.model.stall > 0.6:
			v = plane.airspeed()
			break
	_say("Überzogen")
	_check(s > 0.6, "Strömungsabriss bei %.0f m/s (Rechnung %.0f)" % [v, plane.model.stall_speed(0.0, plane.position.y)])
	plane.stick.y = -1.0
	plane.throttle = 1.0
	var safe := plane.model.stall_speed(0.0, plane.position.y) * 1.25
	for i in 1800:
		await _step(1)
		if plane.pitch() < deg_to_rad(-12.0):
			plane.stick.y = 0.0
		if plane.airspeed() > safe:
			break
	plane.stick.y = 0.5
	while plane.pitch() < 0.03 and t < 400.0:
		await _step(1)
	plane.stick.y = 0.0
	await _step(300)
	_say("Abgefangen")
	_check(plane.model.stall < 0.2 and plane.height > 5.0, "abgefangen in %.0f m Höhe" % plane.height)
