class_name FahrSpieler
extends StadtPlayer
## Spielfigur, die in jedes Fahrzeug steigen kann: mitfahren oder selbst steuern, mit T jederzeit umschaltbar.
## Ein Fahrzeug ist ein Node3D in der Gruppe "fahrzeuge". Was es können muss, steht in docs/steuern.md und wird mit
## FahrSpieler.pruefe(f) geprüft. Flugzeug, BahnZug und Fahrzeug erfüllen es schon.

signal hineingesetzt(f: Node3D, sitz: Dictionary) ## auch beim Platzwechsel; hier kann später die sichtbare Figur Platz nehmen
signal herausgekommen(f: Node3D)

enum Mode { GEHEN, SITZEN, FLIEGEN, FAHREN }

const GRUPPE := "fahrzeuge"
const PLATZTASTEN := 12 ## bis zu so vielen Plätzen wechselt 1 bis 9 den Sitz, darüber (Flugzeug) nicht
const NAH := 5.0 ## kleinster Abstand der Außenkamera

var mode := Mode.GEHEN
var fzg: Node3D ## Fahrzeug, in dem die Figur sitzt; null auf einer Bank
var platz := {} ## Sitzplatz: pos (Augpunkt), dreh, art, freiwillig knoten, blick, fest, neigung, ausstieg
var platz_nr := -1
var outside := false
var look := Vector2.ZERO
var hud: FahrHud
var karte: FahrKarte
var navi: FahrNavi ## Straßennetz und Ziel; null, wo keine Autos fahren
var test := {} ## Eingaben aus dem Test: stick, pedal, gas, bremse, lenken (+ = links), turm, feuer
var blickziel := Vector3.FORWARD ## Blickrichtung der Kamera in der Welt, etwa für Geschütztürme
var _shape: CollisionShape3D
var _innen: OmniLight3D
var _tick := 0
var _fest_in := 0 ## Schritte nach dem Aussteigen, bis die Figur wieder anstößt
var _orbit := Vector2(0.5, 0.22)
var _abstand := 12.0
var _seit_maus := INF ## Zeit seit dem letzten Umsehen mit der Maus; INF = nicht umgesehen
var _folgt := NAN ## Richtung, der die Außenkamera weich nachkommt
var _maus := Vector2.ZERO
var _eigene: Array[RID] = []


func _init() -> void:
	super()
	_shape = get_child(0) as CollisionShape3D
	strahl_maske = 1 | 2 | 4 | 32 # auch Knöpfe und Hebel, die sonst niemandem im Weg sind
	hud = FahrHud.new(self)
	karte = FahrKarte.new(self)
	_innen = OmniLight3D.new() # gestreutes Licht im Fahrzeug, sonst bleiben Armaturen und Bänke schwarz
	_innen.position = Vector3(0, 0.12, 0.1)
	_innen.omni_range = 2.6
	_innen.omni_attenuation = 0.7
	_innen.light_energy = 1.3
	_innen.light_specular = 0.15
	_innen.light_color = Color(0.93, 0.97, 1.0)
	_innen.visible = false
	eye.add_child(_innen)


func _ready() -> void:
	add_child(hud)
	add_child(karte)


## Straßennetz der Szene, beim ersten Gebrauch aufgebaut.
func netz() -> FahrNavi:
	if navi == null or not is_instance_valid(navi.verkehr):
		navi = null
		for v: StadtStrassenVerkehr in get_tree().get_nodes_in_group("strassenverkehr"):
			if v.wege.size() > 0 and (navi == null or v.wege.size() > navi.verkehr.wege.size()):
				navi = FahrNavi.new(v)
	return navi


