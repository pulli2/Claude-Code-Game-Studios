extends SceneTree
## Modellschau: godot -s tools/skischau.gd -- <bild.jpg> <glb-Name> <Teil,Teil…|alle> <x,y,z Kamera> <x,y,z Ziel> [Blickfeld] [Abstand der Teile]

func _init() -> void: _go.call_deferred()
func _go() -> void:
	var a := OS.get_cmdline_user_args()
	BerglandSzene.licht(root)
	var b := MeshInstance3D.new()
	var p := PlaneMesh.new()
	p.size = Vector2(80, 80)
	b.mesh = p
	var s: StandardMaterial3D = SkiStoff.stoff("schnee").duplicate()
	s.uv1_scale = Vector3.ONE * 30
	b.material_override = s
	root.add_child(b)
	var i := 0.0
	var alle := (load("res://assets/ski/%s.glb" % a[1]) as PackedScene).instantiate()
	for m: MeshInstance3D in alle.find_children("*", "MeshInstance3D", true, false):
		if a[2] != "alle" and not String(m.name) in a[2].split(","):
			continue
		var c := m.duplicate() as MeshInstance3D
		root.add_child(c)
		c.transform = m.transform
		c.position.x += i
		i += float(a[6]) if a.size() > 6 else 0.0
		SkiStoff.ankleiden(c)
	var v := func(t: String) -> Vector3:
		var q := t.split_floats(",")
		return Vector3(q[0], q[1], q[2])
	var cam := Camera3D.new()
	root.add_child(cam)
	cam.fov = float(a[5]) if a.size() > 5 else 50.0
	cam.look_at_from_position(v.call(a[3]), v.call(a[4]))
	for k in 3: await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(a[0], 0.92)
	OS.kill(OS.get_process_id())
