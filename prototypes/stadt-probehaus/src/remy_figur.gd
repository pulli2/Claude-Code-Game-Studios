class_name RemyFigur
extends Node3D
## Sichtbarer Körper der Spielfigur: Remy folgt dem StadtPlayer, dreht sich in Laufrichtung und bewegt sich passend zum Tempo.
## Hängt sich selbst an die Figur (StadtPlayer legt ihn an) und liest nur deren Zustand; Laufen und Kollision bleiben dort.
## Bewegungen: assets/menschen/remy/bewegungen.res und assets/menschen/remy_frei.res (tools/remy_bewegungen.gd).

const FREI := "res://assets/menschen/remy_frei.res"
const DREHEN := 11.0 ## Drehtempo (1/s) zur Laufrichtung
const AUGE := Vector3(0, 0, 0.02) ## Augpunkt vor der Mitte der Augenknochen (m)
const KLETTERWEG := 1.15 ## Höhe je Durchlauf der Kletterbewegung (m)
const SITZHOEHE := 0.11 ## Hüftknochen über der Sitzfläche (m)
const WECHSEL := 0.45 ## Dauer von Hinsetzen und Aufstehen (s)
const SCHWUNG := -0.9 ## Schaukeltempo (rad/s) -> Beine vor oder zurück
const STAND := 0.25 ## darunter steht die Figur (m/s)

var p: StadtPlayer
var baum: AnimationTree
var haltung := RemyHaltung.new()
var skelett: Skeleton3D
var blick_yaw := 0.0 ## wohin der Körper zeigt (Welt, wie rotation.y des Spielers)
var ausrichtung := 1.0 ## 1 = Körper zeigt in Laufrichtung, 0 = genau entgegen; bremst beim Umdrehen
var lage := Vector3.ZERO ## geglättete Fußlage für Körper und Kamera (Welt)
var sitz := {} ## von außen gesetzter Sitzplatz, siehe setze()
var weg := {}
var _netze: Array[MeshInstance3D] = []
var _vorher := Vector3.ZERO
var _jetzt := Vector3.ZERO
var _stufe := Vector3.ZERO ## Rest eines Stufensprungs, der weich ausläuft
var _luft := 0.0
var _fall := 0.0
var _zustand := ""
var _seit := 0.0
var _duck := 0.0
var _tempo := 0.0
var _lehnen := 0.0
var _greif := 0.0 ## Restzeit des Zugreifens
var _ziel := Vector3.ZERO
var _links := false
var _hebt := 0.0
var _schatten := false
var _dichte := 1.0
var _von := Transform3D.IDENTITY ## Lage vor dem Hinsetzen oder Aufstehen
var _wechsel := 0.0
var _ruhig := 0.0
var griff: Array[Vector3] = [] ## am Steuer: linkes und rechtes Handgelenk in der Welt; FahrSpieler setzt sie jedes Bild
var _kletterhand := 0.0 ## wie fest die Hände an der Wand liegen


## Sind Modell und Bewegungen da und lesbar? Beide liegen nicht im Git; ohne sie bleibt es bei der Ich-Sicht.
static func vorhanden() -> bool:
	for datei: String in [StadtRemy.ORDNER + "Remy.fbx", StadtRemy.ORDNER + "bewegungen.res", FREI]:
		if not ResourceLoader.exists(datei) or load(datei) == null:
			return false
	return true


func _init(spieler: StadtPlayer) -> void:
	p = spieler
	name = "Remy"
	top_level = true
	process_priority = 100 # nach Figur und Fahrzeugen
	var f := StadtRemy.figur()
	add_child(f)
	skelett = f.find_children("*", "Skeleton3D", true, false)[0]
	for m: MeshInstance3D in f.find_children("*", "MeshInstance3D", true, false):
		_netze.append(m)
	var spieler_an := f.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	var frei := load(FREI) as AnimationLibrary
	spieler_an.add_animation_library("frei", frei)
	weg = frei.get_meta("weg")
	baum = AnimationTree.new()
	baum.tree_root = _baum()
	spieler_an.get_parent().add_child(baum)
	baum.anim_player = baum.get_path_to(spieler_an)
	baum.active = true
	haltung.figur = self
	skelett.add_child(haltung)


