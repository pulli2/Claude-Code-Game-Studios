extends SceneTree
## Prüfbilder einer Wache: godot -s tools/wachbild.gd -- <bau> <ordner> <breite> <punkt> …
## Punkt: name:x:y:z:zielx:ziely:zielz[:öffnung] in Bauplan-Metern (y nach hinten). „auf“ als erster Punkt öffnet alle Drehtüren, „leer“ lässt die Nachbarschaft weg.


func _init() -> void:
	_go.call_deferred()


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var w := int(a[2])
	root.size = Vector2i(w, w * 9 / 16)
	var t0 := Time.get_ticks_msec()
	var s := (load("res://src/%s.tscn" % a[0]) as PackedScene).instantiate() as StadtWacheOrt
	s.nur_haus = "leer" in a
	root.add_child(s)
	print("aufgebaut in ", Time.get_ticks_msec() - t0, " ms")
	var cam := Camera3D.new()
	cam.far = 3000.0
	cam.near = 0.05
	cam.attributes = s._exposure()
	cam.attributes.auto_exposure_speed = 8.0 # mal Bilddauer unter 1, sonst schwingt die Belichtung; darum mit --fixed-fps 10 starten
	s.add_child(cam)
	cam.make_current()
	for i in 4:
		await process_frame
	for p in a.slice(3):
		if p == "leer":
			continue
		if p == "auf":
			for n: String in s.wache.teile:
				if s.wache.teile[n].get_meta("teil").art == "dreh":
					s.wache.teile[n].set_amount(1.0)
			continue
		var q := Array(p.split(":"))
		for i in range(1, q.size()):
			q[i] = float(q[i])
		cam.position = s.v(q[1], q[2], q[3])
		var ziel := s.v(q[4], q[5], q[6])
		cam.look_at(ziel, Vector3.UP if absf((ziel - cam.position).normalized().y) < 0.99 else Vector3.FORWARD)
		cam.fov = q[7] if q.size() > 7 else 65.0
		for i in 7:
			await process_frame
		root.get_viewport().get_texture().get_image().save_png("%s/%s.png" % [a[1], q[0]])
		print(q[0], " ", Time.get_ticks_msec() - t0, " ms ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " Aufrufe ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " Dreiecke")
	OS.kill(OS.get_process_id()) # quit() hängt unter lavapipe beim Abräumen der großen Szene minutenlang
