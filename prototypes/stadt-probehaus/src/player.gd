class_name StadtPlayer
extends CharacterBody3D
## Spielfigur (1,8 m), von hinten gesehen als Remy oder in der Ich-Sicht (V): WASD, Maus, Umschalt = rennen (gehalten: Sprint),
## Leertaste = springen, E = bedienen oder aufsitzen, linke Maustaste = Gegenstand halten/werfen, rechte = über die Schulter schauen,
## Mausrad = Abstand der Kamera.
## rotation.y und eye.rotation.x sind die Blickrichtung der Kamera. Der Körper dreht sich unabhängig davon (figur.blick_yaw).
## Ohne Remys Modell und in Werkzeugen (godot -s …) bleibt es bei der Ich-Sicht wie früher.
## Klettern: gegen Leiter, Netz oder Sprossenwand laufen (W hinauf, S hinab, A/D seitlich, Leertaste loslassen).
## Rutschen: oben auf die Rutsche treten. Schaukel und Karussell: mit W Schwung geben, E steigt ab.

const SPEED := 2.6
const RUN := 4.6
const GEHEN := 2.0 ## Tempo zu Fuß, wenn Remy zu sehen ist
const SEITLICH := 1.4 ## rückwärts und seitwärts mit Blick nach vorn
const SPRINT := 6.4 ## nach SPRINT_AB Sekunden mit Umschalt
const SPRINT_AB := 1.4
const REACH := 2.2
const STEP := 0.22

var eye: Camera3D
var held: RigidBody3D
## Laufrichtung von außen (Test, Film); leer = Tastatur.
var auto_dir := Vector3.INF
## Rutschen als Punktzüge in Weltkoordinaten (oben zuerst).
var slides: Array[PackedVector3Array] = []
## Gerät, auf dem die Figur sitzt.
var ride: Spielgeraet
var climbing := false
var rutsch_yaw := 0.0 ## Richtung der Rutsche an der jetzigen Stelle
var wand_yaw := 0.0 ## Blick zur Kletterwand
## Augenhöhe über den Füßen. Sitzen, Rutschen und Ducken ändern sie, die Kamera folgt.
var augenhoehe := EYE
var ich := true ## Ich-Sicht
var figur: RemyFigur ## null ohne Modell
var kamera: KameraHinten
var strahl_maske := 1 | 2 | 4 ## Ebenen, die der Blick trifft
var wunsch := Vector3.ZERO ## gewünschte Laufrichtung (Welt)
var held_mitte := Vector3.ZERO ## Mitte des getragenen Gegenstands in dessen Raum
var held_breite := 0.1 ## halbe Breite für die Hände (m)
var _rennt := 0.0
var _genommen := 0.0 ## Zeit seit dem Aufheben (s)
enum Suche {ALLES, TEIL, DING} ## E bedient Teile, die linke Maustaste nimmt Dinge
var _sucht := Suche.ALLES
var _schuld := 0.0 ## Weg, den eine Stufe vorweggenommen hat (m); die nächsten Schritte fallen dafür kürzer aus

const CLIMB_LAYER := 16
const EYE := 1.68
var _slide: PackedVector3Array
var _slid := 0.0 ## zurückgelegter Weg auf der Rutsche
var _pace := 0.0
var _rest := 0.0 ## Sperre nach dem Loslassen oder Rutschen
var _from: Vector3


func _init() -> void:
	var s := CollisionShape3D.new()
	var c := CapsuleShape3D.new()
	c.radius = 0.27
	c.height = 1.8
	s.shape = c
	s.position.y = 0.9
	add_child(s)
	eye = Camera3D.new()
	eye.position.y = 1.68
	eye.fov = 72.0
	eye.near = 0.03
	add_child(eye)
	collision_mask = 1 | 2 | 4
	floor_snap_length = 0.3
	floor_max_angle = deg_to_rad(46)
	if RemyFigur.vorhanden():
		figur = RemyFigur.new(self)
		add_child(figur)
		kamera = KameraHinten.new(self)
		add_child(kamera)
		ich_sicht(Engine.get_main_loop().get_script() != null)


