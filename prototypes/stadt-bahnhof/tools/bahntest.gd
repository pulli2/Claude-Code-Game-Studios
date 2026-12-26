extends SceneTree
## Spieltest des Bahnhofs ohne Bild: godot --headless --fixed-fps 60 -s tools/bahntest.gd -- [abschnitt …]
## Abschnitte: wege, bedienen, zug, fahren, umlauf, sitze. Ohne Angabe laufen alle.

var s: StadtBahnhof
var p: BahnSpieler
var gut := 0
var schlecht := 0


func _init() -> void:
	_go.call_deferred()


func pruef(was: String, ok: bool, mehr := "") -> void:
	if ok:
		gut += 1
		print("ok      ", was, " ", mehr)
	else:
		schlecht += 1
		print("FEHLER  ", was, " ", mehr)


func ort_text() -> String:
	var q := p.global_position
	return "(%.2f, %.2f, %.2f)" % [q.x, -q.z, q.y]


func warte(sek: float) -> void:
	for i in int(sek * 60.0):
		await physics_frame


func stell(x: float, y: float, z: float) -> void:
	p.velocity = Vector3.ZERO
	p.global_position = s.v(x, y, z + 0.05)
	p._wagen = null
	await warte(0.3)


## Geht Punkte ab; true, wenn alle erreicht sind.
func geh(l: Array, je := 25.0) -> bool:
	for q: Array in l:
		var n := 0
		while true:
			var d := Vector3(q[0] - p.global_position.x, 0, -q[1] - p.global_position.z)
			if d.length() < 0.35:
				break
			p.auto_dir = d.normalized()
			p.rotation.y = lerp_angle(p.rotation.y, atan2(-d.x, -d.z), 0.2)
			await physics_frame
			n += 1
			if n > je * 60.0:
				p.auto_dir = Vector3.ZERO
				print("        hängt bei ", ort_text(), " auf dem Weg nach ", q)
				return false
	p.auto_dir = Vector3.ZERO
	await warte(0.2)
	return true


func hoehe(z: float) -> bool:
	return absf(p.global_position.y - z) < 0.25


func schau(ziel: Vector3) -> void:
	var a := p.eye.global_position
	var d := ziel - a
	p.rotation.y = atan2(-d.x, -d.z)
	p.eye.rotation = Vector3(atan2(d.y, Vector2(d.x, d.z).length()), 0, 0)
	p.force_update_transform()


func _go() -> void:
	s = (load("res://src/bahnhof.tscn") as PackedScene).instantiate() as StadtBahnhof
	root.add_child(s)
	p = s.spieler
	await warte(1.0)
	for z in s.zuege: # für den Test stehen alle Züge am Bahnsteig, bis _fahren sie losschickt
		z.plan = s.spielzeit() + 4000.0
		z.warte = 4000.0
	var a := OS.get_cmdline_user_args()
	for k: String in (a if a.size() else PackedStringArray(["wege", "bedienen", "zug", "fahren", "umlauf", "sitze"])):
		print("== ", k)
		await call("_" + k)
	print("ERGEBNIS %d gut, %d Fehler" % [gut, schlecht])
	quit(1 if schlecht else 0)


