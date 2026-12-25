class_name StadtBahnhof
extends StadtZentrum
## Hauptbahnhof der Stadt: Empfangsgebäude, Gleishalle, Güterbereich und acht Gleise mit fahrenden Zügen. Alles Bedienbare
## läuft über E. Koordinaten: x Osten, y Norden (Gebäude y 0..20, Gleise y 28..80), z hoch; Bahnsteig und Straße z = 0.

static var stadt: String = JSON.parse_string(FileAccess.get_file_as_string("res://src/stadt.json")).name ## einzige Quelle des Stadtnamens
## Gleis: Titel, Verband, Mitte, hält, erste Abfahrt in Minuten, Zeit im Tunnel, Richtung, Ziele [Nummer, Ziel, über]
const ZUEGE := {
	1: ["Regionalzug", ["regio_kopf", "regio_mitte", "-regio_kopf"], true, 2, 35.0, 1, [["RE 4213", "Tours", "Vichy, Bourges"], ["RE 4219", "Lac-Bleu", "Roanne, Annecy"], ["RE 4231", "Nevers", "Moulins"]]],
	2: ["Éclair", ["eclair_kopf", "eclair_mitte", "eclair_bar", "eclair_mitte", "-eclair_kopf"], true, 1, 45.0, -1, [["ECL 604", "Paris", "Dijon"], ["ECL 618", "Nizza", "Avignon, Marseille"], ["ECL 622", "Straßburg", "Belfort, Colmar"]]],
	3: ["Schnellzug", ["elok", "wagen", "wagen", "-wagen", "wagen"], true, 4, 40.0, 1, [["EC 91", "Bordeaux", "Limoges"], ["EC 97", "Annecy", "Genf"], ["EC 73", "Marseille", "Valence, Avignon"]]],
	4: ["Regionalzug", ["regio_kopf", "-regio_kopf"], true, 3, 50.0, -1, [["RB 805", "Vichy", "alle Halte"], ["RB 811", "Moulins", "alle Halte"]]],
	5: ["Dampfsonderzug", ["dampflok", "tender", "salon", "speise", "-salon"], true, 5, 55.0, 1, [["D 1898", "Saint-Malo", "Tours, Rennes"], ["D 1898", "Colmar", "Belfort"]]],
	6: ["Güterzug", ["diesel", "container_a", "container_b", "kessel", "schuettgut", "holz", "schiebewand", "container_a", "kessel"], false, 1, 60.0, -1, [["GZ 50412", "Le Havre", "Hafenbahn"]]],
}

var haus: BahnhofBau
var gleis: BahnGleis
var bauten: Array[BahnhofBau] = []
var zuege: Array[BahnZug] = []
var spieler: BahnSpieler
var tafel: BahnTafel
var umfeld: BahnUmfeld
var kran: BahnKran
var punkte: Array[Dictionary] = [] ## Sitzplätze und Tastenfelder zum Anvisieren
var gesperrt := {} ## Gleise, deren Signale das Stellwerk auf Halt gelegt hat
var karte := 0 ## Gleis der gezogenen Fahrkarte
var tageszeit := 0.0 ## Spielzeit in Sekunden seit Mitternacht
var _gitter := {} ## Raster der festen Punkte
var _tore := {}
var _treppen: Array[Dictionary] = []
var _uhren: Array = []
var _lauf := 0.0
var _modellzug: Array[Node3D] = []
var _lampe_an := true
var _ansage := 0.0


