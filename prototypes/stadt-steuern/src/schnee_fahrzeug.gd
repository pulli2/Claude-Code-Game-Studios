class_name SchneeFahrzeug
extends FahrKoerper
## Schneemobil und Pistenraupe des Skigebiets. Selbst fahren, wohin man will; mit T fährt das Fahrzeug allein weiter:
## das Schneemobil eine Runde über die blaue Piste, die Raupe walzt ihren Abschnitt.

const ARTEN := {
	"schneemobil": {"titel": "Schneemobil", "mass": Vector3(1.1, 1.05, 2.9), "kamera": 5.4, "vmax": 105.0, "rueck": 3.0, "leistung": 85000.0, "masse": 380.0, "anzug": 6.8,
		"haft": 6.2, "rutsch": 2.6, "roll": 0.8, "einschlag": 30.0, "radstand": 2.0, "drehen": 0.0, "allein": 8.5,
		"plaetze": [["Fahrer", "fahrer", Vector3(0, 1.48, 0.28), Vector3(-0.95, 0.1, 0.3)], ["Sozius", "mitfahrer", Vector3(0, 1.60, 0.92), Vector3(0.95, 0.1, 0.9)]]},
	"pistenraupe": {"titel": "Pistenraupe", "mass": Vector3(4.2, 2.9, 5.4), "kamera": 13.0, "vmax": 22.0, "rueck": 3.6, "leistung": 300000.0, "masse": 9500.0, "anzug": 4.6,
		"haft": 9.0, "rutsch": 9.0, "roll": 0.9, "einschlag": 30.0, "radstand": 3.6, "drehen": 0.75, "allein": 3.4,
		"plaetze": [["Fahrer", "fahrer", Vector3(-0.42, 2.52, -1.42), Vector3(-2.9, 0.1, -1.2)], ["Beifahrer", "mitfahrer", Vector3(0.42, 2.52, -1.42), Vector3(2.9, 0.1, -1.2)]]},
}

var art := ""
var strecke := PackedVector3Array() ## Weltpunkte der Alleinfahrt, geschlossen
var allein := false
var frei := false ## Raupe: von der Spielfigur bewegt; sonst führt sie das Skigebiet
var hoehe_bei := Callable() ## func(x, z): Höhe des Geländes, für die Wegsuche
var anfahrt := PackedVector3Array() ## Weg bis zur Strecke
var ketten := Callable() ## func(weg): bewegt die Kettenstege der Raupe
var figur: Node3D ## Fahrer der Raupe, macht Platz, wenn die Spielfigur steuert
var _d: Dictionary
var _weg := 0.0
var _i := -1
var _fest := 0.0
var _zuletzt := Vector3.ZERO
var _suchpause := 0.0
var _ton: AudioStreamPlayer3D
var _licht: SpotLight3D
var _halten := false ## die Figur will absteigen
var _staub: GPUParticles3D


func _init(a: String) -> void:
	art = a
	_d = ARTEN[a]
	titel = _d.titel
	vmax = float(_d.vmax) / 3.6
	vrueck = _d.rueck
	leistung = _d.leistung
	masse = _d.masse
	anzug = _d.anzug
	haft = _d.haft
	rutsch = _d.rutsch
	roll = _d.roll
	einschlag = _d.einschlag
	radstand = _d.radstand
	drehen = _d.drehen
	kamera = _d.kamera
	var m: Vector3 = _d.mass
	breite = m.x
	laenge = m.z
	hoehe = m.y
	koerper(m, 0.35 if art == "schneemobil" else 0.7)
	for q: Array in _d.plaetze:
		plaetze.append({"name": q[0], "art": q[1], "pos": q[2], "dreh": 0.0, "ausstieg": q[3], "neigung": -0.08})
	add_to_group(FahrSpieler.GRUPPE)


func _ready() -> void:
	_ton = FlugKlang.loop_at(self, "motor", 70.0, 5.0)
	_schneefahne()


