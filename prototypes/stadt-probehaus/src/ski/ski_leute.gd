class_name SkiLeute
extends StadtPassanten
## Skifahrer und Gäste. Ein Fahrer schwingt die Piste hinab, stellt sich am Lift an, fährt hinauf und beginnt von vorn.
## Personen kommen aus tools/wintergaeste.py; Gäste an festen Orten und auf Wegen laufen wie die Passanten der Stadt.

const FAHRER := ["wm_rot", "wf_tuerkis", "wm_blau", "wf_pink", "wm_gelb", "wf_orange"]
const JACKEN := [Color(1, 1, 1), Color(0.72, 0.86, 1.0), Color(1.0, 0.80, 0.62), Color(0.66, 0.72, 0.70), Color(1.0, 0.95, 0.70)]
const ANZAHL := 46
const REIHEN := [2.8, 7.4, 9.8, 15.2, 17.6, 20.0, 22.4] ## Abstand der Wartereihen von der Liftachse; Reihe 0 ist der Einstieg, die Drehkreuze stehen bei 12,6
const SPALTEN := [2.85, 4.2, 5.55, 6.9] ## Bahnen der Drehkreuze, m bergauf
const SCHRITT := 1.35 ## Tempo beim Anstellen in m/s

var g: Skigebiet
var fahrer: Array[Dictionary] = []
var _platz := {} ## Reihe * 4 + Spalte -> Fahrer
var _bahnen := {}


func _init(s: Skigebiet) -> void:
	g = s
	name = "Leute"


func _ready() -> void:
	var z := RandomNumberGenerator.new()
	z.seed = 77
	for n: String in ["blau", "rot"]:
		var p: Array = g.plan.pisten[n].punkte
		var b := PackedVector2Array()
		for q: Array in p:
			b.append(Vector2(q[0], q[2]))
		_bahnen[n] = b
	for i in ANZAHL:
		var f := {"piste": "blau" if i % 5 < 3 else "rot", "mut": z.randf_range(0.85, 1.2), "mitte": z.randf_range(-3.5, 1.5), "weite": z.randf_range(3.2, 5.6), "takt": z.randf_range(22.0, 32.0), "zustand": "", "v": 0.0, "gier": 0.0}
		f.node = person(FAHRER[i % FAHRER.size()], "schwung", JACKEN[(i / FAHRER.size()) % JACKEN.size()], z.randf())
		f.anim = (f.node as Node3D).find_children("*", "AnimationPlayer", true, false)[0]
		_koerper(f.node, 0.3, 1.75)
		f.koerper = (f.node as Node3D).get_child(-1)
		fahrer.append(f)
		if i < 22: # auf der Piste verteilt
			_auf_piste(f)
			f.s = _laenge(f) * fposmod(i * 0.381, 0.94)
		elif i < 39: # auf den Sesseln
			var nr := -1
			for k in g.lift.sessel.size():
				var w := g.lift.weg(k)
				if w > 25.0 and w < float(g.plan.laenge) - 40.0 and g.lift.besetzt[k].count(0) == 4 and (k * 7 + i) % 5 < 2:
					nr = k
			for p in [1, 2] if i % 3 else [0]:
				if nr >= 0 and g.lift.besetzt[nr][p] == 0 and f.zustand == "":
					_auf_sessel(f, nr, p)
			if f.zustand == "":
				_auf_piste(f)
				f.s = _laenge(f) * z.randf() * 0.9
		else: # steht schon an
			var r := 1 + (i - 39) / 4
			_belegen(f, r, (i - 39) % 4)
			(f.node as Node3D).position = _wart(r, (i - 39) % 4)
			f.weg = []
	for f in fahrer:
		if f.zustand == "piste":
			_piste(f, 0.2)
	_gaeste()


# --- Fahrer ----------------------------------------------------------------------------------------------------------------
func _laenge(f: Dictionary) -> float:
	return (_bahnen[f.piste].size() - 1) * 4.0


func _spiele(f: Dictionary, clip: String, tempo := 1.0) -> void:
	var a := f.anim as AnimationPlayer
	if a.current_animation != clip:
		if a.active:
			a.play(clip, 0.45)
		else: # in der Ferne steht die Bewegung still, die Haltung muss trotzdem stimmen
			a.active = true
			a.play(clip, 0.0)
			a.advance(0.0)
	a.speed_scale = tempo


func _auf_piste(f: Dictionary) -> void:
	f.zustand = "piste"
	f.s = 0.0
	f.koerper.process_mode = Node.PROCESS_MODE_INHERIT


