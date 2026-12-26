extends SceneTree
## Hausschau: godot -s tools/skihausschau.gd -- <ordner> <haus> <name:x,y,z:x,y,z:blickfeld> …   (Koordinaten wie in Blender: x rechts, y ins Haus, z hoch)

func _init() -> void: _go.call_deferred()
func _go() -> void:
	var a := OS.get_cmdline_user_args()
	BerglandSzene.licht(root)
	var b := MeshInstance3D.new()
	var p := PlaneMesh.new()
	p.size = Vector2(90, 90)
	b.mesh = p
	var s: StandardMaterial3D = SkiStoff.stoff("schnee").duplicate()
	s.uv1_scale = Vector3.ONE * 34
	b.material_override = s
	root.add_child(b)
	root.add_child(SkiHaus.neu(a[1]))
	var cam := Camera3D.new()
	cam.near = 0.05
	root.add_child(cam)
	for q in a.slice(2):
		var t := q.split(":")
		var v := t[1].split_floats(",")
		var w := t[2].split_floats(",")
		cam.fov = float(t[3])
		cam.look_at_from_position(SkiHaus.punkt(v[0], v[1], v[2]), SkiHaus.punkt(w[0], w[1], w[2]))
		for k in 8: await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(a[0] + "/%s.jpg" % t[0], 0.92)
	OS.kill(OS.get_process_id())
