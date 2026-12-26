extends SceneTree
## Rundgang durchs ganze Haus (StadtTour) mit Remy von hinten: jede Tür, jede Treppe, jeder Raum. Geprüft werden Weg, Bedienen,
## Kamera (nie in der Wand, kein Ruck) und ob die Figur dieselben Dinge trifft wie der Blick vom Kopf aus.
## Ohne Bild: godot --headless --fixed-fps 60 -s tools/remy_rundgang.gd
## Mit Bildern an jeder Station: godot --fixed-fps 60 -s tools/remy_rundgang.gd -- <ordner> [Schritt,Schritt …]
var tour: StadtTour
var p: StadtPlayer
var ordner := ""
var verdeckt := 0
var ruck := 0
var eng := 0
var schritte := 0
var falsch: Array[String] = []


func _init() -> void: _go.call_deferred()


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	if a:
		ordner = a[0]
		DirAccess.make_dir_recursive_absolute(ordner)
		root.size = Vector2i(1280, 720)
	var nur := Array(a[1].split(",")).map(func(t: String) -> int: return int(t)) if a.size() > 1 else []
	RenderingServer.render_loop_enabled = false
	var s: Node = (load("res://src/main.tscn") as PackedScene).instantiate()
	root.add_child(s)
	p = s.player
	p.ich_sicht(false)
	if p.ich:
		print("Remy fehlt in diesem Projekt")
		quit(2)
		return
	for i in 60: await physics_frame
	tour = StadtTour.new(p)
	tour.turn = 12.0
	var ort := p.position
	var alt := p.eye.global_position
	var war := -1
	while nur.is_empty() or tour.step <= nur.max():
		var st: Array = StadtTour.ROUTE[tour.step] if tour.step < StadtTour.ROUTE.size() else []
		if st and st[0] == "use" and tour._phase == 0 and tour._aim(StadtTour.at(st), 0.0) < 0.06:
			_vergleiche(st)
		if ordner and st and (nur.is_empty() or tour.step in nur) and tour.step != war and (st[0] == "mark" or st[0] == "use" and tour._phase == 1 and tour.clock > 0.25):
			war = tour.step
			await _bild("%03d_%s" % [tour.step, st[1] if st[0] == "mark" else "bedienen"])
		if not tour.tick(1.0 / 60.0):
			break
		await physics_frame
		await process_frame
		schritte += 1
		if p.position.distance_to(ort) > 0.3:
			print("  SPRUNG der Figur um %.2f m bei Schritt %d: %s nach %s, Tempo %s" % [p.position.distance_to(ort), tour.step, ort, p.position, p.velocity])
		ort = p.position
		var e := p.eye.global_position
		var kopf := p.figur.lage + Vector3.UP * 1.5
		if p.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(kopf, e, 1 | 2, [p.get_rid()])):
			verdeckt += 1
			if verdeckt % 20 == 1: print("  verdeckt bei Schritt %d, %s, Abstand %.2f" % [tour.step, p.position, p.kamera.abstand])
		if e.distance_to(alt) > 0.35:
			ruck += 1
			if ruck < 12: print("  Ruck %.2f m bei Schritt %d, %s" % [e.distance_to(alt), tour.step, p.position])
		if p.kamera.abstand < 0.8: eng += 1
		alt = e
	print("bedient: %d, Weg-Fehler: %d, anderes Teil getroffen: %d" % [tour.used, tour.failed.size(), falsch.size()])
	for f in tour.failed + falsch: print("  ", f)
	print("Bilder gesamt %d: Wand zwischen Kamera und Kopf %d, Ruck %d, Kamera näher als 0,8 m %d" % [schritte, verdeckt, ruck, eng])
	if ordner:
		OS.kill(OS.get_process_id()) # quit() räumt die große Szene unter Software-Vulkan minutenlang ab
	quit(1 if tour.failed.size() + falsch.size() else 0)


## Trifft Remy dasselbe Teil wie ein Blick vom Kopf auf den Zielpunkt?
func _vergleiche(st: Array) -> void:
	var kopf := p.global_position + Vector3.UP * p.augenhoehe
	var soll := p._strahl(kopf, (StadtTour.at(st) - kopf).normalized() * StadtPlayer.REACH)
	var ist := p._ray()
	if soll.get("collider") != ist.get("collider") and soll.get("collider") is Movable:
		falsch.append("Schritt %d %s: %s statt %s" % [tour.step, st, _name(ist), _name(soll)])


func _name(h: Dictionary) -> String:
	return "%s bei %s" % [(h.collider as Node).get_path().get_concatenated_names().right(40), h.position] if h else "nichts"


func _bild(n: String) -> void:
	var t := Time.get_ticks_msec()
	for i in 2: RenderingServer.force_draw(false)
	root.get_texture().get_image().save_jpg("%s/%s.jpg" % [ordner, n], 0.9)
	print("Bild ", n, " ", Time.get_ticks_msec() - t, " ms")
