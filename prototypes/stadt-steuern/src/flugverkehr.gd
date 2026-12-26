class_name Flugverkehr
extends Node
## Lässt alle Flugzeuge der übergebenen Flughäfen von allein fliegen: mit einem Flughafen Rundflüge, mit mehreren pendeln
## sie. Je Flughafen bewegt sich am Boden immer nur eine Maschine. Sitzt der Spieler am Steuer, hält sich der Verkehr
## heraus, bis er mit T wieder abgibt.

const PAUSE := 150.0 ## Standzeit zwischen zwei Flügen (s)
const EINGESTIEGEN := 8.0 ## Wartezeit, wenn der Spieler als Fahrgast sitzt
const UNTERWEGS := 3 ## so viele Maschinen sind höchstens zugleich in Bewegung, sonst stauen sie sich vor zwei Bahnen
const WEIT_WEG := 260.0 ## verlassene Maschinen kommen erst außer Sicht zurück

var haefen: Array[Node] = []
var spieler: FlugSpieler
var dienst := {} ## Flugzeug -> {heim, stand, ort, platz, uhr, ziel, zielplatz, abfertigung}
var belegt := {} ## Flughafen -> Flugzeug, das sich dort am Boden bewegt oder gerade anfliegt
var _anstehen := {} ## Flughafen -> Flugzeuge in der Warteschleife, wer zuerst kommt, landet zuerst
var _tick := 0


## Jeder Flughafen liefert bahn_welt(), stand_welt(i), rollweg_welt(i), abrollweg_welt(i) und flotte.
func _init(orte: Array[Node], s: FlugSpieler, erste := 40.0) -> void:
	haefen = orte
	spieler = s
	var n := 0
	for h in haefen:
		belegt[h] = null
		_anstehen[h] = [] as Array[Flugzeug]
		for i: int in h.flotte.size():
			var p: Flugzeug = h.flotte[i]
			p.lotse = uebernehmen
			p.crashed.connect(_bruch.bind(p))
			dienst[p] = {"heim": h, "stand": i, "ort": h, "platz": i, "uhr": erste + n * 70.0, "ziel": null, "zielplatz": -1, "abfertigung": false}
			n += 1


func _physics_process(_dt: float) -> void:
	_tick += 1
	if _tick % 15 != 0:
		return
	var dt := 15.0 / Engine.physics_ticks_per_second
	for p: Flugzeug in dienst:
		if not p.broken:
			_takt(p, dienst[p], dt)
	_anzeige()


func _takt(p: Flugzeug, d: Dictionary, dt: float) -> void:
	var drin := spieler != null and spieler.plane == p
	if drin and spieler.steuert(): # der Spieler fliegt selbst
		_freigeben(p)
		d.abfertigung = false
		d.uhr = maxf(d.uhr, 30.0)
		return
	if p.autopilot is Linienpilot:
		return
	if p.occupied or p.autopilot:
		return
	if d.ort == null or p.global_position.distance_to(d.ort.stand_welt(d.platz).origin) > 1.5:
		_verlassen(p, d, drin)
		return
	d.uhr -= dt
	if drin:
		d.uhr = minf(d.uhr, EINGESTIEGEN)
	if d.uhr > 0.0:
		return
	if spieler and not drin and spieler.mode == FahrSpieler.Mode.GEHEN and p.an_bord(spieler.global_position):
		spieler.hud.say("Such dir bitte einen Sitzplatz, dann geht es los. Im Cockpit fliegst du selbst.", 5)
		d.uhr = 6.0
		return
	if belegt[d.ort] != p and not drin and _in_bewegung() >= UNTERWEGS:
		return
	if belegt[d.ort] != p and (belegt[d.ort] != null or not (_anstehen[d.ort] as Array).is_empty() or _im_anflug(d.ort)): # Landungen gehen vor
		if drin and _tick % 300 == 0:
			spieler.hud.say("Wir warten auf die Freigabe, ein anderes Flugzeug rollt gerade", 4)
		return
	belegt[d.ort] = p
	if not d.abfertigung:
		d.abfertigung = true
		if d.ort.has_method("abfertigen"):
			d.ort.abfertigen(p)
		if drin:
			spieler.hud.say("Boarding abgeschlossen, die Türen schließen", 4)
	if d.ort.has_method("startklar") and not d.ort.startklar(p):
		return
	if p.doors.any(func(t: FlugTeil) -> bool: return t.amount > 0.01):
		return
	d.abfertigung = false
	_abflug(p, d)


