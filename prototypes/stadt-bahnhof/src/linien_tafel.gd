class_name LinienTafel
extends BahnTafel
## Anzeigen der kleinen Bahnhöfe und der Linienzüge. Alle Tafeln zeigen die Station, an der die Figur gerade ist.

var _netzbild: Array = []


func setup(o: StadtBahnhof) -> void:
	ort = o
	normal = ThemeDB.fallback_font
	schmal = load("res://assets/schrift/BebasNeue.ttf")
	for h: BahnHalt in (o as Bahnlinie).halte_alle():
		for b in h.baue:
			for n: String in b.parts:
				if n.begins_with("anz_"):
					_anschluss(n.substr(4), b.parts[n], "")
	for z in o.zuege:
		for w in z.wagen:
			for m: MeshInstance3D in w.modell.find_children("anz_*", "MeshInstance3D", true, false):
				_anschluss(String(m.name).substr(4), m, str(z.gleis))
	_liste = seiten.values()


func _klappern(_dt: float) -> void:
	pass


func _malen(p: Dictionary) -> void:
	if p.art == "linie":
		_c = p.c
		_r(0, 0, _c.size.x, _c.size.y, BG)
		_info(_c.size.x, _c.size.y)
		return
	if p.art == "bruecke" or p.art == "abfahrt" or p.art == "abfahrt2":
		_c = p.c
		_r(0, 0, _c.size.x, _c.size.y, BG)
		_info(_c.size.x, _c.size.y)
		return
	super(p)


func _gleis(g: int, w: float, h: float) -> void:
	var o := ort as Bahnlinie
	_r(0, 0, w, h, Color(0.012, 0.045, 0.115))
	_r(0, 0, h * 0.52, h, Color(0.9, 0.9, 0.88))
	_t(str(g), 0, h * 0.80, h * 0.80, Color(0.012, 0.045, 0.115), null, HORIZONTAL_ALIGNMENT_CENTER, h * 0.52)
	var l := o.abfahrten().filter(func(q: Dictionary) -> bool: return q.gleis == g)
	if l.is_empty():
		return
	var q: Dictionary = l[0]
	var x := h * 0.62
	var minuten := floori(q.in / 60.0)
	_t(q.nr, x, h * 0.28, h * 0.27, GELB)
	_t("fährt ein" if q.info == "FÄHRT EIN" else "steht bereit" if q.info == "BEREIT" else "in %d min" % maxi(1, minuten), 0, h * 0.28, h * 0.25, GRUEN if q.info != "" else WEISS, null, HORIZONTAL_ALIGNMENT_RIGHT, w - h * 0.10)
	_passt(q.ziel, x, h * 0.66, h * 0.38, w - x - h * 0.08, WEISS)
	var dann: Dictionary = l[1] if l.size() > 1 else {}
	if dann and fmod(ort.spielzeit(), 8.0) < 4.0:
		_t("danach %s %s" % [dann.nr, dann.ziel], x, h * 0.88, h * 0.15, Color(0.75, 0.82, 0.92), normal, HORIZONTAL_ALIGNMENT_LEFT, w - x - h * 0.06)
	else:
		_t(("über " if q.via != "ohne Halt" else "") + q.via, x, h * 0.88, h * 0.15, Color(0.75, 0.82, 0.92), normal, HORIZONTAL_ALIGNMENT_LEFT, w - x - h * 0.06)


func _info(w: float, h: float) -> void:
	var o := ort as Bahnlinie
	_passt(o.titel_von(o.hier()), w * 0.04, h * 0.16, h * 0.14, w * 0.70, GELB)
	_t(ort.zeit_text(ort.spielzeit()), 0, h * 0.16, h * 0.13, WEISS, null, HORIZONTAL_ALIGNMENT_RIGHT, w * 0.96)
	var l := ort.abfahrten()
	for i in mini(6, l.size()):
		var y := h * (0.31 + i * 0.12)
		_t(l[i].zeit, w * 0.04, y, h * 0.10, WEISS)
		_t(l[i].nr, w * 0.22, y, h * 0.10, GELB)
		_passt(l[i].ziel, w * 0.38, y, h * 0.10, w * 0.46, WEISS)
		_t(str(l[i].gleis), 0, y, h * 0.10, GELB, null, HORIZONTAL_ALIGNMENT_RIGHT, w * 0.94)


func _automat(w: float, h: float) -> void:
	_r(0, 0, w, h, Color(0.01, 0.07, 0.09))
	_r(0, 0, w, h * 0.16, Color(0.80, 0.47, 0.03))
	_t("Fahrkarten", w * 0.04, h * 0.125, h * 0.125, Color(0.02, 0.03, 0.04))
	var l := ort.abfahrten()
	for i in mini(5, l.size()):
		var y := h * (0.20 + i * 0.135)
		var an: bool = ort.karte > 0 and i == (ort as Bahnlinie)._takt_nr
		_r(w * 0.04, y, w * 0.92, h * 0.115, Color(0.04, 0.22, 0.27) if not an else Color(0.05, 0.45, 0.22))
		_passt("%s  %s" % [l[i].nr, l[i].ziel], w * 0.07, y + h * 0.088, h * 0.085, w * 0.52)
		_t("%s  Gleis %d" % [l[i].zeit, l[i].gleis], 0, y + h * 0.082, h * 0.062, GELB, null, HORIZONTAL_ALIGNMENT_RIGHT, w * 0.93)
	_mitte("Knopf drücken, die nächste Fahrt wird gedruckt", h * 0.945, h * 0.05, WEISS, normal)


func _im_zug(z: BahnZug, w: float, h: float) -> void:
	if z == null:
		return
	var l := z as LinienZug
	var o := ort as Bahnlinie
	_r(0, 0, w, h, Color(0.008, 0.035, 0.050))
	_r(0, 0, w, h * 0.24, Color(0.012, 0.085, 0.105))
	_t(z.nummer, w * 0.03, h * 0.19, h * 0.17, GELB)
	_t(ort.zeit_text(ort.spielzeit()), 0, h * 0.19, h * 0.17, WEISS, null, HORIZONTAL_ALIGNMENT_RIGHT, w * 0.97)
	_passt("nach " + z.ziel, w * 0.03, h * 0.48, h * 0.20, w * 0.94, WEISS)
	if l.station:
		_passt(o.titel_von(l.station.ort), w * 0.03, h * 0.72, h * 0.16, w * 0.94, GRUEN)
	else:
		_passt("Nächster Halt  " + o.titel_von(l.fahrweg.naechster(l.s, -8.0 if l._gerade_weg() else 0.5)[0].ort), w * 0.03, h * 0.72, h * 0.15, w * 0.94, WEISS)
	_t("%d km/h" % roundi(absf(z.v) * 3.6), w * 0.03, h * 0.93, h * 0.15, GRAU)