# --- Sicht --------------------------------------------------------------------------------------------
## Ich-Sicht (true) oder von hinten (false).
func ich_sicht(an: bool) -> void:
	if figur == null:
		return
	ich = an
	figur.nur_schatten(an)
	kamera.blaetter(not an)
	if an:
		figur.dichte(1.0)
		eye.fov = 72.0
		if not eye.top_level:
			eye.position = Vector3(0, augenhoehe, 0)
	elif is_inside_tree() and not eye.top_level:
		kamera.springen()


## Blendet Remy ganz aus oder ein, etwa in geschlossenen Fahrzeugen.
func sichtbar(an: bool) -> void:
	if figur:
		figur.visible = an


func sieht_figur() -> bool:
	return figur != null and not ich


## Über die Schulter schauen: rechte Maustaste.
func zielt() -> bool:
	return sieht_figur() and auto_dir == Vector3.INF and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT)


## Körper bleibt in Blickrichtung und geht seitwärts und rückwärts, statt sich zu drehen.
func schaut_vor() -> bool:
	return ich or held != null or zielt()


## Woher und wohin die Figur schaut. Von hinten beginnt der Strahl neben Remys Kopf, nicht an der Kamera,
## damit nichts zwischen Kamera und Figur getroffen wird und die Reichweite an der Figur zählt.
func blick() -> Dictionary:
	var a := eye.global_position
	var d := -eye.global_basis.z
	if sieht_figur() and not eye.top_level:
		a += d * maxf(0.0, (global_position + Vector3.UP * augenhoehe - a).dot(d))
	return {"von": a, "richtung": d}


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		rotation.y -= e.relative.x * 0.0022
		eye.rotation.x = clampf(eye.rotation.x - e.relative.y * 0.0022, -1.45 if ich else -1.2, 1.45 if ich else 0.8)
	elif e is InputEventMouseButton and e.pressed:
		if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		elif e.button_index == MOUSE_BUTTON_LEFT:
			grab()
		elif kamera and e.button_index == MOUSE_BUTTON_WHEEL_UP:
			kamera.wunsch = maxf(KameraHinten.NAH, kamera.wunsch - 0.35)
		elif kamera and e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			kamera.wunsch = minf(KameraHinten.WEIT, kamera.wunsch + 0.35)
	elif e is InputEventKey and e.pressed and not e.echo:
		if e.physical_keycode == KEY_E:
			use()
		elif e.physical_keycode == KEY_V:
			ich_sicht(not ich)
		elif e.physical_keycode == KEY_ESCAPE:
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func _ray() -> Dictionary:
	var b := blick()
	var hit := _strahl(b.von, b.richtung * REACH)
	if ich or figur == null or _brauchbar(hit):
		return hit
	var nah := _daneben(b.von, b.richtung)
	if nah.is_empty():
		nah = _griffnah()
	return nah if nah else hit


## Von hinten steht die Kamera weiter weg, kleine Dinge wie Lichtschalter sind schwerer zu treffen:
## Es gilt auch, was knapp neben der Blickmitte liegt, das Nächste zur Mitte gewinnt.
func _daneben(von: Vector3, d: Vector3) -> Dictionary:
	var quer := d.cross(Vector3.UP).normalized()
	var hoch := quer.cross(d)
	for r: float in [0.03, 0.065, 0.1]:
		for i in 8:
			var w := TAU * i / 8.0
			var hit := _strahl(von, (d + (quer * cos(w) + hoch * sin(w)) * r).normalized() * REACH)
			if _brauchbar(hit):
				return hit
	return {}


func _strahl(von: Vector3, d: Vector3) -> Dictionary:
	return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(von, von + d, strahl_maske, [get_rid()]))


