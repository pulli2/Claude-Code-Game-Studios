extends SceneTree
## Prüfbilder und Messwerte des Berglands: godot -s tools/terrain3d_probe.gd -- <ordner> [ansicht …]
## Ansicht = Name aus ANSICHTEN, sonst alle. Augenhöhe wird über dem Gelände gemessen.

const ANSICHTEN := { ## [Welt x, Augenhöhe, Welt z] nach [x, y, z absolut], Blickfeld
	"tal": [[2700, 1.7, -745], [3560, 330, -640], 72],
	"piste": [[3223, 1.7, -575], [2850, 70, -720], 72],
	"wald": [[3010, 1.7, -560], [3090, 128, -500], 72],
	"nah": [[2800, 1.7, -700], [2806, 60.6, -697], 60],
	"fels": [[3860, 1.7, -640], [4000, 720, -470], 72],
	"flug": [[2350, 260, -1500], [3900, 420, -400], 65],
	"weit": [[2175, 40, 900], [4200, 500, -900], 60],
}
var cam: Camera3D


func _init() -> void: _go.call_deferred()
func _go() -> void:
	var arg := OS.get_cmdline_user_args()
	var t0 := Time.get_ticks_msec()
	var t := Bergland.neu()
	cam = Camera3D.new()
	cam.far = 9000.0
	root.add_child(cam)
	cam.make_current()
	root.add_child(t)
	t.set_camera(cam)
	BerglandSzene.licht(root)
	print("Laden ms ", Time.get_ticks_msec() - t0, "  Gebiete ", t.data.get_region_count(), " à ", t.region_size, "  Version ", t.version)
	var wahl: Array = arg.slice(1) if arg.size() > 1 else ANSICHTEN.keys()
	for n: String in wahl:
		var a: Array = ANSICHTEN[n]
		var p := Vector3(a[0][0], 0, a[0][2])
		p.y = Bergland.hoehe(t, p.x, p.z) + a[0][1]
		cam.fov = a[2]
		cam.look_at_from_position(p, Vector3(a[1][0], a[1][1], a[1][2]))
		for i in 3: await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(arg[0] + "/%s.jpg" % n, 0.92)
		print(n, " Auge ", p.snapped(Vector3.ONE * 0.1), "  Zeichenaufrufe ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), "  Dreiecke ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), "  Grafikspeicher MB ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576)
	OS.kill(OS.get_process_id())

