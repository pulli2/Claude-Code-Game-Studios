extends "res://tools/autofahrt.gd"
## Film: in der Innenstadt zum geparkten Auto laufen, einsteigen, fahren, aussteigen (zentrum); Autobahn (strassen);
## Panzer am Stützpunkt (militaer). godot --fixed-fps 60 -s tools/film_auto.gd -- <ordner> <zentrum|strassen|militaer> [szene …]

const Filmer := preload("res://tools/filmer.gd")

var f: Filmer
var nur: Array = []


func _step(n: int) -> void:
	for i in n:
		await physics_frame
		if f:
			await f.takt()


func _will(n: String) -> bool:
	return nur.is_empty() or n in nur


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	nur = a.slice(2)
	f = Filmer.new(self, a[0])
	if not f.trocken: # ohne Grafikkarte liegt alles im Arbeitsspeicher; weglassen, was die Szene nicht zeigt
		StadtPlatz.ohne = {"zentrum": ["berge", "wachen", "badende", "bargaeste"], "ende": ["wachen", "badende", "bargaeste", "passanten"]}.get(a[1], [])
	s = (load("res://src/%s.tscn" % ("zentrum" if a[1] == "ende" else a[1])) as PackedScene).instantiate()
	if a[1] == "strassen":
		s.position = Vector3(StadtStrassen.WELT.x, 0, StadtStrassen.WELT.y)
	root.add_child(s)
	p = s.player
	if a[1] != "militaer" and not f.trocken:
		for n: ReflectionProbe in s.find_children("*", "ReflectionProbe", true, false):
			n.free()
	if a[1] == "strassen" and not f.trocken:
		s.stuetzpunkt.free()
	if "zeit" in s and s.zeit:
		s.zeit.laeuft = false
		s.zeit.stelle(14.5)
	f.einrichten(p)
	await _step(20)
	if a[1] == "militaer":
		await _panzer()
	elif a[1] == "ende":
		await _ende()
	else:
		v = get_nodes_in_group("strassenverkehr")[0]
		if a[1] == "zentrum":
			await _stadt()
		else:
			await _autobahn()
	print("Ergebnis: ", "alles in Ordnung" if bad == 0 else "%d Fehler" % bad)
	OS.kill(OS.get_process_id())


func _geh(ziel: Vector3, tempo := 1.7) -> bool:
	for i in 60 * 30:
		var d := ziel - p.global_position
		d.y = 0.0
		if d.length() < 0.3:
			p.auto_dir = Vector3.ZERO
			return true
		p.rotation.y = lerp_angle(p.rotation.y, atan2(-d.x, -d.z), 0.05)
		p.auto_dir = d.normalized() * minf(tempo, d.length() + 0.7)
		await _step(1)
	p.auto_dir = Vector3.ZERO
	_check(false, "kommt nicht bis %v, steht bei %v" % [ziel, p.global_position])
	return false


func _stell(ort: Vector3, schau: Vector3) -> void:
	p.auto_dir = Vector3.ZERO
	p.velocity = Vector3.ZERO
	p.global_position = ort
	var d := schau - ort
	p.rotation.y = atan2(-d.x, -d.z)
	p.eye.rotation.x = -0.1
	if s.has_method("_umkreis"):
		s._umkreis(ort)
	p.figur.ruecken(ort)
	p.kamera.springen()
	await _step(20)


## Dreht den Blick weich zum Fahrzeug und drückt E.
func _einsteigen(auto: Node3D, was: String) -> void:
	p.auto_dir = Vector3.ZERO
	for i in 40:
		var d := auto.global_position + Vector3.UP * 0.8 - (p.global_position + Vector3.UP * p.augenhoehe)
		p.rotation.y = lerp_angle(p.rotation.y, atan2(-d.x, -d.z), 0.12)
		p.eye.rotation.x = lerpf(p.eye.rotation.x, clampf(atan2(d.y, Vector2(d.x, d.z).length()), -0.4, 0.2), 0.12)
		await _step(1)
	print("  Hinweis: ", p.hud.prompt.text)
	p.use()
	for i in 60:
		await _step(1)
		if p.fzg:
			break
	_check(p.fzg != null and p.steuert(), "%s: mit E eingestiegen, am Steuer" % was)
	_check(p.outside, "%s: Kamera steht von hinten" % was)



