extends SceneTree
## Prüfbilder des Straßennetzes: godot -s tools/strassenbild.gd -- <ordner> <name,name|alle> [breite]
## Freie Punkte: name:x:y:z:zielx:ziely:zielz:öffnung. Koordinaten wie im Generator (x Ost, y Nord, z oben).
const CAMS := {
	"kreisel_strand": [[-620, -60, 42], [-690, 0, 0], 60], "kreisel_berg": [[670, 3470, 42], [740, 3530, 0], 60], "autobahn": [[748.1, 579.4, 4.6], [748.1, 619.4, 4.7], 66], "schilderbruecke": [[748.1, 862, 3.0], [748.1, 902, 2.2], 66],
	"rampe": [[771, 1230, 1.5], [768, 1270, 1.3], 66], "ausfahrt5": [[590, 2930, 90], [720, 3120, 2], 60], "ausfahrt5_unten": [[698, 3118.2, 1.6], [740, 3119, 2.2], 66],
	"bruecke_unten": [[-150, -14, 1.7], [-185, 0, 5.0], 72], "bruecke_oben": [[-177, -60, 9.4], [-179, 40, 8.0], 66], "fluss_autobahn": [[830, 605.8, 30], [740, 695.8, 2], 60], 
	"steinbruecke": [[381, 744.2, 1.2], [365, 772, 0], 70], "steinbruecke_oben": [[410, 736, 6], [365, 766, 0], 60],
	"tunnel_innen": [[1392, 1348.8, -5.9], [1352, 1348.8, -7.2], 66], "tunnel_portal": [[759, 1345.2, -1.5], [799, 1345.2, -3.8], 66], "unterfuehrung": [[396.5, -52, 0.9], [401, 10, -1.6], 66], "unterfuehrung_tal": [[795, 581.8, 0.0], [755, 581.8, -1.6], 66],
	"berg": [[1602.7, 3075.1, 28.9], [1578.4, 3043.3, 27.6], 66], "wegweiser": [[1537.9, 1421.3, 1.5], [1546.1, 1361.9, 1.3], 66],
	"kreuzung": [[407.0, 243.0, 1.8], [390, 262, 2.8], 76], "stadt": [[402, 180, 1.6], [399, 250, 3.0], 68], "gehweg": [[406.6, 300, 1.8], [401, 340, 2.0], 70], "einbahn": [[380, 360.4, 1.7], [300, 359, 2.2], 66],
	"mil_luft": [[-60, 3560, 130], [-330, 3800, 0], 58], "mil_abzweig": [[-24, 3838, 1.8], [-160, 3798, 2.5], 66], "mil_zufahrt": [[-120, 3801.5, 1.7], [-260, 3800, 3.0], 58],
	"luft_stadt": [[250, 60, 95], [420, 280, 0], 64], "hof": [[320, 285, 14], [350, 330, 0], 70], "garten": [[470, 200, 22], [440, 240, 2], 66],
}


func _init() -> void:
	_go.call_deferred()


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var breite := int(a[2]) if a.size() > 2 else 960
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
	if OS.has_environment("BEL"): # feste Belichtung für vergleichbare Bilder
		cam.attributes = CameraAttributesPractical.new()
		(cam.attributes as CameraAttributesPractical).exposure_multiplier = float(OS.get_environment("BEL"))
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
		var belichtung: CameraAttributesPractical = cam.attributes
		belichtung.auto_exposure_speed = 0.4 # langsame Bilder (Softwaregrafik) lassen die Belichtung sonst aufschaukeln
		for i in (4 if OS.has_environment("BEL") else 30): await process_frame
		belichtung.auto_exposure_speed = 0.001
		for w: Dictionary in s.verkehr.wagen: # kein Auto mitten in der Kamera
			w.node.visible = w.node.global_position.distance_to(p) > 7.0
		root.size = Vector2i(breite, breite * 9 / 16)
		for i in 2: await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg("%s/s_%s.jpg" % [a[0], n], 0.93)
		print(n, " ", Time.get_ticks_msec() - t, " ms, Dreiecke ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " Aufrufe ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	OS.kill(OS.get_process_id())
