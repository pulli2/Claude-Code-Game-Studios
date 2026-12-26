extends SceneTree
## Prüft Autos wie im Spiel, ohne Bild: geparktes Auto nehmen, Wagen aus dem Verkehr übernehmen, von Hand fahren,
## T zum Mitfahren, aussteigen, und ob der Verkehr vor dem abgestellten Wagen hält.
## godot --headless --fixed-fps 60 -s tools/autofahrt.gd -- [strassen|umland|zentrum]

var s: Node3D
var p: FahrSpieler
var v: StadtStrassenVerkehr
var bad := 0


func _init() -> void:
	_go.call_deferred()


func _check(ok: bool, text: String) -> void:
	print("  OK      " if ok else "  FEHLER  ", text)
	if not ok:
		bad += 1


func _step(n: int) -> void:
	for i in n:
		await physics_frame


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	s = (load("res://src/%s.tscn" % (a[0] if a else "strassen")) as PackedScene).instantiate()
	root.add_child(s)
	await _step(5)
	p = s.player
	v = get_nodes_in_group("strassenverkehr")[0]
	print("%d Wagen im Verkehr, %d Autos insgesamt" % [v.wagen.size(), get_nodes_in_group("autos").size()])
	await _geparkt()
	for weg in ["ring_nord", "a_0", "stadt_a", "kueste_a"]:
		await _uebernehmen(weg)
	await _abgestellt()
	print("Ergebnis: ", "alles in Ordnung" if bad == 0 else "%d Fehler" % bad)
	quit(bad)


## Aussteigen, sobald das Fahrzeug es zulässt.
func _raus(f: Node3D) -> bool:
	for i in 1200:
		if p.fzg == null:
			break
		p.test = {"bremse": 1.0} if p.steuert() else {}
		if i % 30 == 0:
			p.aufstehen()
		await _step(1)
	p.test = {}
	await _step(10)
	return p.fzg == null and p.mode == FahrSpieler.Mode.GEHEN


func _geparkt() -> void:
	var im := {}
	for w: Dictionary in v.wagen:
		im[w.node] = true
	var park := get_nodes_in_group("autos").filter(func(q: Node) -> bool: return not im.has(q))
	print("Geparkt: ", park.size())
	for modell: String in FahrAuto.ARTEN:
		var da := park.filter(func(q: StadtStrassenAuto) -> bool: return q.modell() == modell)
		if da.is_empty():
			print("  kein geparkter ", modell)
			continue
		var c := da[da.size() / 2] as StadtStrassenAuto
		p.global_position = c.global_transform * Vector3(-c.breite / 2.0 - 0.7, 0.1, 0.0)
		await _step(20) # Körper der Umgebung entstehen
		p.look_at(Vector3(c.global_position.x, p.global_position.y, c.global_position.z))
		p.eye.rotation.x = -0.25
		await _step(2)
		var gesehen := FahrAuto.im_blick(p)
		_check(gesehen == c, "%s im Blick" % modell)
		var f := FahrAuto.aus(c)
		p.einsteigen(f, 0)
		var ab := f.global_position
		p.test = {"gas": 0.7, "lenken": 1.0} # links aus der Lücke, der Vordermann gibt notfalls nach
		await _step(150)
		p.test = {"gas": 0.7, "lenken": -0.6}
		await _step(60)
		_check(f.global_position.distance_to(ab) > 3.0, "%s fährt aus der Lücke, %.1f m, %.0f km/h" % [modell, f.global_position.distance_to(ab), f.fahrt * 3.6])
		_check(absf(f.global_position.y - ab.y) < 0.6 and f.global_basis.y.y > 0.97, "%s steht aufrecht (%.2f m, %.3f)" % [modell, f.global_position.y - ab.y, f.global_basis.y.y])
		_check(await _raus(f), "%s aussteigen" % modell)
		var o := f.to_local(p.global_position)
		_check(absf(o.x) > c.breite / 2.0 or absf(o.z) > c.laenge / 2.0, "steht neben dem Wagen %v" % o)


## Lenkt wie ein Spieler auf einen Punkt des Fahrwegs voraus.
func _folge(f: FahrAuto, weg: Dictionary, st: Dictionary, vmax: float) -> void:
	var hier := v.to_local(f.global_position)
	var pts: PackedVector3Array = weg.punkte
	var best := INF
	for k in range(st.i, mini(st.i + 40, pts.size() - 1)):
		var d := pts[k].distance_to(hier)
		if d < best:
			best = d
			st.i = k
	var l: PackedFloat32Array = weg.laenge
	var q: Array = v._punkt(weg, l[st.i] + 5.0 + maxf(f.fahrt, 0.0) * 0.55, st.i)
	var z := f.to_local(v.to_global(q[0]))
	var kurve := 2.0 * z.x / maxf(z.length_squared(), 1.0)
	var soll := atan(kurve * f.radstand) / minf(deg_to_rad(f.einschlag), atan(f.radstand * f.haft * 1.08 / maxf(f.fahrt * f.fahrt, 1.0)))
	var tempo := minf(vmax, float(weg.grenze[mini(st.i + 1, pts.size() - 1)])) if weg.has("grenze") else vmax
	for w: Dictionary in v.wagen: # nicht auffahren
		var d := f.to_local((w.node as Node3D).global_position)
		if d.z < 0.0 and d.z > -60.0 and absf(d.x) < 2.0:
			tempo = minf(tempo, sqrt(maxf(0.0, 7.0 * (-d.z - 9.0))))
	p.test = {"gas": clampf((tempo - f.fahrt) * 0.5, -1.0, 1.0), "lenken": clampf(-soll, -1.0, 1.0)}
	st.ab = maxf(st.ab, best)


