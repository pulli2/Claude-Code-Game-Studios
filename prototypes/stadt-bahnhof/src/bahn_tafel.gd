class_name BahnTafel
extends Node
## Anzeigen des Bahnhofs: Fallblatttafel, Zugzielanzeiger, Automaten, Schalter, Streckennetz, Schirme im Zug und im Führerstand.
## Gleiche Anzeigen teilen sich ein Bild.

const WEITE := {"abfahrt": 60.0, "abfahrt2": 60.0, "gleis": 34.0, "bruecke": 30.0}
const BG := Color(0.010, 0.020, 0.040)
const GELB := Color(1.0, 0.74, 0.16)
const WEISS := Color(0.95, 0.95, 0.92)
const GRAU := Color(0.55, 0.60, 0.66)
const GRUEN := Color(0.25, 0.92, 0.45)
const ROT := Color(1.0, 0.27, 0.18)
const ZEICHEN := " ABCDEFGHIJKLMNOPQRSTUVWXYZÉÈÇ0123456789:-.'"

var ort: StadtBahnhof
var schmal: Font
var normal: Font
var seiten := {} ## Schlüssel -> Seite
var _liste: Array = []
var _next := 0
var _wait := 0.0
var _blatt := {} ## Zustand der Fallblätter
var _klapp := 0.0


func setup(o: StadtBahnhof) -> void:
	ort = o
	normal = ThemeDB.fallback_font
	schmal = load("res://assets/schrift/BebasNeue.ttf")
	for b in o.bauten:
		for n: String in b.parts:
			if n.begins_with("anz_"):
				_anschluss(n.substr(4), b.parts[n], "")
	for z in o.zuege:
		for w in z.wagen:
			for m: MeshInstance3D in w.modell.find_children("anz_*", "MeshInstance3D", true, false):
				_anschluss(String(m.name).substr(4), m, str(z.gleis))
	_liste = seiten.values()


## Schlüssel: Art und Nummer; alles Gleichartige teilt sich das Bild.
func _anschluss(n: String, m: MeshInstance3D, zug: String) -> void:
	var t := n.split("_")
	var k := t[0]
	if zug != "":
		k = "zug_" + zug if t[0] in ["info", "ziel"] else "pult_" + t[1]
		if t[0] == "ziel":
			k = "ziel_" + zug
	elif t[0] in ["gleis", "bruecke", "schalter"]:
		k = t[0] + "_" + t[1]
	if not seiten.has(k):
		var a := m.mesh.get_aabb().size
		var breit := maxf(a.x, a.z)
		var px := clampf(1500.0 / breit, 160.0, 1100.0)
		var v := SubViewport.new()
		v.size = Vector2i(roundi(breit * px), roundi(maxf(a.y, 0.05) * px))
		v.disable_3d = true
		v.render_target_update_mode = SubViewport.UPDATE_ONCE
		add_child(v)
		var c := Control.new()
		c.size = Vector2(v.size)
		c.clip_contents = true
		v.add_child(c)
		var s := StandardMaterial3D.new()
		s.albedo_color = Color.BLACK
		s.roughness = 0.5 if k.begins_with("abfahrt") else 0.16
		s.emission_enabled = true
		s.emission_texture = v.get_texture()
		s.emission_energy_multiplier = 0.75 if k.begins_with("abfahrt") else 1.4
		s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		var p := {"k": k, "art": k.get_slice("_", 0), "arg": k.get_slice("_", 1), "port": v, "c": c, "an": [], "mat": s}
		c.draw.connect(_malen.bind(p))
		seiten[k] = p
	seiten[k].an.append(m)
	m.material_override = seiten[k].mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func neu(art: String) -> void:
	for p: Dictionary in _liste:
		if p.art == art:
			_auf(p)


func _auf(p: Dictionary) -> void:
	(p.c as Control).queue_redraw()
	(p.port as SubViewport).render_target_update_mode = SubViewport.UPDATE_ONCE


func _process(dt: float) -> void:
	_klappern(dt)
	_wait -= dt
	if _wait > 0.0 or _liste.is_empty():
		return
	_wait = 0.1
	var a := ort.auge()
	if ort.spieler and ort.spieler.zug: # Tacho und Anzeigen im Führerstand laufen ohne Verzug mit
		for p: Dictionary in _liste:
			if p.art == "pult" and p.an.any(func(m: Node3D) -> bool: return m.global_position.distance_to(a) < 4.0):
				_auf(p)
	for i in 4: # reihum, nie alle auf einmal
		_next = (_next + 1) % _liste.size()
		var p: Dictionary = _liste[_next]
		if p.art.begins_with("abfahrt"):
			continue
		for m: Node3D in p.an:
			if m.global_position.distance_to(a) < WEITE.get(p.art, 14.0):
				_auf(p)
				break