## Lässt sich das Getroffene bedienen oder nehmen?
func _brauchbar(hit: Dictionary) -> bool:
	return hit.get("collider") is Movable and _sucht != Suche.DING or hit.get("collider") is RigidBody3D and _sucht != Suche.TEIL


## Von hinten zählt auch, was Remy direkt vor sich hat: Strahlenfächer von der Brust in Körperrichtung, das Nächste gewinnt.
func _griffnah() -> Dictionary:
	var best := {}
	var guete := INF
	var vor := Basis(Vector3.UP, figur.blick_yaw)
	var brust := global_position + Vector3.UP * (augenhoehe - 0.4)
	for hoch: float in [0.0, -0.35, 0.3, -0.75, -1.3, -2.0]: # bis zu Dingen auf dem Boden
		for grad: float in [0.0, 18.0, -18.0, 38.0, -38.0]:
			var hit := _strahl(brust, vor * Basis(Vector3.UP, deg_to_rad(grad)) * Vector3(0, hoch, -1).normalized() * (1.25 if hoch > -0.5 else 1.6))
			if _brauchbar(hit):
				var g := brust.distance_to(hit.position) + absf(grad) * 0.012 + absf(hoch) * 0.2
				if g < guete:
					guete = g
					best = hit
	return best


## Bedient Tür, Fenster oder Schublade im Blick. Gibt das Teil zurück (oder null).
func use() -> Movable:
	if ride:
		leave()
		return null
	_sucht = Suche.TEIL
	var hit := _ray()
	_sucht = Suche.ALLES
	var m := hit.get("collider") as Movable
	if m and sieht_figur():
		figur.greife(hit.position)
	if m is Spielgeraet and (m as Spielgeraet).rideable():
		mount(m)
	elif m:
		m.toggle()
	return m


func grab() -> RigidBody3D:
	if held:
		held.gravity_scale = 1.0
		held.apply_central_impulse(-eye.global_basis.z * held.mass * 3.5)
		held = null
		if sieht_figur():
			figur.wirf()
		return null
	_sucht = Suche.DING
	var hit := _ray()
	_sucht = Suche.ALLES
	held = hit.get("collider") as RigidBody3D
	if held:
		_genommen = 0.0
		if sieht_figur():
			figur.greife(hit.position)
		held.sleeping = false
		held.gravity_scale = 0.0
		_vermesse(held)
	return held


## Mitte und halbe Breite des Gegenstands, damit die Hände außen anfassen.
func _vermesse(b: RigidBody3D) -> void:
	var box := AABB()
	var leer := true
	for m: VisualInstance3D in b.find_children("*", "VisualInstance3D", true, false):
		var a := b.global_transform.affine_inverse() * m.global_transform * m.get_aabb()
		box = a if leer else box.merge(a)
		leer = false
	held_mitte = Vector3.ZERO if leer else box.get_center()
	held_breite = 0.1 if leer else clampf(minf(box.size.x, box.size.z) / 2.0, 0.03, 0.4)


## Setzt die Figur auf den nächsten freien Platz eines Spielgeräts.
func mount(g: Spielgeraet) -> void:
	_from = global_position
	ride = g
	g.board(global_position)
	velocity = Vector3.ZERO
	var look := g.facing()
	rotation.y = atan2(-look.x, -look.z)


func leave() -> void:
	if ride.has_method("ausstieg"): # Sessellift: Absteigen nur an der Station, dann neben dem Sessel
		var p: Vector3 = ride.call("ausstieg")
		if p == Vector3.INF:
			return
		_from = p
		ride.call("verlassen")
	ride.rider = -1
	ride = null
	global_position = _from + Vector3.UP * 0.02
	velocity = Vector3.ZERO
	augenhoehe = EYE


func _key(k: Key) -> int:
	return int(Input.is_physical_key_pressed(k))


## Eingabe nach vorn (1), zurück (-1); im Test aus auto_dir.
func _ahead() -> float:
	if auto_dir != Vector3.INF:
		return 1.0 if auto_dir.length() > 0.1 and auto_dir.dot(_vorn()) > 0.5 else 0.0
	if ich or climbing or ride:
		return _key(KEY_W) - _key(KEY_S)
	return 1.0 if wunsch.length() > 0.1 else 0.0


