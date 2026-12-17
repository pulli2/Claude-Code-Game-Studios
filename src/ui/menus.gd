class_name Menus
extends CanvasLayer
## Startbildschirm (mit Schwierigkeitswahl), Pause, Tod und Levelabschluss.
## Texte aus dem Original (Einsatz Falke, Kampagne 1).

signal start_requested(difficulty_index: int)
signal resume_requested
signal restart_requested
signal checkpoint_requested
signal quit_requested
## Der Spieler hat den Blut-Schalter umgelegt.
signal blood_toggled(enabled: bool)
## Gegner an/aus (aus = Level ohne Gegner ansehen); das Level wird dafür neu aufgebaut.
signal enemies_toggled(enabled: bool)

## Aktueller Stand des Blut-Schalters (wird vom Spiel aus den Einstellungen gesetzt).
var blood_enabled: bool = true
var enemies_enabled: bool = true

var _panel: PanelContainer
var _box: VBoxContainer
var _difficulty: int = 1
var difficulty_names: PackedStringArray = ["Leicht", "Normal", "Schwer"]
var difficulty_texts: PackedStringArray = ["", "", ""]


func _ready() -> void:
	layer = 10
	process_mode = Node.PROCESS_MODE_ALWAYS
	var bg := ColorRect.new()
	bg.name = "Abdunkeln"
	bg.color = Color(0.02, 0.04, 0.06, 0.72)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	_panel = PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.09, 0.12, 0.16, 0.95)
	sb.border_color = Color(0.6, 0.75, 0.86, 0.3)
	sb.set_border_width_all(1)
	sb.set_corner_radius_all(16)
	sb.set_content_margin_all(28)
	_panel.add_theme_stylebox_override("panel", sb)
	_panel.custom_minimum_size = Vector2(560, 0)
	center.add_child(_panel)
	_box = VBoxContainer.new()
	_box.add_theme_constant_override("separation", 12)
	_panel.add_child(_box)


func _clear() -> void:
	for c in _box.get_children():
		c.queue_free()
	visible = true


func _title(text: String, size: int = 44) -> void:
	var l := Label.new()
	l.text = text
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", Color(0.85, 0.93, 1.0))
	_box.add_child(l)


func _text(text: String, size: int = 16, color: Color = Color(0.85, 0.89, 0.93)) -> void:
	var l := Label.new()
	l.text = text
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	_box.add_child(l)


func _button(text: String, cb: Callable, primary: bool = true) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(0, 48)
	b.add_theme_font_size_override("font_size", 20)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.35, 0.7, 0.3) if primary else Color(0.45, 0.52, 0.6)
	sb.set_corner_radius_all(10)
	b.add_theme_stylebox_override("normal", sb)
	var hb := sb.duplicate()
	hb.bg_color = sb.bg_color.lightened(0.15)
	b.add_theme_stylebox_override("hover", hb)
	b.add_theme_stylebox_override("pressed", hb)
	b.add_theme_color_override("font_color", Color(0.04, 0.1, 0.05) if primary else Color(0.06, 0.1, 0.16))
	b.add_theme_color_override("font_hover_color", Color(0.04, 0.1, 0.05) if primary else Color(0.06, 0.1, 0.16))
	b.pressed.connect(cb)
	_box.add_child(b)
	return b


func show_start(level_title: String, level_short: String) -> void:
	_clear()
	_title("EINSATZ FALKE", 52)
	_text("Kampagne 1 · " + level_title, 18, Color(0.6, 0.77, 0.94))
	_text(level_short)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 8)
	_box.add_child(row)
	var desc := Label.new()
	desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	desc.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	desc.add_theme_font_size_override("font_size", 14)
	desc.add_theme_color_override("font_color", Color(0.7, 0.78, 0.86))
	var group := ButtonGroup.new()
	for i in 3:
		var b := Button.new()
		b.text = difficulty_names[i]
		b.toggle_mode = true
		b.button_group = group
		b.button_pressed = i == _difficulty
		b.custom_minimum_size = Vector2(120, 38)
		b.pressed.connect(func() -> void:
			_difficulty = i
			desc.text = difficulty_texts[i])
		row.add_child(b)
	desc.text = difficulty_texts[_difficulty]
	_box.add_child(desc)
	_text("WASD laufen · Maus zielen · Linksklick schießen · Rechtsklick genau zielen\nShift sprinten · Leertaste springen · Strg/C ducken · Q/E lehnen · R nachladen · 1–4 Waffen · Esc Pause", 13, Color(0.75, 0.8, 0.86))
	_blood_switch()
	_button("Einsatz starten", func() -> void: start_requested.emit(_difficulty))


func show_pause() -> void:
	_clear()
	_title("PAUSE", 40)
	_button("Weiter", func() -> void: resume_requested.emit())
	_blood_switch()
	_button("Level neu starten", func() -> void: restart_requested.emit(), false)
	_button("Beenden", func() -> void: quit_requested.emit(), false)


func show_dead(has_checkpoint: bool) -> void:
	_clear()
	_title("GEFALLEN", 44)
	_text("Die Terrorzelle hat dich erwischt.")
	if has_checkpoint:
		_button("Ab Checkpoint weiter", func() -> void: checkpoint_requested.emit())
	_button("Level neu starten", func() -> void: restart_requested.emit(), not has_checkpoint)


func show_win(title: String, text: String, kills: int, total: int, time_s: float) -> void:
	_clear()
	_title(title.to_upper(), 40)
	_text(text)
	_text("Gegner ausgeschaltet: %d / %d    ·    Zeit: %02d:%02d" % [kills, total, int(time_s) / 60, int(time_s) % 60], 18, Color.WHITE)
	_text("Die nächsten Level („Das Haus“, „Die Dächer“) folgen im nächsten Schritt.", 14, Color(0.6, 0.77, 0.94))
	_button("Nochmal spielen", func() -> void: restart_requested.emit())
	_button("Beenden", func() -> void: quit_requested.emit(), false)


## Schalter „Blut: An/Aus“ und „Gegner: An/Aus“, mittig in einer eigenen Zeile.
func _blood_switch() -> void:
	var g := CheckButton.new()
	g.text = "Gegner (aus = Level ansehen)"
	g.button_pressed = enemies_enabled
	g.add_theme_font_size_override("font_size", 16)
	g.toggled.connect(func(on: bool) -> void:
		enemies_enabled = on
		enemies_toggled.emit(on))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 24)
	row.add_child(g)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	_box.add_child(row)
	var c := CheckButton.new()
	c.text = "Blut anzeigen"
	c.button_pressed = blood_enabled
	c.add_theme_font_size_override("font_size", 16)
	c.toggled.connect(func(on: bool) -> void:
		blood_enabled = on
		blood_toggled.emit(on))
	row.add_child(c)


func hide_all() -> void:
	visible = false
