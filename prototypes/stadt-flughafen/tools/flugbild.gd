extends SceneTree
## Prüfbilder einzelner Flugzeuge auf leerem Beton: godot -s tools/flugbild.gd -- <ordner> <flugzeug> <bild,bild|alle> [breite]
## Kamerapunkte in Flugzeugkoordinaten: x rechts, y vorn, z oben; L = halbe Länge als Einheit bei außen_*.
const OUT := {
	"vorn": [[-0.62, 1.55, 0.10], [0.0, 0.25, 0.10], 42], "seite": [[-2.5, 0.0, 0.14], [0.0, -0.02, 0.16], 46], "hinten": [[0.95, -1.75, 0.28], [0.0, -0.1, 0.14], 46],
	"oben": [[-1.1, 1.3, 1.25], [0.0, -0.05, 0.0], 50], "unten": [[-0.45, 0.55, 0.035], [0.02, -0.25, 0.10], 78], "bug": [[-0.27, 1.22, 0.12], [0.0, 0.85, 0.145], 44],
}


func _init() -> void:
	_go.call_deferred()


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var w := int(a[3]) if a.size() > 3 else 1280
	root.size = Vector2i(w, w * 9 / 16)
	var s := (load("res://src/street.gd") as GDScript).new() as Node3D
	var world := Node3D.new()
	root.add_child(world)
	s._light() # Himmel und Sonne der Stadt
	world.add_child(_take(s, s.env))
	world.add_child(_take(s, s.sun))
	var e: Environment = s.env.environment
	e.sdfgi_enabled = OS.get_environment("GI") != ""
	e.fog_enabled = false
	s.sun.directional_shadow_max_distance = 160.0
	var ground := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(600, 600)
	ground.mesh = pm
	var gm := (StadtMaterials.get_mat("boden_beton") as StandardMaterial3D).duplicate() as StandardMaterial3D
	gm.uv1_scale = Vector3(200, 200, 1)
	ground.material_override = gm
	world.add_child(ground)
	var plane := Flugzeug.new()
	plane.setup(a[1])
	world.add_child(plane)
	if OS.get_environment("OFFEN"):
		plane.set_doors(1.0)
	var cam := Camera3D.new()
	cam.near = 0.03
	world.add_child(cam)
	cam.make_current()
	var half: float = plane.d.L / 2.0
	var all := OUT.keys() + plane.views().keys()
	for n: String in (all if a[2] == "alle" else Array(a[2].split(","))):
		var c: Array
		var k := 1.0
		if n.contains(":"): # freier Punkt: name:x:y:z:zielx:ziely:zielz:öffnung[:belichtung]
			var f := n.split(":")
			c = [[float(f[1]), float(f[2]), float(f[3])], [float(f[4]), float(f[5]), float(f[6])], float(f[7])]
			e.tonemap_exposure = float(f[8]) if f.size() > 8 else 0.8
			n = f[0]
		elif OUT.has(n):
			c = OUT[n]
			k = half
			e.tonemap_exposure = 0.8
		else:
			c = plane.views()[n]
			e.tonemap_exposure = 1.3
		cam.fov = c[2]
		cam.look_at_from_position(Vector3(c[0][0], c[0][2], -c[0][1]) * k, Vector3(c[1][0], c[1][2], -c[1][1]) * k)
		for i in 4: await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/%s_%s.png" % [a[0], a[1], n])
		print(n, " Dreiecke ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
	OS.kill(OS.get_process_id())


func _take(p: Node, n: Node) -> Node:
	p.remove_child(n)
	return n
