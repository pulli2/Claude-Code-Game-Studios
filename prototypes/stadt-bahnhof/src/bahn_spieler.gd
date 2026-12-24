class_name BahnSpieler
extends StadtPlayer
## Spielfigur am Bahnhof: geht wie überall in der Stadt, setzt sich auf Bänke und in Züge, läuft im fahrenden Zug umher und
## fährt jeden Zug vom Führerstand aus.

enum Mode { GEHEN, SITZEN, FAHREN }

var ort: StadtBahnhof
var mode := Mode.GEHEN
var zug: BahnZug
var platz := {} ## Sitz, auf dem die Figur sitzt
var draussen := false
var look := Vector2.ZERO
var hud: BahnHud
var test := {} ## Eingaben aus dem Test: gas (-1..1)
var _shape: CollisionShape3D
var _wagen: BahnWagen
var _tick := 0
var _orbit := Vector2(0.5, 0.2)
var _punkt := {}
var _nah := 9.0 ## Abstand zum Drehpunkt der Außenkamera


func _init() -> void:
	super()
	_shape = get_child(0) as CollisionShape3D
	(_shape.shape as CapsuleShape3D).radius = 0.235 # passt durch Gänge und Zugtüren
	platform_floor_layers = 0 # Züge, Aufzüge und Rolltreppen nehmen die Figur selbst mit
	platform_wall_layers = 0
	hud = BahnHud.new(self)


func _ready() -> void:
	add_child(hud)


func _ray() -> Dictionary:
	var a := eye.global_position
	var q := PhysicsRayQueryParameters3D.create(a, a - eye.global_basis.z * REACH, 1 | 2 | 4 | BahnhofBau.GRIFF, [get_rid()])
	return get_world_3d().direct_space_state.intersect_ray(q)


# --- Eingaben ------------------------------------------------------------------------------------------------------
func _unhandled_input(e: InputEvent) -> void:
	if mode == Mode.GEHEN:
		if e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_H:
			hud.say("WASD gehen, Umschalt laufen, E bedienen, setzen, einsteigen, linke Maustaste Gegenstand nehmen", 7)
		super(e)
		return
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		if draussen:
			_orbit += Vector2(-e.relative.x, e.relative.y) * 0.003
			_orbit.y = clampf(_orbit.y, -0.05, 1.3)
		else:
			look.x = clampf(look.x - e.relative.x * 0.0022, -2.7, 2.7)
			look.y = clampf(look.y - e.relative.y * 0.0022, -1.2, 1.2)
	elif e is InputEventMouseButton and e.pressed:
		if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		elif draussen and e.button_index == MOUSE_BUTTON_WHEEL_UP:
			_nah = maxf(5.0, _nah * 0.88)
		elif draussen and e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			_nah = minf(60.0, _nah * 1.14)
	elif e is InputEventKey and e.pressed and not e.echo:
		key(e.physical_keycode)


func key(k: Key) -> void:
	match k:
		KEY_ESCAPE:
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		KEY_E:
			var m := _ray().get("collider") as BahnTeil if not draussen else null
			if m and m.has_meta("zug") and m.collision_layer == BahnhofBau.GRIFF: # Pfeife, Feuertür im Sitzen
				m.toggle()
			else:
				aufstehen()
		KEY_C:
			draussen = not draussen
			look = Vector2.ZERO
			_nah = 14.0 if zug else 4.0
		KEY_H:
			hud.help = not hud.help
	if mode != Mode.FAHREN:
		return
	match k:
		KEY_R:
			if absf(zug.v) > 0.1:
				hud.say("Erst anhalten, dann die Richtung wechseln", 3)
			else:
				zug.richtung = -zug.richtung
				zug.richtungslicht()
				BahnKlang.play(eye, "hebel", -8.0, 10.0)
				hud.say("Fahrtrichtung: " + ("Osten" if zug.richtung > 0 else "Westen"), 2)
		KEY_O:
			if absf(zug.v) > 0.1:
				hud.say("Während der Fahrt bleiben die Türen zu", 3)
			else:
				zug.tueren(not zug.tueren_offen, true)
		KEY_F:
			zug.pfiff()
		KEY_L:
			zug.licht_an = not zug.licht_an
			zug.richtungslicht()
		KEY_T:
			ort.uebergeben(zug)
			mode = Mode.SITZEN
			hud.say("Der Fahrplan übernimmt. Du kannst sitzen bleiben oder aufstehen.", 4)


