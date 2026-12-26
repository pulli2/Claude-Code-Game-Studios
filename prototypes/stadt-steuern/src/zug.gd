class_name BahnZug
extends Node3D
## Ein Zugverband auf einem Gleis: rollt auf der Gleisachse, hält am Bahnsteig, fährt nach Fahrplan durch die Tunnel und
## kommt auf der anderen Seite wieder. Jede Figur an Bord fährt mit und kann dabei umhergehen. Fahrten macht der Fahrplan,
## oder jemand am Führerstand (hand = true).

signal angekommen(z: BahnZug)
signal abgefahren(z: BahnZug)

enum Lage { STEHT, SCHLIESST, FAEHRT, TUNNEL }

const LUECKE := 0.0
const STATION := 330.0 ## halbe Länge des Bahnhofsbereichs mit 60 km/h
const TEMPO_BAHNHOF := 16.7

var ort: StadtBahnhof
var gleis := 1
var y := 0.0
var titel := ""
var nummer := ""
var ziel := ""
var via := ""
var wagen: Array[BahnWagen] = []
var mitten: PackedFloat32Array ## Lage jedes Wagens ab Zugmitte (+ = Richtung des ersten Wagens)
var umgekehrt: Array[bool] = []
var laenge := 0.0
var sinn := 1 ## +1: der erste Wagen steht im Osten
var s := 0.0 ## Weg der Zugmitte
var v := 0.0 ## Geschwindigkeit in Richtung wachsendes s, m/s
var richtung := 1 ## Fahrtrichtung (+1 nach Osten)
var stand := Lage.STEHT
var warte := 0.0
var haelt := true ## Personenzug mit Halt am Bahnsteig
var pause := 80.0
var fern := 40.0 ## Zeit im Tunnel
var hand := false
var fahrstufe := 0.0 ## -1 Vollbremsung … 1 volle Kraft
var fuehrer: BahnWagen
var masse := 0.0
var kraft := 0.0
var leistung := 0.0
var vmax := 0.0
var tueren_offen := false
var licht_an := true
var druck := 14.0 ## Kesseldruck in bar
var feuer := 0.8
var schranke := [-INF, INF] ## Grenzen für ein Rangiergleis
var plaetze: Array[Dictionary] = [] ## dieselben Sitze wie in punkte, für das Einsteigen (docs/steuern.md)
var hoehe := 4.4
var kamera := 26.0 ## Abstand der Außenkamera
var hinter := Vector2(0.42, 0.2) ## Ruhelage der Außenkamera: schräg von hinten
var spieler: FahrSpieler ## wer im Zug sitzt
var punkte: Array[Dictionary] = [] ## Sitze und Einstiege: per Blick wählbar, ohne eigene Körper
var plan := 0.0 ## planmäßige Abfahrt, Spielzeit in s
var faellig := true ## Halt am Bahnsteig steht noch bevor
var _koerper: Array[StaticBody3D] = []
var _teile: Array = [] ## je Wagen: Name -> BahnTeil
var _alt: Array[Transform3D] = []
var _klang := {}
var _rauch: Array[Dictionary] = []
var _leuchten: Array[Dictionary] = []
var _lampen: Array[Light3D] = []
var _scheinwerfer: Array[SpotLight3D] = []
var _stoss := 0.0
var _takt := 0.0
var _zeiger := {}
var _still := 0.0


## verband: ["elok", "wagen", "-wagen" (umgedreht), …]; der erste Eintrag ist die Spitze nach Osten.
func aufstellen(o: StadtBahnhof, g: int, verband: Array, mitte := 0.0) -> void:
	ort = o
	gleis = g
	y = BahnGleis.GLEISE[g]
	s = mitte
	process_physics_priority = -10
	add_to_group(FahrSpieler.GRUPPE)
	var pos := 0.0
	vmax = 999.0
	for e: String in verband:
		var n := e.trim_prefix("-")
		var w := BahnWagen.new()
		add_child(w)
		w.setup(n)
		wagen.append(w)
		umgekehrt.append(e.begins_with("-"))
		var l: float = w.d.L
		mitten.append(pos - l / 2.0)
		pos -= l
		masse += float(w.d.masse)
		kraft += float(w.d.kraft)
		leistung += float(w.d.leistung)
		vmax = minf(vmax, float(w.d.vmax))
	laenge = -pos
	for i in mitten.size():
		mitten[i] += laenge / 2.0
	for i in wagen.size():
		_ausbauen(i)
	_klaenge()
	setzen()
	_alt.clear()
	for w in wagen:
		_alt.append(w.global_transform)
	richtungslicht()


func kopf(i: int) -> bool:
	return i == 0 or i == wagen.size() - 1