# --- Bewegungsbaum --------------------------------------------------------------------------------------------------
static func _clip(n: String) -> AnimationNodeAnimation:
	var a := AnimationNodeAnimation.new()
	a.animation = n
	return a


static func _misch() -> AnimationNodeBlend2:
	var b := AnimationNodeBlend2.new()
	b.sync = true
	return b


## Alle Gangarten sind gleich lang und im selben Takt, ein gemeinsames TimeScale treibt sie an.
func _baum() -> AnimationNodeBlendTree:
	var t := AnimationNodeBlendTree.new()
	var vor := AnimationNodeBlendSpace1D.new()
	vor.min_space = 0.0
	vor.max_space = 8.0
	vor.sync = true
	for q: Array in GANG:
		vor.add_blend_point(_clip("frei/" + q[1]), q[0], -1, q[1])
	var seit := AnimationNodeBlendSpace2D.new()
	seit.sync = true
	for q: Array in [["gehen", 0, 1], ["rueckwaerts", 0, -1], ["rechts", 1, 0], ["links", -1, 0]]:
		seit.add_blend_point(_clip("frei/" + q[0]), Vector2(q[1], q[2]), -1, q[0])
	var zustand := AnimationNodeTransition.new()
	zustand.xfade_time = 0.22
	for n: String in ["boden", "luft", "klettern", "sitzen", "fahren", "rutschen", "schaukeln"]:
		zustand.add_input(n)
	var land := AnimationNodeOneShot.new()
	land.fadein_time = 0.06
	land.fadeout_time = 0.35
	var wurf := AnimationNodeOneShot.new()
	wurf.fadein_time = 0.08
	wurf.fadeout_time = 0.3
	wurf.filter_enabled = true
	var clip := (load(FREI) as AnimationLibrary).get_animation("werfen")
	for i in clip.get_track_count():
		var spur := clip.track_get_path(i)
		var n := String(spur.get_subname(0))
		if not (n.contains("Leg") or n.contains("Foot") or n.contains("Toe") or n.contains("Hips")):
			wurf.set_filter_path(spur, true)
	var ruhe := AnimationNodeOneShot.new() # wer lange steht, sieht sich um
	ruhe.fadein_time = 0.7
	ruhe.fadeout_time = 0.7
	ruhe.break_loop_at_end = true
	var knoten := {"stehen": _clip("stehen"), "vor": vor, "seit": seit, "schleichen": _clip("frei/schleichen"), "art": _misch(), "duck": _misch(),
		"takt": AnimationNodeTimeScale.new(), "hocke": _clip("frei/ducken"), "steh_duck": _misch(), "bewegt": _misch(), "landen": _clip("frei/landen"),
		"landung": land, "fallen": _clip("frei/fallen"), "sprung": _clip("frei/sprung"), "flug": _misch(), "wand": _clip("frei/wand"),
		"wandtakt": AnimationNodeTimeScale.new(), "sitzen": _clip("sitzen"), "fahren": _clip("frei/fahren"), "zustand": zustand,
		"rutschen": _clip("frei/rutschen"), "schaukel_vor": _clip("frei/schaukel_vor"), "schaukel_rueck": _clip("frei/schaukel_rueck"), "schaukel": _misch(),
		"umschauen": _clip("umschauen"), "ruhe": ruhe, "werfen": _clip("frei/werfen"), "wurf": wurf}
	for n: String in knoten:
		t.add_node(n, knoten[n])
	for q: Array in [["art", 0, "vor"], ["art", 1, "seit"], ["duck", 0, "art"], ["duck", 1, "schleichen"], ["takt", 0, "duck"], ["ruhe", 0, "stehen"], ["ruhe", 1, "umschauen"], ["steh_duck", 0, "ruhe"],
			["steh_duck", 1, "hocke"], ["bewegt", 0, "steh_duck"], ["bewegt", 1, "takt"], ["landung", 0, "bewegt"], ["landung", 1, "landen"], ["flug", 0, "fallen"],
			["flug", 1, "sprung"], ["wandtakt", 0, "wand"], ["zustand", 0, "landung"], ["zustand", 1, "flug"], ["zustand", 2, "wandtakt"], ["zustand", 3, "sitzen"],
			["zustand", 4, "fahren"], ["zustand", 5, "rutschen"], ["schaukel", 0, "schaukel_rueck"], ["schaukel", 1, "schaukel_vor"], ["zustand", 6, "schaukel"], ["wurf", 0, "zustand"], ["wurf", 1, "werfen"], ["output", 0, "wurf"]]:
		t.connect_node(q[0], q[1], q[2])
	return t


