extends "res://tools/bahntest.gd"
## Film: durch den Hauptbahnhof an den Zug, einsteigen, fahren (bahnhof); an einer Station der Stadt ankommen, aussteigen,
## hinausgehen (welt). godot --fixed-fps 60 -s tools/film_zug.gd -- <ordner> <bahnhof|welt> [szene …]

const Filmer := preload("res://tools/filmer.gd")
const ZIEL := "stadtmitte"

var f: Filmer
var nur: Array = []


func warte(sek: float) -> void:
	for i in int(sek * 60.0):
		await physics_frame
		if f:
			await f.takt()


func _will(n: String) -> bool:
	return nur.is_empty() or n in nur


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	nur = a.slice(2)
	f = Filmer.new(self, a[0])
	if a[1] == "welt":
		Bahnlinie.nur = [ZIEL]
		var w: Node = (load("res://src/bahn_welt.tscn") as PackedScene).instantiate()
		root.add_child(w)
		s = w.get("bahn")
		p = s.spieler
		f.einrichten(p)
		await warte(0.5)
		await _ankunft()
	else:
		s = (load("res://src/bahnhof.tscn") as PackedScene).instantiate() as StadtBahnhof
		root.add_child(s)
		p = s.spieler
		f.einrichten(p)
		await warte(0.5)
		for z in s.zuege: # warten, bis der Film sie losschickt
			z.plan = s.spielzeit() + 4000.0
			z.warte = 4000.0
		await _abfahrt()
	print("ERGEBNIS %d gut, %d Fehler" % [gut, schlecht])
	OS.kill(OS.get_process_id())


## Zu einem Weltpunkt, weich und zügig.
func _zu(ziel: Vector3, tempo := 2.0) -> bool:
	for i in 60 * 25:
		var d := ziel - p.global_position
		d.y = 0.0
		if d.length() < 0.3:
			return true
		p.auto_dir = d.normalized() * tempo
		p.rotation.y = lerp_angle(p.rotation.y, atan2(-d.x, -d.z), 0.05)
		await physics_frame
		await f.takt()
	p.auto_dir = Vector3.ZERO
	pruef("Weg nach %v" % ziel, false, ort_text())
	return false


func _hin(ort: Vector3, schau_: Vector3) -> void:
	p.auto_dir = Vector3.ZERO
	p.velocity = Vector3.ZERO
	p._wagen = null
	p.global_position = ort
	var d := schau_ - ort
	p.rotation.y = atan2(-d.x, -d.z)
	p.eye.rotation.x = -0.1
	p.figur.ruecken(ort)
	p.kamera.springen()
	await warte(0.3)


func _abfahrt() -> void:
	var z := s.zug_auf(1)
	if _will("z1_bahnhof"):
		await _hin(s.v(-2.5, -20.0, 0.05), s.v(0, 0, 0))
		await f.los("z1_bahnhof")
		for q: Array in [[0, -3], [0, 3], [4.5, 4.5], [4.5, 9.0]]:
			await _zu(s.v(q[0], q[1], 0))
		f.halt()
	var w := z.wagen[1]
	var best := 0
	for i in w.d.tueren.size():
		if absf(-_tuer(z, w, i).z - 23.5) + absf(_tuer(z, w, i).x) * 0.01 < absf(-_tuer(z, w, best).z - 23.5) + absf(_tuer(z, w, best).x) * 0.01:
			best = i
	var t := _tuer(z, w, best)
	var e := signf(23.5 + t.z)
	if _will("z2_einsteigen"):
		await _hin(Vector3(t.x + 7.0, 0.05, t.z - e * 2.6), t)
		await f.los("z2_einsteigen")
	else:
		await _hin(Vector3(t.x + 2.0, 0.05, t.z - e * 2.6), t)
	await _zu(Vector3(t.x + 0.4, 0, t.z - e * 2.3))
	await _zu(Vector3(t.x, 0, t.z + e * 0.7), 1.3)
	p.auto_dir = Vector3.ZERO
	await warte(0.4)
	pruef("eingestiegen", p._wagen == w, ort_text())
	p.ans_steuer(z) # Taste T im Zug
	await warte(1.4)
	pruef("am Führerstand", p.fzg == z and p.steuert())
	pruef("Kamera von hinten", p.outside)
	p.key(KEY_O)
	await warte(1.5)
	z.fahrstufe = 1.0
	p.test = {"gas": 0.0}
	await warte(8.0)
	pruef("fährt von Hand", absf(z.v) > 2.0, "%.0f km/h" % (absf(z.v) * 3.6))
	f.halt()
	await warte(6.0)
	if _will("z3_fahren"):
		await f.los("z3_fahren")
	await warte(7.0)
	print("  %.0f km/h, s %.0f" % [absf(z.v) * 3.6, z.s])
	f.halt()


func _ankunft() -> void:
	var o := s as Bahnlinie
	var h: BahnHalt = o.stationen[ZIEL]
	var z: LinienZug = o.zuege.filter(func(q: LinienZug) -> bool: return String(q.name) == "kern_a_0")[0]
	for i in 900:
		if z.station and z.station.ort == ZIEL and z.stand == BahnZug.Lage.STEHT:
			break
		await warte(1.0)
	print("  Zug steht in ", z.station.get("ort", "-"))
	var w: BahnWagen
	var oben: Vector3 = h.global_transform * BahnhofBau.at([23.5, 0.0, 0.0]) # vor der Treppe
	var tuer := []
	var d := INF
	for i in z.wagen.size():
		for q: Array in z.wagen[i].d.tueren:
			if q.size() < 5 or int(q[1]) != z.steigseite(i):
				continue
			var innen := z.wagen[i].to_global(BahnWagen.v(float(q[1]) * 0.6, q[0], float(q[2])))
			if absf(innen.distance_to(oben) - 9.0) < d:
				d = absf(innen.distance_to(oben) - 9.0)
				w = z.wagen[i]
				tuer = [innen, w.to_global(BahnWagen.v(float(q[1]) * 3.0, q[0], float(q[2])))]
	print("  Tür ", tuer, " Treppe ", oben)
	await _hin((tuer[0] as Vector3) + Vector3.UP * 0.1, tuer[1])
	p._wagen = w
	if _will("z5_aussteigen"):
		await f.los("z5_aussteigen")
	await warte(0.5)
	await _zu(tuer[1], 1.3)
	pruef("ausgestiegen", p._wagen == null, ort_text())
	await _zu(Vector3(p.global_position.x, 0, oben.z))
	for q: Array in [[23.5, 0], [21, 0], [4.5, 0], [2.6, 0], [0, 2.5]]:
		await _zu(h.global_transform * BahnhofBau.at([q[0], q[1], 0.0]), 2.2)
	pruef("unten an der Straße", absf(p.global_position.y - h.global_position.y + 7.26) < 0.4, ort_text())
	f.halt()