# --- Aufbau der Wagen ---------------------------------------------------------------------------------------------
func _ausbauen(i: int) -> void:
	var w := wagen[i]
	var b := StaticBody3D.new()
	w.add_child(b)
	_koerper.append(b)
	for k: Array in w.d.kasten:
		_kasten(b, k)
	for q: Array in w.d.get("tueren", []): # Niederflurtür: Schräge vom Tritt auf den Wagenboden, damit niemand an der Kante hängt
		if float(q[2]) < 1.1:
			var a := BahnWagen.v(float(q[1]) * 1.44, q[0], q[2])
			var e := BahnWagen.v(float(q[1]) * 1.04, q[0], 1.21)
			var c := CollisionShape3D.new()
			var f := BoxShape3D.new()
			f.size = Vector3(float(q[3]), 0.1, a.distance_to(e))
			c.shape = f
			c.transform = Transform3D(BahnhofBau.slope(a, e), (a + e) / 2.0)
			c.position -= c.basis.y * 0.05
			b.add_child(c)
	# Boden und Seiten der Übergänge zum nächsten Wagen
	if i < wagen.size() - 1 and w.d.has("gang") and wagen[i + 1].d.has("gang"):
		var e := -1.0 if not umgekehrt[i] else 1.0
		var l := float(w.d.L) / 2.0
		for k: Array in [[-0.56, l - 0.62, 1.0, 0.56, l + 0.62, 1.2], [-0.66, l - 0.55, 1.2, -0.50, l + 0.55, 3.4], [0.50, l - 0.55, 1.2, 0.66, l + 0.55, 3.4]]:
			_kasten(b, [k[0], minf(e * k[1], e * k[4]), k[2], k[3], maxf(e * k[1], e * k[4]), k[5]])
	var liste := {}
	for t: Dictionary in w.d.teile:
		var u := t.duplicate()
		if t.art == "schieb_x":
			u.weg = [t.weg, 0, 0]
		elif t.art == "zug":
			u.weg = [0, 0, t.weg]
		elif t.art == "schieb":
			u.erase("weg")
		var m := w.teil(t.n) as MeshInstance3D
		if m == null:
			for c in w.teil(t.n).find_children("*", "MeshInstance3D", true, false):
				m = c
				break
		var f := BahnhofBau.teil_bauen(m, u)
		if t.art == "schieb":
			f.out = Vector3(t.raus, 0, 0)
			f.along = Vector3(0, 0, -float(t.weg))
			f.sound = "tuer"
		elif t.art == "schieb_x":
			f.sound = "tuer"
		elif t.art == "dreh":
			f.sound = "klack"
		if t.n == "pfeife":
			f.action = pfiff
			f.collision_layer = BahnhofBau.GRIFF
		elif t.art == "kohle":
			f.action = schaufeln
			f.collision_layer = BahnhofBau.GRIFF
		elif String(t.n).begins_with("feuer"):
			f.collision_layer = BahnhofBau.GRIFF
		elif String(t.n).begins_with("gang"):
			var aussen := _gang_aussen(i, t.n)
			f.locked = func() -> String: return "Hier endet der Zug" if aussen else ""
		elif String(t.n).begins_with("tuer"):
			f.locked = func() -> String: return "Während der Fahrt bleiben die Türen zu" if absf(v) > 0.3 or stand == Lage.SCHLIESST and not hand else ""
		liste[t.n] = f
		f.set_meta("zug", self)
	_teile.append(liste)
	_sitze(i)
	_einstiege(i)
	for l: Array in w.d.lampen:
		var o := OmniLight3D.new()
		o.position = BahnWagen.v(l[0], l[1], l[2])
		o.light_energy = float(l[3]) * 0.75
		o.omni_range = float(l[4]) * 1.05
		o.omni_attenuation = 1.1
		o.light_color = Color(1.0, 0.87, 0.70)
		o.light_specular = 0.3
		o.distance_fade_enabled = true
		o.distance_fade_begin = 20.0
		o.distance_fade_length = 6.0
		w.add_child(o)
		_lampen.append(o)
	if kopf(i):
		_stirnlicht(i)
	for r: Array in w.d.get("rauch", []):
		_dampf(w, r)
	if w.d.has("strom"):
		w.set_meta("buegel", 0.12)


func _kasten(b: StaticBody3D, k: Array) -> void:
	var c := CollisionShape3D.new()
	var f := BoxShape3D.new()
	f.size = Vector3(k[3] - k[0], k[5] - k[2], k[4] - k[1]).abs().max(Vector3.ONE * 0.02)
	c.shape = f
	c.position = BahnWagen.v((k[0] + k[3]) / 2.0, (k[1] + k[4]) / 2.0, (k[2] + k[5]) / 2.0)
	b.add_child(c)


## Der Durchgang am Ende des Zuges oder zur Lok bleibt zu.
func _gang_aussen(i: int, n: String) -> bool:
	var e := 1 if n.ends_with("_v") else -1
	var nach := i - e * (-1 if umgekehrt[i] else 1) # Vorderseite des ersten Wagens zeigt nach außen
	return nach < 0 or nach >= wagen.size() or not wagen[nach].d.has("gang")


