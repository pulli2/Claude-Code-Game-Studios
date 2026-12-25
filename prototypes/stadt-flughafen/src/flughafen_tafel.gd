class_name FlughafenTafel
extends Node
## Bildschirme des Flughafens: Abflugtafel, Schalter, Waagen, Automaten, Röntgen, Gates, Gepäckbänder, Lotsenplätze.

const REACH := 45.0
const BG := Color(0.012, 0.022, 0.048)
const GELB := Color(1.0, 0.72, 0.10)
const GRUEN := Color(0.25, 0.95, 0.45)
const ROT := Color(1.0, 0.25, 0.18)
const GRAU := Color(0.55, 0.62, 0.72)
const WEISS := Color(0.94, 0.96, 1.0)

var ort: StadtFlughafen
var font: Font
var schmal: Font
var pages: Array[Dictionary] = []
var _wait := 0.0
var _next := 0


func setup(o: StadtFlughafen, parts: Dictionary) -> void:
	ort = o
	font = ThemeDB.fallback_font
	schmal = load("res://assets/schrift/BebasNeue.ttf")
	for n: String in parts:
		if n.begins_with("anz_"):
			_page(n.substr(4), parts[n])


func _page(n: String, m: MeshInstance3D) -> void:
	var a := m.mesh.get_aabb().size
	var kind := n.get_slice("_", 0)
	var px := clampf(1500.0 / maxf(a.x, a.y), 160.0, 900.0)
	if kind == "waage":
		px = 640.0
	var size := Vector2i(roundi(a.x * px), roundi(a.y * px))
	var v := SubViewport.new()
	v.size = size
	v.disable_3d = true
	v.render_target_update_mode = SubViewport.UPDATE_ONCE
	add_child(v)
	var c := Control.new()
	c.size = Vector2(size)
	c.clip_contents = true
	v.add_child(c)
	var p := {"n": n, "art": kind, "arg": n.get_slice("_", 1), "arg2": n.get_slice("_", 2), "port": v, "c": c, "at": m, "lebt": kind in ["tafel", "gate", "tower", "roentgen", "tor", "band", "waage", "automat"], "seit": 0.0}
	c.draw.connect(_draw_page.bind(p))
	pages.append(p)
	var s := StandardMaterial3D.new()
	s.albedo_color = Color.BLACK
	s.roughness = 0.16
	s.emission_enabled = true
	s.emission_texture = v.get_texture()
	s.emission_energy_multiplier = 1.5
	s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	m.material_override = s
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED


func refresh(prefix: String) -> void:
	for p in pages:
		if String(p.n).begins_with(prefix):
			_again(p)


func _again(p: Dictionary) -> void:
	(p.c as Control).queue_redraw()
	(p.port as SubViewport).render_target_update_mode = SubViewport.UPDATE_ONCE


func _process(dt: float) -> void:
	_wait -= dt
	if _wait > 0.0:
		return
	_wait = 0.05
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	for i in 12: # reihum, nie alle auf einmal
		_next = (_next + 1) % pages.size()
		var p := pages[_next]
		if p.lebt and cam.global_position.distance_to((p.at as Node3D).global_position) < REACH:
			_again(p)


# --- Zeichnen ------------------------------------------------------------------------------------------
var _c: Control


func _t(s: String, x: float, y: float, size: float, col := WEISS, f: Font = null, align := HORIZONTAL_ALIGNMENT_LEFT, w := -1.0) -> void:
	_c.draw_string(f if f else font, Vector2(x, y), s, align, w, int(size), col)


func _mid(s: String, y: float, size: float, col := WEISS, f: Font = null) -> void:
	_t(s, 0, y, size, col, f, HORIZONTAL_ALIGNMENT_CENTER, _c.size.x)


func _r(x: float, y: float, w: float, h: float, col: Color) -> void:
	_c.draw_rect(Rect2(x, y, w, h), col)


func _plane(p: Vector2, s: float, rot: float, col: Color) -> void:
	var out := PackedVector2Array()
	for q: Array in [[0, -.5], [.06, -.38], [.06, -.14], [.46, .12], [.46, .22], [.06, .09], [.05, .33], [.16, .42], [.16, .49], [0, .44], [-.16, .49], [-.16, .42], [-.05, .33], [-.06, .09], [-.46, .22], [-.46, .12], [-.06, -.14], [-.06, -.38]]:
		out.append(p + Vector2(q[0], q[1]).rotated(rot) * s)
	_c.draw_colored_polygon(out, col)