## Setzt ein Ziel: Selbstfahrer sehen den Weg auf der Karte, ein Auto auf Mitfahrt bringt die Figur hin.
func fahre_nach(wo: Vector3, name_ := "Markierung") -> bool:
	var n := netz()
	if n == null or n.waehle(wo, name_) == INF:
		hud.say("Dorthin führt keine Straße", 4)
		return false
	if not _route_neu():
		hud.say("Von hier aus gibt es keinen Weg dorthin", 4)
		n.loesche()
		return false
	hud.say("Ziel: %s, %s" % [name_, FahrKarte.weit(n.stand(global_position).x)], 5)
	return true


func _route_neu() -> bool:
	var b := fzg.global_basis if fzg else global_basis
	return navi.berechne(global_position, Vector3(-b.z.x, 0, -b.z.z).normalized(), steuert() or fzg == null)


## Zweimal in der Sekunde: ist die Figur von der Route abgekommen oder angekommen?
func _navigieren() -> void:
	if navi == null or not navi.ziel.is_finite():
		return
	var q := navi.stand(global_position)
	if q.y > 45.0:
		_route_neu()
	elif q.x < 25.0 and (steuert() or fzg == null):
		hud.say("%s: du bist da" % navi.zielname, 6)
		navi.loesche()


## Fehlende Teile der Schnittstelle; leer = in Ordnung.
static func pruefe(f: Node) -> PackedStringArray:
	var out := PackedStringArray()
	if not f.is_in_group(GRUPPE):
		out.append("Gruppe " + GRUPPE)
	for k: String in ["titel", "laenge", "hoehe", "plaetze"]:
		if not k in f:
			out.append("Feld " + k)
	for k: String in ["selbst_steuern", "eingabe", "darf_aussteigen", "hilfe", "werte", "taste"]:
		if not f.has_method(k):
			out.append("Funktion " + k)
	if "plaetze" in f and not (f.get("plaetze") as Array).any(func(q: Dictionary) -> bool: return q.art == "fahrer"):
		out.append("Platz mit art fahrer")
	return out


func steuert() -> bool:
	return mode == Mode.FLIEGEN or mode == Mode.FAHREN


# --- Ein- und Aussteigen -----------------------------------------------------------------------------------------
## Setzt die Figur auf Platz i. Am Steuer übernimmt sie sofort, sonst fährt sie mit.
func einsteigen(f: Node3D, i: int) -> void:
	fzg = f
	platz_nr = i
	platz = f.plaetze[i]
	_hinsetzen()
	outside = not ich # wie in GTA: von hinten, in jedem Fahrzeug und auf jedem Platz; C schaltet nach innen
	_orbit = _hinter()
	_abstand = _weite()
	_eigene.clear()
	for n: Node in f.find_children("*", "CollisionObject3D", true, false) + [f]:
		if n is CollisionObject3D:
			_eigene.append((n as CollisionObject3D).get_rid())
	if f.has_method("eingestiegen"):
		f.eingestiegen(self, i)
	hineingesetzt.emit(f, platz)
	if platz.art == "fahrer":
		umschalten()
	else:
		hud.say("Du fährst mit.   T: selbst steuern   C: Innensicht   E: aussteigen", 6)


func _hinsetzen() -> void:
	_fest_in = 0
	mode = Mode.SITZEN
	look = Vector2.ZERO
	outside = false
	_solid(false)


## T: selbst steuern oder mitfahren. Geht auch in voller Fahrt und von jedem Platz aus.
func umschalten() -> void:
	if fzg == null:
		return
	if steuert():
		var why: String = fzg.selbst_steuern(false)
		if why != "":
			hud.say(why, 5)
			return
		mode = Mode.SITZEN
		hud.help = false
		hud.say("Du fährst jetzt mit.   T: wieder selbst steuern", 5)
		return
	var why: String = fzg.selbst_steuern(true)
	if why != "":
		hud.say(why, 5)
		return
	if platz.art != "fahrer":
		var i := _steuerplatz()
		hud.blink(func() -> void: _platz(i))
	mode = _modus()
	hud.help = true
	hud.say(fzg.begruessung() if fzg.has_method("begruessung") else "Du steuerst selbst.   T: mitfahren", 7)