func _sitze(i: int) -> void:
	var w := wagen[i]
	for q: Array in w.d.sitze:
		var vorn: bool = q[4] == "fahrer"
		var sitz := BahnWagen.v(q[0], q[1], q[2])
		var e := {"w": w, "p": BahnWagen.v(q[0], q[1], float(q[2]) + 0.12), "r": 0.42, "text": "Zug fahren" if vorn else "Platz nehmen", "sitz": sitz, "dreh": deg_to_rad(q[3]), "art": q[4], "zug": self,
			"nr": plaetze.size(), "name": "Führerstand" if vorn else "Fahrgast", "knoten": w, "pos": sitz + Vector3.UP * (0.80 if vorn else 0.74)}
		punkte.append(e)
		plaetze.append(e)


## Lokführerstände liegen zu hoch zum Hineingehen: E steigt ein und aus.
func _einstiege(i: int) -> void:
	var w := wagen[i]
	var l: Array = (w.d.get("einstieg", []) as Array).duplicate()
	if w.art == "elok":
		for t: Array in w.d.tueren:
			l.append([t[1] * 1.95, t[0], t[1] * 0.55, t[0], t[2]])
	for q: Array in l:
		var aussen := BahnWagen.v(q[0], q[1], 0.0)
		var innen := BahnWagen.v(q[2], q[3], float(q[4]) + 0.03)
		var z := float(q[4])
		punkte.append({"w": w, "p": BahnWagen.v(signf(q[0]) * 1.5, q[1], z + 0.55), "r": 0.75, "text": "Einsteigen", "von": 1, "zug": self,
			"tun": func() -> void: ort.spieler.versetzen(w, innen, false)})
		punkte.append({"w": w, "p": BahnWagen.v(signf(q[0]) * 1.40, q[1], z + 1.0), "r": 0.55, "text": "Aussteigen", "von": -1, "zug": self,
			"tun": func() -> void: ort.spieler.versetzen(w, aussen, true)})


# --- Lichter ------------------------------------------------------------------------------------------------------------
func _stirnlicht(i: int) -> void:
	var w := wagen[i]
	var e := 1.0 if (i == 0) != umgekehrt[i] else -1.0 # äußeres Wagenende
	if wagen.size() == 1:
		e = 0.0
	for l: Array in w.d.licht:
		if e != 0.0 and signf(l[3]) != e:
			continue
		var m := MeshInstance3D.new()
		var k := SphereMesh.new()
		k.radius = 0.062
		k.height = 0.05
		k.radial_segments = 16
		k.rings = 6
		m.mesh = k
		m.rotation.x = PI / 2.0
		m.position = BahnWagen.v(l[0], l[1] + signf(l[3]) * 0.012, l[2])
		m.material_override = BahnMaterial.get_mat("zug_licht" if l[4] == "weiss" else "zug_licht_rot")
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.visible = false
		w.add_child(m)
		_leuchten.append({"netz": m, "wagen": i, "ende": signf(l[3]), "art": l[4]})
	for q: float in ([e] if e != 0.0 else [1.0, -1.0]):
		var sp := SpotLight3D.new()
		sp.position = BahnWagen.v(0, q * (float(w.d.L) / 2.0 + 0.3), 1.9)
		sp.rotation = Vector3(-0.045, 0.0 if q > 0 else PI, 0)
		sp.spot_range = 90.0
		sp.spot_angle = 17.0
		sp.light_energy = 26.0
		sp.light_color = Color(1.0, 0.92, 0.78)
		sp.distance_fade_enabled = true
		sp.distance_fade_begin = 150.0
		sp.distance_fade_length = 30.0
		sp.visible = false
		w.add_child(sp)
		sp.set_meta("ende", q)
		sp.set_meta("wagen", i)
		_scheinwerfer.append(sp)


## Weiß an der Spitze, rot am Schluss.
func richtungslicht() -> void:
	for l: Dictionary in _leuchten:
		var vorn := _vorn(l.wagen, l.ende)
		(l.netz as Node3D).visible = licht_an and (vorn == (l.art == "weiss"))
	for sp in _scheinwerfer:
		sp.visible = licht_an and _vorn(sp.get_meta("wagen"), sp.get_meta("ende"))


## Zeigt dieses Wagenende in Fahrtrichtung?
func _vorn(i: int, e: float) -> bool:
	return e * (-1.0 if umgekehrt[i] else 1.0) * sinn == richtung