# --- Flüge ---------------------------------------------------------------------------------------------------------
## Ziel: zu Hause am eigenen Stand, sonst ein freier Gästestand derselben Größe am anderen Flughafen.
func _waehle_ziel(p: Flugzeug, d: Dictionary) -> void:
	d.ziel = d.heim
	d.zielplatz = d.stand
	if d.ort != d.heim:
		return
	for h in haefen:
		if h == d.heim or not h.has_method("stand_art"):
			continue
		for i: int in range(h.flotte.size(), h.stand_anzahl()):
			if h.stand_art(i) == p.kind and _stand_frei(h, i, p):
				d.ziel = h
				d.zielplatz = i
				return


func _stand_frei(h: Node, i: int, p: Flugzeug) -> bool:
	for q: Flugzeug in dienst:
		if q != p and dienst[q].ziel == h and dienst[q].zielplatz == i:
			return false
		if q != p and q.global_position.distance_to(h.stand_welt(i).origin) < 12.0:
			return false
	return true


func _pilot(p: Flugzeug, d: Dictionary) -> Linienpilot:
	var start: Dictionary = (d.ort if d.ort else d.ziel).bahn_welt()
	var a := Linienpilot.new(start, d.ziel.bahn_welt())
	a.heimweg = d.ziel.abrollweg_welt(d.zielplatz)
	a.frei_bahn = _bahn_frei.bind(p)
	a.frei_platz = _anfordern.bind(d.ziel, p)
	a.vorn_frei = _vorn_frei.bind(p)
	a.lage_gewechselt.connect(_gewechselt.bind(p, a))
	return a


func _abflug(p: Flugzeug, d: Dictionary) -> void:
	_waehle_ziel(p, d)
	var a := _pilot(p, d)
	var weg: PackedVector3Array = d.ort.rollweg_welt(d.platz)
	var nase := -p.global_basis.z
	var kurs := (weg[1] - weg[0]).normalized()
	var da := p.global_position
	if nase.dot((weg[0] - da).normalized()) > 0.3 and da.distance_to(weg[0]) > 3.0: # Nase zeigt schon hinaus
		a.hinweg = PackedVector3Array([da])
		a.hinweg.append_array(weg)
	else: # gerade zurück bis zur Rollleitlinie, dann mit dem Heck herumschwenken
		var ecke := _schnitt(da, -nase, weg[0], kurs)
		var r := Linienpilot.radius(p)
		var ende := ecke
		if absf(nase.dot(kurs)) > 0.95:
			a.schub = PackedVector3Array([da, da - nase * (float(p.d.L) * 0.8)])
			ende = a.schub[1]
		else:
			for kurz: float in [1.0, 0.8, 0.65, 0.5, 0.4]: # steht der Nachbar im Weg, schwenkt das Heck enger herum
				ende = ecke - kurs * (r * 0.75 + 6.0) * kurz
				a.schub = PackedVector3Array([da, ecke, ende])
				if _schub_frei(p, a.schub):
					break
		a.hinweg = PackedVector3Array([ende])
		for q in weg:
			if (q - ende).dot(kurs) > 8.0 or a.hinweg.size() > 1:
				a.hinweg.append(q)
	p.fuel = 1.0
	p.set_live(true)
	p.set_lights(true)
	p.autopilot = a


## Schnittpunkt zweier Geraden in der Ebene.
func _schnitt(p: Vector3, a: Vector3, q: Vector3, b: Vector3) -> Vector3:
	var n := a.x * b.z - a.z * b.x
	if absf(n) < 0.05:
		return q
	var t := ((q.x - p.x) * b.z - (q.z - p.z) * b.x) / n
	return p + a * t


