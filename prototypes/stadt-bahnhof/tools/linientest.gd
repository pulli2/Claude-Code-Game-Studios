extends SceneTree
## Prüft das Streckennetz ohne Bild: godot --headless -s tools/linientest.gd -- <umlauf|mitfahren|bedienen|hand> …
## umlauf: alle Züge fahren 40 Minuten im Zeitraffer (Zusammenstöße, Halte, Rucke). mitfahren: Figur steigt ein, fährt eine
## Station weiter und steigt aus. bedienen: Automaten, Aufzug, Bänke, Türen. hand: Führerstand übernehmen, fahren, Zwangsbremsung.

var o: Bahnlinie
var gut := 0
var schlecht := 0


func _init() -> void:
	_go.call_deferred()


func pruefe(ok: bool, was: String) -> void:
	if ok:
		gut += 1
	else:
		schlecht += 1
	print(("ok      " if ok else "FEHLER  ") + was)


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var w: Node = null
	if "welt" in a: # in der ganzen Stadt (braucht deren Projekt)
		w = (load("res://src/bahn_welt.tscn") as PackedScene).instantiate()
		root.add_child(w)
		o = w.get("bahn")
	else:
		o = Bahnlinie.new()
	o.ohne_strecke = "umlauf" in a
	if "umlauf" in a:
		Bahnlinie.nur = ["stadtmitte"]
	var t0 := Time.get_ticks_msec()
	if w == null:
		root.add_child(o)
	print("Aufbau %.1f s, %d Züge, %d Stationen" % [(Time.get_ticks_msec() - t0) / 1000.0, o.zuege.size(), o.stationen.size()])
	await process_frame
	await physics_frame
	for m in a:
		if m == "welt":
			continue
		await call("_" + m)
	print("%d gut, %d Fehler" % [gut, schlecht])
	quit(1 if schlecht else 0)


## Kleinster Abstand zweier Züge, gemessen zwischen den Achsen ihrer Wagen.
func abstand(x: LinienZug, y: LinienZug) -> float:
	var best := INF
	for u: Node3D in x.wagen:
		for v: Node3D in y.wagen:
			for f: float in [-9.0, 0.0, 9.0]:
				for g: float in [-9.0, 0.0, 9.0]:
					best = minf(best, u.to_global(Vector3(0, 0, f)).distance_to(v.to_global(Vector3(0, 0, g))))
	return best


func _umlauf() -> void:
	const DT := 0.05
	var besuche := {}
	var genau := 0.0
	for n: String in o.wege:
		var w: LinienWeg = o.wege[n]
		print("  %s: %s" % [n, ", ".join(w.halte.map(func(h: Dictionary) -> String: return "%s Gl.%d %s @%d" % [h.ort, h.gleis, "R" if h.seite > 0 else "L", h.s]))])
	for z: LinienZug in o.zuege:
		z.set_physics_process(false)
		z.set_process(false)
		besuche[z] = []
		z.angekommen.connect(func(q: LinienZug) -> void:
			besuche[q].append(q.station.ort))
	var alt := {}
	var ruck := 0.0
	var ruck_wo := ""
	var eng := INF
	var eng_wo := ""
	var warten := {}
	for i in int(40.0 * 60.0 / DT):
		o.zeit += DT
		for z: LinienZug in o.zuege:
			z._physics_process(DT)
			var p := z.wagen[0].global_position
			if alt.has(z):
				var d: float = p.distance_to(alt[z][0])
				if d < 100.0 and d - absf(z.v) * DT > ruck and z.stand == BahnZug.Lage.FAEHRT:
					ruck = d - absf(z.v) * DT
					ruck_wo = "%s %s" % [z.name, p]
			alt[z] = [p]
			warten[z] = 0.0 if absf(z.v) > 0.1 else float(warten.get(z, 0.0)) + DT
			if warten[z] > 420.0:
				pruefe(false, "%s steht seit 7 Minuten bei %s, Lage %d, Station %s" % [z.name, p, z.stand, z.station.get("ort", "-")])
				for b in z.stellwerk:
					if z.stellwerk[b] != z and b in z.fahrweg.bloecke.map(func(q: Dictionary) -> int: return q.b):
						print("    Block %d hält %s" % [b, z.stellwerk[b].name])
				return
			if z.stand == BahnZug.Lage.STEHT and z.station:
				genau = maxf(genau, absf(z.s - float(z.station.s)))
		if i % 10 == 0:
			for j in o.zuege.size():
				for k in j:
					var x: LinienZug = o.zuege[j]
					var y_: LinienZug = o.zuege[k]
					if x.wagen[0].global_position.distance_to(y_.wagen[0].global_position) > 60.0:
						continue
					var d := abstand(x, y_)
					if d < eng:
						eng = d
						eng_wo = "%s und %s bei %s" % [x.name, y_.name, x.global_mitte()]
	for z: LinienZug in o.zuege:
		var soll := {}
		for h in z.fahrweg.halte:
			soll[h.ort] = true
		var war := {}
		for n: String in besuche[z]:
			war[n] = true
		pruefe(war.size() == soll.size(), "%s: %d Halte, %d von %d Stationen: %s" % [z.name, besuche[z].size(), war.size(), soll.size(), ", ".join(besuche[z].slice(0, 9))])
	pruefe(genau < 0.4, "Haltegenauigkeit %.2f m" % genau)
	pruefe(ruck < 0.12, "größter Ruck %.3f m bei %s" % [ruck, ruck_wo])
	pruefe(eng > 4.0, "engster Abstand zweier Wagen %.1f m: %s" % [eng, eng_wo])