func _wege() -> void:
	await stell(0, -14, 0)
	pruef("Vorplatz, Haupttür, Halle, Hausbahnsteig", await geh([[0, -3], [0, 3], [4.5, 4.5], [4.5, 11], [0.5, 17], [0, 22.5]]) and hoehe(0), ort_text())
	await stell(-16.1, 11.5, 0)
	pruef("Rolltreppe hinauf zur Galerie", await geh([[-16.1, 14.68], [-1.6, 14.68]]) and hoehe(6), ort_text())
	pruef("Galerie, Brücke zum Bahnsteig 2", await geh([[0, 18], [0, 39.8], [-3.6, 40.55]]) and hoehe(6), ort_text())
	pruef("Rolltreppe hinunter zum Bahnsteig 2", await geh([[-19.5, 40.55]]) and hoehe(0), ort_text())
	pruef("Rolltreppe hinauf vom Bahnsteig 2", await geh([[-19.5, 38.85], [-3.2, 38.85]]) and hoehe(6), ort_text())
	pruef("Brücke zum Bahnsteig 3, Treppe hinunter", await geh([[0, 40], [0, 56.4], [4, 56.4], [18, 56.4]]) and hoehe(0), ort_text())
	pruef("Treppe hinauf vom Bahnsteig 3", await geh([[3.4, 56.4]]) and hoehe(6), ort_text())
	await stell(16, 13.92, 0)
	pruef("Treppe in der Halle", await geh([[1.8, 13.92]]) and hoehe(6), ort_text())
	await stell(-3, -10, 0)
	pruef("Seitenweg am Gebäude vorbei zum Bahnsteig", await geh([[-7, -3.2], [-50, -3.2], [-57.5, 5], [-57.5, 23]]) and hoehe(0), ort_text())
	pruef("Rampe am Bahnsteigende", await _tor("steigtor_0_0") and await geh([[-60, 25.6], [-68, 25.6], [-72, 23.5], [-86, 23.5]]) and absf(p.global_position.y + 0.2) < 0.15, ort_text())
	await stell(-92.65, 80.6, -1.06)
	pruef("Treppe zum Stellwerk", await geh([[-92.65, 87.4]]) and hoehe(2.3), ort_text())
	await stell(112, 89.5, -1.06)
	pruef("Lokschuppen", await geh([[121, 89.5], [140, 89.5]]) and p.global_position.y > -1.2, ort_text())
	await stell(-70, -44, 0)
	pruef("Straße und Zebrastreifen", await geh([[-64.0, -45.6], [-20, -47], [0, -47], [0, -61.5]]) and hoehe(0), ort_text())
	for l: Array in [["Wartesaal", [[-20, 11.8], [-33.45, 11.8], [-33.45, 7.4], [-38.8, 7.0]]], ["Ladenpassage rechts", [[20, 11.8], [40, 11.8]]]]:
		await stell(0, 11.2, 0)
		pruef(l[0], await geh(l[1]), ort_text())


## Öffnet ein Tor oder eine Tür der Bauten, wie es die Taste E tut.
func _tor(n: String) -> bool:
	for b in s.bauten:
		if b.teile.has(n):
			b.teile[n].toggle()
			await warte(1.5)
			return true
	return false


func _bedienen() -> void:
	for b in s.bauten:
		for n: String in b.teile:
			var f: BahnTeil = b.teile[n]
			var t: Dictionary = f.get_meta("teil")
			if t.art in ["knopf", "taste", "hahn"] and f.hint == "":
				print("        ohne Text: ", n)
	await stell(0, 2, 0)
	var vorher := s.karte
	s.haus.teile.karten_0.toggle() if s.haus.teile.has("karten_0") else null
	pruef("Fahrkarte ziehen", s.karte != vorher, "Gleis %d" % s.karte)
	var lose := s.get_children().filter(func(n: Node) -> bool: return n is RigidBody3D).size()
	for n: String in s.haus.teile:
		if String((s.haus.teile[n].get_meta("teil") as Dictionary).get("aktion", "")) == "getraenk":
			s.haus.teile[n].toggle()
			break
	await warte(1.0)
	var neu := s.get_children().filter(func(n: Node) -> bool: return n is RigidBody3D)
	pruef("Getränk fällt ins Fach", neu.size() == lose + 1 and neu[-1].global_position.y > 0.05, str(neu[-1].global_position) if neu else "")
	# Aufzüge
	for a: BahnAufzug in s.find_children("*", "BahnAufzug", true, false):
		var t := a.global_transform
		p.global_position = t * Vector3(0, 0.05, 0.1)
		p.auto_dir = Vector3.ZERO
		await warte(0.5)
		a.rufen(1)
		await warte(10.5)
		pruef("Aufzug %s hinauf" % a.d.name, hoehe(6), ort_text())
		a.rufen(0)
		await warte(10.5)
		pruef("Aufzug %s hinunter" % a.d.name, hoehe(0), ort_text())
		p.auto_dir = t.basis.z
		await warte(2.0)
		p.auto_dir = Vector3.ZERO
		pruef("Aufzug %s verlassen" % a.d.name, not a.drin(p.global_position), ort_text())
	# Stellwerk
	var h: BahnTeil = s.bauten[2].teile.hebel_0
	h.toggle()
	await warte(1.2)
	pruef("Stellhebel sperrt Gleis 1", s.gesperrt.has(1) and not s.darf_fahren(s.zug_auf(1)))
	h.toggle()
	await warte(1.2)
	pruef("Stellhebel gibt Gleis 1 frei", not s.gesperrt.has(1))
	# Kran
	var von := s.kran.last.global_position
	s.kran.start()
	await warte(40.0)
	pruef("Kran setzt den Container um", von.distance_to(s.kran.last.global_position) > 5.0 and not s.kran.laeuft, "%s -> %s" % [von, s.kran.last.global_position])
	# alles einmal bewegen
	var fest := 0
	var alle := 0
	for b in s.bauten:
		for n: String in b.teile:
			var f: BahnTeil = b.teile[n]
			if n.begins_with("liftkabine"): # bewegt der Aufzug, geprüft weiter oben
				continue
			f.set_amount(0.0) # manches Tor steht gerade offen
			var vor := f.target.transform
			f.set_amount(1.0)
			alle += 1
			if vor.is_equal_approx(f.target.transform):
				fest += 1
				if fest < 8:
					print("        bewegt sich nicht: ", n)
			f.set_amount(0.0)
	pruef("bewegliche Teile", fest < 4, "%d von %d" % [alle - fest, alle])