func _draw_page(p: Dictionary) -> void:
	_c = p.c
	var w := _c.size.x
	var h := _c.size.y
	_r(0, 0, w, h, BG)
	match p.art:
		"tafel":
			_board(w, h)
		"schalter":
			var i := int(p.arg)
			var gold := i < 10
			_r(0, 0, w, h, Color(0.01, 0.03, 0.10) if gold else Color(0.62, 0.10, 0.06))
			_t(str(i + 1), 24, h * 0.76, h * 0.72, GELB if gold else WEISS, schmal)
			_t("LUMIÈRE" if gold else ("CORAIL" if i < 15 else "ALIZÉ"), h * 1.05, h * 0.50, h * 0.40, WEISS, schmal)
			_t("Enregistrement  Check-in  " + (["L-600  Gate 1", "C-200  Gate 2", "R-50  Gate 3"][0 if gold else (1 if i < 15 else 2)]), h * 1.07, h * 0.84, h * 0.20, Color(0.85, 0.88, 0.95))
		"waage":
			_r(0, 0, w, h, Color(0.01, 0.015, 0.012))
			_t("%.1f kg" % float(ort.waage.get(int(p.arg), 0.0)), 0, h * 0.74, h * 0.56, GRUEN, schmal, HORIZONTAL_ALIGNMENT_CENTER, w)
		"automat":
			_machine(w, h)
		"roentgen":
			_xray(int(p.arg), w, h)
		"tor":
			var on: bool = ort.tor_licht.get(int(p.arg), 0.0) > 0.0
			_r(0, 0, w, h, Color(0.02, 0.06, 0.03))
			for k in 10:
				_r(w * (k + 0.15) / 10.0, h * 0.3, w * 0.07, h * 0.4, GRUEN if on or k == 0 else Color(0.03, 0.16, 0.06))
		"menue":
			_menu(int(p.arg), w, h)
		"gate":
			_gate(int(p.arg), w, h)
		"plakat":
			_poster(int(p.arg), w, h)
		"band":
			var b := int(p.arg)
			_r(0, 0, h * 1.1, h, GELB)
			_t(str(b + 1), 0, h * 0.86, h * 0.95, BG, schmal, HORIZONTAL_ALIGNMENT_CENTER, h * 1.1)
			_t(["Lumière LM 600   Paris", "Corail CR 200   Nice"][b], h * 1.35, h * 0.44, h * 0.32)
			_t(("Bagages en cours   Gepäck läuft" if ort.band_an[b] else "Bouton vert   Band steht, grüner Knopf"), h * 1.35, h * 0.82, h * 0.22, GRUEN if ort.band_an[b] else GRAU)
		"tower":
			if p.arg2 == "a":
				_radar(w, h, int(p.arg))
			else:
				_strips(w, h)


func _uhr() -> String:
	var t := Time.get_time_dict_from_system()
	return "%02d:%02d" % [t.hour, t.minute]


func _board(w: float, h: float) -> void:
	var line := h / 8.6
	_r(0, 0, w, line * 1.25, GELB)
	_plane(Vector2(line * 0.7, line * 0.62), line * 0.85, PI / 2, BG)
	_t("Départs   Departures   Abflug", line * 1.4, line * 0.92, line * 0.78, BG, schmal)
	_t(ort.titel() + "   " + _uhr(), w * 0.5, line * 0.92, line * 0.78, BG, schmal, HORIZONTAL_ALIGNMENT_RIGHT, w * 0.5 - 20)
	var y := line * 1.95
	var x: Array[float] = [0.012, 0.115, 0.255, 0.55, 0.65, 0.765]
	for i in 6:
		_t(["Zeit", "Flug", "Ziel", "Gate", "Schalter", "Status"][i], x[i] * w, y, line * 0.42, GRAU)
	var i := 0
	for f: Dictionary in ort.fluege:
		y = line * (2.72 + i)
		if i % 2 == 0:
			_r(0, y - line * 0.72, w, line, Color(0.03, 0.055, 0.11))
		var state: String = ort.status(f)
		for k in 6:
			_t(str([f.zeit, f.flug, f.ziel, f.gate if int(f.gate) > 0 else "-", f.schalter, state][k]), x[k] * w, y, line * 0.62, GELB if k == 0 else (GRUEN if k == 5 and int(f.gate) > 0 else WEISS), schmal)
		i += 1


