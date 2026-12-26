extends SceneTree
## Lauf des Skigebiets ohne Bild: godot --headless --fixed-fps 60 -s tools/ski_probe_lauf.gd -- [Sekunden]
## Prüft Fahrgäste (Durchsatz, Stau, Höhe über dem Schnee) und eine Mitfahrt der Spielfigur vom Einstieg bis auf den Berg.

func _init() -> void: _go.call_deferred()
func _go() -> void:
	var arg := OS.get_cmdline_user_args()
	var dauer := float(arg[0]) if arg.size() else 280.0
	var t := Bergland.neu()
	root.add_child(t)
	var p := StadtPlayer.new()
	root.add_child(p)
	t.set_camera(p.eye)
	t.collision_target = p
	var g := Skigebiet.neu(t)
	root.add_child(g)
	p.position = g.to_global(g.lift.ort(4.6, SkiLift.SPUR + 0.3, g.hoehe(4.0, -26.0) + 0.1))
	p.rotation.y = g.rotation.y + deg_to_rad(float(g.plan.grad))
	var gestiegen := {}
	var fehler := 0
	var ab := -1.0
	var oben := -1.0
	var tief := 0.0
	var an := 0
	var vorher := {}
	for i in int(dauer * 60.0):
		await process_frame
		var s := i / 60.0
		if not p.ride and ab < 0.0 and i % 6 == 0: # mit der Taste E: der nächste Sessel
			for q in g.lift.sitze:
				if q.nr >= 0 and q.rideable() and g.lift.weg(q.nr) > 3.2 and g.lift.weg(q.nr) < 5.0 and p.global_position.distance_to(q.seat()) < 2.6:
					p.mount(q)
					ab = s
					print("eingestiegen nach %.1f s" % s)
					break
		if p.ride and s > ab + 20.0 and s < ab + 21.0:
			p.leave() # mitten auf der Strecke: muss abgelehnt werden
			if not p.ride:
				fehler += 1
				print("FEHLER: Ausstieg auf der Strecke möglich")
		if p.ride:
			tief = maxf(tief, p.eye.global_position.y - Bergland.hoehe(t, p.position.x, p.position.z))
		elif ab >= 0.0 and oben < 0.0:
			oben = s
			print("oben ausgestiegen nach %.1f s, Fahrt %.1f s, lokal %s, größte Augenhöhe über Grund %.1f m" % [s, s - ab, g.to_local(p.position).snapped(Vector3.ONE * 0.1), tief])
		for k in g.leute.fahrer.size():
			var f := g.leute.fahrer[k]
			if f.zustand != vorher.get(k, ""):
				gestiegen[f.zustand] = int(gestiegen.get(f.zustand, 0)) + 1
				vorher[k] = f.zustand
			if i > 0 and i % 60 == 0 and f.zustand != "lift":
				var o := (f.node as Node3D).position
				var d := o.y - g.hoehe(o.x, o.z)
				if absf(d) > 0.35 or is_nan(d):
					an += 1
					if an < 6:
						print("Fahrer %d %s schwebt %.2f bei %s" % [k, f.zustand, d, o])
		if i % 2400 == 0:
			var z := {}
			for f in g.leute.fahrer:
				z[f.zustand] = int(z.get(f.zustand, 0)) + 1
			print("%4d s  %s" % [s, z])
	print("Wechsel ", gestiegen, "  Abweichungen vom Boden ", an)
	if ab < 0.0 or oben < 0.0 or an > 0:
		fehler += 1
	for i in 30: await physics_frame
	print("Figur steht %.2f m über dem Schnee" % (p.position.y - Bergland.hoehe(t, p.position.x, p.position.z)))
	fehler += await _baumtest(t, p)
	print("FEHLER ", fehler)
	OS.kill(OS.get_process_id())


## Läuft auf den nächsten Baum zu und muss am Stamm hängen bleiben.
func _baumtest(t: Terrain3D, p: StadtPlayer) -> int:
	var b := Baumkoerper.neu(t, p)
	root.add_child(b)
	p.global_position = Vector3(3010, Bergland.hoehe(t, 3010, -560) + 0.3, -560)
	for i in 40: await physics_frame
	var ziel := Vector3.INF
	for c in b._formen:
		if not c.disabled and (ziel == Vector3.INF or c.position.distance_to(p.global_position) < ziel.distance_to(p.global_position)):
			ziel = c.position
	if ziel == Vector3.INF:
		print("FEHLER kein Baum in der Nähe")
		return 1
	var start := p.global_position
	p.auto_dir = ((ziel - start) * Vector3(1, 0, 1)).normalized()
	var nah := 99.0
	for i in 400:
		await physics_frame
		nah = minf(nah, Vector2(p.global_position.x - ziel.x, p.global_position.z - ziel.z).length())
	var hin := (p.global_position - start).dot(p.auto_dir)
	print("Baum in %.1f m, geringster Abstand zur Stammmitte %.2f m, gelaufen %.1f m, Höhe des Fußpunkts %.2f m über Grund" % [Vector2(start.x - ziel.x, start.z - ziel.z).length(), nah, hin, ziel.y - 2.0 - Bergland.hoehe(t, ziel.x, ziel.z)])
	return 0 if nah > 0.3 else 1
