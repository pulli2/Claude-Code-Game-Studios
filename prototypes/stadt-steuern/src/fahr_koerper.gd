class_name FahrKoerper
extends CharacterBody3D
## Einfache Fahrphysik für Autos, Schneemobile und Pistenraupen: Gas, Bremse, Lenken nach Radstand, Rutschen, Neigung nach dem Boden.
## Trägt alles, was die Schnittstelle zum Einsteigen braucht (docs/steuern.md); die Unterklassen liefern Bild und Ton.

const G := 9.81

var titel := "Fahrzeug"
var laenge := 4.4
var hoehe := 1.4
var kamera := 6.2
var plaetze: Array[Dictionary] = []
var spieler: FahrSpieler
var selbst := false
var tempo := Vector3.ZERO ## Geschwindigkeit in der Welt
var fahrt := 0.0 ## davon nach vorn (m/s)
var gas := 0.0
var lenkung := 0.0 ## Radeinschlag, positiv = rechts
var handbremse := 0.0
var am_boden := true
# Eigenschaften des Fahrzeugs
var vmax := 50.0
var vrueck := 9.0
var leistung := 100000.0
var masse := 1300.0
var anzug := 5.2 ## stärkste Beschleunigung (m/s²)
var bremst := 8.4
var haft := 8.6 ## Seitenhalt (m/s²)
var rutsch := 3.4 ## Seitenhalt mit gezogener Handbremse
var roll := 0.25 ## Rollwiderstand (m/s²)
var einschlag := 36.0 ## größter Lenkeinschlag in Grad
var drehen := 0.0 ## Ketten: Drehung im Stand (rad/s), 0 = Räder
var radstand := 2.6
var breite := 1.7
var _soll := 0.0
var _fall := 0.0
var _reifen := 0.0


## Kasten mit Luft darunter, damit Bordsteine unter dem Fahrzeug durchgehen.
func koerper(mass: Vector3, luft := 0.40) -> CollisionShape3D:
	collision_layer = 1
	collision_mask = 1 | 2 | 4
	motion_mode = CharacterBody3D.MOTION_MODE_FLOATING
	var f := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = Vector3(mass.x, mass.y - luft, mass.z)
	f.shape = s
	f.position.y = luft + s.size.y / 2.0
	add_child(f)
	return f


# --- Schnittstelle zum Einsteigen -----------------------------------------------------------------------------------
func eingestiegen(s: FahrSpieler, _i: int) -> void:
	spieler = s


func ausgestiegen(_s: FahrSpieler, _i: int) -> void:
	spieler = null
	selbst = false
	gas = 0.0


func eingabe(e: Dictionary, _dt: float) -> void:
	gas = e.gas
	_soll = e.lenken
	handbremse = e.bremse


func darf_aussteigen() -> String:
	return "Erst anhalten" if tempo.length() > 2.5 else ""


func werte() -> Array:
	return [["Tempo", "%d km/h" % roundi(absf(fahrt) * 3.6)]]


## Steht verlassen da und braucht keine Rechenzeit.
func ruht() -> bool:
	return not selbst and spieler == null and tempo.length() < 0.05 and am_boden


## Ohne Fahrer rollt es aus.
func ausrollen() -> void:
	gas = 0.0
	_soll = 0.0
	handbremse = 1.0


func aufprall(_wucht: float) -> void:
	pass


func quietschen() -> void:
	pass


## Gegen etwas Festes gedrückt, etwa ein geparktes Auto.
func anschieben(_was: StaticBody3D, _wohin: Vector3, _wucht: float) -> void:
	pass