## Wohin die Figur sich wendet: in der Ich-Sicht der Blick, von hinten die Laufrichtung und beim Klettern die Wand,
## damit sich die Kamera dabei frei drehen lässt.
func _vorn() -> Vector3:
	if ich or figur == null:
		return -global_basis.z
	if climbing:
		return -Basis(Vector3.UP, wand_yaw).z
	return wunsch.normalized() if wunsch.length() > 0.1 else -Basis(Vector3.UP, figur.blick_yaw).z


func _ride(dt: float) -> void:
	rotation.y += ride.turned
	ride.push(_ahead(), dt)
	augenhoehe = Spielgeraet.SIT
	global_position = ride.seat()
	if ride.has_method("fertig") and ride.call("fertig"):
		leave()


# --- Klettern ---------------------------------------------------------------------------------------
func _wall(height: float, reach := 0.85) -> Dictionary:
	var a := global_position + Vector3.UP * height
	return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, a + _vorn() * reach, CLIMB_LAYER))


## Gibt es vor der Figur, zwischen Fuß und Kopf, eine Fläche zum Daraufsteigen?
func _ledge(ahead: Vector3, weit := 0.75, ebenen := 1) -> bool:
	var a := global_position + ahead * weit
	var q := PhysicsRayQueryParameters3D.create(a + Vector3.UP * 1.7, a + Vector3.UP * 0.05, ebenen, [get_rid()])
	q.hit_from_inside = true
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	return not hit.is_empty() and hit.normal.y > 0.7


## Geht es oberhalb weiter: Wand in Griffhöhe, ein Absatz oder die Oberseite von Netz und Kuppel?
func _oben_halt(ahead: Vector3) -> bool:
	if _wall(1.5, 1.4):
		return true
	for weit: float in [0.75, 1.0, 1.3]:
		if _ledge(ahead, weit, 1 | CLIMB_LAYER):
			return true
	return false


func _climb() -> bool:
	var go := _ahead()
	var chest := _wall(1.0, 1.4 if climbing else 0.85) # Netze und Kuppeln weichen nach oben zurück
	var foot := _wall(0.15)
	var hit := chest if chest and (chest.normal.y <= 0.72 or not foot) else foot
	if not hit or hit.normal.y > 0.72 or _rest > 0.0 or (not climbing and go <= 0.0) or (climbing and go < 0.0 and is_on_floor()):
		climbing = false
		return false
	climbing = true
	var n: Vector3 = hit.normal
	wand_yaw = atan2(n.x, n.z)
	var flat := Vector3(n.x, 0, n.z).normalized()
	if auto_dir == Vector3.INF and Input.is_physical_key_pressed(KEY_SPACE):
		velocity = flat * 2.4 + Vector3.UP * 1.5
		climbing = false
		_rest = 0.5
		return false
	if go > 0.0 and absf(n.y) < 0.35 and chest and not _oben_halt(-flat):
		go = 0.0 # oben ist nichts mehr zum Festhalten
	var up := (Vector3.UP - n * n.y).normalized()
	if chest or n.y > 0.12: # Wand oder schräges Netz
		velocity = up * 1.35 * go
		if auto_dir == Vector3.INF:
			velocity += _vorn().cross(Vector3.UP) * (_key(KEY_D) - _key(KEY_A)) * 0.9
		var gap := (Vector3(hit.position.x, 0, hit.position.z) - Vector3(global_position.x, 0, global_position.z)).length()
		velocity -= flat * clampf((gap - 0.42) * 6.0, -1.0, 1.0)
	elif test_move(global_transform.translated(Vector3.UP * 0.1), -flat * 0.3): # Kante noch vor der Brust oder gar kein Absatz
		velocity = up * (go if go < 0.0 or _ledge(-flat) else 0.0) * 1.35
	else:
		velocity = Vector3.UP * 1.3 * go - flat * 1.1 * maxf(go, 0.0)
	move_and_slide()
	return true