func _auf_sessel(f: Dictionary, nr: int, p: int) -> void:
	g.lift.besetzt[nr][p] = 1
	f.zustand = "lift"
	f.nr = nr
	f.sitz = p
	f.koerper.process_mode = Node.PROCESS_MODE_DISABLED
	_spiele(f, "sessel")


func _belegen(f: Dictionary, reihe: int, spalte: int) -> void:
	if f.has("reihe") and _platz.get(int(f.reihe) * 4 + int(f.spalte)) == f.node:
		_platz.erase(int(f.reihe) * 4 + int(f.spalte))
	f.zustand = "warten"
	f.reihe = reihe
	f.spalte = spalte
	_platz[reihe * 4 + spalte] = f.node


## Warteplatz im lokalen Raum: hinter den Drehkreuzen in vier Bahnen, in Reihe 0 vor dem Sessel.
func _wart(reihe: int, spalte: int) -> Vector3:
	var o := g.lift.ort(SkiLift.EINSTIEG, SkiLift.SPUR + SkiLift.PLATZ[spalte], 0) if reihe == 0 else g.lift.ort(SPALTEN[3 - spalte], REIHEN[reihe], 0)
	o.y = g.hoehe(o.x, o.z)
	return o


func _pisten_ort(f: Dictionary, s: float) -> Vector2:
	var b: PackedVector2Array = _bahnen[f.piste]
	var i := clampf(s / 4.0, 0.0, b.size() - 1.001)
	var k := int(i)
	var p := b[k].lerp(b[k + 1], i - k)
	var d := (b[mini(k + 2, b.size() - 1)] - b[maxi(k - 1, 0)]).normalized()
	var l := _laenge(f)
	var rand := smoothstep(0.0, 40.0, s) * (1.0 - smoothstep(l - 45.0, l - 8.0, s))
	return p + Vector2(-d.y, d.x) * (float(f.mitte) + float(f.weite) * sin(TAU * s / float(f.takt))) * rand


func _piste(f: Dictionary, dt: float) -> void:
	var l := _laenge(f)
	var s: float = f.s
	var ziel := 8.6 * float(f.mut) * smoothstep(-6.0, 30.0, s) * lerpf(1.0, 0.24, smoothstep(l - 45.0, l - 4.0, s))
	f.v = move_toward(float(f.v), maxf(ziel, 1.4), dt * 3.0)
	f.s = s + float(f.v) * dt * 0.86
	if f.s >= l:
		f.weg = []
		if f.piste == "blau": # hinter der Talstation herum
			for q: Vector2 in [Vector2(-9.0, -14.0), Vector2(-9.5, 6.0), Vector2(-5.0, 18.0)]:
				f.weg.append(g.lift.ort(q.x, q.y, 0))
		else:
			f.weg.append(g.lift.ort(2.0, 26.0, 0))
		f.zustand = "zulauf"
		return
	var a := _pisten_ort(f, f.s)
	var b := _pisten_ort(f, float(f.s) + 1.2)
	var d := b - a
	var phase := fposmod(float(f.s) / float(f.takt), 1.0)
	var neig := 0.30 * sin(TAU * phase) * smoothstep(20.0, 45.0, s) * (1.0 - smoothstep(l - 60.0, l - 30.0, s)) * minf(float(f.v) / 8.0, 1.1)
	_stellen_ski(f, a, atan2(d.x, d.y), neig, dt)
	if s < 18.0 or s > l - 32.0:
		_spiele(f, "schuss")
	else:
		var an := f.anim as AnimationPlayer
		_spiele(f, "schwung", float(f.v) * 0.86 / float(f.takt) * 3.0)
		var soll := phase * an.current_animation_length
		if absf(wrapf(soll - an.current_animation_position, -1.5, 1.5)) > 0.12:
			an.seek(soll)


