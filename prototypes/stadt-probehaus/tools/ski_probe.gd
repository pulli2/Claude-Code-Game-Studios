extends SceneTree
## Prüfbilder des Skigebiets: godot -s tools/ski_probe.gd -- <ordner> [ansicht …]; Werte lokal: Auge x, Höhe über Schnee, z; Ziel ebenso; Blickfeld

const ANSICHTEN := {
	"dorf": [[14, 2.2, 52], [-2, 5, -20], 70], "dorf2": [[-46, 1.7, 38], [10, 2, -10], 70], "station": [[15, 1.7, -8], [2, 3.5, -26], 65], "kasse": [[16, 1.7, 12], [27, 1.6, 2], 65],
	"stand": [[22, 1.7, 41], [31, 1.2, 25], 65], "verleih": [[-18, 1.7, 14], [-42, 2.4, 4], 62], "piste": [[-40, 1.7, -150], [-20, 30, -420], 65], "pisteoben": [[112, 1.7, -752], [60, -80, -420], 65],
	"gipfel": [[98, 1.7, -722], [70, 5, -755], 72], "terrasse": [[57, 2.3, -738], [70, 1.0, -750], 72], "bergstation": [[112, 1.7, -765], [96, 3, -740], 65], "kreuz": [[128, 1.7, -792], [146, 3, -812], 60],
	"lift": [[20, 14, -180], [60, 60, -500], 60], "flug": [[-160, 90, 160], [60, 120, -500], 62], "raupe": [[0, 0, 0], [0, 0, 0], 55], "huette": [[66, 2.1, -754.5], [62, 1.3, -762], 78], "schlange": [[17.5, 1.7, -26.5], [5, 1.2, -25.5], 62], "fahrt": [[0, 0, 0], [0, 0, 0], 50], "abfahrt": [[0, 0, 0], [0, 0, 0], 50], "sessel": [[9, 7, -60], [11.5, 9.5, -72], 50], "platz": [[6, 1.7, 44], [22, 1.0, 14], 66],
	"nah": [[-5, 1.7, -28], [2.6, 1.6, -33], 60]}
var cam: Camera3D


func _init() -> void: _go.call_deferred()
func _go() -> void:
	var arg := OS.get_cmdline_user_args()
	var t := Bergland.neu()
	cam = Camera3D.new()
	cam.far = 9000.0
	root.add_child(cam)
	cam.make_current()
	root.add_child(t)
	t.set_camera(cam)
	BerglandSzene.licht(root)
	var t0 := Time.get_ticks_msec()
	var g := Skigebiet.neu(t)
	root.add_child(g)
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true)
	for i in 40: # Anlauf ohne Bild
		g.leute._process(0.05)
		g.lift._process(0.05)
		g._process(0.05)
	for k: Node in [g, g.leute, g.lift]: # Standbild: sonst läuft das Motiv zwischen Zielen und Auslösen weg
		k.set_process(false)
	print("Aufbau ms ", Time.get_ticks_msec() - t0)
	for i in 3: await process_frame
	for n: String in (arg.slice(1) if arg.size() > 1 else ANSICHTEN.keys()):
		var a: Array = ANSICHTEN[n]
		var p := Vector3(a[0][0], g.hoehe(a[0][0], a[0][2]) + a[0][1], a[0][2])
		var z := Vector3(a[1][0], g.hoehe(a[1][0], a[1][2]) + a[1][1], a[1][2])
		if n == "raupe":
			z = g.raupe.position + Vector3.UP * 1.3
			p = z + Vector3(-7, 1.2, 8)
		if n == "fahrt" or n == "abfahrt": # neben einem Sessel mit Fahrgästen, vor einem Fahrer auf der Piste
			for f in g.leute.fahrer:
				if f.zustand == ("lift" if n == "fahrt" else "piste") and (n == "fahrt" and g.lift.weg(f.nr) > 200.0 or n != "fahrt" and float(f.s) > 300.0 and float(f.s) < 700.0):
					var k := f.node as Node3D
					z = k.position + Vector3.UP * (0.3 if n == "fahrt" else 0.9)
					p = z + k.basis * (Vector3(2.6, 0.5, 3.4) if n == "fahrt" else Vector3(1.6, 0.2, 5.5))
					if n != "fahrt":
						p.y = maxf(p.y, g.hoehe(p.x, p.z) + 1.2)
		cam.fov = a[2]
		cam.look_at_from_position(g.to_global(p), g.to_global(z))
		for i in 4: await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(arg[0] + "/%s.jpg" % n, 0.92)
		print(n, "  Zeichenaufrufe ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), "  Dreiecke ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
	OS.kill(OS.get_process_id())
