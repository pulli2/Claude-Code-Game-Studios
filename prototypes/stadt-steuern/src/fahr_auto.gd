class_name FahrAuto
extends CharacterBody3D
## Ein Auto der Stadt, in dem die Figur sitzt: selbst fahren, wohin man will, oder mitfahren, dann rollt es im Verkehr mit.
## Entsteht beim Einsteigen aus einem geparkten oder fahrenden StadtStrassenAuto und bleibt danach stehen, wo man es lässt.

## je Modell: Titel, Höchsttempo (km/h), Leistung (W), Masse (kg), Fahrerauge, Rückbank [z] oder leer
const ARTEN := {
	"bmw_e30": ["Limousine", 205.0, 95000.0, 1200.0, Vector3(-0.36, 1.12, 0.18), 0.95],
	"skoda_octavia": ["Kombi", 210.0, 110000.0, 1400.0, Vector3(-0.38, 1.20, 0.12), 0.95],
	"mercedes_sprinter": ["Transporter", 155.0, 95000.0, 2300.0, Vector3(-0.52, 1.92, -1.18), INF],
}
const HAFT := 8.6 ## Seitenhalt der Reifen (m/s²)
const RUTSCH := 3.4 ## mit Handbremse
const G := 9.81

static var _achsen := {}

var titel := "Auto"
var laenge := 4.4
var hoehe := 1.4
var kamera := 6.2
var plaetze: Array[Dictionary] = []
var spieler: FahrSpieler
var auto: StadtStrassenAuto
var selbst := false
var tempo := Vector3.ZERO ## Geschwindigkeit in der Welt
var gas := 0.0
var lenkung := 0.0 ## Radeinschlag, positiv = rechts
var handbremse := 0.0
var am_boden := true
var licht_an := false
var _soll := 0.0
var _vmax := 50.0
var _kraft := 100000.0
var _masse := 1300.0
var _stand := 2.6 ## Radstand
var _spur: Dictionary = {} ## Eintrag im Verkehr, solange das Auto von allein fährt
var _verkehr: StadtStrassenVerkehr
var _raeder: Array[Dictionary] = []
var _rollweg := 0.0
var _neig := Vector2.ZERO
var _fall := 0.0
var _form: CollisionShape3D
var _ton: AudioStreamPlayer3D
var _aussteigen := false
var _reifen := 0.0


# --- Finden und Einsteigen ----------------------------------------------------------------------------------------
## Das Auto, das die Figur aus der Nähe ansieht.
static func im_blick(p: FahrSpieler) -> StadtStrassenAuto:
	var a := p.eye.global_position
	var b := a - p.eye.global_basis.z * 2.9
	var best: StadtStrassenAuto = null
	var nah := 5.0
	for q: StadtStrassenAuto in p.get_tree().get_nodes_in_group(StadtStrassenAuto.GRUPPE):
		var d := q.global_position.distance_to(a)
		if d > nah or not q.is_visible_in_tree():
			continue
		var t := q.global_transform.affine_inverse()
		if AABB(Vector3(-q.breite / 2.0, 0, -q.laenge / 2.0), Vector3(q.breite, q.hoehe, q.laenge)).intersects_segment(t * a, t * b):
			nah = d
			best = q
	return best


## Links steigt man ans Steuer, rechts als Beifahrer ein.
static func tuer(a: StadtStrassenAuto, von: Vector3) -> int:
	return 0 if a.to_local(von).x < 0.25 else 1


## Macht aus einem Auto am Straßenrand oder im Verkehr eines zum Einsteigen.
static func aus(a: StadtStrassenAuto) -> FahrAuto:
	var f := FahrAuto.new()
	f._bauen(a)
	return f


func _bauen(a: StadtStrassenAuto) -> void:
	auto = a
	var art: Array = ARTEN[a.modell()]
	titel = art[0]
	_vmax = float(art[1]) / 3.6
	_kraft = art[2]
	_masse = art[3]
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
	collision_layer = 1
	collision_mask = 1 | 2 | 4
	motion_mode = CharacterBody3D.MOTION_MODE_FLOATING
	_form = CollisionShape3D.new()
	var s := BoxShape3D.new() # unten Luft, damit Bordsteine unter dem Wagen durchgehen
	s.size = Vector3(a.breite - 0.06, a.hoehe - 0.42, a.laenge - 0.06)
	_form.shape = s
	_form.position.y = 0.40 + s.size.y / 2.0
	add_child(_form)
	var auge: Vector3 = art[4]
	var x := a.breite / 2.0 + 0.55
	plaetze.append({"name": "Fahrer", "art": "fahrer", "pos": auge, "dreh": 0.0, "ausstieg": Vector3(-x, 0.1, auge.z), "neigung": -0.04})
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
		_stand = absf(m.position.z) * 2.0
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
	_form.disabled = true
	auto.reparent(_verkehr, true)
	return ""