func _uebernehmen(name_: String) -> void:
	print("Aus dem Verkehr: ", name_)
	var w: Dictionary = {}
	for q: Dictionary in v.wagen:
		if q.weg.name == name_ and q.s < q.weg.laenge[-1] - 2500.0 and q.v > 8.0:
			w = q
			break
	if w.is_empty():
		print("  kein freier Wagen")
		return
	var weg: Dictionary = w.weg
	var st := {"i": w.i, "ab": 0.0}
	var v0: float = w.v
	p.global_position = (w.node as Node3D).global_position + Vector3.UP * 40.0
	s._umkreis(p.global_position) # Boden am neuen Ort sofort fest
	var f := FahrAuto.aus(w.node)
	p.einsteigen(f, 0)
	await _step(1)
	_check(absf(f.fahrt - v0) < 1.5, "übernimmt mit vollem Tempo (%.1f statt %.1f m/s)" % [f.fahrt, v0])
	var stoss := 0
	var los := f.global_position
	var weit := 0.0
	var hoch := 0.0
	for i in 60 * 45:
		_folge(f, weg, st, weg.tempo)
		var vor := f.fahrt
		await _step(1)
		if vor - f.tempo.dot(-f.global_basis.z) > 2.0:
			stoss += 1
			if stoss < 4:
				print("    Stoß bei %v, %s" % [v.to_local(f.global_position), range(f.get_slide_collision_count()).map(func(k: int) -> String: return str((f.get_slide_collision(k).get_collider() as Node).get_path()))])
		weit += absf(f.fahrt) / 60.0
		hoch = maxf(hoch, absf(v.to_local(f.global_position).y - (v._punkt(weg, weg.laenge[st.i], st.i)[0] as Vector3).y))
	_check(stoss == 0, "von Hand %.0f m ohne Anstoß (%d)" % [weit, stoss])
	_check(st.ab < 9.0, "bleibt auf der Straße (%.1f m Punktabstand), Höhe weicht %.2f m ab" % [st.ab, hoch])
	p.umschalten()
	_check(not p.steuert() and f._spur, "T: fährt von allein weiter")
	var ab := f.global_position
	await _step(60 * 20)
	_check(f.global_position.distance_to(ab) > 40.0, "mitgefahren %.0f m" % f.global_position.distance_to(ab))
	p.umschalten()
	await _step(60)
	_check(p.steuert() and f.fahrt > 1.0, "T: wieder am Steuer mit %.0f km/h" % (f.fahrt * 3.6))
	p.umschalten()
	await _step(30)
	var auto := f.auto
	_check(await _raus(f), "aussteigen aus dem fahrenden Wagen, der dafür hält")
	await _step(60 * 12)
	var weiter := v.wagen.filter(func(q: Dictionary) -> bool: return q.node == auto)
	_check(weiter.size() == 1 and weiter[0].v > 2.0, "der Wagen fährt ohne uns weiter")


## Mitten auf der Spur anhalten und aussteigen: alle dahinter müssen halten, keiner fährt hinein.
func _abgestellt() -> void:
	print("Abgestellt auf der Ringstraße")
	var w: Dictionary = v.wagen.filter(func(q: Dictionary) -> bool: return q.weg.name == "ring_nord" and q.v > 8.0)[3]
	p.global_position = (w.node as Node3D).global_position + Vector3.UP * 40.0
	s._umkreis(p.global_position)
	var f := FahrAuto.aus(w.node)
	p.einsteigen(f, 0)
	p.test = {"gas": -1.0}
	for i in 600:
		await _step(1)
		if f.fahrt < 0.3:
			break
	_check(await _raus(f), "aussteigen auf der Fahrbahn")
	var o := f.global_position
	p.global_position = f.to_global(Vector3(9, 0.3, 0))
	var eng := INF
	var steht := 0
	for i in 60 * 60:
		await _step(1)
		steht = 0
		for q: Dictionary in v.wagen:
			var c := q.node as StadtStrassenAuto
			var d := f.to_local(c.global_position)
			if absf(d.x) < 1.8 and absf(d.y) < 2.0:
				eng = minf(eng, absf(d.z) - (c.laenge + f.laenge) / 2.0)
			if d.length() < 60.0 and q.v < 0.2:
				steht += 1
	_check(steht > 0, "%d Wagen warten dahinter" % steht)
	_check(eng > 0.5, "kleinster Abstand %.1f m" % eng)
	_check(f.global_position.distance_to(o) < 0.05, "der abgestellte Wagen steht fest")
	p.einsteigen(f, 0)
	p.umschalten()
	await _step(60 * 15)
	_check(f._spur and f._spur.v > 3.0, "wieder eingestiegen und vom Auto weitergefahren")
	await _raus(f)