# --- Rauch und Dampf --------------------------------------------------------------------------------------------------------
func _dampf(w: BahnWagen, r: Array) -> void:
	var p := GPUParticles3D.new()
	p.position = BahnWagen.v(r[0], r[1], r[2])
	var art: String = r[3]
	p.amount = {"schlot": 90, "zylinder": 26, "ventil": 22, "diesel": 34}[art]
	p.lifetime = {"schlot": 5.5, "zylinder": 1.4, "ventil": 2.2, "diesel": 2.6}[art]
	p.local_coords = false
	p.visibility_aabb = AABB(Vector3(-40, -4, -40), Vector3(80, 40, 80))
	var m := ParticleProcessMaterial.new()
	m.direction = Vector3(signf(r[0]), 0.1, 0) if art == "zylinder" else Vector3.UP
	m.spread = 12.0
	m.initial_velocity_min = {"schlot": 3.2, "zylinder": 1.6, "ventil": 3.5, "diesel": 1.6}[art]
	m.initial_velocity_max = m.initial_velocity_min * 1.5
	m.gravity = Vector3(0.5, 0.55, 0.15)
	m.damping_min = 0.5
	m.damping_max = 1.1
	m.angle_min = -180.0
	m.angle_max = 180.0
	m.angular_velocity_min = -18.0
	m.angular_velocity_max = 18.0
	var kurve := Curve.new()
	kurve.add_point(Vector2(0, 0.16))
	kurve.add_point(Vector2(0.3, 0.55))
	kurve.add_point(Vector2(1, 1.0))
	var ct := CurveTexture.new()
	ct.curve = kurve
	m.scale_curve = ct
	m.scale_min = {"schlot": 2.4, "zylinder": 0.9, "ventil": 1.1, "diesel": 1.1}[art]
	m.scale_max = m.scale_min * 1.5
	var g := Gradient.new()
	var ton := {"schlot": Color(0.50, 0.49, 0.48), "zylinder": Color(0.94, 0.95, 0.96), "ventil": Color(0.95, 0.96, 0.97), "diesel": Color(0.20, 0.19, 0.18)}[art] as Color
	var deck: float = {"schlot": 0.42, "zylinder": 0.34, "ventil": 0.32, "diesel": 0.20}[art]
	g.set_color(0, Color(ton * 0.75, 0.0))
	g.set_color(1, Color(ton * 1.25, 0.0))
	g.add_point(0.07, Color(ton * 0.8, deck))
	g.add_point(0.4, Color(ton * 1.1, deck * 0.6))
	var gt := GradientTexture1D.new()
	gt.gradient = g
	m.color_ramp = gt
	p.process_material = m
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	q.material = wolke()
	p.draw_pass_1 = q
	p.emitting = false
	w.add_child(p)
	_rauch.append({"p": p, "art": art})


static var _wolke: StandardMaterial3D


static func wolke() -> StandardMaterial3D:
	if _wolke == null:
		const N := 128
		var rausch := FastNoiseLite.new()
		rausch.frequency = 0.028
		rausch.fractal_octaves = 4
		rausch.seed = 7
		var b := Image.create(N, N, false, Image.FORMAT_RGBA8)
		for j in N:
			for i in N:
				var r := Vector2(i - 63.5, j - 63.5).length() / 64.0
				var n := rausch.get_noise_2d(i, j) * 0.5 + 0.5
				var a := smoothstep(1.0, 0.15, r + (n - 0.5) * 0.9) * smoothstep(1.0, 0.8, r)
				var h := 0.72 + 0.38 * n - 0.12 * (j / 128.0)
				b.set_pixel(i, j, Color(h, h, h, a))
		b.generate_mipmaps()
		_wolke = StandardMaterial3D.new()
		_wolke.albedo_texture = ImageTexture.create_from_image(b)
		_wolke.vertex_color_use_as_albedo = true
		_wolke.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_wolke.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		_wolke.billboard_keep_scale = true
		_wolke.shading_mode = BaseMaterial3D.SHADING_MODE_PER_VERTEX
		_wolke.diffuse_mode = BaseMaterial3D.DIFFUSE_LAMBERT_WRAP
		_wolke.proximity_fade_enabled = true
		_wolke.proximity_fade_distance = 0.5
		_wolke.cull_mode = BaseMaterial3D.CULL_DISABLED
	return _wolke


func _rauchen() -> void:
	var last := clampf(fahrstufe if hand else (1.0 if absf(v) < 14.0 and stand == Lage.FAEHRT and _will > absf(v) else 0.25), 0.0, 1.0)
	for r: Dictionary in _rauch:
		var p: GPUParticles3D = r.p
		var nah: bool = p.global_position.distance_to(ort.auge()) < 380.0
		match r.art:
			"schlot":
				p.emitting = nah
				p.amount_ratio = lerpf(0.22, 1.0, last)
			"zylinder":
				p.emitting = nah and (absf(v) < 4.0 and absf(v) > 0.05 or stand == Lage.STEHT and fposmod(_takt, 23.0) < 2.5)
			"ventil":
				p.emitting = nah and (druck > 14.6 or stand == Lage.STEHT and fposmod(_takt + 9.0, 47.0) < 6.0)
			"diesel":
				p.emitting = nah
				p.amount_ratio = lerpf(0.25, 1.0, last)


# --- Klang ---------------------------------------------------------------------------------------------------------------------
func _klaenge() -> void:
	for i in wagen.size():
		var a: String = wagen[i].d.art
		if a in ["elektro", "diesel"]:
			_klang["motor%d" % i] = BahnKlang.loop_at(wagen[i], "trafo" if a == "elektro" else "diesel", 95.0, 7.0)
		elif a == "dampf":
			_klang["dampf%d" % i] = BahnKlang.loop_at(wagen[i], "dampf", 60.0, 5.0)
	var m := wagen[wagen.size() / 2]
	_klang["rollen"] = BahnKlang.loop_at(m, "rollen", 130.0, 16.0)
	_klang["bremse"] = BahnKlang.loop_at(m, "bremse", 90.0, 10.0)


