class_name LinienZug
extends BahnZug
## Zug auf einer Linie des Streckennetzes: fährt seinen LinienWeg ab, hält an jeder Station und sichert den Weg vor sich über
## Blöcke (kein Block hat zwei Züge, kreuzende Blöcke sperren einander). Der Führerstand lässt sich wie am Hauptbahnhof übernehmen.

const HALT := 26.0 ## Standzeit in s
const LUFT := 45.0 ## so weit über den Bremsweg hinaus wird der Fahrweg gesichert

var fahrweg: LinienWeg
var stellwerk := {} ## Block -> LinienZug, gemeinsam für alle Züge
var netz: Array ## Blöcke aus bahnlinie.json, für die Konflikte
var station := {} ## Halt, an dem der Zug steht, sonst leer
var letzter := {} ## zuletzt bedienter Halt
var _reserviert: Array[int] = []
var _hand_vorher := false
var _fern := false


## start: Weg der Zugmitte zu Beginn
func einsetzen(o: StadtBahnhof, w: LinienWeg, verband: Array, start: float, nr: int) -> void:
	fahrweg = w
	sinn = 1
	richtung = 1
	aufstellen(o, 4, verband, start)
	gleis = 100 + nr
	titel = w.titel
	nummer = w.nummer
	for b in _koerper:
		b.collision_layer |= Bahnlinie.WAGEN
	for l: Dictionary in _teile:
		for t: BahnTeil in l.values():
			if t.collision_layer & 1:
				t.collision_layer |= Bahnlinie.WAGEN
	_strecke_sichern(0.0)


func global_mitte() -> Vector3:
	return wagen[0].global_position.lerp(wagen[-1].global_position, 0.5)


# --- Lage ---------------------------------------------------------------------------------------------------------------
func setzen() -> void:
	for i in wagen.size():
		var w := wagen[i]
		var r := sinn * (-1 if umgekehrt[i] else 1)
		var c := s + sinn * mitten[i]
		var dg: Array = w.d.dg
		var a := fahrweg.lage(c + r * float(dg[0]))
		var b := fahrweg.lage(c + r * float(dg[-1]))
		var vorn := (a.origin - b.origin).normalized()
		w.global_transform = Transform3D(Basis.looking_at(vorn, Vector3.UP), a.origin - vorn * float(dg[0]))
		if not _fern:
			for k in dg.size():
				var t := fahrweg.lage(c + r * float(dg[k]))
				w.gestelle[k].global_basis = Basis.looking_at(-t.basis.z * r, Vector3.UP)
			if v != 0.0:
				w.rollen(v * r * _dt)
		w.force_update_transform()


## Weit weg genügt die Bewegung: kein Rollen, keine Lichter, kein Ton.
func fern_stellen(an: bool) -> void:
	if an == _fern:
		return
	_fern = an
	set_process(not an)
	visible = not an
	for l in _lampen:
		l.visible = not an
	if an:
		for k: String in _klang:
			(_klang[k] as AudioStreamPlayer3D).stop()


func steigseite(i: int) -> int:
	var h := station if station else fahrweg.naechster(s, 12.0)[0] as Dictionary
	return int(h.seite) * sinn * (-1 if umgekehrt[i] else 1)


func tueren(auf: bool, klang := false) -> void:
	if auf and station.is_empty(): # nur am Bahnsteig
		var n := fahrweg.naechster(s, 12.0)
		if absf(n[1]) > 12.0:
			if hand and ort.spieler:
				ort.spieler.hud.say("Hier ist kein Bahnsteig, die Türen bleiben zu", 3)
			return
	tueren_offen = auf
	for i in wagen.size():
		var seite := steigseite(i)
		for t: Array in wagen[i].d.tueren:
			if t.size() < 5 or int(t[1]) != seite and auf:
				continue
			for n: String in t[4]:
				(_teile[i][n] as BahnTeil).go(1.0 if auf else 0.0, 1.5)
			if klang and wagen[i].global_position.distance_to(ort.auge()) < 60.0:
				BahnKlang.play(wagen[i], "tuer" if auf else "tuerpiep", -8.0, 28.0)


## Strom kommt von der dritten Schiene, die Bügel bleiben unten.
func _strom(_delta: float) -> void:
	pass


func _signale() -> void:
	pass


# --- Fahren ----------------------------------------------------------------------------------------------------------------
func _physics_process(dt: float) -> void:
	_takt += dt
	if hand and not _hand_vorher: # Fahrtrichtung nach dem gewählten Führerstand
		_hand_beginn()
	_hand_vorher = hand
	if hand:
		station = {}
		_handfahrt(dt)
		_zwang(dt)
	else:
		_nach_plan(dt)
	_dt = dt
	if v != 0.0:
		s += v * dt
		_weiter()
	if v != 0.0 or _still < 0.3:
		_still = 0.0 if v != 0.0 else _still + dt
		setzen()
		_mitnehmen()