# --- Fallblatttafel -------------------------------------------------------------------------------------------------------
const SPALTEN := [["zeit", 5], ["nr", 7], ["ziel", 15], ["via", 22], ["gleis", 1], ["info", 12]]


func zeilen() -> Array:
	var out := []
	for f: Dictionary in ort.abfahrten():
		out.append([f.zeit, f.nr, f.ziel, f.via, str(f.gleis), f.info])
	return out


## Jedes Blatt fällt Zeichen für Zeichen weiter, bis der Text stimmt.
func _klappern(dt: float) -> void:
	_klapp -= dt
	if _klapp > 0.0:
		return
	_klapp = 0.05
	var soll := zeilen()
	var bewegt := 0
	for i in 8:
		for j in SPALTEN.size():
			var n: int = SPALTEN[j][1]
			var text: String = (String(soll[i][j]).to_upper() if i < soll.size() else "").rpad(n).left(n)
			var key := i * 10 + j
			var ist: String = _blatt.get(key, " ".repeat(n))
			if ist == text:
				continue
			for k in n:
				if ist[k] != text[k]:
					var von := maxi(ZEICHEN.find(ist[k]), 0)
					var bis := ZEICHEN.find(text[k])
					ist[k] = text[k] if bis < 0 else ZEICHEN[(von + mini(2, posmod(bis - von, ZEICHEN.length()))) % ZEICHEN.length()]
					bewegt += 1
			_blatt[key] = ist
	if bewegt > 0:
		for k: String in ["abfahrt", "abfahrt2"]:
			if seiten.has(k):
				_auf(seiten[k])
		var m: Node3D = seiten.abfahrt.an[0]
		if randf() < 0.55 and m.global_position.distance_to(ort.auge()) < 30.0:
			BahnKlang.play(m, "blatt", -10.0, 26.0)


# --- Zeichnen ----------------------------------------------------------------------------------------------------------------
var _c: Control


func _t(s: String, x: float, y: float, size: float, col := WEISS, f: Font = null, align := HORIZONTAL_ALIGNMENT_LEFT, w := -1.0) -> void:
	_c.draw_string(f if f else schmal, Vector2(x, y), s, align, w, maxi(6, int(size)), col)


## Wie _t, aber so weit verkleinert, dass der Text in die Breite passt (der Stadtname kann sich ändern).
func _passt(s: String, x: float, y: float, size: float, breite: float, col := WEISS) -> void:
	var b := schmal.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, maxi(6, int(size))).x
	_t(s, x, y, size * minf(1.0, breite / maxf(b, 1.0)), col)


func _mitte(s: String, y: float, size: float, col := WEISS, f: Font = null) -> void:
	_t(s, 0, y, size, col, f, HORIZONTAL_ALIGNMENT_CENTER, _c.size.x)


func _r(x: float, y: float, w: float, h: float, col: Color) -> void:
	_c.draw_rect(Rect2(x, y, w, h), col)


func _malen(p: Dictionary) -> void:
	_c = p.c
	var w := _c.size.x
	var h := _c.size.y
	_r(0, 0, w, h, BG)
	match p.art:
		"abfahrt", "abfahrt2":
			_abfahrt(w, h)
		"gleis":
			_gleis(int(p.arg), w, h)
		"bruecke":
			_bruecke(int(p.arg), w, h)
		"automat":
			_automat(w, h)
		"info":
			_info(w, h)
		"netz":
			_netz(w, h)
		"schalter":
			_schalter(int(p.arg), w, h)
		"zug":
			_im_zug(ort.zug_auf(int(p.arg)), w, h)
		"ziel":
			var z := ort.zug_auf(int(p.arg))
			_r(0, 0, w, h, Color(0.012, 0.010, 0.006))
			_mitte(z.nummer + "  " + z.ziel, h * 0.84, h * 0.86, GELB)
		"pult":
			_pult(int(p.arg), w, h)