func _toene(dt: float) -> void:
	var t := absf(v)
	for k: String in _klang:
		var p: AudioStreamPlayer3D = _klang[k]
		var laut := -80.0
		if k.begins_with("motor"):
			laut = -19.0 + minf(t, 20.0) * 0.45
			p.pitch_scale = 0.75 + t * 0.045 if wagen[int(k.trim_prefix("motor"))].d.art == "elektro" else 0.85 + 0.4 * maxf(0.0, fahrstufe if hand else signf(_will - t)) + t * 0.01
		elif k.begins_with("dampf"):
			laut = -26.0
		elif k == "rollen":
			laut = linear_to_db(clampf(t / 26.0, 0.0001, 1.0)) - 4.0
			p.pitch_scale = 0.7 + t * 0.02
		elif k == "bremse":
			laut = -17.0 if t > 0.4 and t < 7.0 and _bremst else -80.0
		p.volume_db = move_toward(p.volume_db, laut, dt * 60.0)
		if (p.volume_db > -60.0) != p.playing:
			p.playing = p.volume_db > -60.0
	_stoss += t * dt
	if _stoss > 20.0:
		_stoss = 0.0
		var w := _naechster()
		if w and t > 2.0:
			BahnKlang.play(w, "schlag", -13.0 + minf(t, 20.0) * 0.35, 45.0)
	if wagen[0].d.art == "dampf" and t > 0.1: # vier Auspuffschläge je Umdrehung
		var u := wagen[0].weg / (PI * float(wagen[0].d.rtreib) / 2.0)
		if floorf(u) != floorf(_zeiger.get("u", u)) and t < 22.0:
			BahnKlang.play(wagen[0], "auspuff", -5.0 - minf(t, 20.0) * 0.4, 160.0)
		_zeiger["u"] = u


func _naechster() -> BahnWagen:
	var best: BahnWagen = null
	var d := 60.0
	for w in wagen:
		var e := w.global_position.distance_to(ort.auge())
		if e < d:
			d = e
			best = w
	return best


func pfiff() -> void:
	var w := fuehrer if fuehrer else wagen[0 if sinn * richtung > 0 else -1]
	if wagen[0].d.art == "dampf":
		w = wagen[0]
	BahnKlang.play(w, "pfeife" if wagen[0].d.art == "dampf" else "horn", 2.0, 260.0)
	if wagen[0].d.art == "dampf":
		var t := _teile[0].get("pfeife") as BahnTeil
		if t:
			ort.bauten[0].press(t, 0.3)


func schaufeln() -> void:
	feuer = minf(1.0, feuer + 0.14)
	BahnKlang.play(wagen[0], "schaufel", 0.0, 20.0)
	ort.say("Kohle ist im Feuer: %d %%" % roundi(feuer * 100.0), 2.5)


# --- Einsteigen, mitfahren, selbst fahren -------------------------------------------------------------------------------------
func eingestiegen(sp: FahrSpieler, _i: int) -> void:
	spieler = sp


func ausgestiegen(_sp: FahrSpieler, _i: int) -> void:
	spieler = null


## Führerstand an der Spitze in Fahrtrichtung; hat der Zug nur einen, dann diesen.
func steuerplatz() -> int:
	var best := -1
	var weit := -INF
	for q in plaetze:
		if q.art != "fahrer":
			continue
		var c := sinn * mitten[wagen.find(q.w)] * richtung
		if c > weit or c == weit and _schaut(q) == richtung:
			weit = c
			best = q.nr
	return best


## Blickrichtung eines Führerstands entlang des Gleises (+1 = wachsendes s).
func _schaut(q: Dictionary) -> int:
	var i := wagen.find(q.w)
	return (sinn * (-1 if umgekehrt[i] else 1)) * (1 if absf(float(q.dreh)) < 1.5 else -1)


## an: der Spieler fährt, auch mitten auf der Strecke, das Tempo bleibt. aus: der Fahrplan übernimmt.
func selbst_steuern(an: bool) -> String:
	if not an:
		if gleis == 7:
			return "Der Rangierzug fährt nur, wenn du ihn fährst"
		ort.uebergeben(self)
		return ""
	var i := steuerplatz()
	if i < 0:
		return "Dieser Zug hat keinen Führerstand"
	if spieler and spieler.platz.get("art", "") == "fahrer":
		i = spieler.platz_nr
	hand = true
	fuehrer = plaetze[i].w
	if absf(v) < 0.1:
		fahrstufe = -0.4
		richtung = _schaut(plaetze[i])
		richtungslicht()
	else: # gerade so viel Kraft, dass das Tempo bleibt
		richtung = int(signf(v))
		fahrstufe = clampf(widerstand(absf(v)) / maxf(anzug(1.0, absf(v)), 0.001), 0.0, 1.0)
	return ""


func begruessung() -> String:
	return "Du sitzt am Führerstand. O schließt die Türen, W gibt Kraft, S bremst." if absf(v) < 0.1 else "Du fährst jetzt selbst. W gibt Kraft, S bremst.   T: Fahrplan übernimmt"