## Welcher Platz steuert? Ein Zug hat an jedem Ende einen, darum darf das Fahrzeug selbst wählen.
func _steuerplatz() -> int:
	if fzg.has_method("steuerplatz"):
		return fzg.steuerplatz()
	for i in fzg.plaetze.size():
		if fzg.plaetze[i].art == "fahrer":
			return i
	return 0


func _platz(i: int) -> void:
	if fzg == null:
		return
	platz_nr = i
	platz = fzg.plaetze[i]
	look = Vector2.ZERO
	hineingesetzt.emit(fzg, platz)


## 1 bis 9: anderer Platz im selben Fahrzeug.
func platz_wechseln(i: int) -> void:
	if fzg == null or i == platz_nr or i >= fzg.plaetze.size() or fzg.plaetze.size() > PLATZTASTEN:
		return
	if steuert():
		var why: String = fzg.selbst_steuern(false)
		if why != "":
			hud.say(why, 4)
			return
		mode = Mode.SITZEN
	_platz(i)
	if platz.art == "fahrer":
		umschalten()
	else:
		hud.say(String(platz.get("name", "Mitfahrer")), 3)


func _modus() -> Mode:
	return Mode.FAHREN


## E: aussteigen. false, wenn es gerade nicht geht.
func aussteigen() -> bool:
	var why: String = fzg.darf_aussteigen()
	if why != "":
		hud.say(why, 3)
		return false
	var f := fzg
	var i := platz_nr
	var out := _ausstieg()
	_verlassen()
	global_position = out.origin
	_shape.disabled = true # erst am neuen Ort fest werden, sonst stößt der Sprung dorthin das Fahrzeug von innen weg
	_fest_in = 3
	if f.has_method("ausgestiegen"):
		f.ausgestiegen(self, i)
	rotation = Vector3(0, out.basis.get_euler().y, 0)
	_figur_frei()
	herausgekommen.emit(f)
	return true


## Remy steht wieder und die Kamera folgt ihm; erst rufen, wenn die Figur an ihrem Platz steht.
func _figur_frei() -> void:
	if figur == null:
		return
	figur.steh_auf()
	sichtbar(true)
	ich_sicht(ich)


## Setzt Remy auf den Platz. Aus den eigenen Augen gesehen wirft er nur Schatten.
func _figur_sitzt() -> void:
	if figur == null:
		return
	sichtbar(not platz.get("verborgen", false))
	figur.nur_schatten(not outside)
	figur.griff.clear()
	if platz.has("lenkrad"): # [Mitte, Halbmesser, Neigung]: Hände auf Viertel vor drei
		var rad := _basis() * Transform3D(Basis(Vector3.RIGHT, -float(platz.lenkrad[2])), platz.lenkrad[0])
		for seite: float in [-1.0, 1.0]:
			figur.griff.append(rad * Vector3(seite * (float(platz.lenkrad[1]) - 0.012), 0.0, 0.02))
	figur.setze(_basis() * Transform3D(Basis(Vector3.UP, float(platz.get("dreh", 0.0))), platz.pos), platz.get("art", "") == "fahrer")


func _verlassen() -> void:
	_solid(true)
	mode = Mode.GEHEN
	_innen.visible = false
	fzg = null
	platz = {}
	platz_nr = -1
	hud.help = false


