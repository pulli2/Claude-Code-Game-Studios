extends SceneTree
## Prüfbilder des Strandflughafens in der Karte: godot -s tools/flughafenwelt.gd -- <ordner> <breite> <bild …>
## bild: Name aus BILDER oder name:x:y:z:zx:zy:zz:blickfeld in Flughafenkoordinaten (x längs der Bahn, y vom Eingang zur Bahn, z hoch).

const BILDER := {
	"zufahrt": [0.0, -98.0, 5.0, 0.0, 0.0, 5.0, 60.0], "kreisel": [-34.0, -112.0, 32.0, 0.0, -20.0, 0.0, 62.0], "ankunft": [3.0, -46.0, 1.7, 0.0, 0.0, 6.0, 72.0],
	"oben": [-20.0, -230.0, 120.0, 0.0, 60.0, 0.0, 58.0], "meer": [120.0, -160.0, 260.0, -60.0, 420.0, 0.0, 62.0], "vomstrand": [-60.0, 640.0, 6.0, 0.0, 60.0, 14.0, 50.0],
	"bahnweg": [146.0, -64.0, 1.7, 92.0, -6.0, 3.0, 70.0], "rand": [150.0, -30.0, 9.0, 0.0, 60.0, 4.0, 70.0], "schneise": [-300.0, 370.0, 12.0, -1200.0, 370.0, 20.0, 46.0], "anflug": [-1250.0, 370.0, 42.0, 0.0, 370.0, 0.0, 50.0],
	"kueste": [420.0, -60.0, 24.0, 0.0, 60.0, 4.0, 60.0], "nord": [900.0, 200.0, 60.0, 0.0, 120.0, 0.0, 55.0],
}


func _init() -> void:
	_go.call_deferred()


func _go() -> void:
	var arg := OS.get_cmdline_user_args()
	var t0 := Time.get_ticks_msec()
	root.size = Vector2i(int(arg[1]), int(arg[1]) * 9 / 16)
	var s := (load("res://src/umland.tscn") as PackedScene).instantiate() as StadtUmland
	root.add_child(s)
	print("aufgebaut %d ms" % (Time.get_ticks_msec() - t0))
	var f := s.flughafen
	var cam := Camera3D.new()
	cam.far = s.player.eye.far
	root.add_child(cam)
	cam.make_current()
	cam.attributes = s.player.eye.attributes.duplicate()
	(cam.attributes as CameraAttributesPractical).auto_exposure_speed = 5.0
	s.player.process_mode = Node.PROCESS_MODE_DISABLED
	if s.ski:
		s.ski.gelaende.set_camera(cam)
	for n: String in arg.slice(2):
		var a: Array = BILDER.get(n, [])
		if a.is_empty():
			var q := n.split(":")
			n = q[0]
			for i in range(1, 8):
				a.append(float(q[i]))
		var t := Time.get_ticks_msec()
		cam.fov = a[6]
		cam.look_at_from_position(f.to_global(f.v(a[0], a[1], a[2])), f.to_global(f.v(a[3], a[4], a[5])))
		s.player.global_position = cam.global_position + Vector3.UP * 300.0
		s._umkreis(cam.position)
		root.size = Vector2i(320, 180) # Belichtung in kleinem Bild einpendeln lassen
		for i in int(OS.get_environment("SONDEN")) if OS.has_environment("SONDEN") else 24:
			await process_frame
		root.size = Vector2i(int(arg[1]), int(arg[1]) * 9 / 16)
		for i in 3:
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/w_%s.png" % [arg[0], n])
		print("%s %d ms, Dreiecke %d Aufrufe %d" % [n, Time.get_ticks_msec() - t, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)])
	OS.kill(OS.get_process_id())