func eingabe(e: Dictionary, dt: float) -> void:
	if e.gas != 0.0:
		fahrstufe = clampf(fahrstufe + float(e.gas) * dt * 0.55, -1.0, 1.0)
	if e.bremse > 0.0:
		fahrstufe = -1.0


func darf_aussteigen() -> String:
	return "Erst anhalten (S oder Leertaste) oder mit T dem Fahrplan übergeben" if hand and absf(v) > 0.3 else ""


func hilfe() -> Array:
	return [["W / S", "mehr Kraft / bremsen"], ["Leertaste", "Schnellbremsung"], ["R", "Fahrtrichtung wechseln"], ["O", "Türen am Bahnsteig"], ["F", "Pfeife oder Horn"], ["L", "Zuglicht"]]


func werte() -> Array:
	var rows := [["Tempo", "%d km/h" % roundi(absf(v) * 3.6)]]
	var h := ort.naechster_halt(self)
	if not hand:
		if ziel != "":
			rows.append(["Ziel", ziel])
		if h < 2500.0:
			rows.append(["Bahnsteig", "%d m" % roundi(h)])
		return rows
	rows += [["Fahrstufe", ("%d %%" % roundi(fahrstufe * 100.0)) if fahrstufe >= 0.0 else "Bremse %d %%" % roundi(-fahrstufe * 100.0)],
		["Richtung", "Osten" if richtung > 0 else "Westen"], ["Türen", "offen" if tueren_offen else "zu"]]
	if h < 2500.0:
		rows.append(["Bahnsteig", "%d m" % roundi(h)])
	if ort.gesperrt.has(gleis):
		rows.append(["Signal", "Halt", Color(1.0, 0.35, 0.25)])
	if wagen[0].d.art == "dampf":
		rows.append(["Kessel", "%.1f bar" % druck])
		rows.append(["Feuer", "%d %%" % roundi(feuer * 100.0)])
	return rows


func taste(k: Key) -> bool:
	match k:
		KEY_R:
			if absf(v) > 0.1:
				ort.say("Erst anhalten, dann die Richtung wechseln", 3)
			else:
				richtung = -richtung
				richtungslicht()
				BahnKlang.play(spieler.eye, "hebel", -8.0, 10.0)
				ort.say("Fahrtrichtung: " + ("Osten" if richtung > 0 else "Westen"), 2)
		KEY_O:
			if absf(v) > 0.1:
				ort.say("Während der Fahrt bleiben die Türen zu", 3)
			else:
				tueren(not tueren_offen, true)
		KEY_F:
			pfiff()
		KEY_L:
			licht_an = not licht_an
			richtungslicht()
		_:
			return false
	return true


# --- Fahren -----------------------------------------------------------------------------------------------------------------------
var _will := 0.0 ## Zielgeschwindigkeit des Fahrplans
var _bremst := false


func _physics_process(dt: float) -> void:
	_takt += dt
	if hand:
		_handfahrt(dt)
	else:
		_fahrplan(dt)
	if v != 0.0:
		s += v * dt
		if s - laenge / 2.0 < schranke[0] or s + laenge / 2.0 > schranke[1]:
			s = clampf(s, schranke[0] + laenge / 2.0, schranke[1] - laenge / 2.0)
			if absf(v) > 0.6:
				BahnKlang.play(wagen[0], "puffer", 0.0, 80.0)
			v = 0.0
		if absf(s) < 1900.0:
			_sprung()
	_dt = dt
	if v != 0.0 or _still < 0.3:
		_still = 0.0 if v != 0.0 else _still + dt
		setzen()
		_mitnehmen()


var _dt := 0.016


func _process(dt: float) -> void:
	_toene(dt)
	_rauchen()
	_strom(dt)
	_instrumente()
	if wagen[0].d.art == "dampf":
		druck = clampf(druck + dt * (0.05 * feuer - 0.012 - (0.05 * maxf(0.0, fahrstufe) if hand else 0.0)), 4.0, 15.0)
		feuer = clampf(feuer - dt * (0.0012 + (0.0035 * maxf(0.0, fahrstufe) if hand else 0.0)), 0.15 if hand else 0.6, 1.0)


## Beschleunigung aus Zugkraft, Leistung und Fahrwiderstand (m/s²).
func anzug(stufe: float, tempo: float) -> float:
	var f := minf(kraft, leistung / maxf(tempo, 0.5)) * stufe
	if wagen[0].d.art == "dampf":
		f *= clampf(druck / 12.0, 0.2, 1.05)
	return minf(f / maxf(masse, 1.0) * 1.25, 1.1)


func widerstand(tempo: float) -> float:
	return 0.012 + 0.0002 * tempo + 0.000022 * tempo * tempo