## Tempo (m/s), bei dem die Gangart rein zu sehen ist
const GANG := [[1.7, "gehen"], [4.4, "joggen"], [6.6, "sprinten"]]


func _setze(n: String, v: Variant) -> void:
	baum.set("parameters/" + n, v)


## Meter je Doppelschritt beim gemischten Gang.
func _schrittweite(v: float) -> float:
	for i in GANG.size():
		if v <= GANG[i][0]:
			return weg[GANG[i][1]] if i == 0 else lerpf(weg[GANG[i - 1][1]], weg[GANG[i][1]], inverse_lerp(GANG[i - 1][0], GANG[i][0], v))
	return weg[GANG[-1][1]]


# --- Von außen --------------------------------------------------------------------------------------------------------
## Dreht sich zum Punkt und streckt kurz die Hand danach aus.
func greife(punkt: Vector3) -> void:
	_ziel = punkt
	_greif = 0.75
	var d := punkt - p.global_position
	_links = Basis(Vector3.UP, blick_yaw).x.dot(d) < -0.12


func wirf() -> void:
	_setze("wurf/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)


## Setzt die Figur auf einen Platz: augen = Augpunkt mit Blick nach -z (Welt). Jedes Bild neu aufrufen, solange der Platz fährt.
func setze(augen: Transform3D, fahrer := false) -> void:
	var neu := sitz.is_empty()
	sitz = {"augen": augen, "fahrer": fahrer}
	if neu:
		_zeige_netze()


func steh_auf() -> void:
	sitz = {}
	_zeige_netze()
	ruecken(p.global_position)


## Ohne Gleiten an einen neuen Ort (nach dem Versetzen).
func ruecken(o: Vector3) -> void:
	_vorher = o
	_jetzt = o
	_stufe = Vector3.ZERO
	blick_yaw = p.rotation.y


## Nur Schatten werfen (Ich-Sicht) oder ganz zu sehen sein.
func nur_schatten(an: bool) -> void:
	if an == _schatten:
		return
	_schatten = an
	_zeige_netze()


## Auf einem Fahrzeugplatz sieht man in der Ich-Sicht Arme und Beine, nur der Kopf fehlt; zu Fuß wirft die Figur dort nur Schatten.
func _zeige_netze() -> void:
	var am_platz := _schatten and not sitz.is_empty()
	haltung.ohne_kopf = am_platz
	for m in _netze:
		var weg_damit := _schatten and (not am_platz or m.name in [&"Hair", &"Eyes", &"Eyelashes"])
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if weg_damit else GeometryInstance3D.SHADOW_CASTING_SETTING_ON


## 0 = unsichtbar, 1 = fest; die Kamera blendet aus, wenn sie zu nah kommt.
func dichte(a: float) -> void:
	if is_equal_approx(a, _dichte):
		return
	_dichte = a
	for m in _netze:
		m.transparency = 1.0 - a


func kopf() -> Vector3:
	return skelett.global_transform * skelett.get_bone_global_pose(haltung.kopf_knochen).origin


# --- Ablauf -----------------------------------------------------------------------------------------------------------
func _ready() -> void:
	ruecken(p.global_position)


func _physics_process(dt: float) -> void:
	var o := p.global_position
	var sprung := o - _jetzt - p.velocity * dt * Vector3(1, 0, 1)
	if o.distance_to(_jetzt) > 1.5: # versetzt
		ruecken(o)
	elif absf(sprung.y) > (0.015 if _stufe.length() > 0.02 else 0.05) and _luft < 0.05: # Stufe, auch in zwei Teilen
		_stufe = (_stufe - sprung).limit_length(0.45)
		_vorher = _jetzt + sprung
	else:
		_vorher = _jetzt
	_jetzt = o
	_stufe *= exp(-dt * 7.5)
	if not sitz:
		_boden(dt)


## Körperrichtung, Tempo und Zustand aus der Bewegung der Figur.
func _boden(dt: float) -> void:
	var v := p.velocity * Vector3(1, 0, 1)
	_tempo = v.length()
	var steht := p.is_on_floor()
	if steht:
		if _luft > 0.12 and _fall < -2.5 and _tempo < 1.0:
			_setze("landung/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)
		_luft = 0.0
	else:
		_luft += dt
		_fall = p.velocity.y
	if _tempo > 1.0:
		_setze("landung/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FADE_OUT)
	var wohin := blick_yaw
	var schnell := DREHEN
	if p.ride:
		var f := p.ride.facing()
		wohin = atan2(-f.x, -f.z)
	elif p.sliding():
		wohin = p.rutsch_yaw
	elif p.schaut_vor():
		wohin = p.rotation.y
	elif p.climbing:
		wohin = p.wand_yaw
	elif _tempo > STAND:
		wohin = atan2(-v.x, -v.z)
	elif _greif > 0.0:
		var d := _ziel - p.global_position
		if (d * Vector3(1, 0, 1)).length() > 0.3:
			wohin = atan2(-d.x, -d.z)
			schnell = 7.0
	var alt := blick_yaw
	var rest := angle_difference(blick_yaw, wohin)
	blick_yaw += clampf(rest * (1.0 - exp(-dt * schnell)), -9.0 * dt, 9.0 * dt)
	var wende := angle_difference(alt, blick_yaw) / dt
	_lehnen = lerpf(_lehnen, clampf(wende * _tempo * 0.012, -0.22, 0.22) if steht else 0.0, 1.0 - exp(-dt * 6.0))
	var e := p.wunsch * Vector3(1, 0, 1)
	ausrichtung = 1.0 if e.length() < 0.1 or p.schaut_vor() else 0.5 + 0.5 * e.normalized().dot(-Basis(Vector3.UP, blick_yaw).z)
	_greif = maxf(0.0, _greif - dt)
	haltung.taste_boden(steht and not p.climbing and p.ride == null and not p.sliding(), _tempo, dt)


func _process(dt: float) -> void:
	if not visible and not p.sieht_figur():
		return
	lage = _vorher.lerp(_jetzt, Engine.get_physics_interpolation_fraction()) + _stufe
	var z := "boden"
	if sitz:
		z = "fahren" if sitz.fahrer else "sitzen"
	elif p.sliding():
		z = "rutschen"
	elif p.ride:
		z = "sitzen" if p.ride.has_method("ausstieg") else "schaukeln" if p.ride.kind == "pendel" else "fahren" if p.ride.kind in ["feder", "wippe"] else "sitzen"
	elif p.climbing:
		z = "klettern"
	elif _luft > 0.13 or _luft > 0.0 and p.velocity.y > 2.0:
		z = "luft"
	if z != _zustand:
		if z == "luft":
			_setze("flug/blend_amount", clampf((_tempo - 1.0) / 2.5, 0.0, 1.0))
		if _sitzt(z) != _sitzt(_zustand) and _zustand: # Hinsetzen und Aufstehen
			_von = global_transform
			_wechsel = WECHSEL
		_setze("zustand/transition_request", z)
		_zustand = z
	var g := 1.0 - exp(-dt * 9.0)
	var vor := p.schaut_vor()
	_seit = lerpf(_seit, 1.0 if vor else 0.0, g)
	_duck = lerpf(_duck, clampf((StadtPlayer.EYE - p.augenhoehe) / 0.26, 0.0, 1.0) * 0.38 if z == "boden" else 0.0, g)
	_setze("bewegt/blend_amount", move_toward(baum.get("parameters/bewegt/blend_amount"), clampf(_tempo / 0.9, 0.0, 1.0), dt * 5.5))
	_setze("art/blend_amount", _seit)
	_setze("duck/blend_amount", _duck)
	_setze("steh_duck/blend_amount", _duck)
	_setze("vor/blend_position", lerpf(baum.get("parameters/vor/blend_position"), _tempo, g))
	var lokal := Basis(Vector3.UP, blick_yaw).inverse() * (p.velocity * Vector3(1, 0, 1))
	var r := Vector2(lokal.x, -lokal.z)
	r = r.normalized() if r.length() > STAND else Vector2.ZERO
	var alt: Vector2 = baum.get("parameters/seit/blend_position")
	_setze("seit/blend_position", alt.lerp(r / maxf(1.0, absf(r.x) + absf(r.y)), g))
	var s := lerpf(_schrittweite(_tempo), lerpf(weg.links, weg.gehen if r.y > 0.0 else weg.rueckwaerts, absf(r.y)), _seit)
	_setze("takt/scale", clampf(_tempo / s, 0.3, 2.2))
	_setze("wandtakt/scale", p.velocity.y / KLETTERWEG * 2.04 if p.climbing else 0.0)
	if z == "schaukeln": # vorschwingen: Beine strecken und zurücklehnen, zurück: Beine anziehen
		_setze("schaukel/blend_amount", lerpf(baum.get("parameters/schaukel/blend_amount"), 0.5 + 0.5 * clampf(p.ride.speed * SCHWUNG, -1.0, 1.0), g * 0.6))
	_ruhig = _ruhig + dt if z == "boden" and _tempo < 0.1 and _greif <= 0.0 and p.held == null else 0.0
	if _ruhig > 14.0:
		_setze("ruhe/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)
		_ruhig = -8.0
	elif _tempo > 0.3 and baum.get("parameters/ruhe/active"):
		_setze("ruhe/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FADE_OUT)
	haltung.lehnen = _lehnen
	_blicke(dt, z)
	_arme(dt)
	_stelle(z)
	if _wechsel > 0.0:
		_wechsel -= dt
		global_transform = _von.interpolate_with(global_transform, smoothstep(0.0, 1.0, 1.0 - _wechsel / WECHSEL))


func _sitzt(z: String) -> bool:
	return z in ["sitzen", "fahren", "rutschen", "schaukeln"]


## Kopf folgt der Kamera, solange sie nicht hinter dem Rücken schaut.
func _blicke(dt: float, z: String) -> void:
	var d := angle_difference(blick_yaw, p.rotation.y)
	var hin := Vector2.ZERO
	if absf(d) < 1.9 and z != "klettern" and not sitz:
		hin = Vector2(clampf(d, -1.0, 1.0), clampf(p.eye.rotation.x, -0.5, 0.45)) * (1.0 if _tempo < 3.0 else 0.5)
	haltung.blick = haltung.blick.lerp(hin, 1.0 - exp(-dt * 5.0))


func _arme(dt: float) -> void:
	var a := smoothstep(0.0, 0.28, _greif) * (1.0 - smoothstep(0.55, 0.75, _greif))
	haltung.hand[0].w = a if _links else 0.0
	haltung.hand[1].w = 0.0 if _links else a
	var hoehe := _ziel.y - lage.y # unter Hüfthöhe geht Remy in die Knie und beugt sich vor
	haltung.buecken = a * clampf(remap(hoehe, 0.95, 0.1, 0.0, 1.0), 0.0, 1.0)
	haltung.hand[0].ziel = _ziel
	haltung.hand[1].ziel = _ziel
	_hebt = move_toward(_hebt, 1.0 if is_instance_valid(p.held) and p.held else 0.0, dt * 5.0)
	if _hebt > 0.0 and is_instance_valid(p.held) and p.held:
		var quer := Basis(Vector3.UP, blick_yaw).x
		for i in 2:
			var s := -1.0 if i == 0 else 1.0
			haltung.hand[i].ziel = p.held.global_transform * p.held_mitte + quer * s * minf(p.held_breite, 0.32) + Vector3.DOWN * 0.03
			haltung.hand[i].w = _hebt
	if griff.size() == 2 and not sitz.is_empty():
		for i in 2:
			haltung.hand[i].ziel = griff[i]
			haltung.hand[i].w = 1.0
	_kletterhand = move_toward(_kletterhand, 1.0 if _zustand == "klettern" else 0.0, dt * 5.0)
	if _kletterhand > 0.0 and _zustand == "klettern":
		for i in 2:
			var halt := _halt_an_wand(haltung.hand[i].roh)
			if halt == Vector3.INF: # nichts erreichbar: Hand vor der Brust statt in der Luft
				halt = p.global_position + Basis(Vector3.UP, p.wand_yaw) * Vector3(-0.18 if i == 0 else 0.18, 1.15, -0.42)
			haltung.hand[i].ziel = (haltung.hand[i].ziel as Vector3).lerp(halt, 1.0 - exp(-dt * 14.0)) if haltung.hand[i].w > 0.0 else halt
			haltung.hand[i].w = _kletterhand


## Nächste Stelle an Wand, Netz oder Tau, an der die Hand Halt findet: auf ihrer Höhe, sonst zur Mitte hin, sonst darunter.
func _halt_an_wand(h: Vector3) -> Vector3:
	var vorn := -Basis(Vector3.UP, p.wand_yaw).z
	var quer := vorn.cross(Vector3.UP)
	var seit := (h - p.global_position).dot(quer)
	var raum := p.get_world_3d().direct_space_state
	for tiefer in 8:
		for anteil: float in [1.0, 0.5, 0.0]:
			var a := p.global_position + quer * seit * anteil
			a.y = h.y - tiefer * 0.12
			var t := raum.intersect_ray(PhysicsRayQueryParameters3D.create(a, a + vorn * 1.1, StadtPlayer.CLIMB_LAYER))
			if t:
				return t.position
	# oben angekommen: auf der Kante oder Plattform abstützen
	for weit: float in [0.55, 0.8]:
		var b := p.global_position + vorn * weit + quer * seit * 0.7
		var t := raum.intersect_ray(PhysicsRayQueryParameters3D.create(b + Vector3.UP * 1.6, b + Vector3.UP * 0.1, 1 | StadtPlayer.CLIMB_LAYER, [p.get_rid()]))
		if t:
			return t.position
	return Vector3.INF


func _stelle(z: String) -> void:
	if _sitzt(z) and not sitz: # Spielgerät, Lift oder Rutsche: Hüfte auf den Sitz, mit dem Gerät geneigt
		var auf := lage
		var hoch := Vector3.UP
		if p.ride:
			auf = p.ride.target.global_transform * p.ride.seats[maxi(p.ride.rider, 0)] if p.ride.seats else p.ride.seat()
			hoch = p.ride.target.global_basis.y.normalized()
		var vorn := -Basis(Vector3.UP, blick_yaw).z # die Kamera darf sich beim Sitzen frei drehen
		var lagen := Basis(hoch.cross(vorn).normalized(), hoch, hoch.cross(vorn).normalized().cross(hoch))
		global_transform = Transform3D(lagen, auf + hoch * SITZHOEHE - lagen * haltung.huefte_lokal())
		return
	if sitz: # Augen auf den Augpunkt
		var augen: Transform3D = sitz.augen
		var b := augen.basis.orthonormalized() * Basis(Vector3.UP, PI)
		global_transform = Transform3D(b, augen.origin - b * haltung.augen_lokal())
		return
	global_transform = Transform3D(Basis(Vector3.UP, blick_yaw + PI), lage)