func _aus_dem_verkehr() -> void:
	if _spur.is_empty():
		return
	tempo = -auto.global_basis.z * _verkehr.nimm(auto)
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


func eingabe(e: Dictionary, _dt: float) -> void:
	gas = e.gas
	_soll = e.lenken
	handbremse = e.bremse


func darf_aussteigen() -> String:
	if _spur:
		if float(_spur.v) > 0.3:
			_spur.anhalten = true
			_aussteigen = true
			return "Der Wagen hält gleich an, dann steigst du aus"
		return ""
	return "Erst anhalten" if tempo.length() > 2.5 else ""


func begruessung() -> String:
	return "Du fährst selbst.   T: das Auto fährt allein   C: Kamera   E: aussteigen"


func hilfe() -> Array:
	return [["W / S", "Gas / bremsen, rückwärts"], ["A / D", "lenken"], ["Leertaste", "Handbremse"], ["L", "Licht"], ["F", "Hupe"]]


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


# --- Fahren ----------------------------------------------------------------------------------------------------------------
func _physics_process(dt: float) -> void:
	if _spur:
		global_transform = auto.global_transform
		_ton.volume_db = -14.0
		_klang(float(_spur.v), 0.3)
		if spieler and _aussteigen and float(_spur.v) < 0.3:
			spieler.aussteigen()
		return
	if not selbst and spieler == null and tempo.length() < 0.05 and am_boden:
		tempo = Vector3.ZERO
		_klang(0.0, 0.0)
		return
	if not selbst:
		gas = 0.0
		_soll = 0.0
		handbremse = 1.0
	_fahre(dt)


func _fahre(dt: float) -> void:
	var vor := -global_basis.z
	var rechts := global_basis.x
	var v := tempo.dot(vor)
	var q := tempo.dot(rechts)
	var t := absf(v)
	var a := 0.0
	if am_boden:
		if gas != 0.0 and (signf(gas) == signf(v) or t < 0.6):
			var top := _vmax if gas > 0.0 else 9.0
			a = gas * minf(5.2 if gas > 0.0 else 3.2, _kraft / (_masse * maxf(t, 4.0))) * clampf((top - t) * 0.4, 0.0, 1.0)
		elif gas != 0.0:
			a = gas * 8.4 # bremsen
		a -= signf(v) * (0.25 + 0.00042 * v * v) if t > 0.05 else 0.0
		if gas == 0.0:
			a -= signf(v) * 0.7 if t > 0.05 else 0.0
		if handbremse > 0.0:
			a -= signf(v) * 5.0 * handbremse
		if absf(vor.y) > 0.02 and (t > 0.1 or gas != 0.0): # bergauf langsamer
			a -= G * vor.y
	var neu := v + a * dt
	if gas == 0.0 and signf(neu) != signf(v) or gas == 0.0 and absf(neu) < 0.06:
		neu = 0.0
	# Lenkeinschlag so weit, wie die Reifen es bei diesem Tempo tragen
	var grenze := minf(deg_to_rad(36.0), atan(_stand * HAFT * 1.08 / maxf(v * v, 1.0)))
	lenkung = move_toward(lenkung, _soll * grenze, dt * (2.4 if _soll == 0.0 or signf(_soll) != signf(lenkung) else 1.5))
	if am_boden:
		var halt := RUTSCH if handbremse > 0.0 and t > 4.0 else HAFT
		var alt := q
		q = move_toward(q, 0.0, halt * dt)
		if absf(alt) > 1.6 and t > 5.0 and _reifen <= 0.0:
			FlugKlang.play(self, "reifen", -8.0, 40.0)
			_reifen = 0.35
		var gier := -neu * tan(lenkung) / _stand
		if handbremse > 0.0 and t > 4.0:
			gier *= 1.45
		rotate(global_basis.y.normalized(), gier * dt)
	_reifen -= dt
	tempo = -global_basis.z * neu + rechts * q
	_boden(dt)
	velocity = Vector3(tempo.x, 0.0, tempo.z)
	var vorher := velocity
	move_and_slide()
	for i in get_slide_collision_count():
		var hit := get_slide_collision(i)
		var n := hit.get_normal()
		var wucht := -vorher.dot(n)
		if hit.get_collider() is RigidBody3D:
			(hit.get_collider() as RigidBody3D).apply_central_impulse(-n * wucht * 8.0)
		if wucht > 2.5:
			FlugKlang.play(self, "aufprall", clampf(wucht - 12.0, -10.0, 4.0), 60.0)
		if absf(n.y) < 0.6 and wucht > 0.0: # abprallen statt kleben
			velocity += Vector3(n.x, 0, n.z) * wucht * 0.18
	if get_slide_collision_count():
		tempo = Vector3(velocity.x, tempo.y, velocity.z)
	_bild(dt, neu, a, lenkung)
	_klang(t, absf(gas))


