class_name FahrAuto
extends FahrKoerper
## Ein Auto der Stadt, in dem die Figur sitzt: selbst fahren, wohin man will, oder mitfahren, dann rollt es im Verkehr mit.
## Entsteht beim Einsteigen aus einem geparkten oder fahrenden StadtStrassenAuto und bleibt danach stehen, wo man es lässt.

## je Modell: Titel, Höchsttempo (km/h), Leistung (W), Masse (kg), Fahrerauge, Rückbank [z] oder leer, Lenkrad [Mitte, Halbmesser, Neigung]
const ARTEN := {
	"bmw_e30": ["Limousine", 205.0, 95000.0, 1200.0, Vector3(-0.36, 1.12, 0.18), 0.95, [Vector3(-0.32, 0.86, -0.36), 0.178, 0.42]],
	"skoda_octavia": ["Kombi", 210.0, 110000.0, 1400.0, Vector3(-0.38, 1.20, 0.12), 0.95, [Vector3(-0.41, 0.89, -0.52), 0.19, 0.42]],
	"mercedes_sprinter": ["Transporter", 155.0, 95000.0, 2300.0, Vector3(-0.52, 1.92, -1.18), INF, [Vector3(-0.51, 1.53, -1.64), 0.22, 0.75]],
}

static var _achsen := {}

var auto: StadtStrassenAuto
var licht_an := false
var _spur: Dictionary = {} ## Eintrag im Verkehr, solange das Auto von allein fährt
var _verkehr: StadtStrassenVerkehr
var _raeder: Array[Dictionary] = []
var _rollweg := 0.0
var _neig := Vector2.ZERO
var _form: CollisionShape3D
var _ton: AudioStreamPlayer3D
var _aussteigen := false


# --- Finden und Einsteigen ----------------------------------------------------------------------------------------
## Das Auto, das die Figur aus der Nähe ansieht.
static func im_blick(p: FahrSpieler) -> StadtStrassenAuto:
	var s := p.blick()
	var a: Vector3 = s.von
	var b: Vector3 = a + s.richtung * 2.9
	var neben := p.sieht_figur() # von hinten gesehen genügt es, neben dem Auto zu stehen
	var fuss := p.global_position + Vector3.UP * 0.6
	var best: StadtStrassenAuto = null
	var nah := 5.0
	for q: StadtStrassenAuto in p.get_tree().get_nodes_in_group(StadtStrassenAuto.GRUPPE):
		var d := q.global_position.distance_to(a)
		if d > nah or not q.is_visible_in_tree():
			continue
		var t := q.global_transform.affine_inverse()
		var kasten := AABB(Vector3(-q.breite / 2.0, 0, -q.laenge / 2.0), Vector3(q.breite, q.hoehe, q.laenge))
		if kasten.intersects_segment(t * a, t * b) or neben and kasten.grow(0.9).has_point(t * fuss):
			nah = d
			best = q
	return best


## Links steigt man ans Steuer, rechts als Beifahrer ein.
## Platz beim Einsteigen: in ein geparktes Auto immer ans Steuer, bei Wagen aus dem Verkehr entscheidet die Seite.
static func tuer(a: StadtStrassenAuto, von: Vector3) -> int:
	var faehrt := false
	for k: StadtStrassenVerkehr in a.get_tree().get_nodes_in_group("strassenverkehr"):
		faehrt = faehrt or k.wagen.any(func(w: Dictionary) -> bool: return w.node == a)
	return 0 if not faehrt or a.to_local(von).x < 0.25 else 1


## Macht aus einem Auto am Straßenrand oder im Verkehr eines zum Einsteigen.
static func aus(a: StadtStrassenAuto) -> FahrAuto:
	var f := FahrAuto.new()
	f._bauen(a)
	return f


