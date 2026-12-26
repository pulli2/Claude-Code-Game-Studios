extends SceneTree
## Prüfbilder des Flughafens: godot -s tools/flughafenbild.gd -- <ordner> <name,name|alle> [breite]; SPIEL=1 mit der Belichtungsautomatik der Spielfigur.
## Freie Punkte: name:x:y:z:zielx:ziely:zielz:öffnung[:belichtung] (Hauskoordinaten).
const CAMS := {
	"vorplatz": [[-24, -21, 1.6], [6, 2, 7.0], 74, 0.8], "eingang": [[0, -10, 1.7], [0, 10, 4.5], 78, 1.0], "halle": [[-9, 1.5, 1.7], [18, 20, 4.0], 80, 1.2], "halle_oben": [[-50, 2, 7.0], [10, 17, 4.0], 76, 1.2],
	"checkin": [[-14, 11.2, 1.65], [-20, 17, 1.3], 66, 1.2], "automaten": [[6.9, 4.2, 1.65], [6.9, 7.2, 1.2], 62, 1.2], "auskunft": [[33.5, 6.2, 1.65], [38, 9.5, 1.4], 66, 1.2], "cafe": [[-54, 9.5, 1.65], [-61, 17, 1.4], 72, 1.2], "presse": [[-42.5, 9.6, 1.65], [-47.5, 16, 1.0], 74, 1.2],
	"kontrolle": [[0.4, 20.4, 1.65], [0.4, 28, 1.1], 82, 1.2], "dutyfree": [[1.0, 31.0, 1.65], [-6, 39, 1.0], 80, 1.2], "waren": [[-4.4, 32.1, 1.5], [-4.7, 33.2, 0.9], 66, 1.2], "rolltreppe": [[13.6, 26.2, 1.65], [16.2, 37, 3.4], 76, 1.2],
	"gate1": [[45.0, 29, 6.7], [55, 46, 6.8], 80, 1.0], "oben": [[24.0, 41, 6.7], [-20, 33, 6.4], 80, 1.0], "bar": [[-31, 31.5, 6.65], [-37, 23, 6.4], 74, 1.2], "west": [[-24, 24, 1.65], [-52, 44, 1.6], 80, 1.2], "ausgabe": [[34, 22.4, 1.65], [45, 33, 0.8], 80, 1.2], "wc": [[56.0, 5.2, 1.65], [64, 7.4, 1.0], 84, 1.3],
	"bruecke": [[53.5, 47.0, 6.65], [49, 62, 6.2], 80, 1.1], "kabine": [[46.6, 68.4, 6.4], [43.4, 70.6, 5.8], 84, 1.1],
	"vorfeld": [[70, 50, 2.0], [28, 90, 4.0], 74, 0.8], "vorfeld2": [[-90, 58, 1.7], [-20, 78, 4.0], 72, 0.8], "luft": [[-190, 230, 95], [10, 60, 5], 62, 0.8], "luft2": [[150, -120, 60], [0, 60, 0], 64, 0.8], "hoch": [[-700, 900, 420], [400, 0, 0], 66, 0.8],
	"tower": [[70, 60, 1.7], [96, 24, 24], 72, 0.8], "kanzel": [[97.5, 20.6, 33.65], [92.5, 30, 32.9], 84, 0.9], "hangar": [[-135, 128, 1.8], [-135, 80, 5], 74, 0.8], "hangar_innen": [[-111, 101, 1.8], [-140, 72, 3.0], 80, 1.2], "wache": [[140, 104, 1.7], [120, 80, 2.4], 70, 0.8],
	"bahn": [[-560, 370, 3], [0, 370, 0], 60, 0.8], "bahn_luft": [[-900, 370, 60], [200, 370, 0], 45, 0.8], "parkplatz": [[-30, -64, 5], [10, -8, 5], 70, 0.8],
}