## Steht am Bahnsteig vor Tür i des Wagens w (Seite des Bahnsteigs).
func _tuer(z: BahnZug, w: BahnWagen, i: int) -> Vector3:
	var q: Array = w.d.tueren[i]
	return w.to_global(BahnWagen.v(float(q[1]) * 1.0, q[0], float(q[2])))


func _zug() -> void:
	for g in [1, 2, 3, 4, 5]:
		var z := s.zug_auf(g)
		var steig: float = {1: 23.5, 2: 39.8, 3: 39.8, 4: 57.6, 5: 57.6}[g]
		var w := z.wagen[mini(3 if g == 5 else 1, z.wagen.size() - 1)]
		var best := 0
		for i in w.d.tueren.size():
			if absf(-_tuer(z, w, i).z - steig) < absf(-_tuer(z, w, best).z - steig):
				best = i
		var t := _tuer(z, w, best)
		var ty := -t.z
		var e := signf(steig - ty)
		await stell(t.x, ty + e * 2.2, 0)
		await warte(2.0)
		var rein := await geh([[t.x, ty - e * 0.75]], 6.0)
		await warte(0.2)
		pruef("Einsteigen Gleis %d %s" % [g, w.art], rein and p._wagen == w and p.global_position.y > 0.05, ort_text())
		pruef("  erkannt als an Bord", s.an_bord(z))
		var raus := await geh([[t.x, ty + e * 2.0]], 6.0)
		pruef("  Aussteigen", raus and p._wagen == null and hoehe(0), ort_text())