func _bauen(a: StadtStrassenAuto) -> void:
	auto = a
	var art: Array = ARTEN[a.modell()]
	titel = art[0]
	vmax = float(art[1]) / 3.6
	leistung = art[2]
	masse = art[3]
	laenge = a.laenge
	hoehe = a.hoehe
	kamera = a.laenge * 0.85 + 2.6
	name = "FahrAuto"
	var v := 0.0
	for k: StadtStrassenVerkehr in a.get_tree().get_nodes_in_group("strassenverkehr"):
		_verkehr = k
		v += k.nimm(a)
	_parkform_weg(a)
	var t := a.global_transform
	var ort := a.get_parent()
	ort.remove_child(a)
	a.remove_from_group(StadtStrassenAuto.GRUPPE)
	add_child(a)
	a.transform = Transform3D.IDENTITY
	_form = koerper(Vector3(a.breite - 0.06, a.hoehe - 0.02, a.laenge - 0.06))
	breite = a.breite
	var auge: Vector3 = art[4]
	var x := a.breite / 2.0 + 0.55
	plaetze.append({"name": "Fahrer", "art": "fahrer", "pos": auge, "dreh": 0.0, "ausstieg": Vector3(-x, 0.1, auge.z), "neigung": -0.04, "lenkrad": art[6]})
	plaetze.append({"name": "Beifahrer", "art": "mitfahrer", "pos": auge * Vector3(-1, 1, 1), "dreh": 0.0, "ausstieg": Vector3(x, 0.1, auge.z)})
	if float(art[5]) < INF:
		for sx: float in [-1.0, 1.0]:
			plaetze.append({"name": "Rückbank", "art": "mitfahrer", "pos": Vector3(sx * absf(auge.x), auge.y, art[5]), "dreh": 0.0, "ausstieg": Vector3(sx * x, 0.1, art[5])})
	add_to_group(FahrSpieler.GRUPPE)
	ort.add_child(self)
	global_transform = t
	tempo = -t.basis.z * v
	_lenkachse()
	_ton = FlugKlang.loop_at(self, "motor", 60.0, 5.0)
	if _verkehr:
		_verkehr.fussgaenger.append(self) # die anderen halten vor dem abgestellten Wagen
	if a._lichter == null:
		a.beleuchten()
	licht_an = a._lichter.visible


## Der feste Klotz eines geparkten Autos muss weg, sobald es fährt.
func _parkform_weg(a: StadtStrassenAuto) -> void:
	var q := PhysicsPointQueryParameters3D.new()
	q.position = a.global_position + Vector3.UP * a.hoehe * 0.5
	for hit in a.get_world_3d().direct_space_state.intersect_point(q, 4):
		if hit.collider is StaticBody3D and (hit.collider as Node).get_child_count() == 1:
			(hit.collider as Node).queue_free()


## Die Vorderräder stecken in einem Netz: nach Seiten trennen, damit jedes für sich einschlägt.
func _lenkachse() -> void:
	for m in auto._achsen:
		var vorn := m.position.z < 0.0
		radstand = absf(m.position.z) * 2.0
		if not vorn:
			_raeder.append({"n": m, "lenkt": false, "r": auto._radius, "p": m.position})
			continue
		var k := auto.modell()
		if not _achsen.has(k):
			_achsen[k] = [_haelfte((m as MeshInstance3D).mesh, -1.0), _haelfte((m as MeshInstance3D).mesh, 1.0)]
		for h: Array in _achsen[k]:
			var n := MeshInstance3D.new()
			n.mesh = h[0]
			n.position = m.position + Vector3(h[1], 0, 0)
			n.visibility_range_end = StadtStrassenAuto.FERN
			n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			auto.add_child(n)
			_raeder.append({"n": n, "lenkt": true, "r": auto._radius, "p": n.position})
		m.visible = false


## Dreiecke einer Seite, um die Radmitte verschoben: [Netz, x der Mitte].
static func _haelfte(netz: Mesh, seite: float) -> Array:
	var b := netz.get_aabb()
	var teile := []
	var innen := INF
	var aussen := 0.0
	for i in netz.get_surface_count():
		var a := netz.surface_get_arrays(i)
		var p: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		var neu := PackedInt32Array()
		for k in range(0, ix.size(), 3):
			if (p[ix[k]].x + p[ix[k + 1]].x + p[ix[k + 2]].x) * seite > 0.0:
				neu.append_array([ix[k], ix[k + 1], ix[k + 2]])
				for j in 3:
					innen = minf(innen, absf(p[ix[k + j]].x))
					aussen = maxf(aussen, absf(p[ix[k + j]].x))
		a[Mesh.ARRAY_INDEX] = neu
		teile.append([a, netz.surface_get_material(i)])
	var mitte := seite * (maxf(innen, aussen - 0.26) + aussen) / 2.0 if aussen > 0.0 else seite * b.size.x * 0.45
	var out := ArrayMesh.new()
	for t: Array in teile:
		var a: Array = t[0]
		if (a[Mesh.ARRAY_INDEX] as PackedInt32Array).is_empty():
			continue
		var p: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var nutzt := PackedByteArray()
		nutzt.resize(p.size())
		for k: int in a[Mesh.ARRAY_INDEX]:
			nutzt[k] = 1
		for k in p.size():
			p[k] = p[k] - Vector3(mitte, 0, 0) if nutzt[k] else Vector3.ZERO
		a[Mesh.ARRAY_VERTEX] = p
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		out.surface_set_material(out.get_surface_count() - 1, t[1])
	return [out, mitte]


