class_name FahrKarte
extends CanvasLayer
## Karte der Straßen: klein unten links beim Fahren, mit M groß. Ein Klick auf einen Ort oder eine Straße setzt das Ziel.
## Norden (+x der Welt) ist oben, Osten (+z) rechts.

const KLEIN := Vector2(220, 150)
const SICHT := 260.0 ## Meter in der kleinen Karte von der Mitte bis zum oberen Rand
const GRUND := Color(0.05, 0.065, 0.08, 0.78)
const LAND := Color(0.10, 0.13, 0.12, 0.96)
const MEER := Color(0.07, 0.17, 0.25)
const STRASSE := Color(0.80, 0.83, 0.86)
const ROUTE := Color(0.98, 0.72, 0.18)
const KUESTE := -262.0 ## südlich davon ist Meer (x)

var spieler: FahrSpieler
var gross := false
var _klein := Control.new()
var _voll := Control.new()
var _font: Font
var _maus_vorher := Input.MOUSE_MODE_CAPTURED
var _punkte := {} ## Ort -> Stelle auf dem Schirm, für den Klick


## Entfernung zum Lesen.
static func weit(m: float) -> String:
	return "%d m" % (roundi(m / 10.0) * 10) if m < 950.0 else ("%.1f km" % (m / 1000.0)).replace(".", ",")


func _init(p: FahrSpieler) -> void:
	spieler = p
	layer = 2
	_font = ThemeDB.fallback_font
	_klein.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	_klein.size = KLEIN
	_klein.clip_contents = true
	_klein.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_klein.draw.connect(_zeichne_klein)
	add_child(_klein)
	_voll.set_anchors_preset(Control.PRESET_FULL_RECT)
	_voll.visible = false
	_voll.draw.connect(_zeichne_gross)
	_voll.gui_input.connect(_klick)
	add_child(_voll)


## M: große Karte auf oder zu.
func schalten() -> void:
	if not gross and spieler.netz() == null:
		spieler.hud.say("Hier gibt es keine Straßenkarte", 3)
		return
	gross = not gross
	_voll.visible = gross
	if gross:
		_maus_vorher = Input.mouse_mode
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	else:
		Input.mouse_mode = _maus_vorher


## Im Straßenfahrzeug, nicht in Flugzeug oder Zug.
func _passt() -> bool:
	var f := spieler.fzg
	return f != null and not (f is Flugzeug or f is BahnZug)


func _process(_dt: float) -> void:
	_klein.visible = not gross and _passt() and spieler.netz() != null
	if _klein.visible:
		var zeilen: int = (spieler.fzg.werte() as Array).size()
		_klein.position = Vector2(20, _voll.get_viewport_rect().size.y - 46 - zeilen * 20 - KLEIN.y)
		_klein.queue_redraw()
	if gross:
		_voll.queue_redraw()


static func _flach(o: Vector3) -> Vector2:
	return Vector2(o.x, o.z)


# --- kleine Karte ----------------------------------------------------------------------------------------------------
func _zeichne_klein() -> void:
	var n := spieler.navi
	if n == null or spieler.fzg == null:
		return
	_klein.draw_rect(Rect2(Vector2.ZERO, KLEIN), LAND)
	var hier := _flach(spieler.fzg.global_position)
	var nase := -spieler.fzg.global_basis.z
	var kurs := Vector2(nase.x, nase.z).normalized()
	var quer := Vector2(-kurs.y, kurs.x) # rechts in Fahrtrichtung, als (x, z)
	var mass := KLEIN.y * 0.62 / SICHT
	var fuss := Vector2(KLEIN.x / 2.0, KLEIN.y * 0.68)
	var t := Transform2D(Vector2(quer.x, -kurs.x) * mass, Vector2(quer.y, -kurs.y) * mass, Vector2.ZERO)
	t.origin = fuss - t.basis_xform(hier)
	var sicht := Rect2(hier - Vector2.ONE * SICHT * 1.6, Vector2.ONE * SICHT * 3.2)
	if hier.x < KUESTE + SICHT * 1.6:
		_klein.draw_colored_polygon(t * PackedVector2Array([Vector2(KUESTE, hier.y - 900), Vector2(KUESTE, hier.y + 900), Vector2(KUESTE - 900, hier.y + 900), Vector2(KUESTE - 900, hier.y - 900)]), MEER)
	for l in n.linien:
		_stuecke(l, sicht, t, STRASSE, 3.0)
	var weg := PackedVector2Array()
	for o in n.offen().slice(0, 60):
		weg.append(t * _flach(o))
	if weg.size() > 1:
		_klein.draw_polyline(weg, ROUTE, 4.0, true)
	if n.ziel.is_finite():
		var z := (t * _flach(n.ziel)).clamp(Vector2(8, 8), KLEIN - Vector2(8, 8))
		_klein.draw_circle(z, 5.0, ROUTE)
	_pfeil(_klein, fuss, Vector2.UP, 8.0)
	var nord := (t.basis_xform(Vector2(1, 0))).normalized()
	_klein.draw_string(_font, fuss + nord * 66.0 * Vector2(1.35, 1.0) + Vector2(-4, 5), "N", HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color(1, 1, 1, 0.85))
	_klein.draw_rect(Rect2(Vector2.ZERO, KLEIN), Color(1, 1, 1, 0.25), false, 1.0)
	if n.ziel.is_finite():
		_klein.draw_rect(Rect2(0, 0, KLEIN.x, 20), Color(0, 0, 0, 0.55))
		_klein.draw_string(_font, Vector2(7, 15), n.zielname, HORIZONTAL_ALIGNMENT_LEFT, 140, 13, Color.WHITE)
		_klein.draw_string(_font, Vector2(7, 15), weit(n.stand(spieler.fzg.global_position).x), HORIZONTAL_ALIGNMENT_RIGHT, KLEIN.x - 14, 13, ROUTE)


