class_name BahnHud
extends CanvasLayer
## Anzeige am Bildrand: was E gerade bewirkt, Meldungen, Werte im Führerstand und die Tastenhilfe.

const HILFE_FAHRT := [["W / S", "mehr Kraft / bremsen"], ["Leertaste", "Schnellbremsung"], ["R", "Fahrtrichtung wechseln"], ["O", "Türen am Bahnsteig"], ["F", "Pfeife oder Horn"], ["L", "Zuglicht"], ["T", "Fahrplan fährt weiter"], ["C", "Kamera innen / außen"], ["E", "aufstehen"], ["H", "Hilfe aus"]]

var spieler: BahnSpieler
var prompt := Label.new()
var note := Label.new()
var draw_ := Control.new()
var black := ColorRect.new()
var help := false
var _left := 0.0
var _font: Font
var _schmal: Font


func _init(p: BahnSpieler) -> void:
	spieler = p
	_font = ThemeDB.fallback_font
	_schmal = load("res://assets/schrift/BebasNeue.ttf")
	for l: Label in [prompt, note]:
		l.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.grow_horizontal = Control.GROW_DIRECTION_BOTH
		l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.75))
		l.add_theme_constant_override("outline_size", 7)
		add_child(l)
	prompt.position.y -= 120
	prompt.add_theme_font_size_override("font_size", 24)
	note.position.y -= 190
	note.add_theme_font_size_override("font_size", 26)
	note.add_theme_color_override("font_color", Color(1.0, 0.86, 0.45))
	draw_.set_anchors_preset(Control.PRESET_FULL_RECT)
	draw_.mouse_filter = Control.MOUSE_FILTER_IGNORE
	draw_.draw.connect(_werte)
	add_child(draw_)
	black.set_anchors_preset(Control.PRESET_FULL_RECT)
	black.color = Color(0, 0, 0, 0)
	black.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(black)


func say(t: String, seconds := 5.0) -> void:
	note.text = t
	_left = seconds


## Kurz abblenden, in der Dunkelheit `what` ausführen, wieder aufblenden.
func blink(what: Callable) -> void:
	var w := create_tween()
	w.tween_property(black, "color:a", 1.0, 0.18)
	w.tween_callback(what)
	w.tween_interval(0.10)
	w.tween_property(black, "color:a", 0.0, 0.35)


func _process(dt: float) -> void:
	_left -= dt
	if _left <= 0.0:
		note.text = ""
	draw_.queue_redraw()


func _werte() -> void:
	var p := spieler
	var b := draw_.size
	if p.mode == BahnSpieler.Mode.GEHEN:
		draw_.draw_circle(b / 2.0, 2.2, Color(1, 1, 1, 0.65))
		return
	if p.mode != BahnSpieler.Mode.FAHREN:
		return
	var z := p.zug
	var rows := [["Zug", z.titel], ["Fahrstufe", ("%d %%" % roundi(z.fahrstufe * 100.0)) if z.fahrstufe >= 0.0 else "Bremse %d %%" % roundi(-z.fahrstufe * 100.0)],
		["Richtung", "Osten" if z.richtung > 0 else "Westen"], ["Türen", "offen" if z.tueren_offen else "zu"]]
	var h := p.ort.naechster_halt(z)
	if h < 2500.0:
		rows.append(["Bahnsteig", "%d m" % roundi(h)])
	if p.ort.gesperrt.has(z.gleis):
		rows.append(["Signal", "Halt"])
	if z.wagen[0].d.art == "dampf":
		rows.append(["Kessel", "%.1f bar" % z.druck])
		rows.append(["Feuer", "%d %%" % roundi(z.feuer * 100.0)])
	var y0 := b.y - 40 - rows.size() * 26
	draw_.draw_rect(Rect2(24, y0 - 78, 300, rows.size() * 26 + 92), Color(0.02, 0.03, 0.05, 0.55))
	draw_.draw_string(_schmal, Vector2(38, y0 - 20), "%d" % roundi(absf(z.v) * 3.6), HORIZONTAL_ALIGNMENT_LEFT, -1, 60, Color.WHITE)
	draw_.draw_string(_font, Vector2(126, y0 - 22), "km/h", HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Color(0.72, 0.78, 0.86))
	for i in rows.size():
		draw_.draw_string(_font, Vector2(38, y0 + 14 + i * 26), rows[i][0], HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color(0.72, 0.78, 0.86))
		draw_.draw_string(_font, Vector2(130, y0 + 14 + i * 26), rows[i][1], HORIZONTAL_ALIGNMENT_RIGHT, 180, 18, Color.WHITE)
	if help:
		var x := b.x - 420
		draw_.draw_rect(Rect2(x, 40, 396, HILFE_FAHRT.size() * 27 + 24), Color(0.02, 0.03, 0.05, 0.62))
		for i in HILFE_FAHRT.size():
			draw_.draw_string(_font, Vector2(x + 16, 70 + i * 27), HILFE_FAHRT[i][0], HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color(1.0, 0.80, 0.35))
			draw_.draw_string(_font, Vector2(x + 130, 70 + i * 27), HILFE_FAHRT[i][1], HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color.WHITE)
	else:
		draw_.draw_string(_font, Vector2(0, 52), "H: Tastenhilfe", HORIZONTAL_ALIGNMENT_RIGHT, b.x - 28, 18, Color(1, 1, 1, 0.8))