func _hand_beginn() -> void:
	if fuehrer and absf(v) < 0.1:
		var i := wagen.find(fuehrer)
		var blick := 1 if (i == 0) == (sinn > 0) else -1
		richtung = blick
		richtungslicht()


func _nach_plan(dt: float) -> void:
	var t := absf(v)
	_bremst = false
	match stand:
		Lage.STEHT:
			v = 0.0
			warte -= dt
			if fahrweg.wende and station and _am_ende():
				_wenden()
			if warte <= 0.0:
				if richtung < 0: # nach einer Handfahrt rückwärts geht es im Fahrplan wieder vorwärts
					richtung = 1
					richtungslicht()
				if _strecke_sichern(30.0) > 25.0:
					stand = Lage.SCHLIESST
					warte = 5.0 if tueren_offen else 0.5
					if tueren_offen:
						tueren(false, true)
				else:
					warte = 2.0
		Lage.SCHLIESST:
			warte -= dt
			if warte <= 0.0:
				stand = Lage.FAEHRT
				letzter = station if station else letzter
				station = {}
				abgefahren.emit(self)
		_:
			stand = Lage.FAEHRT
			var n := fahrweg.naechster(s, 0.3 if letzter.is_empty() else -8.0 if _gerade_weg() else 0.3)
			var halt: float = maxf(0.0, n[1])
			var brems := t * t / (2.0 * 0.55)
			var frei := _strecke_sichern(brems + LUFT)
			var ziel_s := minf(halt, frei)
			_will = minf(vmax / 3.6, fahrweg.tempo(s + laenge / 2.0))
			_will = minf(_will, fahrweg.tempo(s - laenge / 2.0) + 2.0)
			_will = minf(_will, sqrt(maxf(0.0, 2.0 * 0.55 * (ziel_s - 0.05))) + (0.12 if ziel_s > 0.05 else 0.0))
			if t < _will:
				t = minf(_will, t + maxf(0.05, minf(anzug(0.9, t), 0.9) - widerstand(t)) * dt)
			else:
				_bremst = t - _will > 0.002 and ziel_s < 200.0
				t = maxf(_will, t - 0.95 * dt)
			v = t
			if halt < 0.12 and t < 0.25:
				v = 0.0
				station = n[0]
				if fahrweg.wende and _am_ende():
					_wenden()
				stand = Lage.STEHT
				warte = HALT
				plan = ort.spielzeit() + HALT + 5.0
				BahnKlang.play(wagen[0], "luft", -4.0, 40.0)
				tueren(true, true)
				angekommen.emit(self)


## Direkt nach der Abfahrt liegt der bediente Halt noch unter dem Zug.
func _gerade_weg() -> bool:
	return not letzter.is_empty() and absf(float(letzter.s) - s) < 6.0


func _am_ende() -> bool:
	var k := fahrweg.teil(s)
	return k * LinienWeg.TEIL + fahrweg.teile[k].l - s < 80.0


## Kopfbahnhof: dieselbe Stelle auf dem Rückweg, vorn ist jetzt der andere Führerstand.
func _wenden() -> void:
	var k := fahrweg.teil(s)
	var j := (k + 1) % fahrweg.teile.size()
	s = j * LinienWeg.TEIL + float(fahrweg.teile[k].l) - (s - k * LinienWeg.TEIL)
	sinn = -sinn
	richtungslicht()
	for h in fahrweg.halte:
		if fahrweg.teil(h.s) == j and absf(h.s - s) < 10.0:
			station = h
	_strecke_sichern(0.0)


## Übergang am Ende eines Teils: Umlauf geschlossen, oder im Tunnel an die gleiche Stelle der anderen Röhre.
func _weiter() -> void:
	var k := fahrweg.teil(s)
	var x := s - k * LinienWeg.TEIL
	var l: float = fahrweg.teile[k].l
	if fahrweg.rund:
		s = fposmod(x, l)
	elif fahrweg.wende:
		var rand := laenge / 2.0 + 1.5
		if x > l - rand or x < rand:
			s = k * LinienWeg.TEIL + clampf(x, rand, l - rand)
			if absf(v) > 0.6:
				BahnKlang.play(wagen[0], "puffer", 0.0, 80.0)
			v = 0.0
	else:
		var tief := laenge / 2.0 + 14.0
		var n := fahrweg.teile.size()
		if v > 0.0 and x > l - tief:
			s = (k + 1) % n * LinienWeg.TEIL + tief
		elif v < 0.0 and x < tief:
			var j := (k - 1 + n) % n
			s = j * LinienWeg.TEIL + float(fahrweg.teile[j].l) - tief