func _fahren() -> void:
	# mit dem Fahrplan fahren und im Wagen gehen
	var z := s.zug_auf(1)
	var w := z.wagen[1]
	p.global_position = w.to_global(BahnWagen.v(0, 0, 1.25))
	p.auto_dir = Vector3.ZERO
	await warte(0.5)
	pruef("im Zug", p._wagen == w, ort_text())
	var fuss := p.global_position.y
	z.plan = s.spielzeit()
	z.warte = 0.0
	await warte(25.0)
	pruef("Zug fährt mit Figur", z.v > 5.0 and p._wagen == w, "v %.1f m/s, %s" % [z.v, ort_text()])
	var lokal := w.to_local(p.global_position)
	p.auto_dir = -w.global_basis.z
	await warte(1.0)
	p.auto_dir = Vector3.ZERO
	await warte(0.3)
	var l2 := w.to_local(p.global_position)
	pruef("Gehen im fahrenden Zug", l2.z < lokal.z - 1.5 and absf(l2.y - lokal.y) < 0.2, "%s -> %s" % [lokal, l2])
	await warte(120.0)
	pruef("nach der Runde wieder am Bahnsteig", z.stand == BahnZug.Lage.STEHT and absf(z.s) < 0.5 and p._wagen != null, "s %.2f, %s" % [z.s, ort_text()])
	pruef("Höhe gehalten", absf(p.global_position.y - fuss) < 0.1, "%.3f / %.3f" % [fuss, p.global_position.y])
	pruef("Türen offen", z.tueren_offen)
	# selbst fahren: jeder Zug
	for q in s.zuege:
		var sitz := {}
		for r in q.punkte:
			if r.get("art", "") == "fahrer":
				sitz = r
				break
		if sitz.is_empty():
			pruef("Führerstand " + q.titel, false, "kein Fahrersitz")
			continue
		q.warte = 500.0
		q.plan = s.spielzeit() + 500.0
		p.setzen(sitz)
		if q.tueren_offen:
			p.key(KEY_O)
		await warte(0.5)
		var s0 := q.s
		q.fahrstufe = 1.0
		p.test = {"gas": 0.0}
		await warte(20.0)
		var v := q.v
		q.fahrstufe = -1.0
		for k in 45:
			if absf(q.v) > 0.0:
				await warte(1.0)
		pruef("Selbst fahren: %s Gleis %d" % [q.titel, q.gleis], absf(v) > 2.0 and absf(q.v) < 0.05 and absf(q.s - s0) > 10.0, "%.1f km/h nach 20 s, Weg %.0f m" % [absf(v) * 3.6, q.s - s0])
		p.aufstehen()
		await warte(0.4)
		pruef("  Aufstehen", p.mode == BahnSpieler.Mode.GEHEN and p._wagen != null, ort_text())
		p.test = {}
		await stell(0, -14, 0)


## Alle Züge drehen ihre Runden: keiner bleibt hängen, Halt sitzt genau.
func _umlauf() -> void:
	await stell(0, -14, 0)
	var an := {}
	for z in s.zuege:
		an[z.gleis] = 0
		z.angekommen.connect(func(q: BahnZug) -> void:
			an[q.gleis] += 1
			if absf(q.s) > 0.6:
				print("        Halt ungenau: ", q.titel, " ", q.s))
	Engine.time_scale = 1.0
	await warte(900.0)
	for z in s.zuege:
		if z.gleis < 6:
			pruef("Umlauf Gleis %d %s" % [z.gleis, z.titel], an[z.gleis] >= 1, "%d Ankünfte, Lage %d, s %.0f" % [an[z.gleis], z.stand, z.s])
	print("        Güterzug s %.0f v %.1f" % [s.zug_auf(6).s, s.zug_auf(6).v])


## Jeder Sitz: hinsetzen und wieder aufstehen, danach steht die Figur frei auf dem Boden.
func _sitze() -> void:
	var alle := s.punkte.filter(func(q: Dictionary) -> bool: return q.has("sitz"))
	var schlimm := 0
	for i in range(0, alle.size(), 3):
		var q: Dictionary = alle[i]
		p.setzen(q)
		await physics_frame
		p.aufstehen()
		var a := p.global_position
		for k in 12:
			await physics_frame
		var weg := p.global_position.distance_to(q.sitz)
		if weg > 1.9 or absf(p.global_position.y - a.y) > 0.3:
			schlimm += 1
			if schlimm < 10:
				print("        Sitz ", q.sitz, " -> ", p.global_position)
	pruef("Sitze im Bahnhof", schlimm == 0, "%d geprüft, %d schlecht" % [alle.size() / 3, schlimm])
	for z in s.zuege:
		schlimm = 0
		var n := 0
		for q in z.punkte:
			if not q.has("sitz") or q.get("art", "") == "fahrer":
				continue
			n += 1
			if n % 4:
				continue
			p.setzen(q)
			await physics_frame
			p.aufstehen()
			for k in 8:
				await physics_frame
			var o: Vector3 = (q.w as Node3D).to_global(q.sitz)
			if p.global_position.distance_to(o) > 1.9 or p.global_position.y < o.y - 0.85:
				schlimm += 1
				if schlimm < 4:
					print("        ", q.w.art, " Sitz ", q.sitz, " -> ", (q.w as Node3D).to_local(p.global_position))
		pruef("Sitze %s Gleis %d" % [z.titel, z.gleis], schlimm == 0, "%d Plätze, %d schlecht" % [n, schlimm])