func _abfahrt(w: float, h: float) -> void:
	_r(0, 0, w, h, Color(0.020, 0.021, 0.023))
	var kopf := h * 0.17
	_r(0, 0, w, kopf, Color(0.010, 0.055, 0.075))
	_t("ABFAHRT", w * 0.015, kopf * 0.80, kopf * 0.82)
	_t("DÉPARTS", w * 0.16, kopf * 0.80, kopf * 0.82, GELB)
	_t(ort.zeit_text(ort.spielzeit()), 0, kopf * 0.80, kopf * 0.82, WEISS, null, HORIZONTAL_ALIGNMENT_RIGHT, w * 0.985)
	var gesamt := 0
	for s: Array in SPALTEN:
		gesamt += int(s[1])
	var luft := w * 0.012
	var zelle := (w - luft * (SPALTEN.size() + 1)) / gesamt
	var zh := (h - kopf) / 8.0
	for i in 8:
		var x := luft
		for j in SPALTEN.size():
			var n: int = SPALTEN[j][1]
			var ist: String = _blatt.get(i * 10 + j, " ".repeat(n))
			for k in n:
				var y := kopf + i * zh + zh * 0.10
				var hh := zh * 0.80
				_r(x + 0.6, y, zelle - 1.2, hh, Color(0.045, 0.047, 0.051))
				if ist[k] != " ":
					var col := GELB if j in [0, 4] else (ROT if j == 5 and ist.begins_with("SIGNAL") else WEISS)
					_t(ist[k], x, y + hh * 0.84, hh * 0.92, col, null, HORIZONTAL_ALIGNMENT_CENTER, zelle)
				_r(x + 0.6, y + hh * 0.49, zelle - 1.2, maxf(1.0, hh * 0.035), Color(0.008, 0.008, 0.009))
				x += zelle
			x += luft


func _gleis(g: int, w: float, h: float) -> void:
	var z := ort.zug_auf(g)
	_r(0, 0, w, h, Color(0.012, 0.045, 0.115))
	_r(0, 0, h * 0.52, h, Color(0.9, 0.9, 0.88))
	_t(str(g), 0, h * 0.80, h * 0.80, Color(0.012, 0.045, 0.115), null, HORIZONTAL_ALIGNMENT_CENTER, h * 0.52)
	if z == null:
		return
	var x := h * 0.62
	_t(ort.zeit_text(z.plan), x, h * 0.30, h * 0.30, GELB)
	_t(z.nummer, 0, h * 0.28, h * 0.22, WEISS, null, HORIZONTAL_ALIGNMENT_RIGHT, w - h * 0.10)
	_t(z.ziel, x, h * 0.66, h * 0.36, WEISS)
	var i := ort.lage_text(z)
	if i != "" and fmod(ort.spielzeit(), 8.0) < 4.0: # Meldung und Weg wechseln sich ab
		_t(i, x, h * 0.88, h * 0.16, GRUEN if i == "Zug steht bereit" else GELB, normal)
	else:
		_t("über " + z.via, x, h * 0.88, h * 0.15, Color(0.75, 0.82, 0.92), normal, HORIZONTAL_ALIGNMENT_LEFT, w - x - h * 0.06)


func _bruecke(i: int, w: float, h: float) -> void:
	for k in 2:
		var g := 2 + i * 2 + k
		var z := ort.zug_auf(g)
		var y := h * 0.5 * k
		_t(str(g), w * 0.03, y + h * 0.36, h * 0.40, GELB)
		if z:
			_t(z.ziel, w * 0.16, y + h * 0.27, h * 0.24)
			_t(ort.zeit_text(z.plan) + "  " + z.nummer, w * 0.16, y + h * 0.42, h * 0.12, GRAU, normal)
	_r(0, h * 0.495, w, h * 0.01, GRAU)


func _automat(w: float, h: float) -> void:
	_r(0, 0, w, h, Color(0.01, 0.07, 0.09))
	_r(0, 0, w, h * 0.16, Color(0.80, 0.47, 0.03))
	_t("Fahrkarten", w * 0.04, h * 0.125, h * 0.125, Color(0.02, 0.03, 0.04))
	var l := ort.abfahrten()
	for i in mini(5, l.size()):
		var y := h * (0.20 + i * 0.135)
		var an: bool = ort.karte > 0 and l[i].gleis == ort.karte
		_r(w * 0.04, y, w * 0.92, h * 0.115, Color(0.04, 0.22, 0.27) if not an else Color(0.05, 0.45, 0.22))
		_t(l[i].ziel, w * 0.07, y + h * 0.088, h * 0.088)
		_t("%s  Gleis %d" % [l[i].zeit, l[i].gleis], 0, y + h * 0.082, h * 0.065, GELB, null, HORIZONTAL_ALIGNMENT_RIGHT, w * 0.93)
	_mitte("Knopf drücken, die nächste Fahrt wird gedruckt", h * 0.945, h * 0.05, WEISS, normal)