# --- Mit Figur -------------------------------------------------------------------------------------------------------------
func warte(sek: float) -> void:
	for i in int(sek * 60.0):
		await physics_frame


func wo() -> String:
	return "%.2v" % o.spieler.global_position


func stell(h: BahnHalt, x: float, y: float, z: float) -> void:
	o.spieler.velocity = Vector3.ZERO
	o.spieler._wagen = null
	o.spieler.global_position = h.global_transform * BahnhofBau.at([x, y, z + 0.05])
	await warte(0.3)


## Geht zu einem Weltpunkt (Höhe zählt nicht).
func geh(ziel: Vector3, je := 20.0) -> bool:
	var p := o.spieler
	for i in int(je * 60.0):
		var d := ziel - p.global_position
		d.y = 0.0
		if d.length() < 0.35:
			break
		p.auto_dir = d.normalized()
		p.rotation.y = lerp_angle(p.rotation.y, atan2(-d.x, -d.z), 0.2)
		await physics_frame
	p.auto_dir = Vector3.ZERO
	await warte(0.2)
	var rest := ziel - p.global_position
	return Vector2(rest.x, rest.z).length() < 0.8


## Weg in Koordinaten der Station: Punkte (x, y), am Ende Höhe z.
func weg(h: BahnHalt, was: String, start: Array, l: Array, z: float) -> void:
	await stell(h, start[0], start[1], start[2])
	var ok := true
	for q: Array in l:
		ok = ok and await geh(h.global_transform * BahnhofBau.at([q[0], q[1], 0.0]))
		if not ok:
			print("        hängt bei %.2v auf dem Weg nach %s" % [h.to_local(o.spieler.global_position), q])
			break
	var y: float = h.global_transform.affine_inverse().basis.y.dot(o.spieler.global_position - h.global_position)
	pruefe(ok and absf(y - z) < 0.25, "%s: %s, Höhe %.2f" % [h.titel, was, y])