# --- Blickziele -----------------------------------------------------------------------------------------------------------
## Sitz oder Einstieg im Blick: der Punkt, an dem der Blickstrahl am nächsten vorbeigeht.
func _suche() -> Dictionary:
	var a := eye.global_position
	var d := -eye.global_basis.z
	var wand := _ray()
	var weit: float = a.distance_to(wand.position) + 0.35 if wand else 2.4
	var best := {}
	var guete := 1.0
	var drin := _wagen
	for q: Dictionary in ort.punkte_bei(global_position):
		var p: Vector3 = (q.w as Node3D).to_global(q.p) if q.has("w") else q.p
		if q.has("von") and (q.von > 0) == (drin != null and drin == q.w):
			continue
		if q.has("sitz") and q.has("w") and drin != q.w:
			continue
		var rel := p - a
		if rel.length() > 2.5:
			continue
		var t := rel.dot(d)
		if t < 0.15 or t > weit + (0.4 if q.has("von") else 0.0):
			continue
		var g: float = (rel - d * t).length() / float(q.r)
		if g < guete:
			guete = g
			best = q
	return best


func use() -> Movable:
	var hit := _ray()
	var m := hit.get("collider") as Movable
	var p := _suche()
	if m == null or p and p.has("von") and m.has_meta("zug") and m.collision_layer != BahnhofBau.GRIFF:
		if p:
			waehlen(p)
			return null
	if m is BahnTeil and (m as BahnTeil).locked.is_valid():
		var why: String = (m as BahnTeil).locked.call()
		if why != "":
			hud.say(why, 3)
			return m
	return super()


func waehlen(p: Dictionary) -> void:
	if p.has("sitz"):
		setzen(p)
	elif p.has("sperr") and p.sperr.call() != "":
		hud.say(p.sperr.call(), 3)
	else:
		p.tun.call()


func _look_at() -> void:
	var m := _ray().get("collider") as Movable
	_punkt = _suche()
	var t := ""
	if m:
		t = (m as BahnTeil).hint if m is BahnTeil else "Öffnen / schließen"
	if _punkt and (m == null or _punkt.has("von") and m.has_meta("zug") and m.collision_layer != BahnhofBau.GRIFF):
		t = _punkt.text
	elif t == "" and _ray().get("collider") is RigidBody3D:
		hud.prompt.text = "Linke Maustaste  nehmen"
		return
	hud.prompt.text = "E  " + t if t != "" else ""


# --- Sitzen und Fahren --------------------------------------------------------------------------------------------------------
func setzen(p: Dictionary) -> void:
	platz = p
	look = Vector2.ZERO
	draussen = false
	zug = p.get("zug")
	_fest(false)
	mode = Mode.SITZEN
	if p.get("art", "") == "fahrer":
		mode = Mode.FAHREN
		zug.hand = true
		zug.fuehrer = p.w
		zug.fahrstufe = -0.4 if absf(zug.v) < 0.1 else 0.0
		var nach := 1 if (p.w as Node3D).global_basis.z.rotated(Vector3.UP, p.dreh).x < 0.0 else -1
		if absf(zug.v) < 0.1:
			zug.richtung = nach
			zug.richtungslicht()
		hud.help = true
		hud.say("Du sitzt am Führerstand. O schließt die Türen, W gibt Kraft, S bremst.", 7)
	elif zug:
		hud.say("E: aufstehen   C: Außenkamera", 4)
	else:
		hud.say("E: aufstehen", 2.5)


func aufstehen() -> void:
	var p := platz
	if mode == Mode.FAHREN:
		if absf(zug.v) > 0.3:
			hud.say("Erst anhalten (S oder Leertaste) oder mit T dem Fahrplan übergeben", 4)
			return
		zug.fahrstufe = -1.0
		zug.fuehrer = null
		ort.uebergeben(zug)
	_fest(true)
	mode = Mode.GEHEN
	var b := Basis(Vector3.UP, p.dreh)
	if p.has("w"):
		b = (p.w as Node3D).global_basis * b
	var o := _sitz()
	rotation = Vector3(0, b.get_euler().y + clampf(look.x, -1.4, 1.4), 0)
	eye.rotation = Vector3(clampf(look.y, -0.6, 0.6), 0, 0)
	# freie Stelle vor, neben oder hinter dem Sitz
	var hoch := (p.w as Node3D).global_position.y + _boden(p) if p.has("w") else o.y - 0.45
	var frei := false
	for q: Vector2 in [Vector2(0, -0.62), Vector2(0, -0.8), Vector2(0.62, -0.05), Vector2(-0.62, -0.05), Vector2(1.05, -0.05), Vector2(-1.05, -0.05), Vector2(0.6, -0.55), Vector2(-0.6, -0.55), Vector2(0, 0.75), Vector2(1.45, 0), Vector2(-1.45, 0), Vector2(0.0, 1.0)]:
		var t := o + b * Vector3(q.x, 0, q.y)
		t.y = hoch + 0.05
		if not test_move(Transform3D(Basis.IDENTITY, t), Vector3.UP * 0.02):
			global_position = t
			frei = true
			break
	if not frei:
		global_position = Vector3(o.x, hoch + 0.5, o.z)
	velocity = Vector3.ZERO
	zug = null
	platz = {}
	_wagen = ort.wagen_bei(global_position)