func _ready() -> void:
	base()
	room_probes = false
	var t := Time.get_time_dict_from_system()
	tageszeit = t.hour * 3600.0 + t.minute * 60.0 + t.second
	for n: String in ["bahnhof_haus", "bahnhof_gleise", "bahnhof_gelaende"]:
		var b := BahnhofBau.new()
		add_child(b)
		b.load_from(self, n)
		bauten.append(b)
	haus = bauten[0]
	gleis = BahnGleis.new()
	add_child(gleis)
	gleis.aufbauen(bauten[2])
	umfeld = BahnUmfeld.new(self)
	umfeld.aufbauen()
	row._flush()
	BahnLast.oertlich(self)
	_mood()
	_probes()
	_figur()
	_fuhrpark()
	_punkte()
	_tueren()
	_knoepfe()
	_rolltreppen()
	_uhren_finden()
	for b in bauten:
		for e: Dictionary in b.data.get("aufzuege", []):
			var a := BahnAufzug.new()
			add_child(a)
			a.aufstellen(self, b, e)
	_raster()
	kran = BahnKran.new()
	add_child(kran)
	kran.aufstellen(self, bauten[2])
	tafel = BahnTafel.new()
	add_child(tafel)
	tafel.setup(self)
	var h := BahnKlang.loop_at(haus, "halle", 60.0, 14.0)
	h.position = v(0, 10, 5)
	h.volume_db = -20.0
	h.play()
	BahnLast.sparen(self)


# --- Licht -----------------------------------------------------------------------------------------------------------
func _mood() -> void:
	var e := env.environment
	e.sdfgi_enabled = false
	e.fog_density = 0.00012
	e.fog_aerial_perspective = 0.7
	e.ssao_radius = 1.6
	e.ssao_intensity = 3.0
	e.ssao_power = 1.7
	e.ssil_radius = 6.0
	e.ssil_intensity = 1.1
	e.glow_intensity = 0.2
	e.glow_bloom = 0.0
	e.glow_hdr_threshold = 1.5
	e.adjustment_contrast = 1.12
	e.adjustment_saturation = 1.08
	sun.light_color = Color(1.0, 0.89, 0.74)
	sun.light_energy = 3.6
	sun.directional_shadow_max_distance = 150.0
	var up := deg_to_rad(31)
	sun.look_at_from_position(Vector3(-0.62 * cos(up), sin(up), 0.785 * cos(up)) * 50.0, Vector3.ZERO)


## Spiegelsonden mit eigenem Raumlicht je Raum: x0, y0, z0, x1, y1, z1, Helligkeit, Augenhöhe.
func _probes() -> void:
	for q: Array in [[-17.6, 0.3, 0.02, 0.0, 19.6, 16.2, 0.62, 4.0], [0.0, 0.3, 0.02, 17.6, 19.6, 16.2, 0.62, 4.0],
			[-44.4, 0.55, 0.02, -31.1, 8.4, 4.5, 0.5, 1.7], [-30.9, 0.55, 0.02, -18.0, 9.9, 4.5, 0.55, 1.7], [-36.0, 10.1, 0.02, -18.0, 13.5, 4.5, 0.5, 1.7],
			[-33.3, 13.7, 0.02, -18.0, 19.4, 4.5, 0.5, 1.7], [-44.4, 8.6, 0.02, -36.0, 19.4, 3.0, 0.5, 1.5],
			[18.0, 0.55, 0.02, 31.5, 9.9, 4.5, 0.55, 1.7], [31.7, 0.55, 0.02, 44.4, 9.9, 4.5, 0.5, 1.7], [18.0, 10.2, 0.02, 44.4, 13.5, 4.5, 0.5, 1.7],
			[18.0, 13.7, 0.02, 27.0, 19.4, 4.5, 0.55, 1.7], [27.2, 13.7, 0.02, 36.0, 19.4, 4.5, 0.55, 1.7], [36.2, 13.7, 0.02, 44.4, 19.4, 4.5, 0.55, 1.7],
			[118.5, 77.5, -0.7, 155.5, 93.5, 8.0, 0.5, 2.0], [-102.3, 85.3, 2.35, -93.7, 89.7, 5.0, 0.55, 1.6]]:
		_room(q[0], q[1], q[2], q[3], q[4], q[5], q[6], q[7])


func _room(x0: float, y0: float, z0: float, x1: float, y1: float, z1: float, light: float, eye_z: float) -> void:
	var p := ReflectionProbe.new()
	p.position = (v(x0, y0, z0) + v(x1, y1, z1)) / 2.0
	p.size = (v(x1, y1, z1) - v(x0, y0, z0)).abs() + Vector3(0.6, 0.1, 0.6)
	p.origin_offset = Vector3(0, z0 + eye_z - p.position.y, 0)
	p.box_projection = true
	p.ambient_mode = ReflectionProbe.AMBIENT_COLOR
	p.ambient_color = Color(1.0, 0.95, 0.87)
	p.ambient_color_energy = light
	p.max_distance = 90.0
	p.enable_shadows = true
	p.blend_distance = 0.4
	add_child(p)


