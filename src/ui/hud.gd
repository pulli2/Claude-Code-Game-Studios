class_name Hud
extends CanvasLayer
## Anzeige im Spiel: Fadenkreuz (wird mit der Streuung größer), Gesundheit und Schutzweste,
## Waffe und Munition, Aufgabe mit Entfernung und Richtungspfeil, Hinweise, Treffermarke,
## Schadensrichtung, Abschüsse und Zeit.

var player: Player
var _hint: Label
var _hint_t: float = 0.0
var _quest: Label
var _arrow: Label
var _hp: ProgressBar
var _armor: ProgressBar
var _hp_label: Label
var _weapon: Label
var _ammo: Label
var _stats: Label
var _cross: Control
var _hitmark: float = 0.0
var _hitmark_head: bool = false
var _damage_flash: ColorRect
var _damage_dirs: Array = []
var quest_target: Vector3 = Vector3.ZERO
var quest_text: String = ""
var kills: int = 0
var total_enemies: int = 0
var time_s: float = 0.0


func _ready() -> void:
	layer = 5
	var root := Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)
	_damage_flash = ColorRect.new()
	_damage_flash.set_anchors_preset(Control.PRESET_FULL_RECT)
	_damage_flash.color = Color(0.8, 0.0, 0.0, 0.0)
	_damage_flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(_damage_flash)
	_cross = Control.new()
	_cross.set_anchors_preset(Control.PRESET_FULL_RECT)
	_cross.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_cross.draw.connect(_draw_cross)
	root.add_child(_cross)

	_quest = _label(root, 18, Color(0.9, 0.95, 1.0))
	_quest.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_quest.position.y = 14
	_quest.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_quest.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_arrow = _label(root, 30, Color(0.6, 1.0, 0.55))
	_arrow.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_arrow.position.y = 40
	_arrow.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_arrow.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_hint = _label(root, 24, Color.WHITE)
	_hint.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	_hint.position.y = -170
	_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_hint.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_stats = _label(root, 16, Color(0.85, 0.9, 0.95))
	_stats.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_stats.position = Vector2(-20, 14)
	_stats.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_stats.grow_horizontal = Control.GROW_DIRECTION_BEGIN

	var bl := VBoxContainer.new()
	bl.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	bl.position = Vector2(24, -96)
	bl.custom_minimum_size = Vector2(260, 0)
	root.add_child(bl)
	_hp_label = _label(bl, 22, Color.WHITE)
	_hp = _bar(bl, Color(0.45, 0.85, 0.4))
	_armor = _bar(bl, Color(0.4, 0.6, 0.95))
	var br := VBoxContainer.new()
	br.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	br.position = Vector2(-300, -90)
	br.custom_minimum_size = Vector2(280, 0)
	root.add_child(br)
	_weapon = _label(br, 18, Color(0.8, 0.88, 0.95))
	_weapon.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_ammo = _label(br, 34, Color.WHITE)
	_ammo.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT


func _label(parent: Control, size: int, color: Color) -> Label:
	var l := Label.new()
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8))
	l.add_theme_constant_override("shadow_offset_x", 2)
	l.add_theme_constant_override("shadow_offset_y", 2)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(l)
	return l


func _bar(parent: Control, color: Color) -> ProgressBar:
	var b := ProgressBar.new()
	b.max_value = 100
	b.show_percentage = false
	b.custom_minimum_size = Vector2(240, 10)
	var fill := StyleBoxFlat.new()
	fill.bg_color = color
	fill.set_corner_radius_all(3)
	var bg := StyleBoxFlat.new()
	bg.bg_color = Color(0, 0, 0, 0.45)
	bg.set_corner_radius_all(3)
	b.add_theme_stylebox_override("fill", fill)
	b.add_theme_stylebox_override("background", bg)
	parent.add_child(b)
	return b


func hint(text: String, seconds: float = 2.5) -> void:
	_hint.text = text
	_hint_t = seconds


func hit_marker(headshot: bool, kill: bool) -> void:
	_hitmark = 0.35 if headshot or kill else 0.2
	_hitmark_head = headshot or kill


func damage_from(dir: Vector3) -> void:
	_damage_flash.color.a = 0.28
	_damage_dirs.append({"dir": dir, "t": 1.0})


func _process(delta: float) -> void:
	if player == null:
		return
	_hint_t -= delta
	_hint.modulate.a = clampf(_hint_t * 2.0, 0.0, 1.0)
	_hitmark = maxf(_hitmark - delta, 0.0)
	_damage_flash.color.a = maxf(_damage_flash.color.a - delta * 0.6, 0.0)
	for d in _damage_dirs:
		d["t"] -= delta
	_damage_dirs = _damage_dirs.filter(func(d: Dictionary) -> bool: return d["t"] > 0.0)
	_hp.value = player.hp
	_armor.value = player.armor
	_armor.visible = player.armor > 0.0
	_hp_label.text = "♥ %d" % int(ceil(player.hp)) + ("   ◈ %d" % int(player.armor) if player.armor > 0 else "")
	var a := player.arsenal
	var w := a.weapon()
	_weapon.text = "%d · %s" % [w.slot, w.display_name] + ("  · lädt nach …" if a.reload_left > 0.0 else "")
	var r := a.reserve_of(w)
	_ammo.text = "%d / %s" % [a.magazine[w.id], "∞" if r < 0 else str(r)]
	var to := quest_target - player.global_position
	to.y = 0.0
	_quest.text = "%s  ·  %d m" % [quest_text, int(to.length())]
	var fwd := -player.global_transform.basis.z
	var ang := wrapf(atan2(to.x, -to.z) - atan2(fwd.x, -fwd.z), -PI, PI)
	_arrow.text = "▲" if absf(ang) < 0.35 else ("◀" if ang < 0.0 else "▶")
	_stats.text = "Gegner %d / %d\n%02d:%02d" % [kills, total_enemies, int(time_s) / 60, int(time_s) % 60]
	_cross.queue_redraw()


func _draw_cross() -> void:
	if player == null:
		return
	var c := _cross.size * 0.5
	var w := player.arsenal.weapon()
	var spread := w.spread * CombatMath.spread_factor(player.is_moving(), player.is_on_ground(), player.is_crouching(), player.is_aiming())
	var gap := 6.0 + spread * 900.0
	var col := Color(1, 1, 1, 0.85 if not player.is_aiming() else 0.35)
	for d in [Vector2.RIGHT, Vector2.LEFT, Vector2.UP, Vector2.DOWN]:
		_cross.draw_line(c + d * gap, c + d * (gap + 9.0), col, 2.0)
	_cross.draw_circle(c, 1.5, col)
	if _hitmark > 0.0:
		var hc := Color(1.0, 0.25, 0.2) if _hitmark_head else Color.WHITE
		for d in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]:
			_cross.draw_line(c + d * 7.0, c + d * 15.0, hc, 2.5)
	var fwd := -player.global_transform.basis.z
	for dd in _damage_dirs:
		var v: Vector3 = dd["dir"]
		var ang := atan2(v.x, -v.z) - atan2(fwd.x, -fwd.z)
		var p := c + Vector2(sin(ang), -cos(ang)) * 110.0
		_cross.draw_circle(p, 9.0, Color(1.0, 0.15, 0.1, 0.7 * dd["t"]))