const STRAND := {
	"front": [[-30, -40, 1.6], [4, 0, 4.5], 72, 0.8], "eingang": [[2, -11, 1.7], [-3, 8, 4.6], 80, 1.0], "halle": [[17.5, 1.6, 1.7], [-14, 13, 3.2], 80, 1.2], "halle2": [[-18.5, 3.0, 1.7], [16, 11, 3.2], 80, 1.2],
	"checkin": [[-24.0, 4.8, 1.65], [-32, 12, 1.9], 74, 1.2], "surfladen": [[22.6, 3.6, 1.65], [24.6, 12, 1.6], 78, 1.2], "vermietung": [[10, 9.2, 1.65], [10, 16, 1.7], 72, 1.2], "kontrolle": [[-12, 10.6, 1.65], [-12, 19, 1.6], 76, 1.2],
	"hof": [[4.0, 12.0, 1.65], [-2, 21, 2.4], 82, 1.0], "hof2": [[3.0, 22.2, 1.65], [-3, 15, 2.6], 86, 1.0], "bar": [[-20.0, 22.6, 1.65], [-27, 14.6, 2.0], 76, 1.2], "lounge": [[-29.4, 25.8, 1.65], [-39, 32, 1.4], 78, 1.2], "gates": [[4.6, 26.2, 1.65], [-20, 33, 2.0], 78, 1.1], "gate1": [[-19.4, 26.2, 1.65], [-25, 34, 2.0], 76, 1.1],
	"andenken": [[4.4, 28.4, 1.65], [12.5, 28.6, 1.4], 78, 1.2], "ausgabe": [[18.6, 17.4, 1.65], [33, 27, 1.2], 80, 1.2], "ankunft": [[24, 31.6, 1.65], [22, 16, 2.0], 78, 1.2], "wc": [[34.6, 4.6, 1.65], [40, 9, 1.2], 84, 1.3],
	"vorfeld": [[14, 47, 1.8], [-34, 72, 4.0], 76, 0.8], "vorfeld2": [[46, 104, 2.0], [-6, 44, 5.0], 72, 0.8], "tower": [[34, -13, 1.7], [64, 18, 15], 74, 0.8], "tower2": [[86, 60, 1.7], [64, 18, 14], 74, 0.8], "kanzel": [[65.5, 14.6, 25.65], [60.5, 24, 24.9], 84, 0.9], "wache": [[134, 100, 1.7], [116, 70, 2.4], 70, 0.8],
	"luft": [[-150, -190, 85], [10, 20, 2], 58, 0.8], "luft2": [[180, 260, 70], [0, 40, 0], 58, 0.8], "meer": [[-160, -120, 70], [60, 640, -10], 66, 0.8], "bahn": [[-930, 370, 4], [0, 370, 0], 56, 0.8], "strand": [[-20, 612, 2.2], [60, 660, 0.5], 72, 0.8], "bahnweg": [[96, -4.5, 1.7], [122, -36, 1.6], 74, 0.8], "parkplatz": [[40, -62, 4], [-10, -10, 4], 74, 0.8], "garten": [[0, -49, 2.0], [0, 0, 4.6], 78, 0.8],
}


func _init() -> void:
	_go.call_deferred()


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var w := int(a[2]) if a.size() > 2 else 960
	root.size = Vector2i(w, w * 9 / 16)
	var s := (load("res://src/%s.tscn" % (OS.get_environment("SZENE") if OS.get_environment("SZENE") else "flughafen")) as PackedScene).instantiate() as StadtFlughafen
	root.add_child(s)
	print("aufgebaut ", Time.get_ticks_msec(), " ms")
	var e: Environment = s.env.environment
	var game := OS.get_environment("SPIEL") != ""
	s.bordkarte = int(OS.get_environment("KARTE")) # 1 bis 4: Bordkarte auf den Automaten
	s.spieler.hud.visible = false
	s.spieler.set_physics_process(false)
	if OS.get_environment("OFFEN"):
		s.hangar_offen = true
		for t: FlugTeil in s.feld.gruppen.get("hangar", []): t.set_amount(1.0)
		for i in 3:
			for q: FlugTeil in s.feld.gruppen["wache%d" % i]:
				q.set_amount(1.0)
		for p in s.flotte: p.doors[0].set_amount(1.0)
	var cam := Camera3D.new()
	cam.near = 0.05
	cam.far = 12000.0
	root.add_child(cam)
	cam.make_current()
	if game:
		cam.attributes = s.spieler.eye.attributes
	root.size = Vector2i(256, 144) # Spiegelsonden rechnen über viele Bilder verteilt
	for i in int(OS.get_environment("SONDEN") if OS.get_environment("SONDEN") else "60"): await process_frame
	root.size = Vector2i(w, w * 9 / 16)
	for n: String in ((STRAND if s is StadtFlughafenStrand else CAMS).keys() if a[1] == "alle" else Array(a[1].split(","))):
		var c: Array
		if n.contains(":"):
			var f := n.split(":")
			c = [[float(f[1]), float(f[2]), float(f[3])], [float(f[4]), float(f[5]), float(f[6])], float(f[7]), float(f[8]) if f.size() > 8 else 1.0]
			n = f[0]
		else:
			c = (STRAND[n] if s is StadtFlughafenStrand and STRAND.has(n) else CAMS[n])
		var t := Time.get_ticks_msec()
		cam.fov = c[2]
		e.tonemap_exposure = c[3]
		cam.look_at_from_position(s.v(c[0][0], c[0][1], c[0][2]), s.v(c[1][0], c[1][1], c[1][2]))
		s.spieler.global_position = cam.global_position - Vector3.UP * 1.6
		if game: # Belichtung in kleinem Bild einpendeln lassen
			e.tonemap_exposure = 1.0
			root.size = Vector2i(384, 216)
			for i in 16: await process_frame
			root.size = Vector2i(w, w * 9 / 16)
		for i in 5: await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/fh_%s.png" % [a[0], n])
		print(n, " ", Time.get_ticks_msec() - t, " ms, Dreiecke ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " Aufrufe ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	OS.kill(OS.get_process_id())
