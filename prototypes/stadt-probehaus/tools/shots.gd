extends SceneTree
## Prüfbilder aus festen Kamerapunkten: godot -s tools/shots.gd -- <ordner> <name,name|alle> [breite]
const CAMS := {
	"fa_haus": [[30.6, -13.6, 1.7], [36.4, 0.0, 6.9], 66, 0.82],
	"fa_nah": [[34.6, -3.6, 1.7], [33.0, 0.0, 5.4], 66, 0.82],
	"fa_zeile": [[21.0, -12.8, 1.7], [38.5, 0.0, 6.6], 56, 0.82],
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
	"og2_wohnen": [[6.9, 0.8, 9.25], [1.6, 3.9, 8.4], 76, 1.35],
	"og2_kueche": [[5.2, 3.9, 9.2], [10.8, 1.7, 8.5], 72, 1.4],
	"og2_kind": [[11.95, 0.6, 9.25], [13.3, 5.0, 8.3], 80, 1.5],
	"og2_eltern": [[6.5, 8.0, 9.2], [10.4, 10.9, 8.2], 80, 1.4],
	"og2_bad": [[3.4, 7.95, 9.2], [1.0, 11.0, 8.3], 78, 1.5],
	"og3_atelier": [[6.1, 6.3, 12.7], [1.6, 1.4, 11.9], 76, 1.1],
	"og3_atelier2": [[0.8, 0.9, 12.7], [6.0, 5.8, 11.9], 78, 1.1],
	"og3_kueche": [[10.9, 4.6, 12.6], [8.0, 1.2, 11.9], 76, 1.15],
	"og3_musik": [[13.9, 5.5, 12.6], [12.2, 0.8, 11.8], 80, 1.25],
	"og3_schlafen": [[7.3, 8.0, 12.6], [4.6, 10.4, 11.7], 78, 1.2],
	"og3_dunkelkammer": [[8.0, 7.95, 12.6], [11.0, 10.8, 12.1], 80, 1.6],
	"og3_bad": [[3.4, 7.95, 12.6], [0.9, 11.2, 11.9], 78, 1.3],
	"brand": [[46.0, -9.0, 8.0], [36.0, 4.0, 12.0], 60, 0.82],
	"ecke_west": [[-20.0, -14.5, 1.7], [-34.0, 2.0, 8.0], 74, 0.82],
	"fa_buch": [[-16.0, -3.4, 1.7], [-18.5, 0.0, 5.6], 66, 0.82],
	"hof_fassade": [[8.6, 21.0, 1.7], [16.5, 12.0, 6.0], 66, 1.1],
	"hof_block": [[7.0, 14.6, 6.0], [10.0, 48.0, 7.0], 62, 0.85],
	"zeile_west": [[13.0, -12.6, 1.7], [-14.0, -1.0, 6.2], 72, 0.8],
	"zeile_ost": [[7.0, -13.2, 1.7], [30.0, -1.5, 6.0], 72, 0.8],
	"zeile_sued": [[-6.0, -3.0, 1.7], [18.0, -19.0, 6.2], 74, 0.85],
	"zeile_sued2": [[16.0, -3.0, 1.7], [-12.0, -19.0, 6.6], 74, 0.85],
	"oben": [[44.0, -10.0, 13.0], [-10.0, -9.0, 5.0], 66, 0.8],
	"arbeitszimmer": [[4.5, 7.95, 5.8], [9.5, 11.0, 5.0], 74, 1.2],
}
## Kamerapunkte in Wohnviertel (v_) und Zentrum (z_).
const ORTE := {
	"s_luecke": [[-8.0, -11.5, 1.6], [-1.0, 6.0, 0.6], 74, 0.8],
	"s_front": [[-4, -14.6, 1.5], [17, 2, 5.0], 74, 0.8],
	"s_halle_aussen": [[49.5, -14, 1.5], [34, 6, 4.0], 70, 0.8],
	"s_hof": [[1.5, 36.5, 2.6], [24, 18, 1.6], 76, 0.8],
	"s_hof2": [[44, 36, 1.8], [15, 15, 3.0], 74, 0.8],
	"s_klasse": [[0.9, 8.6, 1.65], [8.5, 3.0, 1.1], 78, 1.2],
	"s_klasse2": [[31.2, 0.8, 1.65], [23.5, 7.5, 1.2], 80, 1.25],
	"s_flur": [[31.0, 10.9, 1.65], [10, 11.2, 1.5], 72, 1.25],
	"s_eingang": [[13.2, 0.8, 1.65], [12.8, 9.5, 1.7], 84, 1.25],
	"s_wc": [[5.4, 12.2, 1.65], [1.5, 9.9, 1.0], 84, 1.25],
	"s_lehrer": [[20.6, 9.0, 1.65], [17.9, 2.0, 0.95], 78, 1.35],
	"s_bib": [[8.6, 0.8, 5.65], [2.9, 8.2, 5.0], 78, 1.25],
	"s_natur": [[20.6, 0.9, 5.65], [17.8, 7.5, 5.0], 80, 1.25],
	"s_turn": [[33.0, 5.6, 1.7], [42.5, 21.0, 2.4], 80, 1.1],
	"s_turn2": [[45.6, 23.6, 1.7], [35.0, 8.0, 2.2], 80, 1.1],
	"s_obenflur": [[14.6, 2.0, 5.65], [11.0, 9.0, 4.6], 84, 1.25],
	"k_front": [[16.6, -12.0, 1.6], [7.0, -20.6, 1.7], 74, 1.05],
	"k_garten": [[-3, -45.5, 1.6], [10, -30, 1.0], 74, 0.8],
	"k_sonne": [[10.3, -21.7, 1.55], [16.0, -26.4, 0.95], 76, 1.1],
	"k_sonne2": [[18.1, -21.9, 1.45], [11.6, -25.2, 0.75], 74, 1.1],
	"k_bahn": [[13.5, -23.6, 1.15], [14.1, -22.2, 0.45], 62, 1.25],
	"k_leseecke": [[12.6, -24.6, 1.3], [10.2, -22.2, 0.6], 66, 1.25],
	"k_bau": [[14.6, -23.2, 1.1], [11.4, -25.0, 0.1], 66, 1.25],
	"k_fische": [[-4.2, -31.2, 1.55], [2.2, -25.4, 0.85], 76, 1.1],
	"k_aquarium": [[-0.4, -27.0, 1.35], [-2.0, -25.0, 0.95], 60, 1.1],
	"k_halle": [[6.9, -21.9, 1.55], [7.2, -30.6, 0.95], 76, 1.2],
	"k_bad": [[-4.2, -21.75, 1.55], [-1.2, -24.6, 0.75], 84, 1.15],
	"k_kueche": [[3.8, -24.4, 1.6], [0.1, -21.9, 0.8], 84, 1.25],
	"k_ruhe": [[11.2, -28.6, 1.55], [17.6, -30.8, 0.7], 76, 1.15],
	"p_uebersicht": [[25.6, -17.6, 1.8], [41.0, -26.5, 0.6], 72, 0.8],
	"p_turm": [[44.6, -27.4, 1.6], [39.6, -21.6, 1.9], 80, 0.85],
	"p_schaukel": [[23.6, -26.9, 1.7], [29.5, -19.5, 1.0], 74, 0.8],
	"p_karussell": [[32.4, -33.95, 1.3], [27.4, -29.35, 0.3], 74, 0.8],
	"p_netz": [[33.2, -36.2, 1.6], [38.6, -32.8, 1.5], 80, 0.85],
	"v_nah_klinker": [[-8.4, -5.0, 1.6], [-13.4, 0.0, 2.2], 62, 0.85],
	"v_nah_flach": [[13.0, -5.6, 1.6], [9.6, 0.0, 2.4], 66, 0.85],
	"v_dach": [[-20.0, -9.0, 5.6], [-10.0, 3.0, 5.0], 58, 0.8],
	"v_hinten": [[-17.0, 17.0, 1.7], [-9.0, 9.0, 2.6], 70, 0.85],
	"v_strasse": [[-24.0, -8.4, 1.5], [6.0, -1.0, 2.2], 70, 0.8],
	"v_klinker": [[-14.6, -7.2, 1.5], [-9.6, 2.0, 2.6], 74, 0.8],
	"v_flach": [[17.5, -8.6, 1.5], [11.0, 2.0, 2.4], 74, 0.8],
	"v_kgarten": [[-3.0, 20.4, 1.4], [-11.5, 9.0, 1.8], 74, 0.8],
	"v_pool": [[20.6, 21.4, 1.5], [10.5, 9.0, 1.4], 74, 0.8],
	"v_kwohnen": [[-15.2, 0.8, 1.6], [-12.6, 6.5, 0.9], 82, 1.3],
	"v_kkueche": [[-10.4, 6.5, 1.6], [-6.6, 8.2, 0.9], 82, 1.3],
	"v_kkind": [[-8.5, 0.9, 4.45], [-6.9, 5.0, 3.5], 82, 1.4],
	"v_keltern": [[-11.5, 0.9, 4.45], [-14.6, 5.4, 3.5], 82, 1.4],
	"v_fwohnen": [[19.2, 9.2, 1.6], [9.0, 7.2, 0.9], 78, 1.1],
	"v_fsitz": [[13.2, 9.2, 1.6], [7.6, 7.2, 0.9], 78, 1.1],
	"v_fschlafen": [[13.8, 0.9, 4.75], [15.6, 6.0, 3.8], 82, 1.2],
	"v_garage": [[9.5, -1.4, 1.5], [7.6, 5.0, 1.0], 80, 1.3],
	"z_nah_kontor": [[-21.0, -37.0, 14.6], [-27.0, -46.0, 15.4], 62, 0.85],
	"z_nah_deco": [[-24.5, -7.0, 18.5], [-31.0, 2.0, 19.4], 62, 0.8],
	"z_nah_glas": [[22.0, -7.5, 17.5], [31.0, 5.0, 18.5], 62, 0.8],
	"z_nah_wohn": [[22.0, -37.0, 14.0], [29.0, -46.0, 15.2], 62, 0.85],
	"z_fuss_kontor": [[-20.0, -36.5, 1.7], [-29.0, -46.0, 5.4], 70, 0.85],
	"z_fuss_wohn": [[20.0, -36.0, 1.7], [29.0, -46.0, 5.0], 70, 0.85],
	"z_platz": [[-3.0, -40.0, 1.7], [4.0, 10.0, 52.0], 88, 0.8],
	"z_platz2": [[2.0, -4.0, 1.7], [0.0, -60.0, 28.0], 84, 0.9],
	"z_allee": [[-95.0, -23.0, 1.7], [10.0, -21.0, 34.0], 72, 0.8],
	"z_hof": [[-120.0, 75.0, 45.0], [-20.0, 10.0, 6.0], 55, 0.8],
	"z_luft": [[-190.0, -170.0, 150.0], [10.0, -5.0, 70.0], 58, 0.8],
	"z_deco": [[-30.0, 3.4, 1.7], [-29.0, 18.0, 3.6], 84, 1.2],
	"z_deco_oben": [[-41.5, 7.6, 122.0], [-26.0, 7.4, 120.6], 78, 0.85],
	"z_glas": [[22.0, 8.0, 1.7], [31.0, 15.0, 3.4], 84, 1.0],
	"z_glas_oben": [[25.0, 13.6, 237.9], [34.0, -4.0, 235.0], 82, 0.95],
	"z_kontor": [[-26.0, -47.2, 1.7], [-26.0, -58.0, 3.2], 84, 1.3],
	"z_buero": [[-13.2, -54.6, 47.1], [-22.0, -48.0, 46.2], 82, 1.2],
	"z_wohn": [[28.0, -47.0, 1.7], [28.0, -54.0, 1.5], 84, 1.3],
	"z_wohnung": [[22.4, -46.8, 31.8], [30.0, -52.0, 31.0], 82, 1.25],
}
func _init() -> void:
	_go.call_deferred()