## Zeichnet nur, was im Ausschnitt liegt.
func _stuecke(l: PackedVector2Array, sicht: Rect2, t: Transform2D, c: Color, dick: float) -> void:
	var lauf := PackedVector2Array()
	for p in l:
		if sicht.has_point(p):
			lauf.append(t * p)
		else:
			if lauf.size() > 1:
				_klein.draw_polyline(lauf, c, dick, true)
			lauf.clear()
	if lauf.size() > 1:
		_klein.draw_polyline(lauf, c, dick, true)


func _pfeil(auf: Control, o: Vector2, r: Vector2, g: float) -> void:
	var q := r.orthogonal()
	var form := PackedVector2Array([o + r * g * 1.3, o - r * g * 0.9 + q * g * 0.85, o - r * g * 0.4, o - r * g * 0.9 - q * g * 0.85])
	auf.draw_colored_polygon(form, Color(0.25, 0.72, 1.0))
	form.append(form[0])
	auf.draw_polyline(form, Color.WHITE, 1.5, true)


# --- große Karte -----------------------------------------------------------------------------------------------------
## Welt (x, z) nach Schirm.
func _lage() -> Transform2D:
	var g := spieler.navi.grenzen.grow(260.0)
	var platz := _voll.size - Vector2(80, 130)
	var mass := minf(platz.x / g.size.y, platz.y / g.size.x)
	var t := Transform2D(Vector2(0, -mass), Vector2(mass, 0), Vector2.ZERO)
	t.origin = Vector2(_voll.size.x / 2.0, _voll.size.y / 2.0 + 14.0) - t.basis_xform(g.get_center())
	return t


func _zeichne_gross() -> void:
	var n := spieler.navi
	var b := _voll.size
	var t := _lage()
	_voll.draw_rect(Rect2(Vector2.ZERO, b), LAND)
	var strand := (t * Vector2(KUESTE, 0)).y
	if strand < b.y:
		_voll.draw_rect(Rect2(0, strand, b.x, b.y - strand), MEER)
	for l in n.linien:
		_voll.draw_polyline(t * l, Color(0.02, 0.03, 0.04), 5.0, true)
	for l in n.linien:
		_voll.draw_polyline(t * l, STRASSE, 2.5, true)
	var weg := PackedVector2Array()
	for o in n.offen():
		weg.append(t * _flach(o))
	if weg.size() > 1:
		_voll.draw_polyline(weg, ROUTE, 5.0, true)
	_punkte.clear()
	var maus := _voll.get_local_mouse_position()
	for ort: String in n.orte:
		var p := t * (FahrNavi.ORTE[ort] as Vector2)
		_punkte[ort] = p
		var breit := _font.get_string_size(ort, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x
		var links := p.x + 14.0 + breit > b.x - 10.0
		var an := p.distance_to(maus) < 18.0 or n.zielname == ort
		var x := p.x - 14.0 - breit if links else p.x + 12.0
		_voll.draw_rect(Rect2(x - 4, p.y - 11, breit + 8, 21), Color(0, 0, 0, 0.6))
		_voll.draw_circle(p, 7.0 if an else 5.5, ROUTE if an else Color(0.95, 0.35, 0.30))
		_voll.draw_arc(p, 7.0 if an else 5.5, 0, TAU, 24, Color.WHITE, 1.5, true)
		_voll.draw_string(_font, Vector2(x, p.y + 5), ort, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, ROUTE if an else Color.WHITE)
	if n.ziel.is_finite():
		var z := t * _flach(n.ziel)
		_voll.draw_circle(z, 6.0, ROUTE)
		_voll.draw_arc(z, 11.0, 0, TAU, 32, ROUTE, 2.5, true)
	var f: Node3D = spieler.fzg if spieler.fzg else spieler
	var r := -f.global_basis.z
	_pfeil(_voll, t * _flach(f.global_position), t.basis_xform(Vector2(r.x, r.z)).normalized(), 9.0)
	_voll.draw_rect(Rect2(0, 0, b.x, 56), Color(0, 0, 0, 0.55))
	_voll.draw_string(_font, Vector2(28, 36), "Sunrock City", HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Color.WHITE)
	_voll.draw_string(_font, Vector2(0, 35), "Klick: Ziel setzen    Rechtsklick: Ziel löschen    M: schließen", HORIZONTAL_ALIGNMENT_RIGHT, b.x - 28, 15, Color(0.85, 0.88, 0.92))
	if n.ziel.is_finite():
		_voll.draw_string(_font, Vector2(0, 36), "%s   %s" % [n.zielname, weit(n.stand(spieler.global_position).x)], HORIZONTAL_ALIGNMENT_CENTER, b.x, 19, ROUTE)


func _klick(e: InputEvent) -> void:
	if not (e is InputEventMouseButton and e.pressed):
		return
	_voll.accept_event()
	if e.button_index == MOUSE_BUTTON_RIGHT:
		spieler.navi.loesche()
	elif e.button_index == MOUSE_BUTTON_LEFT:
		for ort: String in _punkte:
			if (_punkte[ort] as Vector2).distance_to(e.position) < 18.0:
				waehle(ort)
				return
		var w := _lage().affine_inverse() * (e.position as Vector2)
		spieler.fahre_nach(Vector3(w.x, 0, w.y))


## Ziel nach Namen, auch für Tests.
func waehle(ort: String) -> bool:
	var o: Vector2 = FahrNavi.ORTE[ort]
	return spieler.fahre_nach(Vector3(o.x, 0, o.y), ort)