# --- Fahren ---------------------------------------------------------------------------------------------------------
## Ein Schritt. Liefert die Beschleunigung nach vorn, für die Neigung des Aufbaus.
func fahre(dt: float) -> float:
	var vor := -global_basis.z
	var rechts := global_basis.x
	var v := tempo.dot(vor)
	var q := tempo.dot(rechts)
	var t := absf(v)
	var a := 0.0
	if am_boden:
		if gas != 0.0 and (signf(gas) == signf(v) or t < 0.6):
			var top := vmax if gas > 0.0 else vrueck
			a = gas * minf(anzug if gas > 0.0 else anzug * 0.6, leistung / (masse * maxf(t, 4.0))) * clampf((top - t) * 0.4, 0.0, 1.0)
		elif gas != 0.0:
			a = gas * bremst # bremsen
		a -= signf(v) * (roll + 0.00042 * v * v) if t > 0.05 else 0.0
		if gas == 0.0:
			a -= signf(v) * 0.7 if t > 0.05 else 0.0
		if handbremse > 0.0:
			a -= signf(v) * 5.0 * handbremse
		if absf(vor.y) > 0.02 and (t > 0.1 or gas != 0.0): # bergauf langsamer
			a -= G * vor.y
		var ueber := t - (vmax if v > 0.0 else vrueck)
		if ueber > 0.0: # der Motor bremst bergab
			a -= signf(v) * minf(ueber * 4.0, bremst)
	var neu := v + a * dt
	if gas == 0.0 and signf(neu) != signf(v) or gas == 0.0 and absf(neu) < 0.06:
		neu = 0.0
	# Lenkeinschlag so weit, wie die Reifen es bei diesem Tempo tragen
	var grenze := deg_to_rad(einschlag) if drehen > 0.0 else minf(deg_to_rad(einschlag), atan(radstand * haft * 1.08 / maxf(v * v, 1.0)))
	lenkung = move_toward(lenkung, _soll * grenze, dt * (2.4 if _soll == 0.0 or signf(_soll) != signf(lenkung) else 1.5))
	if am_boden:
		var halt := rutsch if handbremse > 0.0 and t > 4.0 else haft
		var alt := q
		q = move_toward(q, 0.0, halt * dt)
		if absf(alt) > 1.6 and t > 5.0 and _reifen <= 0.0:
			quietschen()
			_reifen = 0.35
		var gier := -neu * tan(lenkung) / radstand
		if drehen > 0.0: # Ketten drehen auch im Stand
			gier = -lenkung / deg_to_rad(einschlag) * drehen * (-1.0 if neu < -0.5 else 1.0)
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
		if hit.get_collider() is StaticBody3D and absf(n.y) < 0.6:
			anschieben(hit.get_collider(), -n, maxf(wucht, 0.0))
		if wucht > 2.5:
			aufprall(wucht)
		if absf(n.y) < 0.6 and wucht > 0.0: # abprallen statt kleben
			velocity += Vector3(n.x, 0, n.z) * wucht * 0.18
	if get_slide_collision_count():
		tempo = Vector3(velocity.x, tempo.y, velocity.z)
	fahrt = neu
	return a


## Höhe und Neigung nach vier Punkten unter den Rädern; ohne Boden fällt der Wagen.
func _boden(dt: float) -> void:
	var space := get_world_3d().direct_space_state
	var p: Array[Vector3] = []
	var x := breite * 0.42
	for o: Vector3 in [Vector3(-x, 0, -radstand / 2), Vector3(x, 0, -radstand / 2), Vector3(-x, 0, radstand / 2), Vector3(x, 0, radstand / 2)]:
		var w := to_global(o)
		var r := PhysicsRayQueryParameters3D.create(w + Vector3.UP * 0.9, w + Vector3.DOWN * 0.7, 1, [get_rid()])
		var hit := space.intersect_ray(r)
		if hit and (hit.normal as Vector3).y > 0.6:
			p.append(hit.position)
		else:
			p.append(Vector3(w.x, -INF, w.z))
	var da := p.filter(func(k: Vector3) -> bool: return k.y > -INF)
	if da.size() < 2:
		var tief := global_position + Vector3.UP
		if space.intersect_ray(PhysicsRayQueryParameters3D.create(tief, tief + Vector3.DOWN * 400.0, 1, [get_rid()])).is_empty():
			_fall = 0.0 # hier ist die Welt noch nicht geladen: Höhe halten statt ins Nichts fallen
			return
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