func _handfahrt(dt: float) -> void:
	var t := absf(v)
	var r := float(richtung) if t < 0.05 else signf(v)
	_bremst = fahrstufe < -0.05 and t > 0.05
	if fahrstufe > 0.02 and not tueren_offen and (t < 0.05 or signf(v) == richtung):
		var a := anzug(fahrstufe, t) - widerstand(t)
		t = maxf(0.0, t + a * dt) if t < vmax / 3.6 else t - 0.1 * dt
	else:
		t = maxf(0.0, t - (widerstand(t) + maxf(0.0, -fahrstufe) * 1.15) * dt)
	v = r * t
	stand = Lage.FAEHRT if t > 0.01 else Lage.STEHT
	_signale()


## Fahrplan: stehen, Türen zu, anfahren, im Tunnel warten, einfahren, halten.
func _fahrplan(dt: float) -> void:
	var t := absf(v)
	_bremst = false
	match stand:
		Lage.STEHT:
			v = 0.0
			warte -= dt
			if warte <= 0.0:
				if ort.darf_fahren(self):
					stand = Lage.SCHLIESST
					warte = 6.0 if tueren_offen else 1.0
					if tueren_offen:
						tueren(false, true)
				else:
					warte = 4.0
		Lage.SCHLIESST:
			warte -= dt
			if warte <= 0.0:
				stand = Lage.FAEHRT
				abgefahren.emit(self)
				if wagen[0].d.art == "dampf":
					pfiff()
		Lage.TUNNEL:
			v = 0.0
			warte -= dt
			if warte <= 0.0 or ort.an_bord(self):
				stand = Lage.FAEHRT
		Lage.FAEHRT:
			var ziel_s := INF
			var spitze := s + richtung * laenge / 2.0
			var weg := ort.halt_vor(self, spitze) # Weg bis zum nächsten Halt (Bahnsteig oder rotes Signal)
			ziel_s = weg.x
			_will = vmax / 3.6
			if absf(spitze) < STATION or absf(s - richtung * laenge / 2.0) < STATION:
				_will = minf(_will, TEMPO_BAHNHOF if haelt else 19.0)
			else: # rechtzeitig auf Bahnhofstempo
				var bis := -spitze * richtung - STATION
				if bis > 0.0:
					_will = minf(_will, sqrt(TEMPO_BAHNHOF * TEMPO_BAHNHOF + 2.0 * 0.5 * bis))
				_will = minf(_will, 33.0)
			_will = minf(_will, sqrt(maxf(0.0, 2.0 * 0.55 * (ziel_s - 0.05))) + (0.12 if ziel_s > 0.05 else 0.0))
			if t < _will:
				t = minf(_will, t + maxf(0.05, minf(anzug(0.8, t), 0.75) - widerstand(t)) * dt)
			else:
				_bremst = t - _will > 0.002 and ziel_s < 200.0
				t = maxf(_will, t - 0.95 * dt)
			v = richtung * t
			if ziel_s < 0.12 and t < 0.25:
				v = 0.0
				if weg.y > 0.5:
					stand = Lage.STEHT
					faellig = false
					warte = ort.standzeit(self)
					BahnKlang.play(wagen[0], "luft", -4.0, 40.0)
					if haelt:
						tueren(true, true)
					angekommen.emit(self)
	_signale()


func _signale() -> void:
	var g := ort.gleis
	for e: int in [1, -1]:
		for a: String in ["aus", "ein"]:
			var k := "%d:%d:%s" % [gleis, e, a]
			if not g.signale.has(k):
				continue
			var frei := false
			if e == richtung and stand in [Lage.FAEHRT, Lage.SCHLIESST] or hand and e == richtung and not tueren_offen:
				var vorn := (s + richtung * laenge / 2.0) * e
				var ps := BahnGleis.SIGNALE[0] if a == "aus" else -BahnGleis.SIGNALE[1]
				frei = vorn < ps + 1.0 and vorn > ps - 620.0
			if g.signale[k].halt == frei:
				g.stellen(k, not frei)


## Tief im Tunnel wechselt der Zug auf die andere Seite; die Lampen der Röhre stehen danach an derselben Stelle.
func _sprung() -> void:
	if gleis > 6:
		return
	var e := signf(v)
	var spitze := s * e + laenge / 2.0
	var gerade := BahnGleis.X0 + BahnGleis.radius(y) * BahnGleis.THETA
	if spitze < BahnGleis.ende(y) - 24.0 or spitze - laenge < gerade + 4.0:
		return
	var mund := BahnGleis.mund((BahnGleis.GLEISE[(gleis - 1) / 2 * 2 + 1] + BahnGleis.GLEISE[(gleis - 1) / 2 * 2 + 2]) / 2.0) + 14.0
	var u := fposmod(spitze - mund, 16.0)
	var neu := BahnGleis.ende(y) - laenge - 8.0
	neu -= fposmod(neu - mund + u, 16.0) # Abstand zur nächsten Lampe bleibt gleich
	s = e * (-neu - laenge / 2.0)
	if not hand:
		if not ort.an_bord(self):
			stand = Lage.TUNNEL
			warte = fern
		_neue_fahrt()


func _neue_fahrt() -> void:
	ort.neue_fahrt(self)


