extends SceneTree
## Schneemobil und Pistenraupe fahren, abgeben, mitfahren, absteigen: godot --headless --fixed-fps 60 -s tools/schneefahrt.gd
var fehler := 0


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
	var s := (load("res://src/bergland.tscn") as PackedScene).instantiate() as Node3D
	root.add_child(s)
	var p: BahnSpieler = s.figur
	await warte(1.0)
	var fahrzeuge := s.find_children("*", "SchneeFahrzeug", true, false)
	print("Fahrzeuge: ", fahrzeuge.size())
	var arten := {}
	for f: SchneeFahrzeug in fahrzeuge:
		var art := f.titel + (" im Einsatz" if f.figur else "")
		if arten.has(art) or OS.get_cmdline_user_args() and not OS.get_cmdline_user_args()[0] in art or not f.is_in_group("fahrzeuge"):
			continue
		arten[art] = true
		p.global_position = f.to_global(f.plaetze[0].ausstieg) + Vector3.UP * 0.3
		await warte(1.0)
		p.einsteigen(f, 0)
		pruefe(FahrSpieler.pruefe(f).is_empty() and p.steuert(), "%s: am Steuer, %s" % [art, f.global_position.round()])
		var a := f.global_position
		p.test = {"gas": 1.0}
		var schnell := 0.0
		var hoch := 0.0
		for i in 360:
			p.test = {"gas": 1.0, "lenken": 0.4 if i % 240 > 200 else 0.0}
			await physics_frame
			schnell = maxf(schnell, absf(f.fahrt))
			var y := Bergland.hoehe(s.gelaende, f.global_position.x, f.global_position.z)
			hoch = maxf(hoch, absf(f.global_position.y - y))
		pruefe(schnell > 2.0 and a.distance_to(f.global_position) > 5.0, "  %.0f km/h, %.0f m weit, größter Abstand zum Gelände %.2f m" % [schnell * 3.6, a.distance_to(f.global_position), hoch])
		p.test = {}
		p.umschalten()
		pruefe(not p.steuert(), "  abgegeben")
		var weg := 0.0
		var alt := f.global_position
		var schief := 1.0
		var hoehen := Vector2(INF, -INF)
		for i in 60 * 150:
			await physics_frame
			weg += alt.distance_to(f.global_position)
			alt = f.global_position
			schief = minf(schief, f.global_basis.y.y)
			hoehen = Vector2(minf(hoehen.x, alt.y), maxf(hoehen.y, alt.y))
			if i % 1200 == 0:
				print("     ", alt.round(), " v %.1f" % f.fahrt)
		pruefe(weg > 150.0, "  allein weiter: %.0f m in 150 s, Höhe %.0f bis %.0f m, Neigung bis %.0f Grad" % [weg, hoehen.x, hoehen.y, rad_to_deg(acos(schief))])
		p.umschalten()
		await warte(0.5)
		pruefe(p.steuert(), "  wieder selbst")
		p.umschalten()
		await warte(2.0)
		p.aufstehen()
		await warte(5.0)
		pruefe(p.mode == FahrSpieler.Mode.GEHEN and p.global_position.distance_to(f.global_position) < (25.0 if f.allein else 6.0), "  abgestiegen, %.1f m daneben" % p.global_position.distance_to(f.global_position))
	print("Fehler: ", fehler)
	OS.kill(OS.get_process_id())
