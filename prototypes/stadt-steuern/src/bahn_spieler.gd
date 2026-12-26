class_name BahnSpieler
extends FlugSpieler
## Spielfigur für die ganze Stadt: kann alles, was am Flughafen geht, setzt sich dazu auf Bänke und in Züge, läuft im
## fahrenden Zug umher und fährt jeden Zug selbst. Ohne `ort` verhält sie sich wie FlugSpieler.

var ort: StadtBahnhof
var zug: BahnZug:
	get: return fzg as BahnZug
var _wagen: BahnWagen
var _punkt := {}


func _init() -> void:
	super()
	platform_floor_layers = 0 # Züge, Aufzüge und Rolltreppen nehmen die Figur selbst mit
	platform_wall_layers = 0


## Pfeife, Feuertür und Hebel im Führerstand lassen sich im Sitzen bedienen.
func _griff(m: Movable) -> bool:
	return m is BahnTeil and m.has_meta("zug") and m.collision_layer == BahnhofBau.GRIFF or super(m)


## Im fahrenden Zug stehend: T bringt an den Führerstand.
func _unhandled_input(e: InputEvent) -> void:
	if mode == Mode.GEHEN and _wagen and e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_T:
		ans_steuer(_wagen.get_parent() as BahnZug)
		return
	super(e)


func ans_steuer(z: BahnZug) -> void:
	var i := z.steuerplatz()
	if i < 0:
		hud.say("Dieser Zug hat keinen Führerstand", 3)
		return
	hud.blink(func() -> void:
		if mode == Mode.GEHEN:
			setzen(z.plaetze[i]))


# --- Blickziele -----------------------------------------------------------------------------------------------------------
## Sitz oder Einstieg im Blick: der Punkt, an dem der Blickstrahl am nächsten vorbeigeht.
func _suche() -> Dictionary:
	if ort == null:
		return {}
	var b := blick()
	var a: Vector3 = b.von
	var d: Vector3 = b.richtung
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
	if wagen or not _punkt and not m is BahnTeil:
		super()
		return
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
	if p.has("zug"):
		einsteigen(p.zug, p.nr)
		if mode == Mode.SITZEN:
			hud.say("Du fährst mit.   T: selbst fahren   C: Außenkamera   E: aufstehen", 5)
		return
	platz = p
	platz.pos = (p.sitz as Vector3) + Vector3.UP * 0.74
	_hinsetzen()
	hud.say("E: aufstehen", 2.5)


func aufstehen() -> void:
	if fzg and zug == null:
		super()
		return
	var p := platz
	var z := zug
	if z:
		var why := z.darf_aussteigen()
		if why != "":
			hud.say(why, 4)
			return
		if z.hand:
			z.fahrstufe = -1.0
			z.fuehrer = null
			ort.uebergeben(z)
		z.ausgestiegen(self, platz_nr)
	var b := Basis(Vector3.UP, p.dreh)
	if p.has("w"):
		b = (p.w as Node3D).global_basis * b
	var o: Vector3 = (p.w as Node3D).to_global(p.sitz) if p.has("w") else p.sitz
	var schau := look
	_verlassen()
	rotation = Vector3(0, b.get_euler().y + clampf(schau.x, -1.4, 1.4), 0)
	eye.rotation = Vector3(clampf(schau.y, -0.6, 0.6), 0, 0)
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
	_wagen = ort.wagen_bei(global_position)
	_figur_frei()


## Fußbodenhöhe im Wagen über Schienenoberkante.
func _boden(p: Dictionary) -> float:
	var w: BahnWagen = p.w
	return float({"elok": 1.28, "diesel": 1.42, "rangier": 1.62, "dampflok": 1.62}.get(w.art, 1.2))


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
	if figur:
		figur.blick_yaw += d.basis.get_euler().y
	velocity = d.basis * velocity
	force_update_transform()


func _physics_process(dt: float) -> void:
	super(dt)
	if ort and mode == Mode.GEHEN and (_tick % 3 == 0 or _wagen):
		_wagen = ort.wagen_bei(global_position)


## Wie bei der Grundfigur, aber mit höherer Stufe: Trittstufen der Wagen liegen bis 25 cm auseinander. Die Figur wird
## dabei ein Stück auf die Stufe gesetzt, sonst rutscht die runde Kapsel an der Kante wieder ab.
func _step_up(dt: float) -> void:
	if ort == null:
		super(dt)
		return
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
