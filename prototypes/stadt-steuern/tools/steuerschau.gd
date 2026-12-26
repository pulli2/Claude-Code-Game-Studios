extends SceneTree
## Prüfbilder zum Einsteigen und Steuern, feste Abläufe je Szene:
## VK_ICD_FILENAMES=… godot --fixed-fps 60 -s tools/steuerschau.gd -- <ausgabe> <militaer|bergland|bahn_welt|umland> [bild …]
## Umgebung: B und H Bildgröße, FILM Sekunden Video nach jedem Bild, UHR Uhrzeit, SCHNELL=1 ohne teure Effekte.

var out := ""
var s: Node3D
var p: BahnSpieler
var gross := Vector2i(1280, 720)


func _init() -> void:
	_go.call_deferred()


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[0]
	if OS.has_environment("B"):
		gross = Vector2i(int(OS.get_environment("B")), int(OS.get_environment("H")))
	root.size = Vector2i(160, 90)
	s = (load("res://src/%s.tscn" % a[1]) as PackedScene).instantiate()
	if a[1] == "strassen":
		s.position = Vector3(StadtStrassen.WELT.x, 0, StadtStrassen.WELT.y)
	root.add_child(s)
	p = s.player if "player" in s else s.figur
	if OS.has_environment("SCHNELL"):
		root.msaa_3d = Viewport.MSAA_DISABLED
		RenderingServer.directional_shadow_atlas_set_size(2048, true)
		root.positional_shadow_atlas_size = 2048
		for n: ReflectionProbe in s.find_children("*", "ReflectionProbe", true, false):
			n.free()
	if a[1] == "strassen": # ohne Grafikkarte reicht der Speicher sonst nicht
		s.stuetzpunkt.free()
	if "zeit" in s and s.zeit:
		s.zeit.laeuft = false
		s.zeit.stelle(float(OS.get_environment("UHR")) if OS.has_environment("UHR") else 14.5)
	p.eye.attributes = CameraAttributesPractical.new() # feste Belichtung, die Automatik braucht zu viele gezeichnete Bilder
	p.eye.attributes.exposure_multiplier = float(OS.get_environment("BEL")) if OS.has_environment("BEL") else 0.5
	for l: CanvasLayer in s.find_children("*", "CanvasLayer", false, false): # Messanzeige der Teilszenen
		l.visible = false
	await _step(4)
	var alle: Dictionary = {"militaer": {"heran": _heran, "panzer": _panzer, "luke": _luke, "jeep": _jeep, "jeep_remy": _jeep_remy, "jeep_nah": _jeep_nah, "lkw": _lkw, "schuetze": _schuetze, "transport": _transport},
		"bergland": {"schnee": _schnee, "schnee_ich": _schnee_ich, "raupe": _raupe, "raupe_ich": _raupe_ich},
		"flughafen": {"berg_vorfeld": _berg_vorfeld, "cockpit": _cockpit, "flug": _flug, "kabine": _kabine}, "bahnhof": {"fahrgast": _fahrgast, "stand": _stand, "lok": _lok}, "bahn_welt": {"fahrgast": _fahrgast, "stand": _stand, "lok": _lok}, "strassen": {"auto_steht": _auto_steht, "auto_remy": _auto_remy, "auto": _auto, "auto_ich": _auto_ich, "transporter_ich": _transporter_ich, "bmw_ich": _bmw_ich, "karte": _karte},
		"umland": {"karte": _karte, "berg_vorfeld": _berg_vorfeld, "cockpit": _cockpit, "flug": _flug, "kabine": _kabine}}[a[1]]
	for n: String in alle:
		if a.size() > 2 and not n in a.slice(2):
			continue
		await (alle[n] as Callable).call()
		await _bild(n)
		if OS.has_environment("FILM"):
			await _film(n, float(OS.get_environment("FILM")))
		_frei()
	OS.kill(OS.get_process_id())


## Läuft ohne zu zeichnen weiter; braucht --fixed-fps 60.
func _step(n: int) -> void:
	RenderingServer.render_loop_enabled = false
	for i in n:
		await physics_frame
	RenderingServer.render_loop_enabled = true


func _bild(n: String) -> void:
	for i in 12: # Schatten und Belichtung setzen sich
		await process_frame
	root.size = gross
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg("%s_%s.jpg" % [out, n], 0.9)
	print("Bild ", n)
	root.size = Vector2i(160, 90)