# --- Figur, Meldungen, Uhrzeit ---------------------------------------------------------------------------------------------
func _figur() -> void:
	spieler = BahnSpieler.new()
	spieler.ort = self
	player = spieler
	add_child(spieler)
	spieler.position = v(0.0, -14.0, 0.05)
	spieler.eye.attributes = _exposure()
	spieler.eye.far = 6000.0
	spieler.hud.say("Willkommen am Bahnhof %s. H zeigt die Tasten." % stadt, 7)


func say(t: String, s := 5.0) -> void:
	if spieler:
		spieler.hud.say(t, s)


func auge() -> Vector3:
	var c := get_viewport().get_camera_3d()
	return c.global_position if c else Vector3.ZERO


func spielzeit() -> float:
	return tageszeit


static func zeit_text(s: float) -> String:
	var m := floori(fposmod(s, 86400.0) / 60.0)
	return "%02d:%02d" % [m / 60, m % 60]


# --- Züge ---------------------------------------------------------------------------------------------------------------------
func _fuhrpark() -> void:
	for g: int in ZUEGE:
		var q: Array = ZUEGE[g]
		var z := BahnZug.new()
		z.name = "Zug%d" % g
		z.titel = q[0]
		add_child(z)
		z.haelt = q[2]
		z.fern = q[4]
		z.richtung = q[5]
		z.sinn = q[5] # die Lok steht vorn
		z.aufstellen(self, g, q[1], 0.0 if q[2] else -float(q[5]) * 160.0)
		z.set_meta("ziele", q[6])
		z.set_meta("nr", 0)
		_ziel(z)
		z.plan = (floorf(tageszeit / 60.0) + q[3]) * 60.0
		z.warte = z.plan - tageszeit
		z.faellig = false
		if z.haelt:
			z.tueren(true)
		z.angekommen.connect(_an)
		z.abgefahren.connect(_ab)
		zuege.append(z)
	var r := BahnZug.new() # Rangiereinheit im Güterbahnhof: fährt nur, wer sich selbst hineinsetzt
	r.name = "Rangierzug"
	r.titel = "Rangierlok"
	add_child(r)
	r.haelt = false
	r.nummer = "RA 7"
	r.ziel = "Güterbahnhof"
	r.via = stadt
	r.aufstellen(self, 7, ["rangier", "-schuettgut", "schuettgut", "-kessel", "holz"], 62.0)
	r.schranke = [-187.0, 187.0]
	r.warte = INF
	zuege.append(r)
	var w := BahnWagen.new() # Lok in der Werkstatt
	add_child(w)
	w.setup("elok")
	w.global_transform = BahnGleis.lage(8, 134.0)
	var b := StaticBody3D.new()
	w.add_child(b)
	for k: Array in w.d.kasten:
		var c := CollisionShape3D.new()
		var f := BoxShape3D.new()
		f.size = Vector3(k[3] - k[0], k[5] - k[2], k[4] - k[1]).abs()
		c.shape = f
		c.position = BahnWagen.v((k[0] + k[3]) / 2.0, (k[1] + k[4]) / 2.0, (k[2] + k[5]) / 2.0)
		b.add_child(c)
	for x: float in [16.0, 41.5, 54.5]: # Tragwagen unter dem Kran
		var t := BahnWagen.new()
		add_child(t)
		t.setup("container_b" if x > 50.0 else "container_a")
		t.global_transform = BahnGleis.lage(8, -x)
		gleis._kasten(t.global_transform.translated_local(Vector3(0, 2.0, 0)), Vector3(2.5, 3.8, 13.6))


func _ziel(z: BahnZug) -> void:
	var l: Array = z.get_meta("ziele")
	var q: Array = l[int(z.get_meta("nr")) % l.size()]
	z.nummer = q[0]
	z.ziel = q[1]
	z.via = q[2]