## Der Spieler gibt ab (T): Linienpilot aus jeder Lage heraus, am Boden wie in der Luft.
func uebernehmen(p: Flugzeug) -> String:
	var d: Dictionary = dienst[p]
	if not p.occupied and d.ort and p.global_position.distance_to(d.ort.stand_welt(d.platz).origin) < 1.5:
		d.uhr = 0.0
		return ""
	if not p.on_ground:
		if d.ziel == null or p.global_position.distance_to(d.ziel.bahn_welt().pos) > 9000.0:
			d.ziel = d.heim
			d.zielplatz = d.stand
		d.ort = null
		for i in p.running.size():
			p.start_engine(i, true)
		var a := _pilot(p, d)
		a.uebernimm_im_flug()
		p.autopilot = a
		return ""
	var h := _naechster(p.global_position)
	if p.airspeed() < 0.6 and p.global_position.distance_to(h.stand_welt(d.stand).origin) < 1.5 and h == d.heim: # steht wieder am Stand
		p.set_live(false)
		d.ort = h
		d.platz = d.stand
		d.uhr = EINGESTIEGEN
		return ""
	if p.airspeed() > 14.0:
		return "Zu schnell für den Autopiloten. Erst abbremsen oder abheben."
	if belegt[h] != null and belegt[h] != p:
		return "Der Rollweg ist gerade belegt, versuch es gleich noch einmal"
	# auf der Bahn: starten, wenn genug Strecke übrig ist, sonst zum Stand rollen
	var b: Dictionary = h.bahn_welt()
	var rel := p.global_position - (b.pos as Vector3)
	var along := rel.dot(b.dir)
	var cross := absf(rel.dot((b.dir as Vector3).cross(Vector3.UP)))
	var nase := -p.global_basis.z
	d.ziel = d.heim
	d.zielplatz = d.stand
	d.ort = h
	for i in p.running.size():
		p.start_engine(i, true)
	if cross < 14.0 and along > -40.0 and nase.dot(b.dir) > 0.95:
		var a := _pilot(p, d)
		belegt[h] = p
		if float(b.len) - along > float(p.d.flug.vr) * 26.0:
			_waehle_ziel(p, d)
			a = _pilot(p, d)
			a.lage = Linienpilot.Lage.START
		else:
			d.ort = null
			a = _pilot(p, d)
			a.lage = Linienpilot.Lage.ANFLUG
			a._bahn(a.nach)
			a.phase = Autopilot.Phase.STOP
		p.autopilot = a
		return ""
	# irgendwo am Rollweg: dort einfädeln
	var weg: PackedVector3Array = h.rollweg_welt(d.stand if h == d.heim else 0)
	var best := -1
	var weit := 90.0
	var fein := Rollspur.runden(weg, 20.0)
	for i in range(0, fein.size(), 5):
		var v := fein[i] - p.global_position
		v.y = 0.0
		if v.length() > 25.0 and v.length() < weit and v.normalized().dot(nase) > 0.3:
			weit = v.length()
			best = i
	if best < 0:
		return "Roll erst auf einen Rollweg, oder N bringt dich zur Startbahn"
	belegt[h] = p
	_waehle_ziel(p, d)
	var a := _pilot(p, d)
	a.hinweg = PackedVector3Array([p.global_position, p.global_position + nase * 10.0])
	a.hinweg.append_array(fein.slice(best))
	p.autopilot = a
	return ""


func _naechster(o: Vector3) -> Node:
	var best: Node = haefen[0]
	for h in haefen:
		if o.distance_to(h.stand_welt(0).origin) < o.distance_to(best.stand_welt(0).origin):
			best = h
	return best


# --- Freigaben --------------------------------------------------------------------------------------------------------
func _freigeben(p: Flugzeug) -> void:
	for h in haefen:
		if belegt[h] == p:
			belegt[h] = null
		(_anstehen[h] as Array).erase(p)


## Ist eine Maschine in der Luft hierher unterwegs?
func _im_anflug(h: Node) -> bool:
	return dienst.values().any(func(d: Dictionary) -> bool: return d.ort == null and d.ziel == h)


func _in_bewegung() -> int:
	var n := 0
	for p: Flugzeug in dienst:
		n += int(p.autopilot is Linienpilot or belegt.values().has(p))
	return n


func _anfordern(h: Node, p: Flugzeug) -> bool:
	var reihe: Array[Flugzeug] = _anstehen[h]
	if belegt[h] == p: # hat die Freigabe schon; wer sich dann noch einmal anstellt, blockiert den Platz für alle
		return true
	if not p in reihe:
		reihe.append(p)
	if belegt[h] != null or reihe[0] != p:
		return false
	reihe.erase(p)
	belegt[h] = p
	return true


