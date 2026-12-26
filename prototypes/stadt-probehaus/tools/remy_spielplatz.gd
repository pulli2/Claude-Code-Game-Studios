extends SceneTree
## Bilder von Remy an den Kletter- und Spielgeräten im Schulviertel, schräg von der Seite gesehen.
## godot --fixed-fps 60 -s tools/remy_spielplatz.gd -- <ordner> <breite> [name,name]        ohne Bild (nur Ablauf): --headless, ohne Angaben
var s: StadtSchule
var p: StadtPlayer
var ordner := ""


func _init() -> void: _go.call_deferred()


func _go() -> void:
	RenderingServer.render_loop_enabled = false
	var a := OS.get_cmdline_user_args()
	if a:
		ordner = a[0]
		DirAccess.make_dir_recursive_absolute(ordner)
		root.size = Vector2i(int(a[1]), int(a[1]) * 9 / 16)
	var nur := a[2].split(",") if a.size() > 2 else PackedStringArray()
	s = (load("res://src/schule.tscn") as PackedScene).instantiate()
	root.add_child(s)
	p = s.player
	p.ich_sicht(false)
	var pl: Transform3D = s.frames.spielplatz
	for q: Array in [["sprossenwand", Transform3D.IDENTITY, [45.7, 20.0, 0.0], [1, 0], 2.2], ["klettertau", Transform3D.IDENTITY, [43.4, 17.0, 0.0], [0, 1], 3.0],
			["boulderwand", Transform3D.IDENTITY, [35.0, 23.6, 0.0], [0, 1], 3.0], ["turmleiter", pl, [10.05, 7.4, 1.54], [1, 0], 1.3, -60.0],
			["kuppel", pl, [4.6, 20.2, 0.0], [0, -1], 1.6], ["seilpyramide", pl, [12.6, 22.2, 0.0], [0, -1], 2.0, -60.0]]:
		if nur and not q[0] in nur: continue
		var f: Transform3D = q[1]
		await _hin(f * Vector3(q[2][0], q[2][2] + 0.05, -q[2][1]))
		var d: Vector3 = f.basis * Vector3(q[3][0], 0, -q[3][1])
		p.rotation.y = atan2(-d.x, -d.z)
		p.auto_dir = d
		await _warte(q[4])
		print("%s: klettert %s, %.2v, Hände %.2v %.2v" % [q[0], p.climbing, p.position, p.figur.haltung.hand[0].ziel, p.figur.haltung.hand[1].ziel])
		await _bild(q[0], q[5] if q.size() > 5 else 55.0)
	if nur:
		OS.kill(OS.get_process_id())
	var r := p.slides[0]
	var weg := ((r[1] - r[0]) * Vector3(1, 0, 1)).normalized()
	await _hin(r[0] - weg * 0.35 + Vector3.UP * 0.05)
	p.rotation.y = atan2(-weg.x, -weg.z)
	p.auto_dir = weg
	for i in 240:
		await _warte(1.0 / 60.0)
		if p.sliding() and p._slid > 1.0: break
	await _bild("rutsche", 60.0)
	p.auto_dir = Vector3.ZERO
	await _warte(4.0)
	var schon := {}
	for m: Movable in s.movables:
		var g := m as Spielgeraet
		if g == null or not g.rideable(): continue
		var art := String(g.target.name).split("_")[-1]
		if art in schon: continue
		schon[art] = true
		p.mount(g)
		var w := g.facing()
		p.rotation.y = atan2(-w.x, -w.z)
		for i in 60 * 5:
			p.auto_dir = -p.global_basis.z
			await _warte(1.0 / 60.0)
		print("%s: %s Höhe %.2f" % [art, g.target.name, p.position.y])
		await _bild("geraet_" + art, 60.0)
		p.leave()
		p.auto_dir = Vector3.ZERO
		await _warte(0.8)
	OS.kill(OS.get_process_id())


func _hin(o: Vector3) -> void:
	p.auto_dir = Vector3.ZERO
	p.velocity = Vector3.ZERO
	p.climbing = false
	p.global_position = o
	p.reset_physics_interpolation()
	await _warte(0.4)


func _warte(sek: float) -> void:
	for i in maxi(1, int(sek * 60.0)):
		await physics_frame
		await process_frame


## Dreht nur die Kamera, Remy macht weiter, was er tut.
func _bild(n: String, seitlich: float) -> void:
	if ordner.is_empty():
		return
	p.rotation.y += deg_to_rad(seitlich)
	p.eye.rotation.x = -0.1
	for i in 12:
		await physics_frame
		await process_frame
	p.kamera.springen()
	await process_frame
	var voll := root.size # Himmelslicht und Belichtung klein einschwingen lassen
	root.size = Vector2i(192, 108)
	for i in 12: RenderingServer.force_draw(false, 0.1)
	root.size = voll
	for i in 2: RenderingServer.force_draw(false)
	root.get_texture().get_image().save_jpg("%s/%s.jpg" % [ordner, n], 0.92)
	p.rotation.y -= deg_to_rad(seitlich)