func _machine(w: float, h: float) -> void:
	_r(0, 0, w, h, Color(0.02, 0.06, 0.16))
	_r(0, 0, w, h * 0.13, GELB)
	_mid("Bordkarte  Boarding pass", h * 0.09, h * 0.062, BG)
	if ort.bordkarte == 0:
		_plane(Vector2(w / 2, h * 0.38), w * 0.42, 0.6, WEISS)
		_mid("Willkommen  Bienvenue", h * 0.68, h * 0.055)
		_mid("E: Flug wählen", h * 0.80, h * 0.065, GELB)
		_mid(ort.titel(), h * 0.94, h * 0.045, GRAU)
		return
	var f: Dictionary = ort.fluege[ort.bordkarte - 1]
	_r(w * 0.06, h * 0.18, w * 0.88, h * 0.60, WEISS)
	_r(w * 0.06, h * 0.18, w * 0.88, h * 0.10, Color(0.10, 0.25, 0.55))
	_t(f.linie, w * 0.10, h * 0.255, h * 0.06, WEISS)
	_t("%s   %s" % [f.flug, f.ziel], w * 0.10, h * 0.37, h * 0.055, Color.BLACK)
	_t("ab " + FlugOrt.stadt(), w * 0.10, h * 0.41, h * 0.030, Color(0.25, 0.28, 0.34))
	_t("Gate %d" % f.gate, w * 0.10, h * 0.51, h * 0.11, Color.BLACK, schmal)
	_t("%s Uhr" % f.zeit, w * 0.56, h * 0.49, h * 0.065, Color.BLACK)
	for k in 46:
		_r(w * 0.10 + k * w * 0.0175, h * 0.56, w * 0.0175 * (0.3 + 0.6 * absf(sin(k * 12.9898))), h * 0.17, Color.BLACK)
	_mid("E: nächster Flug", h * 0.88, h * 0.055, GELB)


func _xray(i: int, w: float, h: float) -> void:
	_r(0, 0, w, h, Color(0.93, 0.95, 0.96))
	var a: float = ort.wanne_weg(i)
	if a < 0.0:
		_mid("RX-900  bereit", h * 0.55, h * 0.10, Color(0.3, 0.4, 0.5))
	else:
		var x := w * lerpf(1.2, -0.4, clampf((a - 2.2) / 3.2, 0.0, 1.0))
		_c.draw_style_box(_soft(Color(0.98, 0.72, 0.30, 0.55)), Rect2(x - w * 0.24, h * 0.22, w * 0.48, h * 0.55))
		_c.draw_style_box(_soft(Color(0.15, 0.35, 0.75, 0.75)), Rect2(x - w * 0.16, h * 0.32, w * 0.18, h * 0.12)) # Telefon
		_c.draw_circle(Vector2(x + w * 0.12, h * 0.42), h * 0.07, Color(0.2, 0.6, 0.35, 0.7)) # Uhr
		_c.draw_arc(Vector2(x + w * 0.12, h * 0.42), h * 0.10, 0, TAU, 24, Color(0.2, 0.6, 0.35, 0.8), 4)
		for k in 3: # Schlüssel
			_c.draw_line(Vector2(x - w * 0.10, h * 0.62), Vector2(x - w * 0.02 + k * 14, h * (0.58 + k * 0.05)), Color(0.1, 0.2, 0.6, 0.9), 7)
		_c.draw_circle(Vector2(x - w * 0.10, h * 0.62), h * 0.045, Color(0.1, 0.2, 0.6, 0.8))
	_r(0, h * 0.90, w, h * 0.10, Color(0.10, 0.14, 0.20))
	_t("Spur %d   Keine Gefahr   %s" % [i + 1, _uhr()], 12, h * 0.97, h * 0.06, GRUEN)


func _soft(col: Color) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = col
	s.set_corner_radius_all(22)
	return s