func neue_fahrt(z: BahnZug) -> void:
	if not z.has_meta("ziele"):
		return
	z.set_meta("nr", int(z.get_meta("nr")) + 1)
	_ziel(z)
	z.faellig = z.haelt
	z.plan = (ceilf((tageszeit + z.fern + 75.0) / 60.0) + 1.0) * 60.0


func standzeit(z: BahnZug) -> float:
	return maxf(25.0, z.plan - tageszeit)


func zug_auf(g: int) -> BahnZug:
	for z in zuege:
		if z.gleis == g:
			return z
	return null


func darf_fahren(z: BahnZug) -> bool:
	return not gesperrt.has(z.gleis)


## Weg bis zum nächsten Halt vor der Zugspitze: x Meter, y = 1 am Bahnsteig, 0 vor rotem Signal.
func halt_vor(z: BahnZug, spitze: float) -> Vector2:
	var r := float(z.richtung)
	var out := Vector2(INF, 0)
	if z.faellig and z.s * r < 0.6:
		out = Vector2(maxf(0.0, -z.s * r), 1)
	if gesperrt.has(z.gleis):
		for p: float in [-BahnGleis.SIGNALE[1], BahnGleis.SIGNALE[0]]:
			var d := p - 3.0 - spitze * r
			if d > -0.5 and d < out.x:
				out = Vector2(maxf(0.0, d), 0)
	return out


func naechster_halt(z: BahnZug) -> float:
	var d := -z.s * z.richtung
	return d if d > 0.5 else 9999.0


func lage_text(z: BahnZug) -> String:
	if gesperrt.has(z.gleis):
		return "Signal Halt"
	match z.stand:
		BahnZug.Lage.STEHT:
			return "Zug steht bereit" if z.haelt and absf(z.s) < 12.0 else ""
		BahnZug.Lage.SCHLIESST:
			return "Abfahrt"
	return "Zug fährt ein" if z.faellig and naechster_halt(z) < 420.0 else ""


func abfahrten() -> Array:
	var out := []
	for z in zuege:
		if z.gleis > 5:
			continue
		out.append({"t": z.plan, "zeit": zeit_text(z.plan), "nr": z.nummer, "ziel": z.ziel, "via": z.via, "gleis": z.gleis, "info": {"Zug steht bereit": "BEREIT", "Zug fährt ein": "FÄHRT EIN", "Abfahrt": "ABFAHRT", "Signal Halt": "SIGNAL HALT"}.get(lage_text(z), "")})
	out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.t < b.t)
	return out


func _an(z: BahnZug) -> void:
	if an_bord(z):
		say("%s. Der Zug hält einige Minuten, dann geht es weiter nach %s." % [stadt, z.ziel], 7)
	elif _am_bahnhof():
		durchsage("Auf Gleis %d steht %s nach %s zur Abfahrt um %s bereit." % [z.gleis, z.nummer, z.ziel, zeit_text(z.plan)])


func _ab(z: BahnZug) -> void:
	if an_bord(z):
		say("%s nach %s fährt ab. Nächster Halt: %s, nach einer Runde durch die Tunnel." % [z.nummer, z.ziel, stadt], 8)


func _am_bahnhof() -> bool:
	var p := spieler.global_position
	return absf(p.x) < 80.0 and -p.z > -6.0 and -p.z < 68.0


func durchsage(t: String) -> void:
	if tageszeit < _ansage:
		return
	_ansage = tageszeit + 12.0
	BahnKlang.play(spieler.eye, "ansage", -13.0, 60.0)
	say(t, 8)


func wagen_bei(p: Vector3) -> BahnWagen:
	for z in zuege:
		if z.wagen[0].global_position.distance_to(p) > z.laenge + 25.0:
			continue
		var w := z.an_bord_wagen(p)
		if w:
			return w
	return null


func an_bord(z: BahnZug) -> bool:
	if spieler == null:
		return false
	if spieler.mode != BahnSpieler.Mode.GEHEN:
		return spieler.zug == z
	return spieler._wagen != null and spieler._wagen.get_parent() == z