## Fußbodenhöhe im Wagen über Schienenoberkante.
func _boden(p: Dictionary) -> float:
	var w: BahnWagen = p.w
	return float({"elok": 1.28, "diesel": 1.42, "rangier": 1.62, "dampflok": 1.62}.get(w.art, 1.2))


func _sitz() -> Vector3:
	return (platz.w as Node3D).to_global(platz.sitz) if platz.has("w") else platz.sitz


func _fest(on: bool) -> void:
	_shape.disabled = not on
	eye.top_level = not on
	velocity = Vector3.ZERO
	hud.prompt.text = ""
	if on:
		eye.transform = Transform3D(Basis.IDENTITY, Vector3(0, EYE, 0))
		eye.fov = 72.0
		eye.near = 0.03


## Blendet kurz ab und stellt die Figur an eine Stelle des Wagens (oder daneben auf den Boden).
func versetzen(w: Node3D, p: Vector3, raus: bool) -> void:
	hud.blink(func() -> void: stellen(w.to_global(p), raus, w.global_basis))


func stellen(z: Vector3, raus: bool, b := Basis.IDENTITY) -> void:
	if raus:
		var q := PhysicsRayQueryParameters3D.create(z + Vector3.UP * 1.9, z + Vector3.DOWN * 1.5, 1, [get_rid()])
		var h := get_world_3d().direct_space_state.intersect_ray(q)
		if h:
			z = h.position + Vector3.UP * 0.03
	else:
		rotation.y = b.get_euler().y
	global_position = z
	velocity = Vector3.ZERO
	_wagen = ort.wagen_bei(z)


# --- Mitfahren -----------------------------------------------------------------------------------------------------------------
func fahrwagen() -> BahnWagen:
	return _wagen if mode == Mode.GEHEN else null


func mitfahren(d: Transform3D) -> void:
	global_position = d * global_position
	rotation.y += d.basis.get_euler().y
	velocity = d.basis * velocity
	force_update_transform()


func _physics_process(dt: float) -> void:
	_tick += 1
	if mode == Mode.GEHEN:
		super(dt)
		if _tick % 3 == 0 or _wagen:
			_wagen = ort.wagen_bei(global_position)
		if _tick % 6 == 0:
			_look_at()
		return
	if mode == Mode.FAHREN:
		var gas := float(_key(KEY_W) - _key(KEY_S)) if test.is_empty() else float(test.get("gas", 0.0))
		if gas != 0.0:
			zug.fahrstufe = clampf(zug.fahrstufe + gas * dt * 0.55, -1.0, 1.0)
		if _key(KEY_SPACE):
			zug.fahrstufe = -1.0
	global_position = _sitz() + Vector3.DOWN * 0.4


func _process(_dt: float) -> void:
	if mode == Mode.GEHEN:
		return
	var b := Basis(Vector3.UP, platz.dreh)
	if platz.has("w"):
		b = (platz.w as Node3D).global_basis * b
	var auge := _sitz() + Vector3.UP * (0.74 if mode == Mode.SITZEN else 0.80)
	if not draussen:
		eye.near = 0.04
		eye.fov = 74.0
		eye.global_transform = Transform3D(b * Basis(Vector3.UP, look.x) * Basis(Vector3.RIGHT, look.y), auge)
		return
	eye.near = 0.12
	eye.fov = 62.0
	var mitte := (platz.w as Node3D).global_position + Vector3.UP * 2.2 if platz.has("w") else auge
	var dir := Basis(Vector3.UP, b.get_euler().y + _orbit.x) * Basis(Vector3.RIGHT, -_orbit.y) * Vector3(0, 0, 1)
	var goal := mitte + dir * _nah
	var hit := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(mitte + dir * 3.4, goal, 1)) if zug and _nah > 3.6 else {}
	if hit:
		goal = hit.position - dir * 0.25
	eye.global_transform = Transform3D(Basis.IDENTITY, goal).looking_at(mitte, Vector3.UP)


## Wie bei der Grundfigur, aber mit höherer Stufe: Trittstufen der Wagen liegen bis 25 cm auseinander. Die Figur wird
## dabei ein Stück auf die Stufe gesetzt, sonst rutscht die runde Kapsel an der Kante wieder ab.
func _step_up(dt: float) -> void:
	var h := Vector3(velocity.x, 0, velocity.z) * dt
	if not is_on_floor() or h.length() < 0.001 or not test_move(global_transform, h):
		return
	const HIGH := 0.31
	if test_move(global_transform, Vector3.UP * HIGH):
		return
	var up := global_transform.translated(Vector3.UP * HIGH)
	var dir := h.normalized()
	for f: float in [0.24, 0.16, 0.08]:
		if test_move(up, dir * f):
			continue
		var hit := KinematicCollision3D.new()
		if test_move(up.translated(dir * f), Vector3.DOWN * HIGH, hit) and hit.get_normal().y > 0.7:
			var hoch := HIGH + hit.get_travel().y + 0.004
			if hoch > 0.02:
				global_position += Vector3.UP * hoch + dir * minf(f, 0.10)
			return