func _info(w: float, h: float) -> void:
	_passt(StadtBahnhof.stadt + " Central", w * 0.04, h * 0.16, h * 0.15, w * 0.92, GELB)
	var l := ort.abfahrten()
	for i in mini(6, l.size()):
		var y := h * (0.31 + i * 0.12)
		_t(l[i].zeit, w * 0.04, y, h * 0.10, WEISS)
		_t(l[i].ziel, w * 0.22, y, h * 0.10, WEISS)
		_t(str(l[i].gleis), 0, y, h * 0.10, GELB, null, HORIZONTAL_ALIGNMENT_RIGHT, w * 0.94)


func _schalter(i: int, w: float, h: float) -> void:
	_t(str(i + 1), w * 0.03, h * 0.82, h * 0.92, GELB)
	_t(["Fahrkarten", "Reservierung", "Auskunft", "Gruppen"][i % 4], w * 0.24, h * 0.52, h * 0.42)
	_t("geöffnet" if i < 3 else "Pause", w * 0.24, h * 0.86, h * 0.26, GRUEN if i < 3 else ROT)


func _netz(w: float, h: float) -> void:
	_r(0, 0, w, h, Color(0.90, 0.89, 0.84))
	var tief := Color(0.03, 0.09, 0.12)
	_t("Streckennetz", w * 0.03, h * 0.105, h * 0.085, tief)
	var m := Vector2(w * 0.47, h * 0.50)
	for q: Array in [["Nizza", 0.86, 0.90, Color(0.75, 0.30, 0.12), ["Avignon", "Marseille"]], ["Paris", 0.36, 0.16, Color(0.02, 0.42, 0.50), ["Dijon"]], ["Straßburg", 0.88, 0.14, Color(0.80, 0.50, 0.04), ["Belfort", "Colmar"]],
			["Bordeaux", 0.07, 0.84, Color(0.45, 0.06, 0.10), ["Limoges"]], ["Saint-Malo", 0.05, 0.30, Color(0.10, 0.36, 0.18), ["Tours", "Rennes"]], ["Annecy", 0.92, 0.52, Color(0.12, 0.20, 0.45), ["Lac-Bleu", "Genf"]]]:
		var e := Vector2(w * q[1], h * q[2])
		var knick := Vector2(m.x + signf(e.x - m.x) * absf(e.y - m.y), e.y) if absf(e.x - m.x) > absf(e.y - m.y) else Vector2(e.x, m.y + signf(e.y - m.y) * absf(e.x - m.x))
		_c.draw_polyline(PackedVector2Array([m, knick, e]), q[3], h * 0.018, true)
		var n: int = q[4].size()
		for i in n:
			var u := (i + 1.0) / (n + 1.0)
			var l1 := m.distance_to(knick)
			var l2 := knick.distance_to(e)
			var d := u * (l1 + l2)
			var p := m.lerp(knick, d / maxf(l1, 1.0)) if d < l1 else knick.lerp(e, (d - l1) / maxf(l2, 1.0))
			_c.draw_circle(p, h * 0.014, Color.WHITE)
			_t(q[4][i], p.x + h * 0.02, p.y - h * 0.02, h * 0.045, tief, normal)
		_c.draw_circle(e, h * 0.026, q[3])
		_t(q[0], e.x - w * 0.05, e.y - h * 0.045, h * 0.075, tief)
	_c.draw_circle(m, h * 0.05, tief)
	_c.draw_circle(m, h * 0.03, Color.WHITE)
	_t(StadtBahnhof.stadt, m.x - h * 0.19, m.y + h * 0.27, h * 0.075 * minf(1.0, 14.0 / maxi(StadtBahnhof.stadt.length(), 1)), tief, null, HORIZONTAL_ALIGNMENT_CENTER, h * 0.38)