func _bedienen() -> void:
	for n: String in o.stationen:
		var h: BahnHalt = o.stationen[n]
		if h.art == "hbf":
			continue
		if h.art == "berg":
			if not o.welt: # ohne Karte fehlt hier der Berg
				var schnee := BoxShape3D.new()
				schnee.size = Vector3(90, 1, 120)
				o._static(schnee, h.global_position + Vector3(0, -1.36, 0))
			await weg(h, "vom Bahnsteig über den Übergang ins Haus und zum Lift", [0, 2.5, 0], [[27, 2.5], [31, 1.2], [38, 0], [43, 0], [43, 7], [43, 12], [43, 26], [43, 31]], -0.86)
			continue
		await weg(h, "Treppe hinauf", [2.6, 0, -7.26], [[4.5, 0], [21, 0]], 0.0)
		await weg(h, "Treppe hinunter", [21, 0, 0], [[4, 0], [2.6, 0]], -7.26)
	for h: BahnHalt in o.halte_alle():
		for a in h.aufzuege:
			o.spieler.global_position = a.global_transform * Vector3(0, 0.05, 0.1)
			await warte(0.5)
			a.rufen(1)
			await warte(10.0)
			var oben := absf(h.to_local(o.spieler.global_position).y - (6.0 if h.art == "hbf" else 0.0)) < 0.25
			var raus := a.global_transform.basis.z * 2.2 + a.global_position
			var ok := await geh(raus, 6.0)
			pruefe(oben and ok, "%s: Aufzug hinauf und aussteigen, %s" % [h.titel, wo()])
		var karten := 0
		var dosen := 0
		for b in h.baue:
			for n: String in b.teile:
				var f: BahnTeil = b.teile[n]
				var t: Dictionary = f.get_meta("teil")
				if h.art != "hbf" and t.get("aktion", "") == "fahrkarte":
					await stell(h, 0, 0, 0)
					o.karte = 0
					f.toggle()
					karten += 1 if o.karte > 0 else -100
				elif h.art != "hbf" and t.get("aktion", "") == "getraenk":
					var vor := o.get_children().filter(func(q: Node) -> bool: return q is RigidBody3D)
					f.toggle()
					await warte(1.2)
					var neu := o.get_children().filter(func(q: Node) -> bool: return q is RigidBody3D and not q in vor)
					var y := h.to_local(neu[0].global_position).y if neu else -99.0
					dosen += 1 if y > 0.1 and y < 1.0 or h.art != "berg" and y > -7.2 and y < -6.3 else -100
		if h.art != "hbf":
			pruefe(karten > 0 and dosen >= 0, "%s: %d Fahrkarten, %d Dosen" % [h.titel, karten, dosen])
	# sitzen: an jeder Station ein Platz
	for h: BahnHalt in o.halte_alle():
		var l := o.punkte.filter(func(q: Dictionary) -> bool: return q.has("sitz") and q.sitz.distance_to(h.global_position) < 70.0)
		var gut_ := 0
		for q: Dictionary in l.slice(0, 40, 7):
			o.spieler.setzen(q)
			await warte(0.3)
			var sitzt := o.spieler.mode == BahnSpieler.Mode.SITZEN
			o.spieler.aufstehen()
			await warte(0.4)
			if sitzt and o.spieler.mode == BahnSpieler.Mode.GEHEN and absf(o.spieler.global_position.y - q.sitz.y) < 1.2:
				gut_ += 1
			else:
				print("        Sitz ", q.sitz, " ", wo())
		pruefe(gut_ == l.slice(0, 40, 7).size() and gut_ > 0, "%s: %d von %d Plätzen, hinsetzen und aufstehen" % [h.titel, gut_, l.size()])


func zug(n: String) -> LinienZug:
	return o.zuege.filter(func(z: LinienZug) -> bool: return z.name == n)[0]