func _bahn_frei(b: Dictionary, p: Flugzeug) -> bool:
	for q: Flugzeug in dienst:
		if q == p:
			continue
		var rel := q.global_position - (b.pos as Vector3)
		var along := rel.dot(b.dir)
		if absf(rel.dot((b.dir as Vector3).cross(Vector3.UP))) < 45.0 and along > -80.0 and along < float(b.len) + 50.0 and rel.y < 40.0:
			return false
	return true


## Steht jemand auf dem nächsten Stück Rollweg? Flugzeuge, Fahrzeuge und die Spielfigur zählen.
func _vorn_frei(s: Rollspur, p: Flugzeug) -> bool:
	var andere: Array[Array] = [] # Umrisse als Strecken, dazu der nötige Abstand
	var hier := Vector2(p.global_position.x, p.global_position.z)
	for q in p.get_tree().get_nodes_in_group(FahrSpieler.GRUPPE):
		if q == p or not (q is Flugzeug and (q as Flugzeug).on_ground or q is Fahrzeug and (q as Fahrzeug).driven):
			continue
		var o := Vector2((q as Node3D).global_position.x, (q as Node3D).global_position.z)
		if o.distance_to(hier) > 130.0:
			continue
		andere.append([_steht(q) if q is Flugzeug else PackedVector2Array([o, o]), ABSTAND_BODEN if q is Flugzeug else 5.5])
	if spieler and spieler.mode == FahrSpieler.Mode.GEHEN and not p.an_bord(spieler.global_position):
		var o := Vector2(spieler.global_position.x, spieler.global_position.z)
		andere.append([PackedVector2Array([o, o]), 4.0])
	if andere.is_empty():
		return true
	var jetzt := _lage(p, s, s.s)
	for x: float in [2.0, 6.0, 12.0, 20.0, 30.0, 42.0]:
		var dann := _lage(p, s, s.s + x)
		for q in andere:
			var d := abstand(dann, q[0])
			if d < q[1] and d < abstand(jetzt, q[0]) - 0.2: # nur wer näher kommt
				return false
		if s.s + x > s.laenge():
			break
	return true


const ABSTAND_BODEN := 1.5 ## zwischen den Umrissen zweier Flugzeuge (m); zwischen den Ständen geht es eng zu


## Umriss eines Flugzeugs, wo es gerade steht.
static func _steht(p: Flugzeug) -> PackedVector2Array:
	var z := p.global_basis.z
	return umriss(p, Vector2(p.global_position.x, p.global_position.z), Vector2(-z.x, -z.z).normalized())


static func _lage(p: Flugzeug, s: Rollspur, x: float) -> PackedVector2Array:
	var o := s.ort(x)
	var r := s.richtung(x)
	return umriss(p, Vector2(o.x, o.z), Vector2(r.x, r.z))


## Umriss von oben als Streckenpaare: Rumpf, zwei gepfeilte Flügel, Leitwerk.
static func umriss(p: Flugzeug, o: Vector2, nase: Vector2) -> PackedVector2Array:
	var l := float(p.d.L)
	var b := float(p.d.flug.b)
	var quer := nase.orthogonal()
	var spitze := o - nase * b * 0.14
	var heck := o - nase * l * 0.46
	return PackedVector2Array([o + nase * l * 0.5, o - nase * l * 0.5, o, spitze + quer * b * 0.5, o, spitze - quer * b * 0.5, heck + quer * b * 0.17, heck - quer * b * 0.17])


## Kleinster Abstand zweier Umrisse.
static func abstand(a: PackedVector2Array, b: PackedVector2Array) -> float:
	var d := INF
	for i in range(0, a.size(), 2):
		for k in range(0, b.size(), 2):
			var q := Geometry2D.get_closest_points_between_segments(a[i], a[i + 1], b[k], b[k + 1])
			d = minf(d, q[0].distance_to(q[1]))
	return d