func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var w := int(a[2]) if a.size() > 2 else 1280
	root.size = Vector2i(w, w * 9 / 16)
	var s := (load("res://src/%s.tscn" % (OS.get_environment("ORT") if OS.get_environment("ORT") else "main")) as PackedScene).instantiate()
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
		var c := _cam(n, s)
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
		print("Texturen MB ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576, ", Puffer MB ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED) / 1048576)
	OS.kill(OS.get_process_id()) # quit() bleibt mit dem Software-Treiber manchmal hängen


## Kamera zu einem Namen: feste Punkte aus CAMS oder front_/laden_/laden2_/wohn_/wohn2_/bett_/flur_ + Hausname.
func _cam(n: String, s: Node3D) -> Array:
	if ORTE.has(n):
		return ORTE[n]
	if CAMS.has(n):
		return CAMS[n]
	for d: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://assets/haus/strasse.json")):
		if d.name != n.get_slice("_", 1):
			continue
		var r: Dictionary = d.raeume
		var q: Array = r.shop
		var z: float = d.F[1]
		var a: Array
		var b: Array
		var e := 1.25
		match n.get_slice("_", 0):
			"front":
				a = [d.W / 2.0 + 1.5, -14.5, 1.7]
				b = [d.W / 2.0, 0.0, d.top * 0.5]
				e = 0.8
			"laden":
				a = [q[0] + 0.6, q[1] + 0.95, 1.65]
				b = [q[2] - 0.6, q[3] - 0.8, 1.1]
			"laden2":
				a = [q[2] - 0.45, q[3] - 0.6, 1.65]
				b = [q[0] + 0.8, q[1] + 0.8, 1.1]
			"wohn":
				q = r.living
				a = [q[2] - 0.4, q[1] + 0.35, z + 1.6]
				b = [q[0] + 0.6, q[3] - 1.0, z + 0.9]
			"wohn2":
				q = r.living
				a = [q[0] + 0.4, q[3] - 0.4, z + 1.6]
				b = [q[2] - 0.6, q[1] + 0.6, z + 0.9]
			"bett":
				q = r.bed
				a = [q[0] + 0.35, q[1] + 0.35, z + 1.6]
				b = [q[2] - 0.6, q[3] - 0.8, z + 0.8]
			"flur":
				q = r.hall
				a = [(q[0] + q[2]) / 2.0, 0.8, 1.65]
				b = [(q[0] + q[2]) / 2.0, 9.0, 1.8]
		var c: float = cos(d.rot)
		for p: Array in [a, b]:
			p[0] = d.x + c * p[0]
			p[1] = d.y + c * p[1]
		return [a, b, 70 if e < 1 else 80, e]
	return []