## Stellt den Fahrer auf den Hang: Ski liegen in Falllinie des Geländes, neig kippt ihn in die Kurve (positiv = nach links).
func _stellen_ski(f: Dictionary, o: Vector2, gier: float, neig: float, dt: float) -> void:
	var n := f.node as Node3D
	f.gier = lerp_angle(float(f.gier), gier, minf(1.0, dt * 7.0))
	var v := Vector2(sin(f.gier), cos(f.gier)) * 0.75
	var q := Vector2(v.y, -v.x) * 0.3
	var h := func(p: Vector2) -> Vector3: return Vector3(p.x, g.hoehe(p.x, p.y), p.y)
	var lang: Vector3 = h.call(o + v) - h.call(o - v)
	var quer: Vector3 = h.call(o + q) - h.call(o - q)
	var z := lang.normalized()
	var y := z.cross(quer).normalized()
	y = y.lerp(Vector3.UP, 0.45).normalized() # Menschen stehen eher lotrecht als senkrecht zum Hang
	var x := y.cross(z).normalized()
	n.basis = Basis(z, -neig) * Basis(x, z.cross(x).normalized(), z).orthonormalized()
	n.position = ((h.call(o + v) as Vector3) + (h.call(o - v) as Vector3)) / 2.0


func _geh_zu(f: Dictionary, z: Vector3, v: float, dt: float) -> bool:
	var n := f.node as Node3D
	var d := Vector2(z.x - n.position.x, z.z - n.position.z)
	if d.length() < 0.06:
		return true
	var o := Vector2(n.position.x, n.position.z).move_toward(Vector2(z.x, z.z), v * dt)
	_stellen_ski(f, o, atan2(d.x, d.y) if d.length() > 0.25 else float(f.gier), 0.0, dt)
	return false


## Freier Platz am Ende der Schlange, möglichst weit vorn.
func _anstellen(f: Dictionary) -> void:
	for r in range(1, REIHEN.size()):
		for s in [1, 2, 0, 3]:
			var hinten := false
			for r2 in range(r, REIHEN.size()): # nicht vor Wartende drängeln
				hinten = hinten or _platz.has(r2 * 4 + s)
			if not hinten:
				_belegen(f, r, s)
				return


func _warten(f: Dictionary, dt: float) -> void:
	var r: int = f.reihe
	var s: int = f.spalte
	var z := _wart(r, s)
	if not _geh_zu(f, z, SCHRITT * (1.35 if r > 2 else 1.0), dt):
		_spiele(f, "schieben", 1.1)
		return
	_spiele(f, "warten")
	var n := f.node as Node3D
	var blick := g.lift.u() if r == 0 else -g.lift.q()
	_stellen_ski(f, Vector2(n.position.x, n.position.z), atan2(blick.x, blick.z), 0.0, dt * 0.45)
	if r == 0:
		for k in g.lift.sessel.size(): # Sessel kommt von hinten und nimmt die Wartenden mit
			var w := g.lift.weg(k)
			if w > SkiLift.EINSTIEG - 0.35 and w < SkiLift.EINSTIEG + 0.25 and g.lift.besetzt[k][s] == 0:
				_platz.erase(s)
				f.erase("reihe")
				_auf_sessel(f, k, s)
				return
	elif r == 1:
		if not _platz.has(s) and _naechster_sessel() > 4.6:
			_belegen(f, 0, s)
	elif not _platz.has((r - 1) * 4 + s):
		_belegen(f, r - 1, s)


## Sekunden, bis der nächste Sessel am Einstieg ist.
func _naechster_sessel() -> float:
	var best := 99.0
	for k in g.lift.sessel.size():
		var w := g.lift.weg(k)
		var weg := 99.0
		if w > -0.5 and w < 0.0: # noch in der Talscheibe
			weg = 6.0
		elif w >= 0.0 and w < SkiLift.EINSTIEG:
			weg = SkiLift.EINSTIEG - w
		best = minf(best, weg / SkiLift.LANGSAM)
	return best


func _lift(f: Dictionary) -> void:
	var t := g.lift.platz(f.nr, f.sitz)
	var n := f.node as Node3D
	n.transform = Transform3D(t.basis * Basis(Vector3.UP, PI), t.origin)
	if g.lift.weg(f.nr) > float(g.plan.laenge) - SkiLift.AUSSTIEG:
		g.lift.besetzt[f.nr][f.sitz] = 0
		var l: float = g.plan.laenge
		var r: float = SkiLift.SPUR + SkiLift.PLATZ[f.sitz]
		f.weg = [g.lift.ort(l - 1.0, r + 0.3, 0), g.lift.ort(l + 6.0, r + 5.0, 0), g.lift.ort(l + 15.0, r + 14.0, 0)]
		f.gier = atan2(g.lift.u().x, g.lift.u().z)
		f.zustand = "abfahrt"
		f.v = 2.6
		f.koerper.process_mode = Node.PROCESS_MODE_INHERIT