# --- Schnittstelle zum Einsteigen (docs/steuern.md) ------------------------------------------------------------------
func eingestiegen(s: FahrSpieler, i: int) -> void:
	spieler = s
	FlugKlang.play(self, "klack", 2.0, 20.0)
	if plaetze[i].art != "fahrer":
		selbst_steuern(false)


func ausgestiegen(_s: FahrSpieler, _i: int) -> void:
	spieler = null
	selbst = false
	_aussteigen = false
	gas = 0.0
	FlugKlang.play(self, "klack", 2.0, 20.0)
	if _spur: # der Fahrer fährt ohne uns weiter
		_spur.erase("mit")
		_spur.erase("deckel")
		_spur.erase("anhalten")
		_zurueck_in_den_verkehr()


## an: selbst fahren. aus: das Auto reiht sich in den Verkehr ein und fährt allein.
func selbst_steuern(an: bool) -> String:
	if an:
		_aus_dem_verkehr()
		selbst = true
		return ""
	if _spur:
		return ""
	if _verkehr:
		_spur = _verkehr.reihe_ein(auto, tempo.length())
	if _spur.is_empty():
		return "Hier führt keine Straße in deine Richtung. Fahr erst auf eine Fahrspur, dann übernimmt das Auto."
	selbst = false
	_spur.mit = true
	if spieler.navi and spieler.navi.ziel.is_finite():
		spieler._route_neu.call_deferred()
	_verkehr.fussgaenger.erase(self) # zählt jetzt wieder als Wagen
	_form.disabled = true
	auto.reparent(_verkehr, true)
	return ""


func _aus_dem_verkehr() -> void:
	if _spur.is_empty():
		return
	tempo = -auto.global_basis.z * _verkehr.nimm(auto)
	_verkehr.fussgaenger.append(self)
	_spur = {}
	_form.disabled = false
	global_transform = auto.global_transform
	auto.reparent(self, false)
	auto.transform = Transform3D.IDENTITY


## Wieder ein gewöhnliches Auto: der Verkehr behält das Modell, dieser Knoten verschwindet.
func _zurueck_in_den_verkehr() -> void:
	_verkehr.fussgaenger.erase(self)
	for r in _raeder:
		if r.lenkt:
			(r.n as Node).queue_free()
	for m in auto._achsen:
		m.visible = true
	auto.add_to_group(StadtStrassenAuto.GRUPPE)
	queue_free()


func darf_aussteigen() -> String:
	if _spur:
		if float(_spur.v) > 0.3:
			_spur.anhalten = true
			_aussteigen = true
			return "Der Wagen hält gleich an, dann steigst du aus"
		return ""
	return super()


func begruessung() -> String:
	return "Du fährst selbst.   T: das Auto fährt allein   C: Kamera   E: aussteigen"


func hilfe() -> Array:
	return [["M", "Karte und Ziel"], ["W / S", "Gas / bremsen, rückwärts"], ["A / D", "lenken"], ["Leertaste", "Handbremse"], ["L", "Licht"], ["F", "Hupe"]]


func werte() -> Array:
	var v := float(_spur.v) if _spur else tempo.length()
	return [["Tempo", "%d km/h" % roundi(v * 3.6)]]


func taste(k: Key) -> bool:
	match k:
		KEY_L:
			licht_an = not licht_an
			auto.licht(licht_an)
		KEY_F:
			BahnKlang.play(self, "horn", -4.0, 80.0)
		_:
			return false
	return true


func aufprall(wucht: float) -> void:
	FlugKlang.play(self, "aufprall", clampf(wucht - 12.0, -10.0, 4.0), 60.0)