## Vom Führerstand zurück an den Fahrplan.
func uebergeben(z: BahnZug) -> void:
	z.hand = false
	z.fuehrer = null
	z.fahrstufe = 0.0
	if z.gleis == 7:
		z.stand = BahnZug.Lage.STEHT
		z.warte = INF
		z.v = 0.0
		return
	if absf(z.v) > 0.1:
		z.richtung = int(signf(z.v))
		z.richtungslicht()
		z.stand = BahnZug.Lage.FAEHRT
	else:
		z.stand = BahnZug.Lage.STEHT
		z.plan = (ceilf(tageszeit / 60.0) + 1.0) * 60.0
		z.warte = z.plan - tageszeit
	z.faellig = z.haelt and z.s * z.richtung < -1.0


## Wer im Gleis steht, wird vor dem Zug zur Seite gebracht.
func _gefahr() -> void:
	if spieler.mode != BahnSpieler.Mode.GEHEN or spieler._wagen:
		return
	var p := spieler.global_position
	for z in zuege:
		if absf(z.v) < 0.8:
			continue
		var r := signf(z.v)
		var t := BahnGleis.lage_y(z.y, z.s + r * z.laenge / 2.0)
		var q := t.affine_inverse() * p
		var vorn := -q.z * r
		if absf(q.x) < 1.75 and q.y < 1.5 and q.y > -1.0:
			if vorn > 0.0 and vorn < 90.0 and tageszeit > float(z.get_meta("horn", 0.0)):
				z.set_meta("horn", tageszeit + 6.0)
				z.pfiff()
			if vorn > -2.0 and vorn < 0.9 + absf(z.v) * 0.12:
				var x := clampf(p.x, -72.0, 72.0)
				spieler.global_position = v(x, 22.6 if z.gleis < 3 else (39.8 if z.gleis < 4 else 57.6), 0.05) if z.gleis < 6 else v(clampf(p.x, -60.0, 60.0), 84.0, 0.05)
				spieler.velocity = Vector3.ZERO
				say("Das war knapp! Auf den Gleisen fahren Züge. Über die Brücke kommst du sicher hinüber.", 6)


# --- Blickziele ------------------------------------------------------------------------------------------------------------------
func _punkte() -> void:
	for b in bauten:
		for s: Dictionary in b.data.get("sitze", []):
			var p := BahnhofBau.at(s.p)
			punkte.append({"p": p + Vector3.UP * 0.10, "r": 0.42, "text": "Hinsetzen", "sitz": p, "dreh": deg_to_rad(float(s.dreh)) + PI})


func _raster() -> void:
	for q in punkte:
		if q.has("w"):
			continue
		var k := Vector2i(floori(q.p.x / 4.0), floori(q.p.z / 4.0))
		if not _gitter.has(k):
			_gitter[k] = []
		_gitter[k].append(q)


func punkte_bei(p: Vector3) -> Array:
	var out := []
	var k := Vector2i(floori(p.x / 4.0), floori(p.z / 4.0))
	for i in 3:
		for j in 3:
			out.append_array(_gitter.get(k + Vector2i(i - 1, j - 1), []))
	for q in punkte:
		if q.has("w") and (q.w as Node3D).global_position.distance_to(p) < 4.0:
			out.append(q)
	for z in zuege:
		if z.wagen[0].global_position.distance_to(p) < z.laenge + 20.0:
			out.append_array(z.punkte)
	return out


# --- Automatiktüren ------------------------------------------------------------------------------------------------------------------
func _tueren() -> void:
	for b in bauten:
		for g: String in b.gruppen:
			if g.begins_with("tuer"):
				var l: Array = b.gruppen[g]
				_tore[g] = {"teile": l, "mitte": BahnhofBau.at((l[0].get_meta("teil") as Dictionary).mitte), "a": 0.0}


