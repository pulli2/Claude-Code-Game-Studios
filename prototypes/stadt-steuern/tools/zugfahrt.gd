extends SceneTree
## Prüfbilder aus Sicht der Spielfigur: godot -s tools/zugfahrt.gd -- <ordner> <breite> <bild> …   (Bilder: siehe _BILDER)

var s: StadtBahnhof
var p: BahnSpieler


func _init() -> void:
	_go.call_deferred()


func _warte(n: int) -> void:
	for i in n:
		await process_frame


func _sitz(g: int, art: String, nr: int, wagen := "") -> void:
	var n := 0
	for q in s.zug_auf(g).punkte:
		if q.has("sitz") and q.art == art and (wagen == "" or q.w.art == wagen):
			if n == nr:
				p.setzen(q)
				return
			n += 1


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var w := int(a[1])
	root.size = Vector2i(w, w * 9 / 16)
	s = (load("res://src/bahnhof.tscn") as PackedScene).instantiate() as StadtBahnhof
	root.add_child(s)
	p = s.spieler
	p.eye.attributes.auto_exposure_speed = 25.0
	await _warte(3)
	p.hud.visible = "hud" in a
	for b in a.slice(2):
		if b == "hud":
			continue
		match b:
			"fuehrerstand": # Éclair, kurz vor dem Tunnel
				var z := s.zug_auf(2)
				_sitz(2, "fahrer", 0)
				z.tueren(false)
				z.s = z.richtung * 255.0
				z.v = z.richtung * 20.0
				z.fahrstufe = 0.4
				p.look = Vector2(0, -0.05)
			"dampf": # Führerstand der Dampflok
				_sitz(5, "fahrer", 0)
				p.look = Vector2(-0.25, -0.12)
			"aussen": # Außenkamera hinter der fahrenden Dampflok
				var z := s.zug_auf(5)
				_sitz(5, "fahrer", 0)
				z.s = z.richtung * 150.0
				z.v = z.richtung * 14.0
				z.fahrstufe = 0.8
				p.outside = true
				p._abstand = 17.0
				p._orbit = Vector2(2.3, 0.16)
				RenderingServer.render_loop_enabled = false
				await _warte(50)
				RenderingServer.render_loop_enabled = true
			"regio":
				_sitz(1, "gast", 22)
				p.look = Vector2(-0.5, -0.05)
			"bar":
				_sitz(2, "gast", 4, "eclair_bar")
				p.look = Vector2(0.4, -0.08)
			"speise":
				_sitz(5, "gast", 3, "speise")
				p.look = Vector2(0.3, -0.1)
			"tafel": # Bahnsteigschild von nah
				p.stellen(s.v(-20.0, 38.6, 0.05), false)
				p.rotation.y = -PI / 2.0
				p.eye.rotation.x = 0.2
		await _warte(5)
		root.get_viewport().get_texture().get_image().save_png("%s/z_%s.png" % [a[0], b])
		if p.mode != BahnSpieler.Mode.GEHEN:
			p.outside = false
			if p.zug:
				p.zug.v = 0.0
			p.aufstehen()
	quit()
