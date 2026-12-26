extends SceneTree
## Prüfbilder der Musterecke im Zentrum zu festen Uhrzeiten:
## godot -s tools/musterecke.gd -- <ordner> <kamera:uhrzeit,kamera:uhrzeit> [breite]      z. B. platz:16.5,platz:21
const CAMS := { # Ort, Ziel, Bildwinkel
	"platz": [[-5.6, -13.4, 1.7], [3.4, 14.0, 5.2], 74],
	"allee": [[-28.2, -13.4, 1.7], [6.0, -19.6, 3.6], 66],
	"allee_ost": [[28.4, -31.4, 1.7], [-12.0, -20.0, 4.2], 66],
	"zebra": [[-4.2, -31.6, 1.7], [-12.0, -14.0, 2.2], 70],
	"becken": [[4.8, 2.0, 1.7], [-1.0, 18.0, 1.7], 72],
	"cafe": [[-7.2, -10.6, 1.65], [-17.0, -2.4, 1.4], 64],
	"sued": [[-2.0, -30.6, 1.7], [10.0, -52.0, 9.0], 78],
	"weit": [[0.5, -62.0, 11.0], [0.5, 4.0, 16.0], 74],
	"schraeg": [[-34.0, -39.0, 9.0], [4.0, -6.0, 5.0], 66],
	"oben": [[-75.0, -95.0, 62.0], [4.0, -6.0, 4.0], 52],
	"boden": [[-2.0, -13.0, 1.1], [1.6, -10.4, 0.0], 70],
	"fahrbahn": [[-12.4, -20.6, 1.1], [8.0, -23.2, 0.5], 62],
	"leute": [[0.2, -10.6, 1.62], [3.2, -7.4, 1.25], 52],
	"plan": [[0.0, -22.0, 330.0], [0.0, -21.9, 0.0], 62],
	"luft": [[-190.0, -230.0, 120.0], [10.0, 0.0, 0.0], 56],
	"nordstrasse": [[-62.0, 41.0, 1.7], [-120.0, 38.0, 4.0], 70],
	"ecke_no": [[66.0, 36.0, 1.7], [120.0, 50.0, 5.0], 74],
	"ostgasse": [[64.5, 8.0, 1.7], [64.5, 90.0, 5.0], 70],
	"suedstrasse": [[-56.0, -84.0, 1.7], [40.0, -84.0, 5.0], 70],
	"suedwest": [[-64.5, -34.0, 1.7], [-66.0, -120.0, 5.0], 72],
	"allee_weit": [[62.0, -14.2, 1.7], [150.0, -24.0, 3.0], 66],
	"himmel": [[0.0, -36.0, 1.7], [-60.0, -10.0, 34.0], 78],
	"allee_meer": [[-96.0, -14.4, 1.7], [-200.0, -23.0, 3.0], 60],
	"promenade": [[-194.2, 24.0, 1.7], [-197.0, -40.0, 4.2], 66],
	"promenade_nord": [[-197.0, -31.0, 1.7], [-190.0, 40.0, 5.0], 66],
	"uferstrasse": [[-174.2, 42.0, 1.7], [-184.0, -30.0, 3.4], 66],
	"strand": [[-226.0, -8.0, 1.5], [-251.0, -62.0, 1.0], 66],
	"strand_stadt": [[-240.0, -46.0, 0.9], [-178.0, 14.0, 7.0], 68],
	"strandleben": [[-233.5, -31.0, 1.65], [-236.0, 14.0, 1.9], 62],
	"bar": [[-236.0, -31.0, 1.5], [-221.0, -40.5, 1.6], 56],
	"bar_nah": [[-227.5, -37.0, 1.6], [-219.0, -41.0, 1.3], 62],
	"ball": [[-233.0, -5.5, 1.5], [-242.5, 2.0, 1.4], 58],
	"wasser": [[-246.0, -12.0, 0.4], [-264.0, -20.0, -1.4], 56],
	"handtuecher": [[-232.0, -18.0, 1.6], [-242.0, -30.0, -0.8], 56],
	"liegen": [[-223.0, -12.0, 1.4], [-234.0, -26.0, 0.2], 60],
	"duene": [[-206.5, 14.0, 1.8], [-240.0, -14.0, 0.0], 66],
	"kueste": [[-330.0, -210.0, 62.0], [-168.0, 40.0, 0.0], 56],
	"rand": [[560.0, 560.0, 70.0], [900.0, 820.0, 0.0], 56], # Übergang vom Zentrum zu Gärten und Wiese
	"rand_strasse": [[745.0, 398.5, 1.7], [820.0, 402.0, 3.0], 66],
	"rand_haus": [[1025.0, 454.0, 1.7], [1105.0, 480.0, 4.0], 66],
	"rand_wiese": [[1330.0, 560.0, 1.8], [1700.0, 700.0, 4.0], 60],
	"rand_garten": [[905.0, 340.0, 9.0], [985.0, 379.0, 0.0], 62], # Gärten im Wohngürtel
	"landstrasse": [[1330.0, 398.0, 1.7], [1230.0, 402.0, 3.0], 66],
	"weit_oben": [[-700.0, -900.0, 420.0], [700.0, 200.0, 0.0], 60],
	"kueste_nord": [[-215.0, 300.0, 26.0], [-330.0, 900.0, 40.0], 60],
	"dach_west": [[-20.0, -30.0, 128.0], [-330.0, 120.0, 0.0], 62],
	"v_ecke": [[66.6, 33.0, 1.7], [104.0, 41.0, 2.6], 74], # Innenstadt außerhalb der Plaza, src/viertel.gd
	"v_gehweg": [[84.0, 32.7, 1.65], [140.0, 34.6, 1.6], 66],
	"v_kreuzung": [[139.6, 32.4, 1.7], [152.0, 46.0, 2.6], 78],
	"v_markt": [[-50.0, -96.0, 1.7], [-26.0, -116.0, 1.6], 74],
	"v_markt_oben": [[-66.0, -80.0, 14.0], [-28.0, -116.0, 0.0], 66],
	"v_marktstand": [[-27.0, -101.6, 1.65], [-18.6, -104.6, 1.0], 62],
	"v_park": [[172.0, 14.0, 1.7], [189.0, 45.0, 1.5], 72],
	"v_park_oben": [[150.0, -30.0, 32.0], [186.0, 40.0, 0.0], 66],
	"v_teich": [[190.0, 12.0, 1.7], [170.0, 27.0, 0.0], 72],
	"v_vorplatz": [[76.0, 108.0, 1.7], [104.0, 130.0, 6.0], 76],
	"v_kleinpark": [[243.0, -36.5, 1.7], [266.0, -54.0, 1.3], 74],
	"v_ampel": [[139.0, -14.2, 1.7], [150.0, -34.0, 3.4], 70],
	"v_teich_nah": [[190.0, 34.0, 1.7], [172.0, 22.0, -0.4], 70],
	"v_plaza_nord": [[0.0, 41.0, 60.0], [0.0, 41.2, 0.0], 80],
	"v_plaza_sued": [[0.0, -82.0, 60.0], [0.0, -81.8, 0.0], 80],
	"v_plaza_rand": [[62.5, 20.0, 1.7], [60.5, 44.0, 1.0], 75],
	"v_bahnstrasse": [[372.6, -10.5, 1.7], [388.0, 28.0, 1.6], 78],
	"v_bahn_oben": [[385.0, -76.0, 30.0], [385.0, 0.0, 0.0], 66],
	"v_gasse": [[14.0, 42.0, 1.7], [44.0, 39.0, 1.6], 70],
	"v_oben": [[60.0, -60.0, 75.0], [150.0, 60.0, 0.0], 62],
	"v_allee": [[70.0, -14.8, 1.7], [140.0, -22.0, 2.4], 70],
	"dach_ost": [[10.0, -20.0, 128.0], [1500.0, 260.0, 60.0], 58],
}


