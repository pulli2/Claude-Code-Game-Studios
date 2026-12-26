class_name BerglandSzene
extends Node3D
## Bergland zum Begehen (src/bergland.tscn, mit F6 starten): Figur am Dorfplatz, Bildrate und Zeichenlast oben links.
## F1 springt der Reihe nach zu den Messpunkten.

const PUNKTE := [Vector2(2790, -745), Vector2(3223, -575), Vector2(3010, -560), Vector2(2952, -873)]
var gelaende: Terrain3D
var figur: StadtPlayer
var _text: Label
var _punkt := 0


func _ready() -> void:
	gelaende = Bergland.neu()
	figur = BahnSpieler.new()
	add_child(figur)
	figur.eye.far = 9000.0
	add_child(gelaende)
	gelaende.set_camera(figur.eye)
	gelaende.collision_target = figur
	add_child(Baumkoerper.neu(gelaende, figur))
	add_child(Skigebiet.neu(gelaende))
	licht(self)
	_text = Label.new()
	_text.position = Vector2(16, 12)
	var c := CanvasLayer.new()
	c.add_child(_text)
	add_child(c)
	_springe()


func _springe() -> void:
	var p: Vector2 = PUNKTE[_punkt]
	figur.velocity = Vector3.ZERO
	figur.position = Vector3(p.x, Bergland.hoehe(gelaende, p.x, p.y) + 0.4, p.y)
	figur.rotation.y = -PI / 2.0 # Blick bergauf (+x)


func _unhandled_key_input(e: InputEvent) -> void:
	if e.is_pressed() and (e as InputEventKey).keycode == KEY_F1:
		_punkt = (_punkt + 1) % PUNKTE.size()
		_springe()


func _process(_d: float) -> void:
	_text.text = "%d Bilder/s   %d Zeichenaufrufe   %.1f Mio. Dreiecke   Punkt %d (F1 weiter)" % [Engine.get_frames_per_second(), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, _punkt + 1]


## Wintersonne, Himmel und Dunst.
static func licht(ziel: Node) -> void:
	var s := DirectionalLight3D.new()
	s.rotation_degrees = Vector3(-34, 62, 0)
	s.light_color = Color(1.0, 0.95, 0.87)
	s.light_energy = 1.9
	s.light_angular_distance = 0.5
	s.shadow_enabled = true
	s.directional_shadow_max_distance = 450.0
	ziel.add_child(s)
	var e := Environment.new()
	var h := PanoramaSkyMaterial.new()
	h.panorama = load("res://assets/berge/kloofendal_43d_clear_puresky_4k.hdr")
	e.sky = Sky.new()
	e.sky.sky_material = h
	e.background_mode = Environment.BG_SKY
	e.background_energy_multiplier = 0.9
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.fog_enabled = true
	e.fog_mode = Environment.FOG_MODE_DEPTH
	e.fog_depth_begin = 500.0
	e.fog_depth_end = 9000.0
	e.fog_density = 0.55
	e.fog_light_color = Color(0.62, 0.72, 0.86)
	e.fog_sky_affect = 0.0
	var w := WorldEnvironment.new()
	w.environment = e
	ziel.add_child(w)