## Läuft weiter und speichert 15 Bilder je Sekunde für ein Video.
func _film(n: String, sek: float) -> void:
	DirAccess.make_dir_recursive_absolute("%s_%s" % [out, n])
	root.size = gross
	for i in int(sek * 15.0):
		await _step(3)
		await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg("%s_%s/%04d.jpg" % [out, n, i], 0.92)
	root.size = Vector2i(160, 90)


func _frei() -> void:
	p.hud.visible = true
	if p.karte.gross:
		p.karte.schalten()
	p.test = {}
	if p.fzg:
		var f := p.fzg
		var o := p._ausstieg()
		p._verlassen()
		f.ausgestiegen(p, 0)
		p.global_position = o.origin
		p._figur_frei()


func _art(t: String, i := 0) -> Node3D:
	return get_nodes_in_group("fahrzeuge").filter(func(f: Node3D) -> bool: return f.titel == t and f.is_visible_in_tree())[i]


## Von hinten gesehen wie im Spiel.
func _dritte() -> void:
	p.ich_sicht(false)


func _fahre(f: Node3D, sek: float, lenk := 0.0) -> void:
	p.einsteigen(f, 0)
	p.test = {"gas": 1.0, "lenken": lenk}
	await _step(int(sek * 60.0))


# --- Stützpunkt ------------------------------------------------------------------------------------------------------
func _heran() -> void:
	_dritte()
	var f := _art("Kampfpanzer", 2)
	p.global_position = f.to_global(f.plaetze[0].ausstieg + Vector3(1.6, 0, -1.5))
	p.look_at(f.global_position * Vector3(1, 0, 1) + Vector3.UP * p.global_position.y)
	p.eye.rotation.x = -0.12
	p.figur.ruecken(p.global_position)
	p.kamera.springen()
	await _step(40)


func _panzer() -> void:
	_dritte()
	await _fahre(_art("Kampfpanzer", 2), 2.5)
	p._orbit = Vector2(0.55, 0.16)


func _luke() -> void:
	p.ich_sicht(true)
	await _fahre(_art("Kampfpanzer", 2), 1.5)
	p.platz_wechseln(1)
	await _step(60)


func _jeep() -> void:
	_dritte()
	await _fahre(_art("Geländewagen"), 2.0)
	p._orbit = Vector2(-0.6, 0.12)
	p._abstand = 6.0


func _jeep_remy() -> void:
	await _jeep()
	p._orbit = Vector2(2.5, 0.1)
	p._abstand = 5.0
	p.hud.visible = false


func _jeep_nah() -> void:
	p.ich_sicht(true)
	await _fahre(_art("Geländewagen"), 1.5)


func _lkw() -> void:
	p.ich_sicht(true)
	await _fahre(_art("Militär-Lkw"), 1.5)


func _schuetze() -> void:
	p.ich_sicht(true)
	var f := _art("Kampfpanzer", 2)
	p.einsteigen(f, 2)
	await _step(60)


func _transport() -> void:
	p.ich_sicht(true)
	var f := _art("Transportpanzer", 1)
	p.einsteigen(f, 4)
	await _step(60)


# --- Schnee ----------------------------------------------------------------------------------------------------------
func _schnee() -> void:
	_dritte()
	var f := _art("Schneemobil")
	await _fahre(f, 2.5, 0.2)
	p._orbit = Vector2(-0.7, 0.12)
	p._abstand = 4.6


func _schnee_ich() -> void:
	p.ich_sicht(true)
	await _fahre(_art("Schneemobil", 1), 1.5)


func _raupe() -> void:
	_dritte()
	await _fahre(_art("Pistenraupe", 1), 3.0)
	p._orbit = Vector2(-0.8, 0.12)
	p._abstand = 10.0


func _raupe_ich() -> void:
	p.ich_sicht(true)
	await _fahre(_art("Pistenraupe", 1), 1.0)


# --- Bahn ------------------------------------------------------------------------------------------------------------
func _zuege() -> Array:
	return s.bahn.zuege if "bahn" in s else s.zuege


func _zug(n: String) -> LinienZug:
	return (_zuege() as Array).filter(func(z: LinienZug) -> bool: return String(z.name).begins_with(n))[0]


func _stand() -> void:
	p.ich_sicht(true)
	var z: BahnZug = _zuege()[0]
	p.setzen(z.plaetze[z.steuerplatz()])
	z.fahrstufe = 1.0
	await _step(600)


func _fahrgast() -> void:
	p.ich_sicht(true)
	var z: BahnZug = _zuege()[0]
	var i := z.plaetze.find_custom(func(q: Dictionary) -> bool: return q.art != "fahrer")
	p.setzen(z.plaetze[i])
	p.look = Vector2(0.7, -0.05)
	await _step(300)