func _menu(i: int, w: float, h: float) -> void:
	_r(0, 0, w, h, Color(0.055, 0.045, 0.040))
	_t(["Café", "Boulangerie", "Boissons"][i], 28, h * 0.19, h * 0.17, GELB, schmal)
	_c.draw_line(Vector2(28, h * 0.24), Vector2(w - 28, h * 0.24), Color(0.5, 0.42, 0.3), 2)
	var list: Array = [[["Espresso", "2,20"], ["Café crème", "3,80"], ["Cappuccino", "4,20"], ["Chocolat chaud", "4,50"], ["Thé vert", "3,60"]],
		[["Croissant", "1,90"], ["Pain au chocolat", "2,30"], ["Gâteau aux carottes", "4,90"], ["Tarte aux fraises", "5,20"], ["Sandwich jambon", "6,50"]],
		[["Eau minérale", "2,50"], ["Jus d'orange", "4,20"], ["Limonade", "3,80"], ["Cidre", "4,60"], ["Vin rouge", "5,90"]]][i]
	for k in 5:
		_t(list[k][0], 28, h * (0.38 + k * 0.135), h * 0.10)
		_t(list[k][1] + " €", 0, h * (0.38 + k * 0.135), h * 0.10, GELB, null, HORIZONTAL_ALIGNMENT_RIGHT, w - 28)


func _gate(n: int, w: float, h: float) -> void:
	var f: Dictionary = ort.fluege[n - 1]
	_r(0, 0, w, h * 0.22, GELB)
	_t("%s   %s" % [f.flug, f.zeit], 20, h * 0.165, h * 0.15, BG, schmal)
	_t(f.linie, 0, h * 0.155, h * 0.09, BG, null, HORIZONTAL_ALIGNMENT_RIGHT, w - 20)
	_t(f.ziel, 20, h * 0.47, h * 0.22, WEISS, schmal)
	var weg: bool = ort.flotte.size() >= n and not ort.at_stand(n - 1)
	_t("Unterwegs  En vol" if weg else "Einsteigen  Embarquement", 20, h * 0.66, h * 0.115, GRAU if weg else GRUEN)
	_t(f.typ, 20, h * 0.84, h * 0.09, GRAU)
	_plane(Vector2(w - h * 0.32, h * 0.62), h * 0.5, 0.7, Color(0.12, 0.22, 0.42))


func _radar(w: float, h: float, k: int) -> void:
	_r(0, 0, w, h, Color(0.004, 0.022, 0.014))
	var c := Vector2(w * 0.5, h * 0.52)
	var reach: float = [400.0, 1500.0, 5000.0, 1500.0, 400.0][k]
	var s := h * 0.46 / reach
	for i in 4:
		_c.draw_arc(c, h * 0.46 * (i + 1) / 4.0, 0, TAU, 64, Color(0.05, 0.32, 0.18), 1.5)
	var mid := Vector2(-20, -200) # Bildmitte in Weltkoordinaten (x, z)
	if reach > 500.0:
		mid = Vector2(ort.bahn_0 + ort.bahn_l * 0.34, -ort.bahn_y)
	var world := func(p: Vector3) -> Vector2: return c + (Vector2(p.x, p.z) - mid) * s
	_c.draw_line(world.call(Vector3(ort.bahn_0, 0, -ort.bahn_y)), world.call(Vector3(ort.bahn_0 + ort.bahn_l, 0, -ort.bahn_y)), Color(0.35, 0.75, 0.5), maxf(3.0, 45 * s))
	_c.draw_line(world.call(Vector3(ort.quer[0], 0, -ort.rollweg_y)), world.call(Vector3(ort.quer[2], 0, -ort.rollweg_y)), Color(0.1, 0.4, 0.25), maxf(1.5, 23 * s))
	_c.draw_rect(Rect2(world.call(Vector3(-66, 0, -46)), Vector2(132, 46) * s), Color(0.12, 0.42, 0.28))
	var a := fposmod(Time.get_ticks_msec() * 0.0016, TAU)
	for i in 14:
		_c.draw_line(c, c + Vector2.from_angle(a - i * 0.035) * h * 0.46, Color(0.15, 0.9, 0.45, 0.32 * (1.0 - i / 14.0)), 2)
	for p: Flugzeug in ort.flotte:
		var q: Vector2 = world.call(ort.to_local(p.global_position))
		if q.distance_to(c) < h * 0.5:
			_plane(q, 26, deg_to_rad(p.heading()) + ort.global_rotation.y, GELB if p.occupied else GRUEN)
			_t("%s  %03d" % [String(p.d.titel).get_slice(" ", 0), roundi(p.global_position.y / 0.3048 / 100.0)], q.x + 14, q.y - 8, 15, WEISS)
	_t("%d m" % reach, 12, h - 14, 18, Color(0.3, 0.8, 0.5))