func _tore_laufen(dt: float) -> void:
	var p := spieler.global_position
	for g: String in _tore:
		var d: Dictionary = _tore[g]
		var rel: Vector3 = p - d.mitte
		var a := move_toward(d.a, 1.0 if Vector2(rel.x, rel.z).length() < 3.2 and absf(rel.y) < 2.0 else 0.0, dt / 0.8)
		if a != d.a:
			d.a = a
			for t: BahnTeil in d.teile:
				t.set_amount(smoothstep(0.0, 1.0, a))


# --- Rolltreppen --------------------------------------------------------------------------------------------------------------------------
const STUFE := 0.4
const LAUF := 0.52


func _rolltreppen() -> void:
	for b in bauten:
		for r: Dictionary in b.data.get("rolltreppen", []):
			var t := Transform3D(Basis(Vector3.UP, deg_to_rad(r.dreh)), BahnhofBau.at(r.p))
			var weg := float(r.run) + 2.0 * float(r.flat) - 0.72
			var lagen := []
			for i in int(weg / STUFE) + 1:
				lagen.append(t)
			var g := BahnhofBau.stapel(bauten[2].meshes.stufe, lagen)
			g.visibility_range_end = 60.0
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			g.custom_aabb = t * AABB(Vector3(-1, -1, -weg - 1), Vector3(2, float(r.h) + 2, weg + 2))
			add_child(g)
			var l := func(y: float, z: float) -> Vector3: return t * Vector3(0, z, -y)
			var f: float = r.flat
			b.ramp(l.call(-0.05, 0.0), l.call(f, 0.0), 1.0)
			b.ramp(l.call(f, 0.0), l.call(f + float(r.run), r.h), 1.0)
			b.ramp(l.call(f + float(r.run), r.h), l.call(f * 2.0 + float(r.run), r.h), 1.0)
			var ton := BahnKlang.loop_at(g, "rolltreppe", 16.0, 2.5)
			ton.position = l.call(1.0, 0.5)
			ton.volume_db = -14.0
			ton.play()
			_treppen.append({"i": int(r.i), "t": t, "inv": t.affine_inverse(), "r": r, "mm": g.multimesh, "an": true, "weg": 0.0, "ton": ton})
	for q in _treppen:
		_stufen(q)


func _stufen(q: Dictionary) -> void:
	var r: Dictionary = q.r
	var mm: MultiMesh = q.mm
	var n := mm.instance_count
	for k in n:
		var y := fposmod(k * STUFE + q.weg, n * STUFE)
		var z := clampf((y + 0.36 - float(r.flat)) * tan(deg_to_rad(30.0)), 0.0, float(r.h))
		mm.set_instance_transform(k, (q.t as Transform3D) * Transform3D(Basis.IDENTITY, Vector3(0, z - 0.006, -(0.36 + y))))


func _treppen_laufen(dt: float) -> void:
	var a := auge()
	for q in _treppen:
		if not q.an:
			continue
		var r: Dictionary = q.r
		var e := 1.0 if r.auf else -1.0
		q.weg += e * LAUF * dt
		if a.distance_to((q.t as Transform3D).origin) < 60.0:
			_stufen(q)
		if spieler.mode != BahnSpieler.Mode.GEHEN or not spieler.is_on_floor():
			continue
		var p: Vector3 = (q.inv as Transform3D) * spieler.global_position
		var y := -p.z
		if absf(p.x) > 0.56 or y < 0.1 or y > float(r.run) + 2.0 * float(r.flat) - 0.1:
			continue
		var steil := y > float(r.flat) and y < float(r.flat) + float(r.run)
		var soll := clampf((y - float(r.flat)) * tan(deg_to_rad(30.0)), 0.0, float(r.h))
		if absf(p.y - soll) > 0.5:
			continue
		var weg := (q.t as Transform3D).basis * Vector3(0, tan(deg_to_rad(30.0)) if steil else 0.0, -1.0) * e * LAUF * dt
		if not spieler.test_move(spieler.global_transform.translated(Vector3.UP * 0.02), weg):
			spieler.global_position += weg


# --- Uhren ------------------------------------------------------------------------------------------------------------------------------------
func _uhren_finden() -> void:
	for b in bauten:
		for n: String in b.parts:
			if n.begins_with("uhr_") and n.get_slice("_", n.get_slice_count("_") - 1) in ["h", "m", "s"]:
				var u := b.parts[n] as Node3D
				_uhren.append([u, n.right(1), u.transform])