## Freie Stelle neben dem Fahrzeug: erst die vorgesehene, dann die andere Seite, dann rundum.
func _ausstieg() -> Transform3D:
	if fzg.has_method("ausstieg"):
		return fzg.ausstieg(platz_nr)
	var yaw := Basis(Vector3.UP, fzg.global_rotation.y)
	var p: Vector3 = platz.get("ausstieg", Vector3(-2, 0, 0))
	var l := float(fzg.laenge) / 2.0 + 0.8
	var form := CapsuleShape3D.new()
	form.radius = 0.25
	form.height = 1.7
	for q: Vector3 in [p, p * Vector3(-1, 1, 1), Vector3(0, p.y, l), Vector3(0, p.y, -l), p + Vector3(signf(p.x), 0, 0)]:
		var w := fzg.to_global(q)
		var ray := PhysicsRayQueryParameters3D.create(w + Vector3.UP * 1.6, w + Vector3.DOWN * 2.5, 1, _eigene)
		var hit := get_world_3d().direct_space_state.intersect_ray(ray)
		if hit:
			w = hit.position + Vector3.UP * 0.03
		var s := PhysicsShapeQueryParameters3D.new()
		s.shape = form
		s.transform = Transform3D(Basis.IDENTITY, w + Vector3.UP * 0.92)
		s.collision_mask = collision_mask
		if get_world_3d().direct_space_state.intersect_shape(s, 1).is_empty():
			return Transform3D(yaw, w)
	return Transform3D(yaw, fzg.to_global(Vector3(0, float(fzg.hoehe) + 0.1, 0)))


func _solid(on: bool) -> void:
	_shape.disabled = not on
	eye.top_level = not on
	velocity = Vector3.ZERO
	hud.prompt.text = ""
	if on:
		augenhoehe = EYE
		eye.transform = Transform3D(Basis.IDENTITY, Vector3(0, EYE, 0))
		eye.fov = 72.0
		eye.near = 0.03


# --- Eingaben ----------------------------------------------------------------------------------------------------
func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_M:
		karte.schalten()
		return
	if mode == Mode.GEHEN:
		if e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_H:
			hud.say("WASD gehen, Umschalt laufen, E bedienen und einsteigen, linke Maustaste Gegenstand nehmen und werfen", 7)
		super(e)
		return
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_maus += Vector2(e.relative.x, -e.relative.y) * 0.0022
		if outside:
			_orbit += Vector2(-e.relative.x, e.relative.y) * 0.003
			_orbit.y = clampf(_orbit.y, -0.2, 1.35)
			_seit_maus = 0.0
		elif not platz.get("fest", false):
			var g: Vector4 = platz.get("blick", Vector4(-2.7, 2.7, -1.2, 1.2))
			look.x = clampf(look.x - e.relative.x * 0.0022, g.x, g.y)
			look.y = clampf(look.y - e.relative.y * 0.0022, g.z, g.w)
	elif e is InputEventMouseButton and e.pressed:
		if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		elif outside and e.button_index == MOUSE_BUTTON_WHEEL_UP:
			_abstand = maxf(NAH, _abstand * 0.88)
		elif outside and e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			_abstand = minf(140.0, _abstand * 1.14)
	elif e is InputEventKey and e.pressed and not e.echo:
		key(e.physical_keycode)


## Tasten im Sitz und am Steuer.
func key(k: Key) -> void:
	match k:
		KEY_ESCAPE:
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		KEY_E:
			var m := _ray().get("collider") as Movable if not outside else null
			if m and _griff(m):
				m.toggle()
			else:
				aufstehen()
		KEY_T:
			umschalten()
		KEY_C:
			outside = not outside
			_orbit = _hinter()
			look = Vector2.ZERO
			_abstand = _weite()
		KEY_H:
			hud.help = not hud.help
		_:
			if k >= KEY_1 and k <= KEY_9 and fzg and fzg.plaetze.size() <= PLATZTASTEN:
				platz_wechseln(k - KEY_1)
			elif fzg and steuert():
				fzg.taste(k)


## Schalter, die sich im Sitzen drücken lassen.
func _griff(_m: Movable) -> bool:
	return false


func aufstehen() -> void:
	aussteigen()