## Fährt in der Innenstadt auf der Spur z nach Osten, ohne aufzufahren.
func _gerade(a: FahrAuto, z: float, vmax: float) -> void:
	var o := a.to_local(Vector3(a.global_position.x + 7.0 + maxf(a.fahrt, 0.0) * 0.8, a.global_position.y, z))
	var soll := atan(2.0 * o.x / maxf(o.length_squared(), 1.0) * a.radstand) / deg_to_rad(a.einschlag)
	var tempo := vmax
	for w: Dictionary in v.wagen:
		var d := a.to_local((w.node as Node3D).global_position)
		if d.z < 0.0 and d.z > -50.0 and absf(d.x) < 2.0:
			tempo = minf(tempo, sqrt(maxf(0.0, 6.0 * (-d.z - 8.0))))
	p.test = {"gas": clampf((tempo - a.fahrt) * 0.5, -1.0, 1.0), "lenken": clampf(-soll * 1.6, -1.0, 1.0)}


func _stadt() -> void:
	var im := {}
	for w: Dictionary in v.wagen:
		im[w.node] = true
	var c: StadtStrassenAuto = null
	for q: StadtStrassenAuto in get_nodes_in_group("autos"):
		if not im.has(q) and q.global_position.distance_to(Vector3(27, 0, 28)) < 2.0:
			c = q
	var tuer := c.to_global(Vector3(c.breite / 2.0 + 0.75, 0.0, 0.3)) # Beifahrerseite, dort ist der Gehweg
	await _step(60 * 30) # bis die Ampel vor uns grün wird
	await _stell(Vector3(2.0, 0.05, 36.0), Vector3(20, 0, 33))
	if _will("a1_laufen"):
		await f.los("a1_laufen")
	await _geh(Vector3(14.0, 0, 32.4))
	await _geh(tuer + Vector3(-3.0, 0, 1.2))
	await _geh(tuer, 1.2)
	await _einsteigen(c, "Auto")
	var a := p.fzg as FahrAuto
	if a == null:
		f.halt()
		return
	await _step(30)
	p.test = {"gas": 0.5, "lenken": 1.0}
	await _step(45)
	for i in 60 * 13:
		_gerade(a, 24.9, 13.0)
		await _step(1)
		if f.trocken and i % 60 == 0:
			print("    ", a.global_position.round(), " %.1f m/s" % a.fahrt)
	print("  Stadt: %.0f km/h bei %v" % [a.fahrt * 3.6, a.global_position])
	f.halt()
	for i in 60 * 6:
		_gerade(a, 24.9, 12.0)
		await _step(1)
	if _will("a3_aussteigen"):
		await f.los("a3_aussteigen")
	for i in 60 * 2:
		_gerade(a, 24.9, 7.0)
		await _step(1)
	p.test = {"bremse": 1.0}
	for i in 60 * 6:
		await _step(1)
		if absf(a.fahrt) < 0.1:
			break
	await _step(30)
	p.test = {}
	p.key(KEY_E)
	await _step(20)
	_check(p.fzg == null and p.mode == FahrSpieler.Mode.GEHEN, "ausgestiegen bei %v" % p.global_position)
	var seit := a.global_basis.x * signf(a.to_local(p.global_position).x)
	await _geh(p.global_position + seit * 1.5 - a.global_basis.z * 4.0, 1.2)
	f.halt()