func _strips(w: float, h: float) -> void:
	_t("Lotse   " + _uhr(), 16, h * 0.10, h * 0.075, GELB)
	var i := 0
	for p: Flugzeug in ort.flotte:
		var y := h * (0.15 + i * 0.165)
		_r(12, y, w - 24, h * 0.145, Color(0.82, 0.88, 0.92))
		_t(p.d.titel, 24, y + h * 0.065, h * 0.06, Color.BLACK)
		var state := "am Stand" if i != ort.hangar_stand and ort.at_stand(i) else ("Halle" if i == ort.hangar_stand and not p.occupied and p.global_position.distance_to(ort.stand_welt(i).origin) < 5.0 else ("rollt" if p.on_ground else "im Flug"))
		_t("%s   %d kt   %d ft" % [state, roundi(p.airspeed() * 1.944 if p.occupied else 0.0), roundi(maxf(0.0, p.global_position.y) / 0.3048)], 24, y + h * 0.125, h * 0.048, Color(0.1, 0.2, 0.45))
		i += 1


## Werbeplakate der vier Fluglinien und Läden.
func _poster(i: int, w: float, h: float) -> void:
	var ads: Array = [["LUMIÈRE", "Paris  Montréal  Tokyo", "Über Nacht ans andere Ende der Welt", Color(0.02, 0.05, 0.20), Color(0.95, 0.62, 0.25)],
		["CORAIL", "Nice ab 59 €", "Zum Frühstück ans Meer", Color(0.05, 0.42, 0.62), Color(1.0, 0.52, 0.38)],
		["ALIZÉ", "Annecy  Biarritz", "Mit dem Propeller in die Berge", Color(0.06, 0.34, 0.30), Color(0.78, 0.90, 0.55)],
		["BOURGOGNE", "Rundflug über " + FlugOrt.stadt(), "Neun Plätze, eine Aussicht", Color(0.28, 0.03, 0.08), Color(0.98, 0.78, 0.52)],
		["DUTY FREE", "Düfte  Pralinen  Weine", "Nach der Kontrolle geradeaus", Color(0.06, 0.05, 0.07), Color(0.85, 0.64, 0.32)]][i % 5]
	var top: Color = ads[3]
	var low: Color = ads[4]
	for k in 60: # Himmel
		_r(0, h * k / 60.0, w, h / 60.0 + 1.0, top.lerp(low, pow(k / 59.0, 1.7)))
	var sun := Vector2(w * (0.72 if i % 2 else 0.30), h * 0.62)
	for k in 6:
		_c.draw_circle(sun, h * (0.34 - k * 0.04), Color(1, 0.93, 0.78, 0.10 + k * 0.05))
	for layer in 3: # Berge, Hügel oder Meer
		var pts := PackedVector2Array([Vector2(0, h)])
		for k in 41:
			var x := k / 40.0
			var y := 0.70 + layer * 0.075 - (0.10 - layer * 0.025) * absf(sin(x * (5.0 + i % 3 * 2.0) + layer * 1.9 + i)) - 0.02 * sin(x * 23.0 + i * 2.0 + layer)
			pts.append(Vector2(x * w, y * h))
		pts.append(Vector2(w, h))
		_c.draw_colored_polygon(pts, low.lerp(top, 0.45 + layer * 0.27))
	if i % 5 == 4: # Flakons
		for k in 3:
			var x := w * (0.62 + k * 0.12)
			var t := h * (0.22 + 0.07 * k)
			_c.draw_style_box(_soft([Color(0.9, 0.45, 0.5), Color(0.92, 0.65, 0.25), Color(0.25, 0.42, 0.8)][k]), Rect2(x - w * 0.045, h * 0.86 - t, w * 0.09, t))
			_r(x - w * 0.018, h * 0.86 - t - h * 0.075, w * 0.036, h * 0.07, Color(0.9, 0.8, 0.55))
	else:
		_plane(Vector2(w * (0.36 if i % 2 else 0.68), h * 0.34), h * 0.52, 0.95 if i % 2 else -0.7, WEISS)
	var dark := Color(0, 0, 0, 0.28)
	_r(0, h * 0.80, w, h * 0.20, dark)
	_t(ads[0], w * 0.04, h * 0.19, h * 0.17, WEISS, schmal)
	_t(ads[1], w * 0.04, h * 0.885, h * 0.075, WEISS, schmal)
	_t(ads[2], w * 0.04, h * 0.965, h * 0.052, Color(1, 1, 1, 0.88))