## Höhe und Neigung nach vier Punkten unter den Rädern; ohne Boden fällt der Wagen.
func _boden(dt: float) -> void:
	var space := get_world_3d().direct_space_state
	var p: Array[Vector3] = []
	var x := auto.breite * 0.42
	for o: Vector3 in [Vector3(-x, 0, -_stand / 2), Vector3(x, 0, -_stand / 2), Vector3(-x, 0, _stand / 2), Vector3(x, 0, _stand / 2)]:
		var w := to_global(o)
		var r := PhysicsRayQueryParameters3D.create(w + Vector3.UP * 0.9, w + Vector3.DOWN * 0.7, 1, [get_rid()])
		var hit := space.intersect_ray(r)
		if hit and (hit.normal as Vector3).y > 0.6:
			p.append(hit.position)
		else:
			p.append(Vector3(w.x, -INF, w.z))
	var da := p.filter(func(k: Vector3) -> bool: return k.y > -INF)
	if da.size() < 2:
		am_boden = false
		_fall -= G * dt
		global_position.y += _fall * dt
		return
	var mitte := 0.0
	for k: Vector3 in da:
		mitte += k.y / da.size()
	if not am_boden and global_position.y > mitte + 0.05:
		_fall -= G * dt
		global_position.y = maxf(mitte, global_position.y + _fall * dt)
		return
	am_boden = true
	_fall = 0.0
	global_position.y = lerpf(global_position.y, mitte, minf(1.0, dt * 16.0))
	if da.size() < 4:
		return
	var vor := ((p[0] + p[1]) - (p[2] + p[3])).normalized()
	var quer := ((p[1] + p[3]) - (p[0] + p[2])).normalized()
	var hoch := quer.cross(vor).normalized()
	var ziel := Basis(vor.cross(hoch).normalized(), hoch, -vor).orthonormalized()
	global_basis = global_basis.orthonormalized().slerp(ziel, minf(1.0, dt * 9.0))


## Räder drehen und lenken, der Aufbau neigt sich in Kurven und beim Bremsen.
func _bild(dt: float, v: float, a: float, lenk: float) -> void:
	_rollweg += v * dt
	for r in _raeder:
		var b := Basis(Vector3.UP, -lenk if r.lenkt else 0.0) * Basis(Vector3.RIGHT, -_rollweg / float(r.r))
		(r.n as Node3D).transform = Transform3D(b, r.p)
	var quer := clampf(v * v * tan(lenk) / _stand, -HAFT, HAFT)
	_neig = _neig.lerp(Vector2(a * 0.0036, quer * 0.0042), minf(1.0, dt * 5.0))
	(auto.get_child(0) as Node3D).rotation = Vector3(_neig.x, 0, _neig.y)


## Motorton mit Gängen: die Drehzahl steigt im Gang und fällt beim Schalten.
func _klang(v: float, last: float) -> void:
	if spieler == null and v < 0.1:
		_ton.stop()
		return
	if not _ton.playing:
		_ton.play()
	var gaenge := [0.0, 8.0, 15.0, 24.0, 35.0, 90.0]
	var g := 0
	while v > gaenge[g + 1] and g < 4:
		g += 1
	var drehzahl := 0.75 + 0.9 * (v - gaenge[g]) / (float(gaenge[g + 1]) - float(gaenge[g])) + (0.25 if g > 0 else 0.0)
	_ton.pitch_scale = lerpf(_ton.pitch_scale, drehzahl, 0.12)
	_ton.volume_db = lerpf(_ton.volume_db, -13.0 + last * 6.0, 0.1)
