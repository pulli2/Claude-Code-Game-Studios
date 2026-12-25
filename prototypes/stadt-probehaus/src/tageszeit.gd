class_name StadtTageszeit
extends Node
## Tag-Nacht-Wechsel: eine Uhr stellt Sonne, Mond, Himmel, Dunst, Belichtung, Straßenlampen, Fenster, Schilder und Autolicht.
## Alles läuft stufenlos; stelle(19.5) springt auf eine Uhrzeit. T hält die Uhr an, Bild auf/ab stellt sie um eine halbe Stunde.

const BREITE := 36.0 ## geografische Breite: Sonnenstand wie an einer warmen Küste
const NEIGUNG := 12.0 ## Sonnendeklination, später April
const MITTAG := 12.6
const SONNE := 3.7 ## Lichtstärke bei hoher Sonne

signal lampen_geschaltet(an: bool)

var stunde := 16.5
var minuten_je_tag := 48.0 ## echte Minuten für 24 Stunden
var laeuft := true
var ort: Node3D ## Szene mit env, sun und player
var abend := 0.0 ## 0 Tag, 1 Nacht: Anteil beleuchteter Fenster und Schilder
var hoehe := 45.0 ## Sonnenhöhe in Grad
var belichtung := 1.0
var nass := 0.0 ## Nässe der Straßen, 0..1

var _himmel: ShaderMaterial
var _lampen: Array[Light3D] = []
var _gluehen: Array = [] ## [Material, Stärke bei Tag, Stärke bei Nacht]
var _zuletzt := {}
var _alt := -99.0


func _init(ziel: Node3D) -> void:
	ort = ziel


func _ready() -> void:
	var e: Environment = ort.env.environment
	_himmel = ShaderMaterial.new()
	_himmel.shader = load("res://src/shaders/himmel.gdshader")
	var t := NoiseTexture2D.new()
	t.width = 1024
	t.height = 1024
	var n := FastNoiseLite.new()
	n.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	n.frequency = 0.006
	n.fractal_octaves = 7
	n.fractal_gain = 0.52
	n.seed = 11
	t.noise = n
	t.seamless = true
	t.seamless_blend_skirt = 0.3
	t.generate_mipmaps = true
	_himmel.set_shader_parameter("t_wolke", t)
	var s := Sky.new()
	s.sky_material = _himmel
	s.radiance_size = Sky.RADIANCE_SIZE_128
	s.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	e.sky = s
	e.sky_rotation = Vector3.ZERO
	e.background_energy_multiplier = 1.0
	e.ambient_light_energy = 1.7 # Licht aus dem ganzen Himmel, sonst werden die Straßenschluchten schwarz
	stelle(stunde)


## Lampe, die in der Dämmerung angeht. watt: Lichtstärke bei Nacht.
func lampe(l: Light3D, watt: float) -> void:
	l.set_meta("watt", watt)
	l.set_meta("versatz", fposmod(absf(l.position.x) * 0.137 + absf(l.position.z) * 0.071, 1.0))
	l.light_energy = 0.0
	l.visible = false
	_lampen.append(l)
	_zuletzt.erase("lampe")


## Leuchtendes Material mit eigener Stärke bei Tag und Nacht.
func gluehen(m: BaseMaterial3D, tag: float, nacht: float) -> void:
	m.emission_energy_multiplier = tag
	_gluehen.append([m, tag, nacht])
	_zuletzt.erase("lampe")


## Springt auf eine Uhrzeit.
func stelle(h: float) -> void:
	stunde = fposmod(h, 24.0)
	_alt = -99.0
	_zuletzt.clear()
	_stellen()


func uhr() -> String:
	return "%02d:%02d" % [int(stunde), int(fposmod(stunde, 1.0) * 60.0)]


func _unhandled_key_input(e: InputEvent) -> void:
	if not (e is InputEventKey and e.pressed):
		return
	match (e as InputEventKey).physical_keycode:
		KEY_T:
			if not e.is_echo():
				laeuft = not laeuft
		KEY_PAGEUP:
			stelle(stunde + 0.5)
		KEY_PAGEDOWN:
			stelle(stunde - 0.5)


func _process(dt: float) -> void:
	if laeuft:
		stunde = fposmod(stunde + dt * 24.0 / (minuten_je_tag * 60.0), 24.0)
		_stellen()


## Richtung zur Sonne (Osten +x, Süden +z).
static func sonnenrichtung(h: float) -> Vector3:
	var w := deg_to_rad((h - MITTAG) * 15.0)
	var b := deg_to_rad(BREITE)
	var d := deg_to_rad(NEIGUNG)
	return Vector3(-cos(d) * sin(w), sin(b) * sin(d) + cos(b) * cos(d) * cos(w), sin(b) * cos(d) * cos(w) - cos(b) * sin(d)).normalized()


## Was von der Sonne durch die Luft kommt, je Farbe; bei tiefem Stand rot.
static func sonnenfarbe(grad: float) -> Color:
	var g := maxf(grad, -0.8)
	var masse := 1.0 / (sin(deg_to_rad(maxf(g, 0.0))) + 0.15 * pow(maxf(g, 0.0) + 3.885, -1.253))
	return Color(exp(-0.055 * masse), exp(-0.128 * masse), exp(-0.290 * masse))


