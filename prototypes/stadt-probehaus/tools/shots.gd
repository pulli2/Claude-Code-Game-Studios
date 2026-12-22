extends SceneTree
## Prüfbilder aus festen Kamerapunkten: godot -s tools/shots.gd -- <ordner> <name,name|alle> [breite]
const CAMS := {
	"strasse": [[-4.5, -12.2, 1.7], [7.0, 0.0, 5.6], 68, 0.82],
	"front": [[7.3, -15.0, 1.7], [7.3, 0, 7.4], 75, 0.82],
	"fassade": [[1.2, -4.6, 1.7], [5.0, 0, 6.2], 60, 0.82],
	"cafe_aussen": [[11.8, -4.2, 1.65], [5.6, 0.4, 1.7], 62, 0.7],
	"cafe_innen": [[1.0, 1.1, 1.65], [7.2, 6.6, 1.25], 70, 1.1],
	"theke": [[8.7, 3.8, 1.6], [5.6, 7.2, 1.25], 62, 1.2],
	"lager": [[8.6, 8.7, 1.65], [2.6, 11.2, 0.9], 70, 1.4],
	"eingang": [[13.0, 0.9, 1.65], [13.0, 9.0, 1.7], 70, 1.3],
	"treppe": [[12.1, 6.3, 5.85], [13.6, 10.5, 5.4], 74, 1.3],
	"flur": [[10.6, 6.7, 5.85], [2.0, 6.6, 5.4], 70, 1.4],
	"salon": [[6.7, 4.9, 5.8], [1.2, 1.7, 5.2], 72, 1.15],
	"salon2": [[0.8, 0.9, 5.8], [6.0, 5.0, 5.3], 74, 1.15],
	"kueche": [[10.9, 5.2, 5.8], [7.9, 1.4, 5.2], 70, 1.15],
	"schlafzimmer": [[11.85, 0.9, 5.8], [13.7, 4.6, 5.1], 78, 1.2],
	"bad": [[3.4, 7.95, 5.8], [1.4, 11.0, 4.9], 76, 1.3],
	"hof": [[8.6, 13.6, 1.75], [6.9, 22.0, 1.2], 74, 1.25],
	"hof_oben": [[2.2, 11.9, 6.3], [9.0, 20.5, 0.2], 74, 0.8],
	"hof_rueck": [[8.6, 25.4, 1.7], [6.4, 12.0, 3.1], 74, 1.2],
	"laube": [[6.9, 16.9, 1.65], [2.6, 13.2, 1.2], 66, 1.35],
	"pumpe": [[11.0, 14.3, 1.55], [13.4, 16.4, 0.75], 62, 1.3],
	"garten": [[7.4, 19.2, 1.7], [3.2, 24.6, 0.9], 72, 1.0],
	"feuer": [[9.9, 22.3, 1.6], [6.6, 24.6, 0.5], 62, 1.0],
	"schuppen": [[2.05, 23.2, 1.65], [2.1, 26.6, 1.1], 72, 1.0],
	"beete": [[9.9, 23.4, 1.65], [13.3, 25.2, 0.6], 66, 0.85],
	"muell": [[11.4, 15.0, 1.65], [12.7, 12.6, 0.8], 62, 0.85],
	"arbeitszimmer": [[4.5, 7.95, 5.8], [9.5, 11.0, 5.0], 74, 1.2],
}
func _init() -> void:
	_go.call_deferred()
func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var w := int(a[2]) if a.size() > 2 else 1280
	root.size = Vector2i(w, w * 9 / 16)
	var s := (load("res://src/main.tscn") as PackedScene).instantiate()
	root.add_child(s)
	print("aufgebaut ", Time.get_ticks_msec(), " ms")
	var off := OS.get_environment("OFF").split(",")
	var e: Environment = s.env.environment
	if "gi" in off: e.sdfgi_enabled = false
	s.sun.visible = not "sun" in off
	if "ssil" in off: e.ssil_enabled = false
	if "rauh" in off: (StadtMaterials.get_mat("glas") as StandardMaterial3D).roughness = 0.12
	if "aussen" in off:
		for p in s.find_children("*", "ReflectionProbe", true, false):
			if not p.interior: p.free()
	if "ssr" in off: e.ssr_enabled = false
	if "ss" in off: e.ssao_enabled = false; e.ssil_enabled = false
	if "probe" in off:
		for p in s.find_children("*", "ReflectionProbe", true, false): p.free()
	if OS.get_environment("ABEND"): s.evening()
	await process_frame
	print("1. Bild ", Time.get_ticks_msec(), " ms")
	s.player.process_mode = Node.PROCESS_MODE_DISABLED
	for m: Movable in s.movables:
		var n := String(m.target.name)
		if n.contains("innentuer") or n.contains("fluegeltuer") or n.contains("ladentuer") or n.contains("haustuer") or n.contains("hoftuer") or n.contains("gartentor") or n.contains("schuppentuer"):
			m.set_amount(1.0)
		if n.contains("tonnendeckel_tonne_schwarz") or n.contains("muelltuer") and m.target.position.x > 11.5 and m.target.position.x < 12.5:
			m.set_amount(0.9)
		if OS.get_environment("AN") and (n.contains("schwengel") or n == "Flammen"): # Wasser und Feuer an
			m.set_amount(1.0)
			m.used.emit(true)
	var names := CAMS.keys() if a[1] == "alle" else Array(a[1].split(","))
	var cam := Camera3D.new()
	cam.near = 0.03
	root.add_child(cam)
	cam.make_current()
	for n: String in names:
		var c: Array = CAMS[n]
		cam.fov = c[2]
		e.tonemap_exposure = c[3] * (float(OS.get_environment("EV")) if OS.get_environment("EV") else 1.0)
		cam.look_at_from_position(s.v(c[0][0], c[0][1], c[0][2]), s.v(c[1][0], c[1][1], c[1][2]))
		if n == "schlafzimmer":
			for m: Movable in s.movables:
				if String(m.target.name).contains("schranktuer") or String(m.target.name).contains("schranklade"):
					m.set_amount(0.8)
		var t := Time.get_ticks_msec()
		if OS.get_environment("FR"):
			for i in int(OS.get_environment("FR")): await process_frame
		else:
			# SDFGI kann nach einem Kamerasprung ungültige Zellen behalten (weiße und schwarze Flächen): neu aufbauen
			var gi := e.sdfgi_enabled
			e.sdfgi_enabled = false
			for i in 2: await process_frame
			e.sdfgi_enabled = gi
			# klein einschwingen lassen (GI, Sonden), dann in voller Größe
			root.size = Vector2i(384, 216)
			for i in 24: await process_frame
			# Verlaufspuffer von SSR/SSIL sind direkt nach dem Größenwechsel ungültig: ein Bild ohne, dann wieder an
			var was := [e.ssr_enabled, e.ssil_enabled]
			e.ssr_enabled = false
			e.ssil_enabled = false
			root.size = Vector2i(w, w * 9 / 16)
			for i in 2: await process_frame
			e.ssr_enabled = was[0]
			e.ssil_enabled = was[1]
			for i in 2: await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/%s%s%s.png" % [a[0], n, OS.get_environment("TAG"), "_abend" if OS.get_environment("ABEND") else ""])
		print(n, " ", Time.get_ticks_msec() - t, " ms, Dreiecke ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
	quit()