func _autobahn() -> void:
	var w: Dictionary = v.wagen.filter(func(q: Dictionary) -> bool: return q.weg.name == "a_0" and q.v > 8.0 and q.s < q.weg.laenge[-1] - 2500.0 and (q.node as StadtStrassenAuto).modell() == "bmw_e30")[0]
	p.global_position = (w.node as Node3D).global_position + Vector3.UP * 40.0
	s._umkreis(p.global_position)
	var a := FahrAuto.aus(w.node)
	p.einsteigen(a, 0)
	var st := {"i": w.i, "ab": 0.0}
	for i in 60 * 5:
		_folge(a, w.weg, st, 36.0)
		await _step(1)
	if _will("a2_autobahn"):
		await f.los("a2_autobahn")
	for i in 60 * 11:
		_folge(a, w.weg, st, 38.0)
		await _step(1)
	_check(st.ab < 9.0, "Autobahn: %.0f km/h, Abstand zur Spur %.1f m" % [a.fahrt * 3.6, st.ab])
	f.halt()


func _panzer() -> void:
	var k: Node3D = get_nodes_in_group("fahrzeuge").filter(func(q: Node3D) -> bool: return q.titel == "Kampfpanzer" and q.is_visible_in_tree())[2]
	var ein: Vector3 = k.to_global(k.plaetze[0].ausstieg)
	var weg := (ein - k.global_position) * Vector3(1, 0, 1)
	await _stell(ein + weg.normalized() * 7.0 - k.global_basis.z * 5.0 + Vector3.UP * 0.05, k.global_position)
	if _will("p1_panzer"):
		await f.los("p1_panzer")
	await _geh(ein + weg.normalized() * 0.6, 1.9)
	await _einsteigen(k, "Panzer")
	if p.fzg == null:
		f.halt()
		return
	await _step(40)
	var ab := k.global_position
	p.umschalten() # der Fahrer kennt die Strecke, gefahren wird sie von Hand
	var weg_ := (k.fahrer.anfahrt as PackedVector3Array) + (k.fahrer.strecke as PackedVector3Array)
	p.umschalten()
	_check(p.steuert(), "Panzer: von Hand")
	var j := 0
	while j < weg_.size() - 1 and (absf(atan2(-k.to_local(weg_[j]).x, -k.to_local(weg_[j]).z)) > 0.7 or k.to_local(weg_[j]).length() < 14.0): # dort einfädeln, wohin er schon schaut
		j += 1
	if f.trocken:
		print("    Strecke ", Array(weg_.slice(maxi(0, j - 3), j + 12)).map(func(q: Vector3) -> String: return "%d,%d" % [q.x, q.z]))
	for i in 60 * 14:
		while j < weg_.size() - 1 and Vector2(weg_[j].x - k.global_position.x, weg_[j].z - k.global_position.z).length() < 9.0:
			j += 1
		var o := k.to_local(weg_[j])
		var ecke := atan2(-o.x, -o.z)
		var vmax := 9.0 if absf(ecke) < 0.5 else 2.0
		p.test = {"gas": clampf((vmax - k.tempo) * 0.5, -0.6, 0.9), "lenken": clampf(ecke * 1.6, -1.0, 1.0), "turm": Vector2(0.006, 0.0) if i > 420 and i < 600 else Vector2.ZERO}
		await _step(1)
		p._orbit = Vector2(lerpf(0.0, 0.75, smoothstep(120.0, 700.0, i)), 0.2)
		if f.trocken and i % 60 == 0:
			print("    ", k.global_position.round(), " %.1f m/s, Punkt %d %v" % [k.tempo, j, weg_[j].round()])
	print("  Panzer: %.0f m gefahren, %.0f km/h, Neigung %.2f" % [ab.distance_to(k.global_position), k.tempo * 3.6, k.global_basis.y.y])
	p.test = {"bremse": 1.0}
	for i in 60 * 6:
		await _step(1)
		if absf(k.tempo) < 0.1:
			break
	await _step(20)
	p.test = {}
	p.key(KEY_E)
	await _step(20)
	_check(p.fzg == null and p.mode == FahrSpieler.Mode.GEHEN, "aus dem Panzer ausgestiegen")
	var raus := (p.global_position - k.global_position) * Vector3(1, 0, 1)
	await _geh(p.global_position + raus.normalized() * 3.0 - k.global_basis.z * 2.0, 1.4)
	f.halt()