# --- Rutschen ---------------------------------------------------------------------------------------
## Wer oben auf eine Rutsche zugeht, setzt sich und rutscht.
func _find_slide() -> void:
	if _rest > 0.0 or _ahead() <= 0.0:
		return
	for s in slides:
		var way := ((s[1] - s[0]) * Vector3(1, 0, 1)).normalized()
		var d := global_position - s[0]
		var along := d.dot(way)
		if absf(d.y) < 0.4 and along > -0.6 and along < 0.4 and absf(d.dot(way.cross(Vector3.UP))) < 0.28 and way.dot(_vorn()) > 0.6:
			_slide = s
			rutsch_yaw = atan2(-way.x, -way.z)
			_slid = along
			_pace = 1.0
			return


func _glide(dt: float) -> void:
	if _slid < 0.0: # Anlauf: hinsetzen und an die Kante rutschen
		var way := ((_slide[1] - _slide[0]) * Vector3(1, 0, 1)).normalized()
		_slid += _pace * dt
		global_position = global_position.lerp(_slide[0] + way * _slid, minf(1.0, dt * 12.0))
		augenhoehe = lerpf(augenhoehe, 0.62, minf(1.0, dt * 7.0))
		return
	var rest := _slid
	for i in _slide.size() - 1:
		var seg := _slide[i + 1] - _slide[i]
		var l := seg.length()
		if rest <= l:
			var dir := seg / l
			_pace = clampf(_pace + (-dir.y * 9.81 * 0.62 - 0.9 - _pace * 0.12) * dt, 0.5, 6.0)
			_slid += _pace * dt
			global_position = _slide[i] + dir * rest
			augenhoehe = lerpf(augenhoehe, 0.62, minf(1.0, dt * 7.0))
			var to := atan2(-dir.x, -dir.z)
			if Vector2(dir.x, dir.z).length() > 0.05:
				rutsch_yaw = to
				rotation.y = lerp_angle(rotation.y, to, minf(1.0, dt * 5.0))
			return
		rest -= l
	var last := (_slide[-1] - _slide[-2]).normalized()
	global_position = _slide[-1] + Vector3(last.x, 0, last.z) * 0.35 + Vector3.UP * 0.05
	velocity = Vector3(last.x, 0, last.z) * _pace * 0.6
	_slide = PackedVector3Array()
	_rest = 0.6


func sliding() -> bool:
	return not _slide.is_empty()


func _physics_process(dt: float) -> void:
	_rest = maxf(0.0, _rest - dt)
	if ride:
		_ride(dt)
		return
	if sliding():
		_glide(dt)
		return
	if augenhoehe != EYE:
		augenhoehe = move_toward(augenhoehe, EYE, dt * 2.5)
	if _climb():
		return
	_find_slide()
	var d := auto_dir
	var run := false
	var tempo := SPEED
	if d == Vector3.INF:
		d = Vector3(int(Input.is_physical_key_pressed(KEY_D)) - int(Input.is_physical_key_pressed(KEY_A)), 0,
			int(Input.is_physical_key_pressed(KEY_S)) - int(Input.is_physical_key_pressed(KEY_W)))
		d = global_basis * d.normalized()
		run = Input.is_physical_key_pressed(KEY_SHIFT)
		if is_on_floor() and Input.is_physical_key_pressed(KEY_SPACE):
			velocity.y = 4.2
		if sieht_figur():
			tempo = _tempo(d, run, dt)
			run = false
	wunsch = d
	var v := d * (RUN if run else tempo)
	var flach := Vector3(move_toward(velocity.x, v.x, dt * 18.0), 0, move_toward(velocity.z, v.z, dt * 18.0))
	if not ich:
		var zug := dt * (5.0 if not is_on_floor() else 18.0 if v.length() < 0.1 else 11.0)
		flach = Vector3(velocity.x, 0, velocity.z).move_toward(v, zug)
	velocity.x = flach.x
	velocity.z = flach.z
	velocity.y -= 9.81 * dt
	_step_up(dt)
	var kurz := 1.0
	if _schuld > 0.0 and flach.length() > 0.1:
		var teil := minf(_schuld, flach.length() * dt * 0.75)
		_schuld -= teil
		kurz = 1.0 - teil / (flach.length() * dt)
	velocity *= Vector3(kurz, 1.0, kurz)
	move_and_slide()
	velocity /= Vector3(kurz, 1.0, kurz)
	for i in get_slide_collision_count():
		var b := get_slide_collision(i).get_collider() as RigidBody3D
		if b:
			_schiebe(b, -get_slide_collision(i).get_normal() * Vector3(1, 0, 1), v)
	if held:
		var goal := eye.global_position - eye.global_basis.z * 0.9
		if sieht_figur():
			goal = global_position + Basis(Vector3.UP, figur.blick_yaw) * Vector3(0, 1.12, -0.42 - held_breite) - held.global_basis * held_mitte
		_genommen += dt
		var fest := 1.0 if ich else smoothstep(0.2, 0.75, _genommen) # erst greift die Hand zu, dann kommt der Gegenstand mit
		held.linear_velocity = (goal - held.global_position) * 12.0 * fest
		held.angular_velocity *= 0.8