func _process(dt: float) -> void:
	super(dt)
	var cam := get_viewport().get_camera_3d()
	for f in fahrer:
		match f.zustand:
			"piste":
				_piste(f, dt)
			"zulauf":
				_spiele(f, "schieben", 1.25)
				if f.weg.is_empty():
					_anstellen(f)
				elif _geh_zu(f, f.weg[0], 2.3, dt):
					f.weg.pop_front()
			"warten":
				_warten(f, dt)
			"lift":
				_lift(f)
			"abfahrt":
				_spiele(f, "schuss")
				if f.weg.is_empty():
					f.piste = "rot" if f.piste == "blau" and float(f.mut) > 0.95 else "blau"
					var b: PackedVector2Array = _bahnen[f.piste]
					f.weg = [Vector3(b[0].x, 0, b[0].y)]
					f.zustand = "start"
				elif _geh_zu(f, f.weg[0], 2.6, dt):
					f.weg.pop_front()
			"start":
				_spiele(f, "schieben", 1.2)
				if _geh_zu(f, f.weg[0], 2.6, dt):
					_auf_piste(f)
		if cam:
			var a := f.anim as AnimationPlayer
			var nah := cam.global_position.distance_squared_to((f.node as Node3D).global_position) < 140.0 * 140.0
			if a.active and not nah:
				a.advance(0.5) # Überblendung beenden, bevor die Haltung einfriert; erst der zweite Schritt zeigt sie ohne Rest
				a.advance(0.01)
			a.active = nah