func _eingabe() -> Dictionary:
	var e := {"stick": Vector2(_key(KEY_D) - _key(KEY_A), _key(KEY_S) - _key(KEY_W)), "pedal": float(_key(KEY_R) - _key(KEY_Q)),
		"gas": float(_key(KEY_W) - _key(KEY_S)), "schub": float(_key(KEY_SHIFT) - _key(KEY_CTRL)), "lenken": float(_key(KEY_D) - _key(KEY_A)),
		"bremse": float(_key(KEY_SPACE)), "feuer": Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED,
		"turm": _maus, "ziel": blickziel}
	_maus = Vector2.ZERO
	if not test.is_empty():
		e.merge({"stick": test.get("stick", Vector2.ZERO), "pedal": test.get("pedal", 0.0), "gas": test.get("gas", 0.0), "schub": test.get("gas", 0.0),
			"lenken": -float(test.get("lenken", 0.0)), "bremse": test.get("bremse", 0.0), "turm": test.get("turm", Vector2.ZERO), "feuer": test.get("feuer", false)}, true)
	return e


# --- Blickziele ---------------------------------------------------------------------------------------------------
## Fahrzeug im Blick, in das man von außen mit E einsteigt, und der nächste Platz: {fzg, i} oder leer.
func _einstieg(hit: Dictionary) -> Dictionary:
	var n := hit.get("collider") as Node
	while n and not n.is_in_group(GRUPPE):
		n = n.get_parent()
	if n == null and sieht_figur(): # von hinten gesehen genügt es, neben der Tür zu stehen
		for f: Node3D in get_tree().get_nodes_in_group(GRUPPE):
			if f.global_position.distance_to(global_position) < float(f.laenge) / 2.0 + 3.0 and f.plaetze.any(func(q: Dictionary) -> bool: return q.has("ausstieg") and f.to_global(q.ausstieg).distance_to(global_position) < 1.3):
				n = f
				break
	if n == null:
		var a := FahrAuto.im_blick(self)
		return {"auto": a, "i": FahrAuto.tuer(a, global_position)} if a else {}
	var best := -1
	var d := INF
	for i: int in n.plaetze.size():
		var q: Dictionary = n.plaetze[i]
		if not q.has("ausstieg"):
			continue
		var w := (n as Node3D).to_global(q.ausstieg).distance_to(global_position) - (0.6 if q.art == "fahrer" else 0.0)
		if w < d:
			d = w
			best = i
	if n is FahrAuto and not (n as FahrAuto)._spur: # abgestellt: immer ans Steuer
		best = 0
	return {"fzg": n, "i": best} if best >= 0 else {}


## Fahrzeuge trägt niemand weg.
func grab() -> RigidBody3D:
	if held == null:
		var c := _ray().get("collider") as Node
		if c and c.is_in_group(GRUPPE):
			return null
	return super()


func use() -> Movable:
	if ride == null and held == null:
		var hit := _ray()
		if not hit.get("collider") is Movable:
			var q := _einstieg(hit)
			if q:
				einsteigen(q.fzg if q.has("fzg") else FahrAuto.aus(q.auto), q.i)
				return null
	return super()


## Text zur Taste E für das, was die Figur gerade ansieht.
func _look_at() -> void:
	var hit := _ray()
	var m := hit.get("collider") as Movable
	if m:
		var t: String = m.hint if "hint" in m else "Öffnen / schließen"
		hud.prompt.text = "E  " + t if t != "" else ""
		return
	var q := _einstieg(hit)
	if q.has("auto"):
		hud.prompt.text = "E  Auto fahren" if q.i == 0 else "E  im Auto mitfahren"
	elif q:
		hud.prompt.text = "E  %s: %s" % [q.fzg.titel, q.fzg.plaetze[q.i].get("name", "einsteigen")]
	elif hit.get("collider") is RigidBody3D:
		hud.prompt.text = "Linke Maustaste  nehmen"
	else:
		hud.prompt.text = ""


