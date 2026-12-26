extends SceneTree
## Figurenschau: godot -s tools/gastschau.gd -- <bild.jpg> <art:clip:stelle:grad,…> <x,y,z Kamera> <x,y,z Ziel> [Blickfeld] [Abstand]

func _init() -> void: _go.call_deferred()
func _go() -> void:
	var a := OS.get_cmdline_user_args()
	BerglandSzene.licht(root)
	var b := MeshInstance3D.new()
	var p := PlaneMesh.new()
	p.size = Vector2(60, 60)
	b.mesh = p
	var s: StandardMaterial3D = SkiStoff.stoff("schnee").duplicate()
	s.uv1_scale = Vector3.ONE * 30
	b.material_override = s
	root.add_child(b)
	var l := SkiLeute.new(null)
	root.add_child(l)
	var x := 0.0
	for t: String in a[1].split(","):
		var q := t.split(":")
		var n := l.person(q[0], q[1], Color.WHITE, float(q[2]))
		(n.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer).pause()
		n.position = Vector3(x, 1.0 if q[1] == "sessel" else 0.0, 0)
		n.rotation.y = deg_to_rad(float(q[3]))
		x += float(a[5]) if a.size() > 5 else 1.4
	var v := func(t: String) -> Vector3:
		var q := t.split_floats(",")
		return Vector3(q[0], q[1], q[2])
	var cam := Camera3D.new()
	root.add_child(cam)
	cam.fov = float(a[4]) if a.size() > 4 else 45.0
	cam.look_at_from_position(v.call(a[2]), v.call(a[3]))
	for k in 3: await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(a[0], 0.92)
	OS.kill(OS.get_process_id())