## Schluss: mit dem Aufzug der Tour Étoile auf die Dachterrasse, Blick aufs Meer, Rundflug mit Bergen dahinter.
func _ende() -> void:
	var lift: StadtAufzug = null
	for q: StadtAufzug in s.find_children("*", "StadtAufzug", true, false):
		if q.stops[1].name == "32":
			lift = q
	var tuer: Transform3D = lift.stops[0].frame
	var oben: Transform3D = lift.stops[1].frame
	if _will("e1_aufzug"):
		await _stell(tuer * Vector3(1.6, 0.05, 4.6), tuer.origin)
		await f.los("e1_aufzug")
		await _geh(tuer * Vector3(0.6, 0, 1.6))
		lift._call(0)
		await _step(50)
		await _geh(tuer * Vector3(0.0, 0, -1.1), 1.2)
		_check(lift.inside(0, p.global_position), "steht in der Kabine")
		for i in 40: # umdrehen
			p.rotation.y = lerp_angle(p.rotation.y, tuer.basis.get_euler().y + PI, 0.1)
			await _step(1)
		lift._ride(0)
		await _step(170)
		f.halt()
		while lift.busy:
			await _step(1)
		_check(p.global_position.y > 118.0, "oben auf %.1f m" % p.global_position.y)
	else:
		await _stell(oben * Vector3(0, 0.05, -1.1), oben * Vector3(0, 0, 3))
		lift._call(1)
	if _will("e2_terrasse"):
		await f.los("e2_terrasse")
	await _step(40)
	await _geh(oben * Vector3(-0.6, 0, 1.9), 1.4)
	await _geh(oben * Vector3(-0.8, 0, 6.0), 1.6)
	f.halt()
	await _stell(s.v(-42.6, 19.0, 118.6), s.v(-43.6, 10.0, 118.6))
	if _will("e3_meer"):
		await f.los("e3_meer")
		await _geh(s.v(-43.4, 13.6, 118.6), 1.4)
		for i in 60 * 4: # ans Geländer, Blick nach Westen aufs Meer
			p.rotation.y = lerp_angle(p.rotation.y, PI / 2.0 - 0.25 + 0.5 * smoothstep(80.0, 240.0, i), 0.05)
			p.eye.rotation.x = lerpf(p.eye.rotation.x, -0.16, 0.05)
			await _step(1)
		_check(p.global_position.y > 118.0, "am Geländer bei %v" % p.global_position)
		f.halt()
	if _will("e4_flug"):
		p.global_position = s.v(-43.6, 13.6, 118.6)
		p.rotation.y = PI / 2.0
		await _step(10)
		var c := Camera3D.new()
		c.fov = 58.0
		c.far = 6000.0
		c.attributes = p.eye.attributes
		s.add_child(c)
		var orte: Array[Vector3] = [Vector3(-47.5, 121.0, -8.5), Vector3(-62.0, 126.0, 4.0), Vector3(-130.0, 142.0, 50.0), Vector3(-260.0, 128.0, 95.0), Vector3(-430.0, 96.0, 110.0), Vector3(-520.0, 88.0, 112.0)]
		var ziele: Array[Vector3] = [Vector3(-43.0, 119.8, -13.6), Vector3(-42.0, 119.0, -14.0), Vector3(-20.0, 105.0, -20.0), Vector3(20.0, 85.0, -40.0), Vector3(80.0, 80.0, -60.0), Vector3(100.0, 85.0, -65.0)]
		c.position = orte[0]
		c.look_at(ziele[0])
		c.make_current()
		await f.los("e4_flug")
		const DAUER := 60 * 13
		for i in DAUER:
			var t := smoothstep(0.0, 1.0, float(i) / DAUER) * (orte.size() - 1)
			var k := mini(int(t), orte.size() - 2)
			var u := t - k
			var kurve := func(l: Array[Vector3]) -> Vector3:
				return l[k].cubic_interpolate(l[k + 1], l[maxi(0, k - 1)], l[mini(l.size() - 1, k + 2)], u)
			c.position = kurve.call(orte)
			c.look_at(kurve.call(ziele))
			await _step(1)
		f.halt()