## Wer von Hand fährt, wird vor einem belegten Block und vor dem Prellbock angehalten.
func _zwang(dt: float) -> void:
	var t := absf(v)
	if t < 0.05:
		_strecke_sichern(0.0)
		return
	var frei := _strecke_sichern(t * t / (2.0 * 0.8) + LUFT)
	if fahrweg.wende and richtung > 0:
		var k := fahrweg.teil(s)
		frei = minf(frei, k * LinienWeg.TEIL + fahrweg.teile[k].l - s - laenge / 2.0 - 2.0)
	if t > sqrt(maxf(0.0, 2.0 * 0.8 * (frei - 2.0))) + 0.3:
		v = signf(v) * maxf(0.0, t - 1.6 * dt)
		fahrstufe = minf(fahrstufe, -0.5)
		_bremst = true
		if ort.spieler and not has_meta("zwang"):
			ort.spieler.hud.say("Zwangsbremsung: Der Abschnitt vor dir ist belegt", 4)
			set_meta("zwang", true)
	elif has_meta("zwang"):
		remove_meta("zwang")


# --- Blöcke -----------------------------------------------------------------------------------------------------------------
func _frei(b: int) -> bool:
	var z: LinienZug = stellwerk.get(b)
	if z != null and z != self:
		return false
	for k: float in netz[b].k:
		z = stellwerk.get(int(k))
		if z != null and z != self:
			return false
	return true


## Hält alle Blöcke unter dem Zug und möglichst viele bis `weit` vor der Spitze. Liefert den gesicherten Weg vor der Spitze.
func _strecke_sichern(weit: float) -> float:
	var l := fahrweg.bloecke
	var n := l.size()
	var r := richtung
	var halb := laenge / 2.0 + 2.0
	var i := fahrweg.block(s)
	var neu: Array[int] = [l[i].b]
	# rückwärts bis zum Schluss des Zuges
	var x := _im_block(s, i)
	var d: float = x if r > 0 else l[i].e - l[i].a - x
	var j := i
	while d < halb:
		j = _nachbar(j, -r)
		if j < 0:
			break
		neu.append(l[j].b)
		d += float(l[j].e) - float(l[j].a)
	# vorwärts
	d = l[i].e - l[i].a - x if r > 0 else x
	j = i
	while d < halb: # hier steht der Zug schon
		j = _nachbar(j, r)
		if j < 0:
			break
		neu.append(l[j].b)
		d += float(l[j].e) - float(l[j].a)
	while j >= 0 and d < halb + weit:
		# ein Fahrweg über kreuzende Blöcke wird nur ganz vergeben, mit Platz dahinter
		var gruppe: Array[int] = []
		var lang := 0.0
		var q := j
		var hinter := 0.0
		while hinter < laenge + 10.0:
			q = _nachbar(q, r)
			if q < 0 or q in gruppe:
				break
			gruppe.append(q)
			var ql: float = l[q].e - l[q].a
			lang += ql
			if (netz[l[q].b].k as Array).is_empty():
				if gruppe.size() == 1:
					break
				hinter += ql
			else:
				hinter = 0.0
		if gruppe.is_empty() or not gruppe.all(func(g: int) -> bool: return _frei(l[g].b)):
			break
		for g in gruppe:
			neu.append(l[g].b)
		d += lang
		j = q
		if q < 0:
			break
	for b in _reserviert:
		if not b in neu and stellwerk.get(b) == self:
			stellwerk.erase(b)
	for b in neu:
		if not stellwerk.has(b):
			stellwerk[b] = self
	_reserviert = neu
	return d - halb - 3.0 if weit > 0.0 else 0.0


func _im_block(weg: float, i: int) -> float:
	var x := weg
	if fahrweg.rund:
		x = fposmod(weg, fahrweg.teile[0].l)
	return clampf(x - float(fahrweg.bloecke[i].a), 0.0, float(fahrweg.bloecke[i].e) - float(fahrweg.bloecke[i].a))


## Nächster Block in Fahrtrichtung (r = +1) oder dagegen; -1 am Prellbock.
func _nachbar(i: int, r: int) -> int:
	if i < 0:
		return -1
	var l := fahrweg.bloecke
	var j := posmod(i + r, l.size())
	if fahrweg.wende and fahrweg.teil(l[i].a) != fahrweg.teil(l[j].a):
		return -1
	return j