## Kommt das Flugzeug beim Zurückschieben an allen anderen vorbei?
func _schub_frei(p: Flugzeug, schub: PackedVector3Array) -> bool:
	var s := Rollspur.new(schub, Linienpilot.SCHUB_BOGEN if p.model.m > 9000.0 else 14.0, 2.4, true)
	var jetzt := _steht(p)
	for q: Flugzeug in dienst:
		if q == p or not q.on_ground or q.global_position.distance_to(p.global_position) > 130.0:
			continue
		var da := _steht(q)
		for x in range(4, int(s.laenge()) + 4, 3):
			var d := abstand(_lage(p, s, x), da)
			if d < ABSTAND_BODEN + 1.0 and d < abstand(jetzt, da) - 0.2:
				return false
	return true


# --- Lagen, Zwischenfälle ----------------------------------------------------------------------------------------------------
const ANSAGE := {Linienpilot.Lage.SCHUB: "Wir werden zurückgeschoben", Linienpilot.Lage.ROLLEN: "Wir rollen zur Startbahn", Linienpilot.Lage.START: "Es geht los, wir starten",
	Linienpilot.Lage.STRECKE: "Wir sind in der Luft.   T: selbst fliegen   C: Außenkamera", Linienpilot.Lage.KREIS: "Der Platz ist belegt, wir drehen eine Warteschleife", Linienpilot.Lage.ANFLUG: "Wir beginnen den Landeanflug",
	Linienpilot.Lage.HEIM: "Gelandet. Wir rollen zum Stand", Linienpilot.Lage.STAND: "Angekommen. E: aufstehen"}


func _gewechselt(l: Linienpilot.Lage, p: Flugzeug, a: Linienpilot) -> void:
	if p.autopilot != a:
		return
	var d: Dictionary = dienst[p]
	if spieler and spieler.plane == p:
		spieler.hud.say(ANSAGE[l], 6)
	match l:
		Linienpilot.Lage.STRECKE:
			if belegt.get(d.ort) == p:
				belegt[d.ort] = null
			d.ort = null
		Linienpilot.Lage.STAND:
			_ankunft.call_deferred(p, d)


func _ankunft(p: Flugzeug, d: Dictionary) -> void:
	p.autopilot = null
	d.ort = d.ziel
	d.platz = d.zielplatz
	d.uhr = PAUSE
	_an_den_stand(p, d)


func _an_den_stand(p: Flugzeug, d: Dictionary) -> void:
	p.set_live(false)
	var t: Transform3D = d.ort.stand_welt(d.platz)
	if t.basis.z.dot(p.global_basis.z) < 0.0: # im Hangar steht es dann mit der Nase nach innen
		t.basis = t.basis.rotated(Vector3.UP, PI)
	if p.global_position.distance_to(t.origin) < 3.0:
		create_tween().tween_property(p, "global_transform", t, 1.0)
	else:
		p.reset_to(t)
	for i in p.running.size():
		p.start_engine(i, false)
	p.set_lights(false)
	_freigeben(p)
	if d.ort == d.heim and d.ort.has_method("angekommen"):
		d.ort.angekommen(p)


## Steht irgendwo ohne Pilot: erst außer Sicht holt es der Schlepper zurück an den eigenen Stand.
func _verlassen(p: Flugzeug, d: Dictionary, drin: bool) -> void:
	_freigeben(p)
	if drin or spieler and spieler.global_position.distance_to(p.global_position) < WEIT_WEG:
		return
	d.ort = d.heim
	d.platz = d.stand
	d.uhr = PAUSE
	_an_den_stand(p, d)


func _bruch(p: Flugzeug) -> void:
	_freigeben(p)
	if spieler and spieler.plane == p: # der Flughafen stellt den Spieler neu auf die Bahn
		spieler.mode = FahrSpieler.Mode.FLIEGEN
		return
	p.autopilot = null
	await get_tree().create_timer(2.0).timeout
	var d: Dictionary = dienst[p]
	d.ort = d.heim
	d.platz = d.stand
	d.uhr = PAUSE
	p.reset_to(d.heim.stand_welt(d.stand))
	_an_den_stand(p, d)


## Cockpitanzeige und Landehilfe beziehen sich auf die Bahn, zu der das Flugzeug des Spielers will.
func _anzeige() -> void:
	if spieler == null:
		return
	var p := spieler.plane
	var h := _naechster(p.global_position if p else spieler.global_position)
	if p and not p.on_ground and dienst.has(p) and dienst[p].ziel and p.autopilot:
		h = dienst[p].ziel
	FlugAnzeige.runway = h.bahn_welt()
	spieler.bahn = FlugAnzeige.runway
