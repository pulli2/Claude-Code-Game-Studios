class_name Bahnlinie
extends StadtBahnhof
## Das Schienennetz von Sunrock City: elf Stationen, vier Linien, Hochbahn, Bergbahn. Aufbau aus src/bahnlinie.json
## (tools/bahnlinie_plan.py). Weltkoordinaten der Karte: x zu den Bergen, z nach Osten, y Höhe.
## `umgebung`: die Stadtkarte (BahnWelt), die Licht, Boden und Figur stellt; ohne sie steht die Bahn auf einer schlichten Ebene.

const WAGEN := 256 ## Kollisionsebene der Linienzüge: an Bord stößt die Figur nur an den Zug, nicht an das Gelände im Tunnel
const DATEN := "res://src/bahnlinie.json"
const VERBAND := ["regio_kopf", "-regio_kopf"]
const START := "stadtmitte"
const FERN := 700.0

var umgebung: StadtOrt
var welt: bool:
	get:
		return umgebung != null

var netz: Dictionary
var strecke: LinienBau
var stationen := {} ## Name -> BahnHalt
var berghaus: BahnHalt
var wege := {} ## Linie -> LinienWeg
var stellwerk := {}
var gelaende: Node3D ## Berge, wenn vorhanden
static var nur: Array = [] ## für Tests und Bilder: nur diese Stationen aufstellen (leer = alle)
var ohne_strecke := false
var _takt_nr := 0


func _ready() -> void:
	if welt:
		into = self
		env = umgebung.env
		sun = umgebung.sun
		row = StadtHaeuser.new(self, false)
	else:
		base()
	room_probes = false
	var t := Time.get_time_dict_from_system()
	tageszeit = t.hour * 3600.0 + t.minute * 60.0 + t.second
	netz = JSON.parse_string(FileAccess.get_file_as_string(DATEN))
	if not welt:
		_figur()
		_ebene()
		_mood()
	_stationen()
	row._flush()
	if not ohne_strecke:
		strecke = LinienBau.new()
		strecke.name = "Strecke"
		add_child(strecke)
		strecke.aufbauen(self, netz)
	_zuege()
	_raster()
	_bedienung()
	tafel = LinienTafel.new()
	add_child(tafel)
	tafel.setup(self)
	for w: BahnWagen in find_children("*", "BahnWagen", true, false):
		BahnLast._wagen(w)
	hinstellen(START)
	_begruessen()


func _begruessen() -> void:
	spieler.hud.say("Willkommen bei der Bahn in %s. H zeigt die Tasten." % stadt, 7)


# --- Aufbau ---------------------------------------------------------------------------------------------------------------
## Ebene mit Löchern für Tröge und Gleisbett.
func _ebene() -> void:
	var flaechen := [Rect2(-700, -1700, 2900, 4000)]
	for l: Array in netz.bau.loecher:
		var q := Rect2(l[0], l[1], l[2] - l[0], l[3] - l[1])
		var neu := []
		for f: Rect2 in flaechen:
			neu.append_array(ohne_loch(f, q))
		flaechen = neu
	for f: Rect2 in flaechen:
		var m := MeshInstance3D.new()
		var p := PlaneMesh.new()
		p.size = f.size
		m.mesh = p
		m.position = Vector3(f.get_center().x, -0.15, f.get_center().y)
		m.material_override = BahnMaterial.get_mat("rasen") if BahnMaterial.has("rasen") else StadtMaterials.get_mat("rasen")
		add_child(m)
		var s := BoxShape3D.new()
		s.size = Vector3(f.size.x, 1.0, f.size.y)
		_static(s, Vector3(f.get_center().x, -0.65, f.get_center().y))


## Zerlegt f in höchstens vier Rechtecke ohne q.
static func ohne_loch(f: Rect2, q: Rect2) -> Array:
	if not f.intersects(q):
		return [f]
	var c := f.intersection(q)
	var out := []
	for r: Rect2 in [Rect2(f.position, Vector2(c.position.x - f.position.x, f.size.y)), Rect2(Vector2(c.end.x, f.position.y), Vector2(f.end.x - c.end.x, f.size.y)),
			Rect2(Vector2(c.position.x, f.position.y), Vector2(c.size.x, c.position.y - f.position.y)), Rect2(Vector2(c.position.x, c.end.y), Vector2(c.size.x, f.end.y - c.end.y))]:
		if r.size.x > 0.01 and r.size.y > 0.01:
			out.append(r)
	return out


