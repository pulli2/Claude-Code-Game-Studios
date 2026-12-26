extends SceneTree
## Prüfbilder der Einsatzgebäude an ihrem Platz in der Stadt: godot -s tools/stadtbild.gd -- <ordner> <breite> [stunde=12.5] [ohne=gruen,leute] <bau>/<name>:x:y:z:zielx:ziely:zielz[:öffnung] …
## Punkte in Bauplan-Metern des Gebäudes (y nach hinten).


func _init() -> void:
	_go.call_deferred()


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	root.size = Vector2i(int(a[1]), int(a[1]) * 9 / 16)
	var haeuser := {}
	for p in a.slice(2):
		if p.begins_with("ohne="):
			StadtPlatz.ohne = p.get_slice("=", 1).split(",")
		elif p.contains("/"):
			haeuser[p.get_slice("/", 0)] = true
	if haeuser.size() == 1: # spart Speicher
		StadtWachen.nur = haeuser.keys()[0]
	var t0 := Time.get_ticks_msec()
	var s := (load("res://src/zentrum.tscn") as PackedScene).instantiate() as StadtZentrum
	root.add_child(s)
	print("aufgebaut in ", Time.get_ticks_msec() - t0, " ms")
	var wachen: Dictionary = s.get_node("wachen").wachen
	var cam := Camera3D.new()
	cam.far = 4500.0
	cam.near = 0.05
	cam.attributes = s._exposure()
	cam.attributes.auto_exposure_speed = 8.0 # mit --fixed-fps 10 starten, sonst schwingt die Belichtung
	s.add_child(cam)
	cam.make_current()
	for p in a.slice(2):
		if p.begins_with("stunde="):
			s.zeit.stelle(p.get_slice("=", 1).to_float())
			continue
		if p.begins_with("ohne="):
			continue
		var q := Array(p.split(":"))
		for i in range(1, q.size()):
			q[i] = float(q[i])
		var w: StadtWache = wachen[q[0].get_slice("/", 0)]
		cam.position = w.global_transform * w.at([q[1], q[2], q[3]])
		cam.look_at(w.global_transform * w.at([q[4], q[5], q[6]]))
		cam.fov = q[7] if q.size() > 7 else 65.0
		s.player.global_position = Vector3(cam.position.x, 0.1, cam.position.z) # Nahbereich, Wiese und Passanten folgen dem Spieler
		for i in 9:
			await process_frame
		root.get_viewport().get_texture().get_image().save_png("%s/%s.png" % [a[0], q[0].replace("/", "_")])
		print(q[0], " ", Time.get_ticks_msec() - t0, " ms ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " Aufrufe ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " Dreiecke, Grafikspeicher ", int(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1e6), " MB")
	OS.kill(OS.get_process_id()) # quit() hängt unter lavapipe beim Abräumen der großen Szene minutenlang