func _stellen() -> void:
	var s := sonnenrichtung(stunde)
	hoehe = rad_to_deg(asin(s.y))
	var mond := sonnenrichtung(stunde + 11.2)
	mond = Vector3(mond.x, mond.y * 0.8 + 0.12, mond.z * 0.7 + 0.35).normalized()
	var nacht := smoothstep(0.5, -9.0, hoehe)
	abend = smoothstep(9.0, -4.0, hoehe)
	var sun: DirectionalLight3D = ort.sun
	var bei_tag := smoothstep(-0.7, 4.0, hoehe)
	if hoehe > -0.9:
		var f := sonnenfarbe(hoehe)
		var hell := maxf(f.r, 0.001)
		sun.light_color = Color(1.0, f.g / hell, f.b / hell).lerp(Color.WHITE, 0.10)
		sun.light_energy = SONNE * f.r / 0.94 * bei_tag
		sun.light_angular_distance = 0.5
		_richte(sun, s)
	else:
		sun.light_color = Color(0.62, 0.74, 1.0)
		sun.light_angular_distance = 0.0 # Mondschatten sind zu schwach für teure weiche Ränder
		sun.light_energy = 0.085 * smoothstep(-5.0, -11.0, hoehe) * smoothstep(0.02, 0.2, mond.y)
		_richte(sun, mond)
	sun.visible = sun.light_energy > 0.001
	# Himmel und Dunst folgen in kleinen Schritten, sonst müsste die Himmelskugel in jedem Bild neu gerechnet werden
	if absf(stunde - _alt) < 0.012:
		return
	_alt = stunde
	var e: Environment = ort.env.environment
	_himmel.set_shader_parameter("sonne", s)
	_himmel.set_shader_parameter("mond", mond)
	_himmel.set_shader_parameter("nacht", nacht)
	_himmel.set_shader_parameter("zug", Vector2(stunde * 0.55, stunde * 0.2))
	var warm := smoothstep(16.0, 1.0, hoehe) * smoothstep(-6.0, 1.0, hoehe)
	var tag := smoothstep(-6.0, 14.0, hoehe)
	e.fog_light_color = Color(0.020, 0.021, 0.030).lerp(Color(0.60, 0.70, 0.82), tag).lerp(Color(0.95, 0.56, 0.32), warm * 0.55)
	e.fog_light_energy = lerpf(1.0, 0.9, tag)
	e.fog_sun_scatter = 0.10 + 0.22 * warm
	# Belichtung: das Auge gewöhnt sich an die Dunkelheit, aber die Nacht bleibt Nacht
	belichtung = lerpf(lerpf(2.1, 1.5, smoothstep(-10.0, -3.0, hoehe)), 0.78, smoothstep(-3.0, 13.0, hoehe))
	e.glow_intensity = lerpf(0.30, 0.62, abend)
	e.glow_bloom = lerpf(0.01, 0.05, abend)
	e.glow_hdr_threshold = 1.0
	e.adjustment_saturation = lerpf(1.08, 1.12, warm)
	if ort.player and ort.player.eye.attributes:
		(ort.player.eye.attributes as CameraAttributesPractical).auto_exposure_scale = lerpf(0.42, 0.20, nacht)
	_schalten(e, nacht, warm, tag)


func _richte(l: DirectionalLight3D, s: Vector3) -> void:
	l.look_at_from_position(s * 50.0, Vector3.ZERO, Vector3.UP if absf(s.y) < 0.99 else Vector3.RIGHT)


## Lampen, Fenster und Schilder. Jede Lampe springt zu ihrer eigenen Zeit an.
func _schalten(_e: Environment, nacht: float, warm: float, tag: float) -> void:
	var war: float = _zuletzt.get("lampe", -1.0)
	var stand := smoothstep(5.0, 0.5, hoehe)
	if absf(stand - war) > 0.004:
		_zuletzt.lampe = stand
		for l in _lampen:
			var v: float = l.get_meta("versatz")
			l.light_energy = float(l.get_meta("watt")) * smoothstep(v * 0.7, v * 0.7 + 0.12, stand)
			l.visible = l.light_energy > 0.01
			l.set_meta("an", l.visible)
		for g: Array in _gluehen:
			(g[0] as BaseMaterial3D).emission_energy_multiplier = lerpf(g[1], g[2], stand)
		if war < 0.0 or (stand > 0.5) != (war > 0.5):
			lampen_geschaltet.emit(stand > 0.5)
	var ton := Color(0.012, 0.016, 0.030).lerp(Color(0.92, 0.98, 1.05), tag).lerp(Color(1.05, 0.62, 0.40), warm * 0.6)
	var bild := [abend, ton]
	if not _zuletzt.has("glas") or absf(_zuletzt.glas[0] - abend) > 0.003 or absf((_zuletzt.glas[1] as Color).r - ton.r) > 0.004:
		_zuletzt.glas = bild
		StadtMaterials.daemmerung(abend, ton)