## Höhe des Bahnsteigs: Schienenoberkante + 0,76.
func _steighoehe(n: String) -> float:
	match netz.stationen[n].art:
		"hbf":
			return 0.0
		"berg":
			return 62.06
	return 7.23


func _stationen() -> void:
	for n: String in netz.stationen:
		if not nur.is_empty() and not n in nur:
			continue
		var q: Dictionary = netz.stationen[n]
		var lage := Transform3D(Basis(Vector3.UP, deg_to_rad(q.dreh)), Vector3(q.p[0], _steighoehe(n), q.p[-1]))
		stationen[n] = _halt(q.art, q.titel, q.akzent, lage)
		if q.art == "berg": # das Haus steht gedreht neben Gleis 1, die Tür in der Mitte des Übergangs
			berghaus = _halt("berghaus", q.titel, q.akzent, lage * Transform3D(Basis(Vector3.UP, PI / 2.0), Vector3(43.0, 0, 22.3)))


func _halt(art: String, titel: String, akzent: String, lage: Transform3D) -> BahnHalt:
	var h := BahnHalt.new()
	h.art = art
	h.titel = titel
	h.akzent = akzent
	h.transform = lage
	add_child(h)
	h.aufbauen(self)
	return h


func halte_alle() -> Array:
	return stationen.values() + ([berghaus] if berghaus else [])


func _zuege() -> void:
	var nr := 0
	for n: String in netz.linien:
		var d: Dictionary = netz.linien[n]
		var w := LinienWeg.aus(n, d, netz)
		wege[n] = w
		var anzahl := int(d.zuege)
		for i in anzahl: # gleichmäßig verteilt, je an einem Halt
			var k := (i * w.halte.size() / anzahl + (0 if n.ends_with("a") else 1) + (int(d.start) * 3 if w.wende else 0)) % w.halte.size()
			var h: Dictionary = {}
			for v in w.halte.size():
				h = w.halte[(k + v) % w.halte.size()]
				if zuege.all(func(z: LinienZug) -> bool: return z.global_mitte().distance_to(w.lage(h.s).origin) > 60.0 or absf((z.global_mitte() - w.lage(h.s).origin).dot(w.lage(h.s).basis.x)) > 3.0):
					break
			var z := LinienZug.new()
			z.name = "%s_%d" % [n, i]
			z.stellwerk = stellwerk
			z.netz = netz.bloecke
			add_child(z)
			z.einsetzen(self, w, VERBAND, h.s, nr)
			z.station = h
			if w.wende and z._am_ende():
				z._wenden()
			z.warte = 6.0 + 2.0 * nr
			z.plan = tageszeit + z.warte + 5.0
			z.angekommen.connect(_an)
			z.abgefahren.connect(_ab)
			zuege.append(z)
			_ziele(z)
			z.tueren(true)
			nr += 1


## Punkte und Knöpfe der Stationen in Weltkoordinaten.
func _bedienung() -> void:
	for h: BahnHalt in halte_alle():
		for b in h.baue:
			for n: String in b.teile:
				var f: BahnTeil = b.teile[n]
				var t: Dictionary = f.get_meta("teil")
				if t.has("aktion") and not String(t.aktion).begins_with("lift") and t.art == "knopf":
					f.action = _gedrueckt.bind(b, f, String(t.aktion))
				elif t.art == "dreh":
					f.sound = "klack"


func _raster() -> void:
	for h: BahnHalt in halte_alle():
		for b in h.baue:
			for s: Dictionary in b.data.get("sitze", []):
				var p := h.global_transform * BahnhofBau.at(s.p)
				punkte.append({"p": p + Vector3.UP * 0.10, "r": 0.42, "text": "Hinsetzen", "sitz": p, "dreh": deg_to_rad(float(s.dreh)) + PI + h.global_basis.get_euler().y})
	super()


## Stellt die Figur auf den Bahnsteig einer Station.
func hinstellen(n: String) -> void:
	if not stationen.has(n):
		return
	var h: BahnHalt = stationen[n]
	spieler.global_position = h.global_transform * (Vector3(2.5, 0.1, 1.2) if h.art != "hbf" else Vector3(4.0, 0.1, -40.0))
	spieler.rotation.y = h.global_basis.get_euler().y - PI / 2.0
	spieler.velocity = Vector3.ZERO


# --- Auskunft ---------------------------------------------------------------------------------------------------------------
## Name der Station, die der Figur am nächsten liegt.
func hier() -> String:
	var best := START
	var d := INF
	var p := auge()
	for n: String in netz.stationen:
		var q: Dictionary = netz.stationen[n]
		var e := Vector2(p.x - float(q.p[0]), p.z - float(q.p[-1])).length() - (40.0 if n == "hbf" else 0.0)
		if e < d:
			d = e
			best = n
	return best


