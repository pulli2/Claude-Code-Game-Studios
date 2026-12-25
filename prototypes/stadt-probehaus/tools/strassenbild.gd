extends SceneTree
## Prüfbilder des Straßennetzes: godot -s tools/strassenbild.gd -- <ordner> <name,name|alle> [breite]
## Freie Punkte: name:x:y:z:zielx:ziely:zielz:öffnung. Koordinaten wie im Generator (x Ost, y Nord, z oben).
const CAMS := {
	"autobahn": [[-640, -11.5, 2.2], [-500, -6, 1.8], 62], "autobahn_auto": [[-560, -4.0, 1.5], [-400, -7.0, 1.6], 66], "rand": [[-612, -17.5, 1.7], [-590, -9, 0.6], 66],
	"nase": [[-470, -16, 3.0], [-400, -20, 1.0], 62], "rampe": [[-345, -34, 0.0], [-255, -80, 1.0], 66, 4.0],
	"bruecke_unten": [[-150, -14, 1.7], [-185, 0, 5.0], 72], "bruecke_neben": [[-120, -44, 7.0], [-185, 4, 4.0], 62], "bruecke_oben": [[-177, -60, 9.4], [-179, 40, 8.0], 66], "landstrasse": [[-178, -260, 5.0], [-179, -120, 6.0], 62],
	"landstrasse_mensch": [[-175.4, 420, 0.0], [-181, 520, -0.4], 66, 1.68], "einmuendung": [[-150, -350, 4.0], [-184, -325, 0.5], 68],
	"unterfuehrung": [[396.5, -52, 0.9], [401, 10, -1.6], 66], "unterfuehrung_innen": [[404.8, -12, -0.9], [398, 20, -1.2], 76], "unterfuehrung_oben": [[408.5, -70, 9], [400, 0, -1], 62],
	"kreuzung": [[407.0, 243.0, 1.8], [390, 262, 2.8], 76], "stadt": [[402, 180, 1.6], [399, 250, 3.0], 68], "gehweg": [[406.6, 300, 1.8], [401, 340, 2.0], 70], "einbahn": [[380, 360.4, 1.7], [300, 359, 2.2], 66], "einbahn_ecke": [[221.5, 352, 1.8], [218.6, 330, 2.2], 74],
	"steinbruecke": [[676, 214, 1.0], [698, 250, -0.6], 70], "steinbruecke_oben": [[664, 246.0, 0.0], [720, 249, 0.2], 66, 1.68], "flussbruecke": [[676, -60, 0.0], [706, 0, -1.0], 70, 1.68],
	"luft_anschluss": [[-380, -230, 130], [-170, 0, 0], 60], "luft_stadt": [[250, 60, 95], [420, 280, 0], 64], "luft_fluss": [[860, -160, 90], [600, 120, 0], 64], "hof": [[320, 285, 14], [350, 330, 0], 70], "garten": [[470, 200, 22], [440, 240, 2], 66],
	"hoch": [[-900, -900, 480], [100, 0, 0], 60],
}


func _init() -> void:
	_go.call_deferred()


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var w := int(a[2]) if a.size() > 2 else 960
	root.size = Vector2i(160, 90)
	var s := (load("res://src/strassen.tscn") as PackedScene).instantiate() as StadtStrassen
	root.add_child(s)
	print("aufgebaut ", Time.get_ticks_msec(), " ms")
	s.player.set_physics_process(false)
	var cam := Camera3D.new()
	cam.near = 0.05
	cam.far = 6000.0
	root.add_child(cam)
	cam.make_current()
	cam.attributes = s.player.eye.attributes
	for i in 12: await process_frame
	for n: String in (CAMS.keys() if a[1] == "alle" else Array(a[1].split(","))):
		var c: Array
		if n.contains(":"):
			var f := n.split(":")
			c = [[float(f[1]), float(f[2]), float(f[3])], [float(f[4]), float(f[5]), float(f[6])], float(f[7])]
			if f.size() > 8:
				c.append(float(f[8]))
			n = f[0]
		else:
			c = CAMS[n]
		var t := Time.get_ticks_msec()
		cam.fov = c[2]
		var p := s.v(c[0][0], c[0][1], c[0][2])
		var ziel := s.v(c[1][0], c[1][1], c[1][2])
		s.player.global_position = p - Vector3.UP * 1.6
		if c.size() > 3: # Augenhöhe über dem Boden an dieser Stelle
			s._umkreis(p)
			await physics_frame
			await physics_frame
			var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 60, p - Vector3.UP * 60, 1)
			var hit := s.get_world_3d().direct_space_state.intersect_ray(q)
			if hit:
				p.y = hit.position.y + c[3]
				ziel.y += p.y
		cam.look_at_from_position(p, ziel)
		root.size = Vector2i(160, 90)
		for i in 8: await process_frame # Belichtung einpendeln
		root.size = Vector2i(w, w * 9 / 16)
		for i in 2: await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg("%s/s_%s.jpg" % [a[0], n], 0.93)
		print(n, " ", Time.get_ticks_msec() - t, " ms, Dreiecke ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " Aufrufe ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	OS.kill(OS.get_process_id())
