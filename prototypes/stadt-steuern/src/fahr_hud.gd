class_name FahrHud
extends CanvasLayer
## Anzeige am Bildrand für jedes Fahrzeug: was E gerade bewirkt, Meldungen, Werte, wer steuert, und die Tastenhilfe.

const GRAU := Color(0.72, 0.78, 0.86)
const GELB := Color(1.0, 0.80, 0.35)
const GRUND := Color(0.02, 0.03, 0.05, 0.46)

var spieler: FahrSpieler
var prompt := Label.new()
var note := Label.new()
var draw_ := Control.new()
var black := ColorRect.new()
var help := false:
	set(an):
		help = an
		_hilfe = HILFE_BLEIBT if an else 0.0
const HILFE_BLEIBT := 9.0 ## so lange steht die Tastenhilfe nach dem Einsteigen (s)
var _hilfe := 0.0
var _left := 0.0
var _war := -1
var _font: Font


func _init(p: FahrSpieler) -> void:
	spieler = p
	_font = ThemeDB.fallback_font
	for l: Label in [prompt, note]:
		l.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.grow_horizontal = Control.GROW_DIRECTION_BOTH
		l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.75))
		l.add_theme_constant_override("outline_size", 7)
		add_child(l)
	prompt.position.y -= 96
	prompt.add_theme_font_size_override("font_size", 20)
	note.position.y -= 124
	note.add_theme_font_size_override("font_size", 20)
	note.add_theme_color_override("font_color", Color(1.0, 0.86, 0.45))
	draw_.set_anchors_preset(Control.PRESET_FULL_RECT)
	draw_.mouse_filter = Control.MOUSE_FILTER_IGNORE
	draw_.draw.connect(_zeichnen)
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
	w.tween_property(black, "color:a", 1.0, 0.2)
	w.tween_callback(what)
	w.tween_interval(0.12)
	w.tween_property(black, "color:a", 0.0, 0.4)


func _process(dt: float) -> void:
	if help:
		_hilfe -= dt
		if _hilfe <= 0.0:
			help = false
	_left -= dt
	if _left <= 0.0:
		note.text = ""
	if spieler.mode != FahrSpieler.Mode.GEHEN or _war != spieler.mode: # zu Fuß bleibt nur der Punkt in der Mitte
		draw_.queue_redraw()
	_war = spieler.mode


func _text(x: float, y: float, t: String, c: Color, breit := -1.0, wo := HORIZONTAL_ALIGNMENT_LEFT, groesse := 15) -> void:
	draw_.draw_string(_font, Vector2(x, y), t, wo, breit, groesse, c)


func _zeichnen() -> void:
	var p := spieler
	var b := draw_.size
	if p.mode == FahrSpieler.Mode.GEHEN:
		draw_.draw_circle(b / 2.0, 2.2, Color(1, 1, 1, 0.65))
		return
	if p.fzg == null:
		return
	var rows: Array = p.fzg.werte()
	if not rows.is_empty():
		var y0 := b.y - 28 - rows.size() * 20
		draw_.draw_rect(Rect2(20, y0 - 10, 220, rows.size() * 20 + 16), GRUND)
		for i in rows.size():
			_text(30, y0 + 11 + i * 20, rows[i][0], GRAU)
			_text(30, y0 + 11 + i * 20, rows[i][1], rows[i][2] if rows[i].size() > 2 else Color.WHITE, 200, HORIZONTAL_ALIGNMENT_RIGHT)
	if p.fzg.has_method("warnung"):
		var w: String = p.fzg.warnung()
		if w != "":
			_text(0, b.y * 0.28, w, Color(1, 0.25, 0.15), b.x, HORIZONTAL_ALIGNMENT_CENTER, 30)
	# oben links: Fahrzeug und wer gerade steuert
	var selbst := p.steuert()
	draw_.draw_rect(Rect2(20, 20, 220, 48), GRUND)
	_text(30, 39, p.fzg.titel, Color.WHITE)
	_text(30, 59, "Du steuerst" if selbst else "Du fährst mit", GELB if selbst else Color(0.55, 0.85, 1.0))
	_text(30, 59, "T  " + ("mitfahren" if selbst else "steuern"), GRAU, 200, HORIZONTAL_ALIGNMENT_RIGHT, 13)
	var list: Array = (p.fzg.hilfe() if selbst else []) + [["T", "mitfahren" if selbst else "selbst steuern"], ["C", "Kamera innen / außen"]]
	if p.fzg.plaetze.size() > 1 and p.fzg.plaetze.size() <= FahrSpieler.PLATZTASTEN:
		list.append(["1 bis %d" % mini(9, p.fzg.plaetze.size()), "Platz wechseln"])
	list += [["E", "aussteigen"], ["H", "Hilfe aus"]]
	if not help:
		_text(0, 39, "H  Tastenhilfe", Color(1, 1, 1, 0.7), b.x - 24, HORIZONTAL_ALIGNMENT_RIGHT, 13)
		return
	var spalte := 0.0 # so breit wie nötig
	var rechts := 0.0
	for q: Array in list:
		spalte = maxf(spalte, _font.get_string_size(q[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x)
		rechts = maxf(rechts, _font.get_string_size(q[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x)
	var breit := spalte + rechts + 36.0
	var x := b.x - 20.0 - breit
	draw_.draw_rect(Rect2(x, 20, breit, list.size() * 21 + 14), GRUND)
	for i in list.size():
		_text(x + 10, 42 + i * 21, list[i][0], GELB)
		_text(x + 26 + spalte, 42 + i * 21, list[i][1], Color.WHITE)