## Gleisnummern unter 100 gibt es an jeder Station: gemeint ist der Zug, der dort der Figur am nächsten ist.
func zug_auf(g: int) -> BahnZug:
	if g >= 100:
		return super(g)
	var best: BahnZug = null
	var d := INF
	for z: LinienZug in zuege:
		var e := z.global_mitte().distance_to(auge())
		if e < d:
			d = e
			best = z
	return best


func titel_von(n: String) -> String:
	return netz.stationen[n].titel


## Ziel und Zwischenhalte ab der jetzigen Stelle.
func _ziele(z: LinienZug) -> void:
	var w := z.fahrweg
	var h: Dictionary = z.station if z.station else w.naechster(z.s)[0]
	var i := w.halte.find(h)
	var folge := []
	for k in range(1, w.halte.size() + 1):
		folge.append(w.halte[(i + k) % w.halte.size()].ort)
	var ziel_ := ""
	if w.wende: # bis zum nächsten Kopfbahnhof
		for n: String in folge:
			if n.begins_with("flug"):
				ziel_ = n
				break
	else: # Umläufe nennen den Halt auf der anderen Seite, ab dort den Hauptbahnhof
		var j := folge.find("hbf")
		ziel_ = "hbf" if j < folge.size() / 2 and j >= 0 else folge[folge.size() / 2 - 1]
		if z.fahrweg.halte.size() < 3:
			ziel_ = folge[0]
	z.ziel = titel_von(ziel_)
	var e := folge.find(ziel_)
	z.via = ", ".join(folge.slice(0, e).slice(0, 3).map(func(n: String) -> String: return titel_von(n))) if e > 0 else "ohne Halt"


## Sekunden bis zur Ankunft an einem Halt, geschätzt aus Weg und Halten dazwischen.
func ankunft(z: LinienZug, h: Dictionary) -> float:
	if z.station == h:
		return 0.0
	var w := z.fahrweg
	var d := w.bis(z.s, h)
	var stopps := 0
	for q in w.halte:
		if q != h and w.bis(z.s, q) < d:
			stopps += 1
	return d / 15.0 + stopps * (LinienZug.HALT + 14.0) + (z.warte if z.stand == BahnZug.Lage.STEHT else 0.0)


## Nächste Fahrten ab der Station, an der die Figur steht (oder ab `n`).
func abfahrten_ab(n: String) -> Array:
	var out := []
	for z: LinienZug in zuege:
		for h in z.fahrweg.halte:
			if h.ort != n:
				continue
			var da := ankunft(z, h)
			var t := tageszeit + da + (z.warte if z.station == h else LinienZug.HALT)
			var ziel_ := z.ziel
			out.append({"t": t, "zeit": zeit_text(t), "nr": z.nummer, "ziel": ziel_, "via": z.via, "gleis": h.gleis, "zug": z, "in": da, "info": "BEREIT" if z.station == h else "FÄHRT EIN" if da < 25.0 else ""})
	out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.t < b.t)
	return out


func abfahrten() -> Array:
	return abfahrten_ab(hier())


func naechster_halt(z: BahnZug) -> float:
	var l := z as LinienZug
	if l == null:
		return super(z)
	if l.richtung > 0:
		return l.fahrweg.naechster(l.s)[1]
	var d := INF
	for h in l.fahrweg.halte:
		if l.fahrweg.teil(h.s) == l.fahrweg.teil(l.s) and l.s - h.s > 0.5:
			d = minf(d, l.s - h.s)
	return d


func lage_text(z: BahnZug) -> String:
	if z.stand == BahnZug.Lage.STEHT and (z as LinienZug).station:
		return "Zug steht bereit"
	return "Abfahrt" if z.stand == BahnZug.Lage.SCHLIESST else ""


func neue_fahrt(z: BahnZug) -> void:
	_ziele(z as LinienZug)


func _an(z: BahnZug) -> void:
	var l := z as LinienZug
	_ziele(l)
	if an_bord(z):
		say("%s. Weiter geht es nach %s." % [titel_von(l.station.ort), l.ziel], 6)
	elif _am_steig(l):
		durchsage("Gleis %d: %s nach %s. Bitte einsteigen." % [l.station.gleis, l.nummer, l.ziel])


func _ab(z: BahnZug) -> void:
	var l := z as LinienZug
	_ziele(l)
	if an_bord(z):
		say("Nächster Halt: %s" % titel_von(l.fahrweg.naechster(l.s, -8.0)[0].ort), 6)