func _lok() -> void:
	_dritte()
	var z: BahnZug = _zuege()[1]
	p.setzen(z.plaetze[z.steuerplatz()])
	p.outside = true
	p._orbit = Vector2(0.6, 0.12)
	p._abstand = 26.0
	z.fahrstufe = 1.0
	await _step(400)


# --- Flug ------------------------------------------------------------------------------------------------------------
func _flieger(n := 0) -> Flugzeug:
	return s.flugverkehr.dienst.keys()[n] if "flugverkehr" in s and s.flugverkehr else s.flotte[n]


func _berg_vorfeld() -> void:
	_dritte()
	var b: StadtFlughafen = s if s is StadtFlughafen else s.flughafen_berg
	p.global_position = b.to_global(Vector3(10, 0.2, -108))
	p.rotation.y = b.global_rotation.y + 2.6
	p.eye.rotation.x = -0.05
	p.figur.ruecken(p.global_position)
	p.kamera.springen()
	await _step(60)


func _cockpit() -> void:
	p.ich_sicht(true)
	var f := _flieger()
	p.einsteigen(f, p.pilot_seat(f))
	await _step(30)


func _flug() -> void:
	p.ich_sicht(true)
	var f := _flieger()
	p.einsteigen(f, p.pilot_seat(f))
	f.global_position = Vector3(1500, 420, -300) if s is StadtUmland else Vector3(-500, 160, 900)
	f.global_basis = Basis(Vector3.UP, PI)
	f.on_ground = false
	f.velocity = Vector3(0, 0, 105)
	p.test = {"gas": 0.6}
	await _step(60)


func _kabine() -> void:
	p.ich_sicht(true)
	var f := _flieger(1)
	var i := f.plaetze.find_custom(func(q: Dictionary) -> bool: return q.art != "fahrer")
	p.einsteigen(f, i + 6)
	p.look = Vector2(0.9, -0.1)
	await _step(30)


# --- Autos -----------------------------------------------------------------------------------------------------------
## Ein Wagen aus dem Verkehr, dort, wo das Licht gut ist.
func _wagen(modell: String, weg := "stadt_a") -> FahrAuto:
	var v: StadtStrassenVerkehr = get_nodes_in_group("strassenverkehr")[0]
	var w: Dictionary = v.wagen.filter(func(q: Dictionary) -> bool: return q.weg.name == weg and (q.node as StadtStrassenAuto).modell() == modell and q.v > 6.0)[0]
	p.global_position = (w.node as Node3D).global_position + Vector3.UP * 2.0
	s._umkreis(p.global_position)
	return FahrAuto.aus(w.node)


func _im_auto(modell: String, ich: bool, i := 0, weg := "stadt_a") -> FahrAuto:
	p.ich_sicht(ich)
	var f := _wagen(modell, weg)
	p.einsteigen(f, 1)
	p.fahre_nach(p.global_position + Vector3(900, 0, 300), "Raststätte")
	await _step(240)
	if i == 0:
		p.platz_wechseln(0)
		p.test = {"gas": 0.3}
		await _step(12)
	p.outside = not ich
	return f


## Remy steht neben einem geparkten Auto.
func _auto_steht() -> void:
	_dritte()
	var im := {}
	for w: Dictionary in get_nodes_in_group("strassenverkehr")[0].wagen:
		im[w.node] = true
	var c: StadtStrassenAuto = get_nodes_in_group("autos").filter(func(q: StadtStrassenAuto) -> bool: return not im.has(q) and q.modell() == "skoda_octavia")[6]
	p.global_position = c.to_global(Vector3(-c.breite / 2.0 - 0.75, 0.05, 0.4))
	s._umkreis(p.global_position)
	p.rotation.y = c.global_rotation.y - 0.35
	p.eye.rotation.x = -0.12
	p.figur.ruecken(p.global_position)
	p.kamera.springen()
	await _step(40)


func _auto() -> void:
	await _im_auto("bmw_e30", false)
	p._orbit = Vector2(0.25, 0.16)


func _auto_remy() -> void:
	await _im_auto("skoda_octavia", false)
	p._orbit = Vector2(2.6, 0.10)
	p._abstand = 5.0


func _auto_ich() -> void:
	await _im_auto("skoda_octavia", true)


func _bmw_ich() -> void:
	await _im_auto("bmw_e30", true)


func _transporter_ich() -> void:
	await _im_auto("mercedes_sprinter", true, 1)


func _karte() -> void:
	p.ich_sicht(false)
	p.karte.schalten()
	p.karte.waehle("Militärstützpunkt")
	await _step(10)