func _init() -> void:
	_go.call_deferred()


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var w := int(a[2]) if a.size() > 2 else 1280
	root.size = Vector2i(w, w * 9 / 16)
	StadtPlatz.ohne = OS.get_environment("OHNE").split(",")
	StadtNah.je_bild = 2000
	if OS.get_environment("BEREICH"): # x,y,Halbmesser: nur diese Baufelder bauen, spart Zeit und Speicher
		var q := OS.get_environment("BEREICH").split_floats(",")
		StadtViertel.bereich = Vector3(q[0], q[1], q[2])
	var s := (load("res://src/zentrum.tscn") as PackedScene).instantiate() as StadtZentrum
	root.add_child(s)
	if OS.get_environment("NUR") == "strand": # Innenstadt weglassen, sonst reicht der Speicher der Prüfumgebung mit Badegästen nicht
		var weg := 0
		var liste: Array[Node] = s.get_children()
		for n: Node in s.get_children():
			if n.get_script() == null and n.get_child_count() > 0 and not n is VisualInstance3D and not n is CollisionObject3D:
				liste.append_array(n.get_children())
		for n: Node in liste:
			if n is MeshInstance3D and n.mesh:
				var b := (n as MeshInstance3D).global_transform * (n as MeshInstance3D).mesh.get_aabb()
				if b.position.x > -140.0 and b.size.y < 45.0:
					n.free()
					weg += 1
		print("ohne Innenstadt: ", weg, " Teile weniger, ", OS.get_static_memory_usage() / 1000000, " MB")
	print("aufgebaut ", Time.get_ticks_msec(), " ms")
	s.zeit.laeuft = false
	s.env.environment.sky.process_mode = Sky.PROCESS_MODE_QUALITY # Himmelslicht sofort vollständig, nicht über viele Bilder verteilt
	s.player.process_mode = Node.PROCESS_MODE_DISABLED
	var cam := Camera3D.new()
	cam.near = 0.05
	cam.far = 4500.0
	root.add_child(cam)
	cam.make_current()
	var e: Environment = s.env.environment
	var aus := OS.get_environment("OFF").split(",")
	if "gi" in aus: e.sdfgi_enabled = false
	for auftrag: String in a[1].split(","):
		var n := auftrag.get_slice(":", 0)
		var h := float(auftrag.get_slice(":", 1))
		var c: Array = CAMS[n]
		s.zeit.stelle(h)
		cam.fov = c[2]
		cam.look_at_from_position(s.v(c[0][0], c[0][1], c[0][2]), s.v(c[1][0], c[1][1], c[1][2]))
		e.tonemap_exposure = s.zeit.belichtung * (float(OS.get_environment("EV")) if OS.get_environment("EV") else 1.0)
		for n2: Node in s.get_children():
			if n2 is StadtLeben:
				n2.verteile(cam, 100)
		var gi := e.sdfgi_enabled
		e.sdfgi_enabled = false
		await process_frame
		e.sdfgi_enabled = gi
		root.size = Vector2i(384, 216) # klein einschwingen lassen (Himmel, GI), dann in voller Größe
		var t0 := Time.get_ticks_msec()
		for i in int(OS.get_environment("N")) if OS.get_environment("N") else 24:
			await process_frame
			if i < 4: print("Bild ", i, " ", Time.get_ticks_msec() - t0, " ms")
		var war := [e.ssr_enabled, e.ssil_enabled]
		e.ssr_enabled = false
		e.ssil_enabled = false
		root.size = Vector2i(w, w * 9 / 16)
		await process_frame
		e.ssr_enabled = war[0]
		e.ssil_enabled = war[1]
		for i in 2: await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/%s_%s%s.png" % [a[0], n, s.zeit.uhr().replace(":", ""), OS.get_environment("TAG")])
		print("%s %s  %d Dreiecke, %d Aufrufe, %d ms" % [n, s.zeit.uhr(), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Time.get_ticks_msec()])
	quit()
