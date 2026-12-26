extends SceneTree
## Prüft das Streckennetz ohne Bild: godot --headless -s tools/linientest.gd -- <umlauf|mitfahren|bedienen|hand> …
## umlauf: alle Züge fahren 40 Minuten im Zeitraffer (Zusammenstöße, Halte, Rucke). mitfahren: Figur steigt ein, fährt eine
## Station weiter und steigt aus. bedienen: Automaten, Aufzug, Bänke, Türen. hand: Führerstand übernehmen, fahren, Zwangsbremsung.

var o: Bahnlinie
var gut := 0
var schlecht := 0


func _init() -> void:
	_go.call_deferred()


func pruefe(ok: bool, was: String) -> void:
	if ok:
		gut += 1
	else:
		schlecht += 1
	print(("ok      " if ok else "FEHLER  ") + was)


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	o = Bahnlinie.new()
	o.ohne_strecke = "umlauf" in a
	if "umlauf" in a:
		o.nur = ["stadtmitte"]
	var t0 := Time.get_ticks_msec()
	root.add_child(o)
	print("Aufbau %.1f s, %d Züge, %d Stationen" % [(Time.get_ticks_msec() - t0) / 1000.0, o.zuege.size(), o.stationen.size()])
	await process_frame
	await physics_frame
	for m in a:
		await call("_" + m)
	print("%d gut, %d Fehler" % [gut, schlecht])
	quit(1 if schlecht else 0)


func _umlauf() -> void:
	const DT := 0.05
	var besuche := {}
	var genau := 0.0
	for n: String in o.wege:
		var w: LinienWeg = o.wege[n]
		print("  %s: %s" % [n, ", ".join(w.halte.map(func(h: Dictionary) -> String: return "%s Gl.%d %s @%d" % [h.ort, h.gleis, "R" if h.seite > 0 else "L", h.s]))])
	for z: LinienZug in o.zuege:
		z.set_physics_process(false)
		z.set_process(false)
		besuche[z] = []
		z.angekommen.connect(func(q: LinienZug) -> void:
			besuche[q].append(q.station.ort))
	var alt := {}
	var ruck := 0.0
	var ruck_wo := ""
	var eng := INF
	var eng_wo := ""
	var warten := {}
	for i in int(40.0 * 60.0 / DT):
		o.zeit += DT
		for z: LinienZug in o.zuege:
			z._physics_process(DT)
			var p := z.wagen[0].global_position
			if alt.has(z):
				var d: float = p.distance_to(alt[z][0])
				if d < 100.0 and d - absf(z.v) * DT > ruck and z.stand == BahnZug.Lage.FAEHRT:
					ruck = d - absf(z.v) * DT
					ruck_wo = "%s %s" % [z.name, p]
			alt[z] = [p]
			warten[z] = 0.0 if absf(z.v) > 0.1 else float(warten.get(z, 0.0)) + DT
			if warten[z] > 420.0:
				pruefe(false, "%s steht seit 7 Minuten bei %s, Lage %d, Station %s" % [z.name, p, z.stand, z.station.get("ort", "-")])
				for b in z.stellwerk:
					if z.stellwerk[b] != z and b in z.fahrweg.bloecke.map(func(q: Dictionary) -> int: return q.b):
						print("    Block %d hält %s" % [b, z.stellwerk[b].name])
				return
			if z.stand == BahnZug.Lage.STEHT and z.station:
				genau = maxf(genau, absf(z.s - float(z.station.s)))
		if i % 10 == 0:
			for j in o.zuege.size():
				for k in j:
					var x: LinienZug = o.zuege[j]
					var y_: LinienZug = o.zuege[k]
					if x.wagen[0].global_position.distance_to(y_.wagen[0].global_position) > 60.0:
						continue
					for u: Node3D in x.wagen:
						for v: Node3D in y_.wagen:
							for f: float in [-9.0, 0.0, 9.0]:
								for g: float in [-9.0, 0.0, 9.0]:
									var d := u.to_global(Vector3(0, 0, f)).distance_to(v.to_global(Vector3(0, 0, g)))
									if d < eng:
										eng = d
										eng_wo = "%s und %s bei %s" % [x.name, y_.name, u.global_position]
	for z: LinienZug in o.zuege:
		var soll := {}
		for h in z.fahrweg.halte:
			soll[h.ort] = true
		var war := {}
		for n: String in besuche[z]:
			war[n] = true
		pruefe(war.size() == soll.size(), "%s: %d Halte, %d von %d Stationen: %s" % [z.name, besuche[z].size(), war.size(), soll.size(), ", ".join(besuche[z].slice(0, 9))])
	pruefe(genau < 0.4, "Haltegenauigkeit %.2f m" % genau)
	pruefe(ruck < 0.12, "größter Ruck %.3f m bei %s" % [ruck, ruck_wo])
	pruefe(eng > 4.0, "engster Abstand zweier Wagen %.1f m: %s" % [eng, eng_wo])
