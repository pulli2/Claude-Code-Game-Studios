extends Node
## Misst die Bildrate an festen Kamerapunkten, je einmal mit und ohne Pflanzen. tools/bildrate.tscn öffnen, F6, etwa drei Minuten warten.
## Das Ergebnis steht danach auf dem Bildschirm und in bildrate.txt im Projektordner.

const ORTE := {
	"main": {
		"Straße": [[-6.0, -3.0, 1.7], [18.0, -19.0, 6.2], 74],
		"Hof": [[8.6, 25.4, 1.7], [6.4, 12.0, 3.1], 74],
	},
	"vorort": {"Garten": [[-3.0, 20.4, 1.4], [-11.5, 9.0, 1.8], 74]},
	"schule": {"Spielplatz": [[25.6, -17.6, 1.8], [41.0, -26.5, 0.6], 72]},
	"zentrum": {"Hochhäuser": [[-3.0, -40.0, 1.7], [4.0, 10.0, 52.0], 88]},
}
## Einschwingen und Messen je Durchgang in Sekunden
const RUHE := 2.5
const DAUER := 5.0

var _text := Label.new()


func _ready() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var ebene := CanvasLayer.new()
	ebene.layer = 50
	add_child(ebene)
	_text.position = Vector2(40, 40)
	_text.add_theme_font_size_override("font_size", 26)
	_text.add_theme_constant_override("outline_size", 10)
	_text.add_theme_color_override("font_outline_color", Color.BLACK)
	ebene.add_child(_text)
	_messen()


func _messen() -> void:
	var g := get_viewport().get_visible_rect().size
	var zeilen := ["%s, %d x %d" % [RenderingServer.get_video_adapter_name(), get_window().size.x, get_window().size.y],
			"Ort: Bilder je Sekunde mit Pflanzen (langsamste 5 %) / ohne Pflanzen"]
	var ruhe := RUHE if g.x > 700.0 else 0.0
	for ort: String in ORTE:
		_text.text = "\n".join(zeilen) + "\n\nLädt %s, bitte warten" % ort
		for i in 3:
			await get_tree().process_frame
		var s := (load("res://src/%s.tscn" % ort) as PackedScene).instantiate()
		add_child(s)
		await get_tree().process_frame
		s.player.process_mode = Node.PROCESS_MODE_DISABLED
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		var gruen: Array[MeshInstance3D] = []
		for m: MeshInstance3D in s.find_children("LOD0", "MeshInstance3D", true, false):
			if m.get_parent().has_node("Schatten"):
				for k in m.get_parent().get_children():
					gruen.append(k)
		var cam := Camera3D.new()
		cam.near = 0.03
		add_child(cam)
		cam.make_current()
		for n: String in ORTE[ort]:
			var c: Array = ORTE[ort][n]
			cam.fov = c[2]
			cam.look_at_from_position(s.v(c[0][0], c[0][1], c[0][2]), s.v(c[1][0], c[1][1], c[1][2]))
			var werte := []
			for an: bool in [true, false]:
				for m in gruen:
					m.visible = an
				_text.text = "\n".join(zeilen) + "\n\nMisst %s %s" % [n, "mit Pflanzen" if an else "ohne Pflanzen"]
				await get_tree().create_timer(ruhe).timeout
				werte.append(await _lauf())
			for m in gruen:
				m.visible = true
			zeilen.append("%s: %d (%d) / %d" % [n, werte[0][0], werte[0][1], werte[1][0]])
			print(zeilen[-1], ", Pflanzenteile ", gruen.size())
		cam.queue_free()
		s.queue_free()
		for i in 3:
			await get_tree().process_frame
	var f := FileAccess.open("res://bildrate.txt", FileAccess.WRITE)
	f.store_string("\n".join(zeilen) + "\n")
	f.close()
	_text.text = "\n".join(zeilen) + "\n\nFertig. Bitte dieses Bild an Claude schicken."
	print("FERTIG")
	if DisplayServer.get_name() == "headless":
		get_tree().quit()


## Mittlere Bildrate und Bildrate der langsamsten fünf Prozent.
func _lauf() -> Array:
	var zeiten := PackedFloat64Array()
	var ende := Time.get_ticks_usec() + int(DAUER * 1e6)
	var vorher := Time.get_ticks_usec()
	while Time.get_ticks_usec() < ende:
		await get_tree().process_frame
		var jetzt := Time.get_ticks_usec()
		zeiten.append((jetzt - vorher) / 1e6)
		vorher = jetzt
	var summe := 0.0
	for t in zeiten:
		summe += t
	zeiten.sort()
	return [roundi(zeiten.size() / summe), roundi(1.0 / zeiten[int(zeiten.size() * 0.95)])]