# --- Lage im Raum -------------------------------------------------------------------------------------------------------------------
func setzen() -> void:
	for i in wagen.size():
		var w := wagen[i]
		var r := sinn * (-1 if umgekehrt[i] else 1) # +1: Wagen zeigt nach Osten
		var c := s + sinn * mitten[i]
		var dg: Array = w.d.dg
		var a := BahnGleis.lage_y(y, c + r * float(dg[0]))
		var b := BahnGleis.lage_y(y, c + r * float(dg[-1]))
		if dg.size() == 1 or absf(float(dg[0]) - float(dg[-1])) < 0.5:
			a = BahnGleis.lage_y(y, c + r * 2.0)
			b = BahnGleis.lage_y(y, c - r * 2.0)
		var vorn := (a.origin - b.origin).normalized()
		var f0 := float(dg[0]) if dg.size() > 1 else 2.0
		if w.art == "dampflok": # Rahmen folgt den Treibrädern
			a = BahnGleis.lage_y(y, c + r * 2.0)
			b = BahnGleis.lage_y(y, c - r * 2.0)
			vorn = (a.origin - b.origin).normalized()
			f0 = 2.0
		w.global_transform = Transform3D(Basis.looking_at(vorn, Vector3.UP), a.origin - vorn * f0)
		if absf(c) > BahnGleis.X0 - 20.0 or w.has_meta("krumm"): # Drehgestelle stellen sich in den Bogen
			w.set_meta("krumm", true)
			for k in dg.size():
				if w.art == "dampflok" and k == 0:
					continue
				var t := BahnGleis.lage_y(y, c + r * float(dg[k]))
				var g := w.gestelle[k]
				var h := Basis.looking_at(-t.basis.z * r, Vector3.UP)
				g.global_basis = h
			if absf(c) < BahnGleis.X0 - 20.0:
				w.remove_meta("krumm")
		if v != 0.0:
			w.rollen(v * r * _dt)
		w.force_update_transform()


## Wer an Bord ist, macht die Bewegung des Wagens mit.
func _mitnehmen() -> void:
	var sp := ort.spieler
	for i in wagen.size():
		var neu := wagen[i].global_transform
		var alt := _alt[i]
		_alt[i] = neu
		if sp == null or neu == alt:
			continue
		if sp.fahrwagen() == wagen[i]:
			sp.mitfahren(neu * alt.affine_inverse())


func an_bord_wagen(p: Vector3) -> BahnWagen:
	for w in wagen:
		var q := w.global_transform.affine_inverse() * p
		if absf(q.x) < 1.55 and absf(q.z) < float(w.d.L) / 2.0 + 0.02 and q.y > 0.7 and q.y < 4.2:
			return w
	return null


# --- Türen -----------------------------------------------------------------------------------------------------------------------------
## Seite des Bahnsteigs im Wagen: +1 rechts, -1 links, 0 kein Bahnsteig.
func steigseite(i: int) -> int:
	var nord: int = {1: -1, 2: 1, 3: -1, 4: 1, 5: -1}.get(gleis, 0)
	return -nord * sinn * (-1 if umgekehrt[i] else 1)


func tueren(auf: bool, klang := false) -> void:
	tueren_offen = auf
	for i in wagen.size():
		var seite := steigseite(i)
		for t: Array in wagen[i].d.tueren:
			if t.size() < 5 or int(t[1]) != seite and auf or wagen[i].d.art == "dampf":
				continue
			if auf and absf(wagen[i].to_global(BahnWagen.v(0, t[0], 0)).x) > 74.0: # nur wo ein Bahnsteig ist
				continue
			for n: String in t[4]:
				(_teile[i][n] as BahnTeil).go(1.0 if auf else 0.0, 1.5)
			if klang and wagen[i].global_position.distance_to(ort.auge()) < 60.0:
				BahnKlang.play(wagen[i], "tuer" if auf else "tuerpiep", -8.0, 28.0)


# --- Stromabnehmer, Instrumente ------------------------------------------------------------------------------------------------------------
func _strom(dt: float) -> void:
	for i in wagen.size():
		var w := wagen[i]
		if not w.d.has("strom") or w.d.strom.is_empty():
			continue
		var n: int = w.d.strom.size()
		var hinten := 0 if n == 1 else (1 if _vorn(i, 1.0) else 0) # der hintere Bügel liegt an
		for k in n:
			var goal := BahnGleis.DRAHT - float(w.d.strom[k][1]) if k == hinten else 0.12
			var h := move_toward(w.strom_hub[k], goal, dt * 0.35)
			if h != w.strom_hub[k]:
				w.buegel(k, h)


func _instrumente() -> void:
	var sp := ort.spieler
	if fuehrer == null or sp == null:
		return
	for n: String in ["hebel_fahr_a", "hebel_brems_a", "hebel_fahr_b", "hebel_brems_b"]:
		var h := fuehrer.teil(n)
		if h == null:
			continue
		if not _zeiger.has(h):
			_zeiger[h] = h.transform
		var a := maxf(0.0, fahrstufe) if n.contains("fahr") else maxf(0.0, -fahrstufe)
		h.transform = (_zeiger[h] as Transform3D) * Transform3D(Basis(Vector3.RIGHT, -a * 0.6), Vector3.ZERO)