func _uhren_stellen() -> void:
	var s := tageszeit
	for u: Array in _uhren:
		var a := 0.0
		match u[1]:
			"h":
				a = fposmod(s / 43200.0, 1.0)
			"m":
				a = floorf(fposmod(s / 60.0, 60.0)) / 60.0 # springt jede volle Minute
			"s":
				a = minf(fposmod(s, 60.0) / 58.5, 1.0) # Bahnhofsuhr: wartet oben auf die Minute
		(u[0] as Node3D).transform = (u[2] as Transform3D) * Transform3D(Basis(Vector3.BACK, -a * TAU), Vector3.ZERO)


# --- Knöpfe ------------------------------------------------------------------------------------------------------------------------------------
func _knoepfe() -> void:
	for b in bauten:
		for n: String in b.teile:
			var f: BahnTeil = b.teile[n]
			var t: Dictionary = f.get_meta("teil")
			if t.art == "hahn":
				f.used.connect(_hahn.bind(f, t))
			elif t.has("aktion") and not String(t.aktion).begins_with("lift"):
				if t.art == "dreh":
					f.used.connect(_hebel.bind(f, String(t.aktion)))
				else:
					f.action = _gedrueckt.bind(b, f, String(t.aktion))
			elif t.art == "dreh":
				f.sound = "klack"
	for m: Dictionary in haus.data.get("modellbahn", []):
		var netz: Mesh = haus.meshes.get("spielzug")
		for i in 4:
			var k := MeshInstance3D.new()
			k.mesh = netz
			k.scale = Vector3.ONE * (0.5 if i == 0 else 0.42)
			k.set_meta("bahn", m)
			k.set_meta("i", i)
			add_child(k)
			_modellzug.append(k)


func _gedrueckt(b: BahnhofBau, f: BahnTeil, was: String) -> void:
	if not was.begins_with("taste"):
		BahnKlang.play(f, "klack", -4.0, 12.0)
	b.press(f)
	var arg := was.get_slice(":", 1)
	match was.get_slice(":", 0):
		"fahrkarte":
			var l := abfahrten()
			var i := 0
			for k in l.size():
				if l[k].gleis == karte:
					i = (k + 1) % l.size()
			karte = l[i].gleis
			BahnKlang.play(f, "drucker", -4.0, 14.0)
			say("Fahrkarte: %s um %s nach %s, Gleis %d. Noch einmal drücken wählt die nächste Fahrt." % [l[i].nr, l[i].zeit, l[i].ziel, karte], 7)
			tafel.neu("automat")
		"getraenk":
			var out: Array = (f.get_meta("teil") as Dictionary).ausgabe
			BahnKlang.play(f, "muenze", -4.0, 12.0)
			_lose(haus.meshes[["dose_rot", "dose_blau", "dose_gelb", "dose_gruen"][randi() % 4]], v(out[0], out[1], out[2]), 0.35)
			say("Dose im Ausgabefach, linke Maustaste nimmt sie", 4)
		"spuelen":
			BahnKlang.play(f, "spuelung", -2.0, 14.0)
		"rolltreppe":
			for q in _treppen:
				if q.i == int(arg):
					q.an = not q.an
					(q.ton as AudioStreamPlayer3D).stream_paused = not q.an
					say("Rolltreppe läuft" if q.an else "Rolltreppe steht", 2)
		"taste":
			BahnKlang.play(f, "ton_%d" % (36 + int(arg)), 0.0, 45.0)
		"foto":
			_foto(f)
		"kran":
			kran.start()