# --- Ablauf ---------------------------------------------------------------------------------------------------------
func _physics_process(dt: float) -> void:
	_tick += 1
	if _tick % 30 == 0:
		_navigieren()
	if mode == Mode.GEHEN:
		if _fest_in > 0:
			_fest_in -= 1
			_shape.disabled = _fest_in > 0
			return
		super(dt)
		if _tick % 6 == 0:
			_look_at()
		return
	if platz_nr >= 0:
		if not is_instance_valid(fzg):
			_verlassen()
			_figur_frei()
			return
		var e := _eingabe()
		if steuert():
			fzg.eingabe(e, dt)
		elif platz.art == "schuetze":
			fzg.eingabe({"turm": e.turm, "feuer": e.feuer, "ziel": e.ziel}, dt)
	global_position = _sitz() + Vector3.DOWN * 1.1


## Bezugslage des Platzes in der Welt.
func _basis() -> Transform3D:
	if platz.has("knoten"):
		return (platz.knoten as Node3D).global_transform
	return fzg.global_transform if fzg else Transform3D.IDENTITY


func _sitz() -> Vector3:
	return _basis() * (platz.pos as Vector3)


func _weite() -> float:
	if fzg == null:
		return 4.0
	return float(fzg.kamera) if "kamera" in fzg else float(fzg.laenge) * 0.95 + 5.0


## Ruhelage der Außenkamera hinter dem Fahrzeug; Züge zeigen sie etwas von der Seite, sonst sähe man nur das Dach.
func _hinter() -> Vector2:
	return fzg.hinter if fzg and "hinter" in fzg else Vector2(0.0, 0.22)


## Nach dem Umsehen dreht die Kamera beim Fahren von selbst wieder hinter das Fahrzeug.
func _kamera_zurueck(dt: float) -> void:
	if _seit_maus == INF:
		return
	_seit_maus += dt
	if _seit_maus < 2.5 or not steuert():
		return
	var h := _hinter()
	_orbit = Vector2(lerp_angle(_orbit.x, h.x, minf(1.0, dt * 2.0)), lerpf(_orbit.y, h.y, minf(1.0, dt * 2.0)))


func _process(dt: float) -> void:
	if mode == Mode.GEHEN:
		_folgt = NAN
		return
	_figur_sitzt()
	_innen.visible = not outside and fzg != null and not platz.get("lukenblick", false)
	var b := _basis()
	if not outside:
		_folgt = NAN
		eye.near = 0.04
		eye.fov = 74.0
		eye.global_transform = b * Transform3D(Basis(Vector3.UP, look.x + float(platz.get("dreh", 0.0))) * Basis(Vector3.RIGHT, look.y + (float(platz.get("neigung", 0.0)) if steuert() else 0.0)), platz.pos)
		blickziel = -eye.global_basis.z
		return
	eye.near = 0.2
	eye.fov = 62.0
	var mid := b.origin + Vector3.UP * (float(fzg.hoehe) * 0.5) if fzg else b * (platz.pos as Vector3)
	_kamera_zurueck(dt)
	var ziel := (b.basis * Basis(Vector3.UP, 0.0 if fzg and not platz.has("w") else float(platz.get("dreh", 0.0)))).get_euler().y
	_folgt = ziel if is_nan(_folgt) else lerp_angle(_folgt, ziel, 1.0 - exp(-dt * 5.0))
	var yaw := _folgt + _orbit.x
	var dir := Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, -_orbit.y) * Vector3(0, 0, 1)
	var goal := mid + dir * _abstand
	if fzg and fzg.has_method("boden"):
		goal.y = maxf(goal.y, fzg.boden() + 0.6) # Flugzeug: nur der Boden zählt, keine Wände
	else:
		var hit := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(mid, goal, 1 | 2, _eigene))
		if hit:
			goal = (hit.position as Vector3).lerp(mid, 0.06)
	eye.global_transform = Transform3D(Basis.IDENTITY, goal).looking_at(mid, Vector3.UP)
	blickziel = -eye.global_basis.z
