extends SceneTree
## Film mit Remy von hinten, gespielt über echte Tastendrücke: rennt den Gehweg entlang, springt, geht zur Cafétür, öffnet sie und geht hinein.
## Probelauf ohne Bild: godot --headless --fixed-fps 24 -s tools/remy_film.gd
## Film: godot --fixed-fps 24 -s tools/remy_film.gd -- <ordner> <breite> [von-bis Bilder]; dann ffmpeg -framerate 24 -i f_%05d.jpg …
## Bilder außerhalb des Bereichs laufen ohne Zeichnen durch, so lässt sich ein abgebrochener Film fortsetzen.

## ["dreh", Grad, s] Kamera um Remy drehen, ["geh", x, y, rennen] mit W zum Punkt lenken, ["taste", Taste], ["warte", s], ["blick", x, y, z] Kamera auf einen Punkt richten
const START := [27.0, -2.3, 90.0] ## x, y, Kamerarichtung in Grad
const ABLAUF := [["warte", 0.8], ["dreh", -150.0, 0.01], ["dreh", 150.0, 2.6], ["geh", 23.6, -2.3, false], ["geh", 16.5, -2.2, true], ["taste", KEY_SPACE],
	["geh", 9.6, -2.7, true], ["geh", 6.3, -1.3, false], ["blick", 6.35, 0.17, 1.2], ["taste", KEY_E], ["warte", 0.9], ["geh", 6.2, 1.4, false],
	["geh", 6.6, 4.4, false], ["dreh", 130.0, 2.2], ["warte", 0.6]]

var p: StadtPlayer
var ordner := ""
var nr := 0
var von := 0
var bis := 99999


func _init() -> void: _go.call_deferred()


func _go() -> void:
	RenderingServer.render_loop_enabled = false
	var a := OS.get_cmdline_user_args()
	if a:
		ordner = a[0]
		DirAccess.make_dir_recursive_absolute(ordner)
		root.size = Vector2i(int(a[1]), int(a[1]) * 9 / 16)
		if a.size() > 2:
			von = int(a[2].get_slice("-", 0))
			bis = int(a[2].get_slice("-", 1))
	var s: Node = (load("res://src/main.tscn") as PackedScene).instantiate()
	root.add_child(s)
	p = s.player
	p.position = StadtTour.at(["", START[0], START[1]])
	p.rotation.y = deg_to_rad(START[2])
	p.eye.rotation.x = -0.12
	p.ich_sicht(false)
	for i in 24: await process_frame
	p.kamera.springen()
	for q: Array in ABLAUF:
		match q[0]:
			"warte":
				await _bilder(q[1])
			"dreh":
				var n := maxi(1, int(q[2] * 24.0))
				var anfang := p.rotation.y
				for i in n:
					p.rotation.y = anfang + deg_to_rad(q[1]) * smoothstep(0.0, 1.0, (i + 1.0) / n)
					await _bilder(0.0)
			"taste":
				_taste(q[1], true)
				await _bilder(0.0)
				await _bilder(0.0)
				_taste(q[1], false)
			"blick":
				for i in 14:
					var d := StadtTour.at(q) - p.eye.global_position
					p.rotation.y = lerp_angle(p.rotation.y, atan2(-d.x, -d.z), 0.25)
					p.eye.rotation.x = lerpf(p.eye.rotation.x, atan2(d.y, Vector2(d.x, d.z).length()), 0.25)
					await _bilder(0.0)
			"geh":
				await _geh(q)
		print("Bild %d nach %s: %s, Kamera %.2f m" % [nr, q, p.position, p.kamera.abstand])
	print("Bilder gesamt ", nr)
	OS.kill(OS.get_process_id()) # quit() räumt die große Szene unter Software-Vulkan minutenlang ab


func _geh(q: Array) -> void:
	_taste(KEY_W, true)
	_taste(KEY_SHIFT, q[3])
	var ziel := StadtTour.at([0, q[1], q[2]])
	for i in 400:
		var d := (ziel - p.position) * Vector3(1, 0, 1)
		if d.length() < (0.6 if q[3] else 0.25):
			break
		p.rotation.y = lerp_angle(p.rotation.y, atan2(-d.x, -d.z), 0.16)
		p.eye.rotation.x = lerpf(p.eye.rotation.x, -0.12, 0.08)
		await _bilder(0.0)
	_taste(KEY_W, false)
	_taste(KEY_SHIFT, false)


func _taste(k: Key, an: bool) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = k
	e.keycode = k
	e.pressed = an
	Input.parse_input_event(e)


## Läuft mindestens ein Bild weiter und speichert jedes Bild im gewünschten Bereich.
func _bilder(sek: float) -> void:
	for i in maxi(1, int(sek * 24.0)):
		await process_frame
		if ordner and nr >= von and nr < bis:
			RenderingServer.force_draw(false, 1.0 / 24.0)
			root.get_texture().get_image().save_jpg("%s/f_%05d.jpg" % [ordner, nr], 0.92)
		nr += 1
