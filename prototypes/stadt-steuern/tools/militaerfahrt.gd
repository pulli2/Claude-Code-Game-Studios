extends SceneTree
## Einsteigen, selbst fahren, abgeben, mitfahren, schießen, aussteigen: godot --headless --fixed-fps 60 -s tools/militaerfahrt.gd
## Mit Bildern: ohne --headless und -- <ordner>
var fehler := 0
var s: Node3D
var p: BahnSpieler


func _init() -> void:
	_go.call_deferred()


func pruefe(gut: bool, was: String) -> void:
	if not gut:
		fehler += 1
	print("ok      " if gut else "FEHLER  ", was)


func warte(t: float) -> void:
	for i in int(t * 60.0):
		await physics_frame


func _go() -> void:
	s = (load("res://src/militaer.tscn") as PackedScene).instantiate() as Node3D
	root.add_child(s)
	p = s.player
	var st: MilStuetzpunkt = s.stuetzpunkt
	await warte(1.0)
	var arten := {}
	for f in st.fahrzeuge:
		if OS.get_cmdline_user_args() and not OS.get_cmdline_user_args()[0] in f.titel:
			continue
		if arten.has(f.titel) and f.position.x > -100.0 or f.fahrer:
			continue
		var halle := f.position.x < -100.0
		if arten.has(f.titel + str(halle)):
			continue
		arten[f.titel] = true
		arten[f.titel + str(halle)] = true
		pruefe(FahrSpieler.pruefe(f).is_empty(), "%s Schnittstelle %s" % [f.titel, FahrSpieler.pruefe(f)])
		p.einsteigen(f, 0)
		await warte(0.5)
		pruefe(p.steuert(), "  am Steuer")
		p.umschalten()
		pruefe(p.mode == FahrSpieler.Mode.SITZEN and f.fahrer != null, "  Fahrer übernimmt, %s" % p.hud.prompt.text)
		if f.fahrer == null:
			p._verlassen()
			continue
		var weg := 0.0
		var alt := f.global_position
		var steil := 1.0
		var steht := 0.0
		var steht_max := 0.0
		for i in 60 * 120:
			await physics_frame
			weg += alt.distance_to(f.global_position)
			alt = f.global_position
			if i % 120 == 0 and OS.get_cmdline_user_args():
				print("    ", st.to_local(alt).round(), " v %.1f gas %.2f lenk %.2f frei %s anfahrt %d zurueck %.1f" % [f.tempo, f.gas, f.lenken, f.fahrer._frei, f.fahrer.anfahrt.size(), f.fahrer._zurueck])
			steil = minf(steil, f.global_basis.y.y)
			steht = steht + 1.0 / 60.0 if absf(f.tempo) < 0.2 else 0.0
			steht_max = maxf(steht_max, steht)
		pruefe(weg > 350.0 and steil > 0.9 and steht_max < 12.0, "  mitgefahren %.0f m in 2 min (%s), Neigung %.0f Grad, längster Halt %.0f s, jetzt %s" % [weg, "aus der Halle" if halle else "vom Vorfeld", rad_to_deg(acos(steil)), steht_max, st.to_local(f.global_position).round()])
		for i in f.plaetze.size():
			if f.plaetze[i].art == "schuetze":
				p.platz_wechseln(i)
				var w0 := (f.waffe.turm() as Node3D).rotation.y
				p.test = {"turm": Vector2(0.05, 0.0), "feuer": true}
				await warte(2.0)
				p.test = {}
				pruefe(absf(angle_difference(w0, f.waffe.turm().rotation.y)) > 0.1, "  Turm gedreht um %.0f Grad, fährt weiter mit %.1f m/s" % [rad_to_deg(angle_difference(w0, f.waffe.turm().rotation.y)), f.tempo])
		p.umschalten()
		pruefe(p.steuert() and f.spieler_steuert, "  in der Fahrt selbst übernommen")
		p.test = {"bremse": 1.0}
		await warte(3.0)
		p.test = {}
		p.umschalten()
		await warte(4.0)
		var v := f.tempo
		p.aufstehen()
		await warte(4.0)
		pruefe(p.mode == FahrSpieler.Mode.GEHEN and p.global_position.distance_to(f.global_position) < 8.0, "  Halt auf Wunsch aus %.1f m/s, ausgestiegen %.1f m daneben, Höhe %.2f" % [v, p.global_position.distance_to(f.global_position), p.global_position.y])
		await warte(3.0)
		pruefe(f.fahrer == null and f.freeze, "  steht wieder")
		f.stellen(Vector3(600 + arten.size() * 20, -0.2, 300), 0.0)
	print("Fehler: ", fehler)
	OS.kill(OS.get_process_id())