## Geparkte Autos lassen sich ein Stück wegschieben, solange dahinter Platz ist. So kommt man aus jeder Lücke.
func anschieben(was: StaticBody3D, wohin: Vector3, wucht: float) -> void:
	var c := parkform(was)
	if c == null:
		return
	wohin.y = 0.0
	var weg := wohin.normalized() * (minf(absf(gas) * 0.9 + wucht * 0.6, 3.0) * get_physics_process_delta_time())
	var q := PhysicsShapeQueryParameters3D.new()
	var form := was.get_child(0) as CollisionShape3D
	q.shape = form.shape
	q.transform = form.global_transform.translated(weg * 3.0 + Vector3.UP * 0.12)
	q.collision_mask = 1 | 2
	q.exclude = [was.get_rid(), get_rid()]
	if get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty():
		was.global_position += weg
		c.global_position += weg


## Das geparkte Auto zu einem festen Körper, sonst null.
func parkform(was: StaticBody3D) -> StadtStrassenAuto:
	if was.get_child_count() != 1 or not was.get_child(0) is CollisionShape3D:
		return null
	var o := (was.get_child(0) as Node3D).global_position
	for q: StadtStrassenAuto in get_tree().get_nodes_in_group(StadtStrassenAuto.GRUPPE):
		if absf(q.global_position.x - o.x) < 0.4 and absf(q.global_position.z - o.z) < 0.4:
			return q
	return null


func quietschen() -> void:
	FlugKlang.play(self, "reifen", -8.0, 40.0)


# --- Ablauf ----------------------------------------------------------------------------------------------------------
func _physics_process(dt: float) -> void:
	if _spur:
		global_transform = auto.global_transform
		_nach_route()
		_klang(float(_spur.v), 0.3)
		if spieler and _aussteigen and float(_spur.v) < 0.3:
			spieler.aussteigen()
		return
	if ruht():
		tempo = Vector3.ZERO
		_klang(0.0, 0.0)
		return
	if not selbst:
		ausrollen()
	var a := fahre(dt)
	_bild(dt, fahrt, a, lenkung)
	_klang(absf(fahrt), absf(gas))


## Mitfahrt mit Ziel: an gemeinsamen Stücken den Fahrweg wechseln und am Ziel halten.
func _nach_route() -> void:
	var n := spieler.navi if spieler else null
	if n == null or n.verkehr != _verkehr or not n.ziel.is_finite() or _aussteigen:
		return
	if n.strecke.is_empty():
		return
	if n.fuehre(_spur):
		_spur.anhalten = true
		if float(_spur.v) < 0.3:
			spieler.hud.say("%s: du bist da.   E: aussteigen   M: neues Ziel" % n.zielname, 8)
			n.loesche()


## Räder drehen und lenken, der Aufbau neigt sich in Kurven und beim Bremsen.
func _bild(dt: float, v: float, a: float, lenk: float) -> void:
	_rollweg += v * dt
	for r in _raeder:
		var b := Basis(Vector3.UP, -lenk if r.lenkt else 0.0) * Basis(Vector3.RIGHT, -_rollweg / float(r.r))
		(r.n as Node3D).transform = Transform3D(b, r.p)
	var quer := clampf(v * v * tan(lenk) / radstand, -haft, haft)
	_neig = _neig.lerp(Vector2(a * 0.0036, quer * 0.0042), minf(1.0, dt * 5.0))
	(auto.get_child(0) as Node3D).rotation = Vector3(_neig.x, 0, _neig.y)


## Motorton mit Gängen: die Drehzahl steigt im Gang und fällt beim Schalten.
func _klang(v: float, last: float) -> void:
	if spieler == null and v < 0.1:
		_ton.stop()
		return
	if not _ton.playing:
		_ton.play()
	var gaenge: Array[float] = [0.0, 8.0, 15.0, 24.0, 35.0, 90.0]
	var g := 0
	while v > gaenge[g + 1] and g < 4:
		g += 1
	var drehzahl: float = 0.75 + 0.9 * (v - gaenge[g]) / (gaenge[g + 1] - gaenge[g]) + (0.25 if g > 0 else 0.0)
	_ton.pitch_scale = lerpf(_ton.pitch_scale, drehzahl, 0.12)
	_ton.volume_db = lerpf(_ton.volume_db, -13.0 + last * 6.0, 0.1)