func selbst_steuern(an: bool) -> String:
	if not an and strecke.is_empty():
		return "Hier gibt es keine Strecke für die Alleinfahrt"
	if not an and not (figur and not frei) and not _zur_strecke():
		return "Von hier findet es keinen Weg zur Piste. Fahr ein Stück näher heran."
	selbst = an
	allein = not an and (frei or figur == null) # die Raupe fährt sonst schon von allein
	frei = frei or an
	if an:
		_i = -1
	if figur:
		figur.visible = not an
	return ""


func begruessung() -> String:
	return "Du fährst selbst.   T: %s   C: Kamera   E: absteigen" % ("die Raupe walzt allein weiter" if art == "pistenraupe" else "fährt allein über die Piste")


func darf_aussteigen() -> String:
	if not selbst and absf(fahrt) > 0.3:
		_halten = true
		return "Es hält gleich an, dann steigst du ab"
	return super()


func ausgestiegen(s: FahrSpieler, i: int) -> void:
	_halten = false
	super(s, i)
	if figur:
		figur.visible = true
		allein = frei
	elif allein:
		allein = false


## Solange die Figur hinsieht, springt die Raupe nicht auf ihre Bahn zurück.
func spieler_nah() -> bool:
	var k := get_viewport().get_camera_3d()
	return k != null and k.global_position.distance_to(global_position) < 55.0


func hilfe() -> Array:
	return [["W / S", "Gas / bremsen, rückwärts"], ["A / D", "lenken" if art == "schneemobil" else "lenken, im Stand drehen"], ["Leertaste", "Bremse"], ["L", "Licht"]]


func taste(k: Key) -> bool:
	if k != KEY_L:
		return false
	for l: SpotLight3D in find_children("*", "SpotLight3D", true, false):
		_licht = l
		l.visible = not l.visible
	if _licht == null:
		_licht = SpotLight3D.new()
		_licht.position = Vector3(0, 0.85, -1.2)
		_licht.rotation.x = deg_to_rad(-7)
		_licht.spot_range = 45.0
		_licht.spot_angle = 30.0
		_licht.light_energy = 8.0
		_licht.light_color = Color(1.0, 0.95, 0.86)
		add_child(_licht)
	return true


func _physics_process(dt: float) -> void:
	if figur and not frei: # das Skigebiet bewegt sie
		fahrt = 0.0
		if spieler and not _ton.playing:
			_ton.play()
		return
	if _halten and spieler and not selbst:
		ausrollen()
		if absf(fahrt) < 0.3:
			spieler.aussteigen()
	elif allein and not selbst:
		_lenke_allein(dt)
	elif ruht():
		tempo = Vector3.ZERO
		_ton.stop()
		_staub.emitting = false
		return
	elif not selbst:
		ausrollen()
	fahre(dt)
	_weg += fahrt * dt
	if ketten.is_valid():
		ketten.call(_weg)
	_staub.emitting = absf(fahrt) > 4.0 and am_boden
	if not _ton.playing:
		_ton.play()
	_ton.pitch_scale = lerpf(_ton.pitch_scale, (1.1 if art == "schneemobil" else 0.6) + absf(fahrt) / vmax * 0.9 + absf(gas) * 0.15, 0.1)
	_ton.volume_db = -12.0 + absf(gas) * 5.0


## Sucht den Weg zur nächsten Stelle der Strecke.
func _zur_strecke() -> bool:
	anfahrt.clear()
	var hier := global_position
	var best := Wegsuche.naechster(strecke, 0, strecke.size(), hier)
	_i = best
	var d := Wegsuche.flach(strecke[best], hier)
	if d < 5.0:
		return true
	if d > 280.0 or not hoehe_bei.is_valid():
		return false
	for k: int in [2, 5, 0]:
		_i = (best + k) % strecke.size()
		anfahrt = Wegsuche.weg(self, laenge, breite, strecke[_i], hoehe_bei)
		if anfahrt.size() > 1:
			return true
	return false