## Einsteigen, bis zu einem Halt mitfahren, aussteigen.
func _fahrt(n: String, ab: String, bis: String) -> void:
	var z := zug(n)
	for i in 900:
		if z.station and z.station.ort == ab and z.stand == BahnZug.Lage.STEHT:
			break
		await warte(1.0)
	z.warte = maxf(z.warte, 20.0)
	var w := z.wagen[1]
	var hbf: BahnHalt = o.stationen[ab]
	# Tür auf der Bahnsteigseite, der Mitte am nächsten
	var tuer := func(m: Vector3) -> Array:
		var best := []
		var d := INF
		for q: Array in w.d.tueren:
			if q.size() < 5 or int(q[1]) != z.steigseite(1):
				continue
			var innen := w.to_global(BahnWagen.v(float(q[0]) if absf(q[0]) > 2.0 else float(q[1]), 0.0, 0.0))
			innen = w.to_global(BahnWagen.v(float(q[1]) * 0.6, q[0], float(q[2])))
			var aussen := w.to_global(BahnWagen.v(float(q[1]) * 3.0, q[0], float(q[2])))
			if innen.distance_to(m) < d:
				d = innen.distance_to(m)
				best = [innen, aussen]
		return best
	var t: Array = tuer.call(hbf.global_position)
	o.spieler._wagen = null
	o.spieler.velocity = Vector3.ZERO
	o.spieler.global_position = Vector3(t[1].x, hbf.global_position.y + 0.1, t[1].z)
	await warte(2.5)
	var drin := await geh(t[0], 6.0)
	pruefe(drin and o.spieler._wagen == w, "%s: Einsteigen in %s nach %s, %s" % [o.titel_von(ab), z.nummer, z.ziel, wo()])
	await warte(0.3)
	o.spieler.global_position = w.to_global(BahnWagen.v(0, 0, 1.25)) if o.spieler._wagen == w else o.spieler.global_position
	await warte(0.5)
	var fuss := w.to_local(o.spieler.global_position).y
	var tief := INF
	var hoch := -INF
	var schnell := 0.0
	for i in 900 * 6:
		await warte(1.0 / 6.0)
		var y := w.to_local(o.spieler.global_position).y
		tief = minf(tief, y)
		hoch = maxf(hoch, y)
		schnell = maxf(schnell, z.v)
		if z.station and z.station.ort == bis or o.spieler._wagen != w:
			break
	pruefe(o.spieler._wagen == w and hoch - tief < 0.15 and schnell > 10.0, "  Fahrt bis %s: %.0f km/h, Höhe im Wagen %.2f bis %.2f (Start %.2f), %s" % [o.titel_von(bis), schnell * 3.6, tief, hoch, fuss, wo()])
	await warte(2.5)
	t = tuer.call(o.spieler.global_position)
	await geh((t[0] as Vector3).lerp(o.spieler.global_position, 0.0) - (t[1] - t[0]) * 0.25, 8.0)
	var raus := await geh(t[1], 6.0)
	pruefe(raus and o.spieler._wagen == null and absf(o.spieler.global_position.y - (o.stationen[bis] as BahnHalt).global_position.y) < 0.2, "  Aussteigen %s, %s" % [o.titel_von(bis), wo()])


func _mitfahren() -> void:
	await _fahrt("kern_a_0", "stadtmitte", "oststadt")
	await _fahrt("berg_b_0", "hbf", "berg")
	await _fahrt("berg_a_0", "berg", "hbf")
	await _fahrt("flug_a_0", "oststadt", "flug_strand")


func _hand() -> void:
	var z := zug("ring_a_0")
	while z.station.is_empty():
		await warte(1.0)
	z.warte = 500.0
	var q: Dictionary = z.punkte.filter(func(r: Dictionary) -> bool: return r.get("art", "") == "fahrer")[0]
	o.spieler.setzen(q)
	if z.tueren_offen:
		o.spieler.key(KEY_O)
	await warte(0.5)
	var s0 := z.s
	o.spieler.test = {"gas": 0.0}
	z.fahrstufe = 1.0
	await warte(20.0)
	var v := z.v
	z.fahrstufe = -1.0
	for k in 60:
		if absf(z.v) > 0.0:
			await warte(1.0)
	pruefe(absf(v) > 3.0 and absf(z.s - s0) > 20.0 and absf(z.v) < 0.05, "Führerstand: %.0f km/h nach 20 s, Weg %.0f m" % [v * 3.6, z.s - s0])
	# auf den nächsten Zug auffahren: die Sicherung muss vorher bremsen
	z.fahrstufe = 1.0
	var andere := o.zuege.filter(func(x: LinienZug) -> bool: return x != z)
	for x: LinienZug in andere:
		x.warte = 5000.0
	var eng := INF
	for i in 600:
		await warte(0.5)
		if z.fahrstufe > -0.4:
			z.fahrstufe = 1.0
		for x: LinienZug in andere:
			eng = minf(eng, abstand(x, z))
		if absf(z.v) < 0.05 and i > 20:
			break
	pruefe(absf(z.v) < 0.05 and eng > 4.0, "Zwangsbremsung vor belegtem Abschnitt, engster Abstand %.1f m" % eng)
	o.spieler.aufstehen()
	await warte(0.4)
	pruefe(o.spieler.mode == BahnSpieler.Mode.GEHEN and o.spieler._wagen != null, "Aufstehen im Führerstand, %s" % wo())
	o.spieler.test = {}
	for x: LinienZug in andere:
		x.warte = 3.0
	var besucht := []
	z.angekommen.connect(func(y: LinienZug) -> void: besucht.append(y.station.ort))
	await warte(400.0)
	pruefe(besucht.size() > 1, "danach wieder nach Fahrplan: %s" % ", ".join(besucht))