func _hebel(an: bool, f: BahnTeil, was: String) -> void:
	BahnKlang.play(f, "hebel", 0.0, 18.0)
	var i := int(was.get_slice(":", 1))
	if i < 6:
		var g := i + 1
		if an:
			gesperrt[g] = true
			gleis.stellen("%d:1:aus" % g, true)
			gleis.stellen("%d:-1:aus" % g, true)
		else:
			gesperrt.erase(g)
		say("Gleis %d: Signale %s" % [g, "auf Halt, kein Zug fährt ein oder aus" if an else "wieder frei"], 4)
		tafel.neu("gleis")
	elif i < 12:
		BahnKlang.play(f, "bruecke", -14.0, 20.0)
		say("Weiche %d liegt jetzt %s" % [i - 5, "auf Abzweig" if an else "gerade"], 3)
	elif i == 12:
		BahnKlang.play(f, "glocke", 0.0, 60.0)
	else:
		_lampe_an = not an
		for l in bauten[1].lampen:
			l.visible = _lampe_an
		say("Bahnsteigbeleuchtung " + ("aus" if an else "an"), 2)


func _hahn(an: bool, f: BahnTeil, t: Dictionary) -> void:
	var s := f.get_node_or_null("Strahl") as MeshInstance3D
	if s == null:
		s = MeshInstance3D.new()
		s.name = "Strahl"
		var c := CylinderMesh.new()
		c.top_radius = 0.007
		c.bottom_radius = 0.009
		c.height = t.strahl[3]
		s.mesh = c
		s.material_override = StadtMaterials.water(1.0)
		s.top_level = true
		f.add_child(s)
		s.global_position = v(t.strahl[0], t.strahl[1], t.strahl[2] - t.strahl[3] / 2.0)
		var a := BahnKlang.loop_at(s, "wasser", 9.0, 1.2)
		a.name = "Ton"
		a.volume_db = -14.0
	s.visible = an
	var ton := s.get_node("Ton") as AudioStreamPlayer3D
	if an:
		ton.play()
	else:
		ton.stop()


## Vier Blitze, dann fällt der Fotostreifen aus dem Fach.
func _foto(f: BahnTeil) -> void:
	if f.has_meta("laeuft"):
		return
	f.set_meta("laeuft", true)
	var bilder: Array[Image] = []
	for i in 4:
		await get_tree().create_timer(0.9).timeout
		var l := OmniLight3D.new()
		l.light_energy = 9.0
		l.omni_range = 3.0
		add_child(l)
		l.global_position = f.global_position + Vector3.UP * 0.4
		BahnKlang.play(f, "blitz", -4.0, 14.0)
		await get_tree().create_timer(0.09).timeout
		l.queue_free()
	var streifen := BoxMesh.new()
	streifen.size = Vector3(0.05, 0.0012, 0.20)
	streifen.material = BahnMaterial.get_mat("papier")
	var p := spieler.global_position - spieler.global_basis.z * 0.45 + Vector3.UP * 0.95
	_lose(streifen, p, 0.02)
	say("Der Fotostreifen ist fertig", 3)
	f.remove_meta("laeuft")


func _lose(m: Mesh, p: Vector3, kg: float) -> RigidBody3D:
	var b := RigidBody3D.new()
	b.mass = kg
	b.collision_layer = 4
	b.collision_mask = 1 | 2 | 4
	var g := MeshInstance3D.new()
	g.mesh = m
	b.add_child(g)
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	var a := m.get_aabb()
	s.size = a.size.max(Vector3.ONE * 0.012)
	c.shape = s
	c.position = a.get_center()
	b.add_child(c)
	add_child(b)
	b.global_position = p
	return b


# --- Ablauf ---------------------------------------------------------------------------------------------------------------------------------------
func _physics_process(dt: float) -> void:
	tageszeit += dt
	_treppen_laufen(dt)
	_tore_laufen(dt)
	_gefahr()
	umfeld.laufen(dt)


func _process(dt: float) -> void:
	super(dt)
	_lauf += dt
	_uhren_stellen()
	for k in _modellzug:
		var m: Dictionary = k.get_meta("bahn")
		var a := -_lauf * 0.55 + int(k.get_meta("i")) * 0.135
		var p := BahnhofBau.at(m.p)
		k.position = p + Vector3(cos(a) * float(m.a), 0.012, -sin(a) * float(m.c))
		k.rotation.y = atan2(sin(a) * float(m.a), cos(a) * float(m.c))
