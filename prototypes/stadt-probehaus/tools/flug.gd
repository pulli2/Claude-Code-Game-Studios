extends SceneTree
## Kamerafahrten als Einzelbilder: ORT=main|vorort|zentrum godot -s tools/flug.gd -- <ordner> <breite> <fps> [nur jedes n-te Bild]
## Fahrt: Start, Ende, Blick am Start, Blick am Ende (Hauskoordinaten), Sekunden, Belichtung, Öffnungswinkel
const FAHRTEN := {
	"main": [
		[[-34.0, -9.6, 1.7], [-6.0, -9.6, 1.9], [0.0, -8.0, 4.0], [30.0, -9.0, 5.0], 8.0, 0.80, 70],
		[[20.0, -7.0, 1.7], [20.0, -14.0, 9.0], [40.0, -19.0, 5.0], [-10.0, -19.0, 5.0], 6.0, 0.80, 70]],
	"vorort": [
		[[-30.0, -10.0, 1.6], [-8.0, -10.0, 1.8], [-8.0, 2.0, 2.5], [14.0, 3.0, 2.5], 7.0, 0.80, 70],
		[[26.0, 23.0, 5.5], [12.0, 22.0, 2.0], [12.0, 9.0, 2.0], [12.0, 6.0, 2.5], 6.0, 0.80, 70]],
	"zentrum": [
		[[2.0, -40.0, 1.8], [2.0, -14.0, 1.8], [0.0, 10.0, 30.0], [0.0, 10.0, 90.0], 6.0, 0.85, 78],
		[[-190.0, -170.0, 90.0], [-60.0, -220.0, 170.0], [10.0, -5.0, 70.0], [10.0, -5.0, 90.0], 7.0, 0.80, 60]]}

func _init() -> void: _go.call_deferred()

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var place := OS.get_environment("ORT")
	var fps := int(a[2])
	var every := int(a[3]) if a.size() > 3 else 1
	var full := Vector2i(int(a[1]), int(a[1]) * 9 / 16)
	root.size = full
	var s := (load("res://src/%s.tscn" % place) as PackedScene).instantiate()
	root.add_child(s)
	var e := (s.find_children("*", "WorldEnvironment", true, false)[0] as WorldEnvironment).environment
	e.sdfgi_enabled = false
	e.ssr_enabled = false
	e.ssil_enabled = false
	root.msaa_3d = Viewport.MSAA_2X
	var cam := Camera3D.new()
	cam.far = 4500.0
	s.add_child(cam)
	cam.make_current()
	var eye: Node3D = s.player
	eye.process_mode = Node.PROCESS_MODE_DISABLED
	RenderingServer.render_loop_enabled = false
	var n := 0
	for f: Array in FAHRTEN[place]:
		var count := int(f[4] * fps)
		cam.fov = f[6]
		e.tonemap_exposure = f[5]
		for i in count:
			n += 1
			if i % every and i > 0:
				continue
			var t := smoothstep(0.0, 1.0, i / float(count - 1))
			var p := _v(f[0]).lerp(_v(f[1]), t)
			cam.look_at_from_position(p, _v(f[2]).lerp(_v(f[3]), t))
			eye.global_position = p # Sichtweiten und Lampen richten sich nach der Figur
			await process_frame
			if i == 0:
				root.size = Vector2i(192, 108)
				for k in 8: RenderingServer.force_draw(false)
				root.size = full
				RenderingServer.force_draw(false)
			RenderingServer.force_draw(false, 1.0 / fps)
			root.get_texture().get_image().save_jpg("%s/%s_%05d.jpg" % [a[0], place, n], 0.92)
	print(place, " Bilder ", n)
	OS.kill(OS.get_process_id())

func _v(q: Array) -> Vector3:
	return Vector3(q[0], q[2], -q[1])