## Folgt der Strecke; vor Hindernissen hält es, festgefahren setzt es zurück und sucht neu.
func _lenke_allein(dt: float) -> void:
	handbremse = 0.0
	var hier := global_position
	var vor := -global_basis.z
	var n := strecke.size()
	var blick := laenge * 0.6 + 3.0 + absf(fahrt) * 0.5
	if _i < 0:
		_i = Wegsuche.naechster(strecke, 0, n, hier)
	if anfahrt:
		var k := Wegsuche.naechster(anfahrt, 0, mini(8, anfahrt.size()), hier)
		while k < anfahrt.size() and Wegsuche.flach(anfahrt[k], hier) < blick * 0.7:
			k += 1
		anfahrt = anfahrt.slice(k)
	else:
		_i = Wegsuche.naechster(strecke, _i, 10, hier)
		while Wegsuche.flach(strecke[_i], hier) < blick:
			_i = (_i + 1) % n
		_suchpause -= dt
		if Wegsuche.flach(strecke[_i], hier) > 30.0 and _suchpause <= 0.0 and hoehe_bei.is_valid(): # Lücke der Strecke, etwa durch das Dorf
			_suchpause = 4.0
			anfahrt = Wegsuche.weg(self, laenge, breite, strecke[_i], hoehe_bei)
	var ziel := (anfahrt[0] if anfahrt else strecke[_i]) - hier
	var w := vor.signed_angle_to(Vector3(ziel.x, vor.y, ziel.z), Vector3.UP)
	_soll = clampf(-w * 2.0, -1.0, 1.0)
	if _fest < 0.0:
		_fest = minf(0.0, _fest + dt)
		gas = -0.7
		_soll = -_soll
		if _fest == 0.0:
			_zur_strecke()
		return
	var soll := float(_d.allein) * clampf(1.2 - absf(w), 0.35, 1.0) * (0.6 if anfahrt else 1.0)
	var a := global_position + global_basis.y * 0.9
	var offen := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, a + vor * (laenge / 2.0 + 2.0 + fahrt * 0.8), 2 | 4, [get_rid()])).is_empty()
	if not offen:
		soll = 0.0
	gas = clampf((soll - fahrt) * 1.6, -1.0, 1.0) if offen or fahrt > 0.2 else 0.0
	_fest = _fest + dt if offen and hier.distance_to(_zuletzt) < 0.25 * dt else 0.0 # was sich wirklich bewegt, nicht was es möchte
	_zuletzt = hier
	if _fest > 2.5 or drehen == 0.0 and absf(w) > 2.0 and absf(fahrt) < 2.0:
		_fest = -2.0


## Aufgewirbelter Schnee hinter der Kette.
func _schneefahne() -> void:
	_staub = GPUParticles3D.new()
	_staub.amount = 60
	_staub.lifetime = 1.1
	_staub.emitting = false
	_staub.position = Vector3(0, 0.15, laenge * 0.45)
	_staub.visibility_range_end = 150.0
	_staub.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var v := ParticleProcessMaterial.new()
	v.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	v.emission_box_extents = Vector3(breite * 0.3, 0.05, 0.1)
	v.direction = Vector3(0, 0.6, 1)
	v.spread = 22.0
	v.initial_velocity_min = 1.5
	v.initial_velocity_max = 4.0
	v.gravity = Vector3(0, -4.0, 0)
	v.scale_min = 0.25
	v.scale_max = 0.8
	var g := Gradient.new()
	g.set_color(0, Color(0.95, 0.97, 1.0, 0.5))
	g.set_color(1, Color(0.95, 0.97, 1.0, 0.0))
	var gt := GradientTexture1D.new()
	gt.gradient = g
	v.color_ramp = gt
	_staub.process_material = v
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	var m := StandardMaterial3D.new()
	var k := GradientTexture2D.new()
	k.fill = GradientTexture2D.FILL_RADIAL
	k.fill_from = Vector2(0.5, 0.5)
	k.fill_to = Vector2(0.98, 0.5)
	k.gradient = Gradient.new()
	k.gradient.set_color(0, Color(1, 1, 1, 0.8))
	k.gradient.set_color(1, Color(1, 1, 1, 0))
	m.albedo_texture = k
	m.vertex_color_use_as_albedo = true
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.proximity_fade_enabled = true
	q.material = m
	_staub.draw_pass_1 = q
	add_child(_staub)