func _im_zug(z: BahnZug, w: float, h: float) -> void:
	if z == null:
		return
	_r(0, 0, w, h, Color(0.008, 0.035, 0.050))
	_r(0, 0, w, h * 0.24, Color(0.012, 0.085, 0.105))
	_t(z.nummer, w * 0.03, h * 0.19, h * 0.17, GELB)
	_t(ort.zeit_text(ort.spielzeit()), 0, h * 0.19, h * 0.17, WEISS, null, HORIZONTAL_ALIGNMENT_RIGHT, w * 0.97)
	_t("nach " + z.ziel, w * 0.03, h * 0.48, h * 0.22)
	if z.stand == BahnZug.Lage.STEHT:
		_t("Abfahrt " + ort.zeit_text(z.plan), w * 0.03, h * 0.72, h * 0.16, GRUEN)
	else:
		_passt("Nächster Halt  " + StadtBahnhof.stadt, w * 0.03, h * 0.72, h * 0.16, w * 0.94, WEISS)
	_t("%d km/h" % roundi(absf(z.v) * 3.6), w * 0.03, h * 0.93, h * 0.15, GRAU)


func _pult(i: int, w: float, h: float) -> void:
	var z := ort.spieler.zug if ort.spieler and ort.spieler.zug else ort.zug_auf(2)
	var m := Vector2(w, h) / 2.0
	var r := minf(w, h) * 0.42
	match i:
		0:
			var top := maxf(z.vmax * 1.1, 60.0)
			for k in 13:
				var a := deg_to_rad(135.0 + 270.0 * k / 12.0)
				_c.draw_line(m + Vector2(cos(a), sin(a)) * r * 0.86, m + Vector2(cos(a), sin(a)) * r, WEISS, h * 0.012)
				if k % 2 == 0:
					var q := m + Vector2(cos(a), sin(a)) * r * 0.68
					_t(str(roundi(top * k / 12.0 / 10.0) * 10), q.x - r * 0.3, q.y + r * 0.08, r * 0.20, WEISS, normal, HORIZONTAL_ALIGNMENT_CENTER, r * 0.6)
			var z_ := deg_to_rad(135.0 + 270.0 * clampf(absf(z.v) * 3.6 / top, 0.0, 1.0))
			_c.draw_line(m, m + Vector2(cos(z_), sin(z_)) * r * 0.90, GELB, h * 0.022)
			_c.draw_circle(m, r * 0.09, GELB)
			_t("%d" % roundi(absf(z.v) * 3.6), 0, m.y + r * 0.62, r * 0.42, WEISS, null, HORIZONTAL_ALIGNMENT_CENTER, w)
		1:
			_t("KRAFT", w * 0.08, h * 0.20, h * 0.13, GRAU)
			_r(w * 0.08, h * 0.27, w * 0.84, h * 0.16, Color(0.04, 0.06, 0.08))
			_r(w * 0.08, h * 0.27, w * 0.84 * maxf(0.0, z.fahrstufe), h * 0.16, GRUEN)
			_t("BREMSE", w * 0.08, h * 0.64, h * 0.13, GRAU)
			_r(w * 0.08, h * 0.71, w * 0.84, h * 0.16, Color(0.04, 0.06, 0.08))
			_r(w * 0.08, h * 0.71, w * 0.84 * maxf(0.0, -z.fahrstufe), h * 0.16, ROT)
		2:
			var rot: bool = ort.gesperrt.has(z.gleis)
			_t("SIGNAL", w * 0.08, h * 0.22, h * 0.14, GRAU)
			_c.draw_circle(Vector2(w * 0.30, h * 0.58), h * 0.18, ROT if rot else GRUEN)
			_t("HALT" if rot else "FAHRT", w * 0.48, h * 0.65, h * 0.22, ROT if rot else GRUEN)
		3:
			_t(z.nummer + "  " + z.ziel, w * 0.06, h * 0.24, h * 0.17, GELB)
			_t(ort.zeit_text(ort.spielzeit()), w * 0.06, h * 0.50, h * 0.20)
			_t("Türen " + ("offen" if z.tueren_offen else "zu"), w * 0.06, h * 0.72, h * 0.14, GELB if z.tueren_offen else GRUEN)
			var d := ort.naechster_halt(z)
			_t("Halt in %d m" % roundi(d) if d < 3000.0 else "Strecke frei", w * 0.06, h * 0.92, h * 0.14, GRAU)