## Schiebt leichte Dinge wie Stühle vor sich her, höchstens so schnell, wie die Figur geht; Schweres bleibt stehen.
func _schiebe(b: RigidBody3D, n: Vector3, v: Vector3) -> void:
	var fehlt := v.dot(n) - b.linear_velocity.dot(n)
	if fehlt > 0.0:
		b.apply_central_impulse(n * minf(fehlt * b.mass, 0.8))


## Tempo von hinten gesehen: gehen, rennen, nach kurzem Anlauf sprinten; beim Umdrehen und seitwärts langsamer.
func _tempo(d: Vector3, run: bool, dt: float) -> float:
	_rennt = _rennt + dt if run and d.length() > 0.1 else 0.0
	if schaut_vor():
		return SEITLICH if not run or d.dot(-global_basis.z) < 0.5 else SPEED
	var v := GEHEN
	if run:
		v = lerpf(RUN, SPRINT, smoothstep(SPRINT_AB, SPRINT_AB + 0.8, _rennt))
	return v * lerpf(0.3, 1.0, smoothstep(0.1, 0.8, figur.ausrichtung))


## Hebt die Figur über niedrige Kanten (Schwellen, Stufen bis STEP) und setzt sie ein Stück auf die Stufe,
## sonst rutscht die runde Kapsel bei langsamem Gang an der Kante wieder ab. Auf Möbel, Kübel und Türblätter wird nur gehoben,
## nie vorgesetzt: Der Versatz drückte die Figur sonst in den beweglichen Körper, und der flöge davon.
func _step_up(dt: float) -> void:
	var h := Vector3(velocity.x, 0, velocity.z) * dt
	if not is_on_floor() or h.length() < 0.001 or not test_move(global_transform, h):
		return
	if test_move(global_transform, Vector3.UP * STEP):
		return
	var up := global_transform.translated(Vector3.UP * STEP)
	var dir := h.normalized()
	for f: float in [0.24, 0.16, 0.08]:
		if test_move(up, dir * f):
			continue
		var hit := KinematicCollision3D.new()
		if test_move(up.translated(dir * f), Vector3.DOWN * STEP, hit) and hit.get_normal().y > 0.7:
			var hoch := STEP + hit.get_travel().y + 0.004
			if not hit.get_collider() is StaticBody3D or hit.get_collider() is AnimatableBody3D:
				if f < 0.1:
					global_position.y += hoch
				continue
			if hoch > 0.02:
				global_position += Vector3.UP * hoch + dir * minf(f, 0.1)
				_schuld = minf(f, 0.1)
			return