# --- Gäste -----------------------------------------------------------------------------------------------------------------
func _gaeste() -> void:
	var auf := func(x: float, z: float, h := 0.0) -> Vector3: return Vector3(x, g.hoehe(x, z) + h, z)
	var orte := [ # [Art, Bewegung, x, z, Blickrichtung (0 = +z), Farbton]
		["wm_gast", "reden", 27.0, 26.8, 32, 0], ["wf_gast", "zuhoeren", 28.0, 28.4, 212, 0], ["wf_lila", "reden", 31.9, 31.2, 230, 1], ["wm_alt", "zuhoeren", 30.5, 30.0, 50, 0], ["wf_alt", "stehen", 24.0, 30.8, 45, 2],
		["wm_gast", "stehen", 26.4, 34.6, 60, 3], ["wf_gast", "reden", 29.9, 34.6, -65, 4], ["wm_alt", "umschauen", 28.4, 37.5, 190, 2],
		["wf_lila", "umschauen", -13.0, 7.6, 190, 0], ["wm_gast", "stehen", -14.6, 7.8, 175, 2], ["wf_alt", "stehen", 23.6, -0.2, 194, 1], ["wm_alt", "umschauen", 22.6, 1.0, 200, 3],
		["wm_gast", "sitzen", -3.0, 24.05, 160, 4], ["wf_gast", "sitzen", 22.1, 38.05, 200, 3], ["wf_lila", "reden", 11.2, 27.6, 200, 2], ["wf_alt", "umschauen", 13.4, 28.2, 215, 0]]
	for o: Array in orte:
		steht(o[0], o[1], auf.call(o[2], o[3]), o[4], o[5])
	var lw := g.lift.ort(8.4, 5.2, 0)
	steht("wm_liftwart", "umschauen", auf.call(lw.x, lw.z), 250)
	lw = g.lift.ort(float(g.plan.laenge) - 7.5, 5.6, 0)
	steht("wm_liftwart", "stehen", auf.call(lw.x, lw.z), 200)
	# hinter Theken: Stand, Kasse
	for o: Array in [["wf_alt", "reden", 33.0, 22.0, -28.0, Vector3(0.5, 0.17, -0.85)], ["wm_gast", "stehen", 33.0, 22.0, -28.0, Vector3(-1.1, 0.17, -0.95)], ["wm_liftwart", "zuhoeren", 24.0, -2.0, 14.0, Vector3(-0.7, 0.24, -1.25)], ["wf_gast", "stehen", 24.0, -2.0, 14.0, Vector3(0.7, 0.24, -1.25)]]:
		var b := Basis(Vector3.UP, deg_to_rad(o[4]))
		steht(o[0], o[1], (auf.call(o[2], o[3]) as Vector3) + b * (o[5] as Vector3), o[4], 0)
	# Hütte und Verleih: Sitzplätze aus haeuser.json, dazu Bedienung und Kundschaft
	var haus := func(n: String, x: float, y: float, h: float) -> Vector3:
		var t := Transform3D(Basis(Vector3.UP, deg_to_rad(g.plan[n][3])), Vector3(g.plan[n][0], g.plan[n][1], g.plan[n][2]))
		return t * SkiHaus.punkt(x, y, h)
	var daten: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/ski/haeuser.json"))
	var arten := ["wm_gast", "wf_gast", "wf_lila", "wm_alt", "wf_alt"]
	var k := 0
	for q: Array in daten.huette.sitze:
		k += 1
		if k % 5 in [1, 2, 4]:
			steht(arten[k % 5], "sitzen_tisch", haus.call("huette", q[0], q[1], daten.huette.masse[2]), 180.0 - float(q[2]), k)
	for q: Array in daten.verleih.sitze.slice(1, 3):
		k += 1
		steht(arten[k % 5], "sitzen", haus.call("verleih", q[0], q[1], daten.verleih.masse[2]), 180.0 - float(q[2]) + float(g.plan.verleih[3]), k)
	for o: Array in g.plan.get("personal", []):
		steht(o[1], o[2], haus.call(o[0], o[3], o[4], daten[o[0]].masse[2]), float(o[5]) + float(g.plan[o[0]][3]), 0)
	for o: Array in [["wf_gast", "reden", 1.35, 4.05, 140, 1], ["wm_gast", "zuhoeren", 2.35, 2.9, -30, 2], ["wm_alt", "umschauen", -2.6, 1.6, 40, 0], ["wf_lila", "stehen", -1.3, 5.9, 10, 3]]: # Terrasse
		steht(o[0], o[1], haus.call("huette", o[2], -o[3], 0.43), o[4], o[5])
	for o: Array in [[-5.4, 3.6, 0.0], [3.9, 4.6, 90.0]]:
		for s: Array in [[-0.35, 1.0], [0.4, -1.0]]:
			var b := Basis(Vector3.UP, deg_to_rad(o[2]))
			k += 1
			steht(arten[k % 5], "sitzen_tisch", (haus.call("huette", o[0], -float(o[1]), 0.43) as Vector3) + b * Vector3(s[0], -0.06, s[1] * 0.66), float(o[2]) + (180.0 if s[1] > 0 else 0.0), k)
	# Wege durchs Dorf und oben zwischen Bergstation, Hütte und Kreuz
	var wege := [[Vector2(-30, 4), Vector2(-16, 12), Vector2(8, 16), Vector2(20, 18), Vector2(27, 24)], [Vector2(20, 4), Vector2(8, 10), Vector2(-14, 10), Vector2(-28, 10)], [Vector2(-20, 34), Vector2(-4, 28), Vector2(14, 22), Vector2(22, 6)],
		[Vector2(60, -743), Vector2(76, -746), Vector2(86, -758), Vector2(106, -775), Vector2(134, -796)], [Vector2(74, -744), Vector2(84, -748), Vector2(92, -756), Vector2(116, -756)]]
	for i in wege.size():
		var p := PackedVector3Array()
		for q: Vector2 in wege[i]:
			p.append(auf.call(q.x, q.y))
		geht(arten[i % 5], p, fposmod(i * 0.37, 1.0), false, 0.4, i)
		if i < 3:
			geht(arten[(i + 2) % 5], p, fposmod(i * 0.37 + 0.45, 1.0), false, 0.4, i + 2)


## Stoff zu einem Materialnamen: Körper und Kleidung wie bei den Passanten, Ausrüstung aus SkiStoff.
static func winterstoff(n: String, ton := Color.WHITE) -> Material:
	if n == "handschuh":
		return SkiStoff.stoff("polster")
	for a: String in ["haut", "auge", "braue", "wimper", "haar", "kleid", "schuh_"]:
		if n.begins_with(a):
			return stoff(n, ton if a == "kleid" else Color.WHITE)
	return SkiStoff.stoff(n)


## Stellt eine Person auf; ab = Stelle im Bewegungsablauf 0 bis 1.
func person(art: String, bewegung: String, ton := Color.WHITE, ab := 0.0) -> Node3D:
	if not art.begins_with("w"):
		return super(art, bewegung, ton, ab)
	var s := (load(ORDNER + art + ".glb") as PackedScene).instantiate() as Node3D
	add_child(s)
	for m: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
		m.visibility_range_end = 420.0
		m.lod_bias = 0.8
		m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		m.extra_cull_margin = 1.2
		for i in m.mesh.get_surface_count():
			m.set_surface_override_material(i, winterstoff(m.mesh.surface_get_material(i).resource_name, ton))
	var a := s.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	a.play(bewegung)
	a.seek(ab * a.current_animation_length, true)
	return s