func _am_steig(z: LinienZug) -> bool:
	return z.station and hier() == z.station.ort and z.global_mitte().distance_to(spieler.global_position) < 45.0


## Vom Führerstand zurück an den Fahrplan.
func uebergeben(z: BahnZug) -> void:
	var l := z as LinienZug
	if l == null:
		super(z)
		return
	l.hand = false
	l.fuehrer = null
	l.fahrstufe = 0.0
	if absf(l.v) > 0.1 and l.v > 0.0:
		l.richtung = 1
		l.stand = BahnZug.Lage.FAEHRT
		l.letzter = {}
		return
	l.v = 0.0
	l.stand = BahnZug.Lage.STEHT
	l.warte = 20.0
	l.plan = tageszeit + 25.0
	var n := l.fahrweg.naechster(l.s, 3.0)
	if absf(n[1]) < 3.0:
		l.station = n[0]
		l.letzter = n[0]


func _gefahr() -> void:
	if spieler.mode != BahnSpieler.Mode.GEHEN or spieler._wagen:
		return
	var p := spieler.global_position
	for z: LinienZug in zuege:
		if absf(z.v) < 0.8 or z.global_mitte().distance_to(p) > 160.0:
			continue
		var r := signf(z.v)
		var t := z.fahrweg.lage(z.s + r * z.laenge / 2.0)
		var q := t.affine_inverse() * p
		var vorn := -q.z * r
		if absf(q.x) < 1.75 and q.y < 1.5 and q.y > -1.0:
			if vorn > 0.0 and vorn < 90.0 and tageszeit > float(z.get_meta("horn", 0.0)):
				z.set_meta("horn", tageszeit + 6.0)
				z.pfiff()
			if vorn > -2.0 and vorn < 0.9 + absf(z.v) * 0.12:
				hinstellen(hier())
				say("Das war knapp! Auf den Gleisen fahren Züge.", 6)


func _gedrueckt(b: BahnhofBau, f: BahnTeil, was: String) -> void:
	match was.get_slice(":", 0):
		"getraenk":
			BahnKlang.play(f, "klack", -4.0, 12.0)
			b.press(f)
			var out: Array = (f.get_meta("teil") as Dictionary).ausgabe
			BahnKlang.play(f, "muenze", -4.0, 12.0)
			_lose(_dose(), b.global_transform * v(out[0], out[1], out[2]), 0.35)
			say("Dose im Ausgabefach, linke Maustaste nimmt sie", 4)
		"fahrkarte":
			BahnKlang.play(f, "klack", -4.0, 12.0)
			b.press(f)
			var l := abfahrten()
			if l.is_empty():
				return
			_takt_nr = (_takt_nr + 1) % mini(5, l.size())
			var q: Dictionary = l[_takt_nr]
			karte = q.gleis
			BahnKlang.play(f, "drucker", -4.0, 14.0)
			say("Fahrkarte: %s um %s nach %s, Gleis %d. Noch einmal drücken wählt die nächste Fahrt." % [q.nr, q.zeit, q.ziel, q.gleis], 7)
			tafel.neu("automat")
		_:
			super(b, f, was)


static var _dosen := {}


func _dose() -> Mesh:
	var n: String = ["dose_rot", "dose_blau", "dose_gelb", "dose_gruen"][randi() % 4]
	if not _dosen.has(n):
		var c := CylinderMesh.new()
		c.top_radius = 0.031
		c.bottom_radius = 0.033
		c.height = 0.12
		c.material = BahnMaterial.get_mat(n)
		_dosen[n] = c
	return _dosen[n]


# --- Ablauf ------------------------------------------------------------------------------------------------------------------
func _physics_process(dt: float) -> void:
	tageszeit += dt
	var p := spieler.global_position
	for h: BahnHalt in halte_alle():
		if h.global_position.distance_to(p) < 160.0:
			h.tore_laufen(p, dt)
	_gefahr()
	var im_zug := spieler._wagen != null and spieler._wagen.get_parent() is LinienZug
	spieler.collision_mask = WAGEN | 2 | 4 if im_zug else 1 | 2 | 4
	if gelaende and im_zug: # tief unter dem Gelände hält niemand die Figur fest, sie steht im Wagen
		pass
	var a := auge()
	for z: LinienZug in zuege:
		z.fern_stellen(z.global_mitte().distance_to(a) > FERN)


func _process(_dt: float) -> void:
	for h: BahnHalt in halte_alle():
		if h.global_position.distance_to(auge()) < 200.0:
			h.uhren_stellen(tageszeit)
