extends SceneTree
## Prüfbilder des Stützpunkts: godot -s tools/milstuetzschau.gd -- <ausgabe> <uhrzeit> "x,y,z,zx,zy,zz,fov" …
## Ohne Kameras: die festen Prüfpunkte aus FEST. LISTE=1 nennt Bildzeit, Zeichenaufrufe und Dreiecke.
const FEST := {
	"tor": [[196, 1.7, 5.5], [150, 3.2, -1.5], 62], "luft": [[205, 85, 150], [10, 0, -20], 58], "vorfeld": [[-50, 1.7, 20], [-24, 1.6, -60], 66],
	"halle": [[-84, 1.7, -108], [-125, 2.5, -126], 66], "halle_innen": [[-104, 1.7, -137], [-128, 2.0, -121], 72, 1.9], "stab": [[80, 1.7, -8], [112, 4.0, -36], 66],
	"antreten": [[40, 1.7, -40], [26, 1.2, -58], 60], "zelte": [[4, 1.7, 56], [32, 1.4, 50], 66], "munition": [[84, 1.7, 162], [112, 1.8, 140], 66],
	"gelaende": [[-50, 2.4, 142], [-92, 1.6, 184], 62], "hindernis": [[24, 1.7, -96], [34, 1.6, -140], 64], "tank": [[132, 1.7, 62], [108, 2.0, 46], 66],
	"kantine": [[122.5, 2.2, -187.6], [100, 1.1, -192], 72, 3.0], "stube": [[89.6, 2.15, -84.9], [86.0, 1.1, -81.4], 78, 3.2], "buero": [[97.6, 2.15, -35.0], [94.2, 1.2, -31.6], 76, 3.2],
	"boden": [[-60, 1.7, -30], [-52, 0, -36], 62], "wache": [[158, 1.7, 1.5], [146, 1.9, 8.0], 66]}
var bild := 0
var out := ""
var cams: Array = []
var cam: Camera3D
var szene: Node3D
var stunde := 15.5
var warte := 4
var gross := Vector2i.ZERO
var namen: Array = []
var t0 := 0


func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[0]
	stunde = float(a[1])
	for s: String in a.slice(2):
		if FEST.has(s):
			namen.append(s)
			cams.append(FEST[s])
		elif s == "alle":
			for k: String in FEST:
				namen.append(k)
				cams.append(FEST[k])
		else:
			var f := s.split_floats(",")
			namen.append(str(cams.size()))
			cams.append([[f[0], f[1], f[2]], [f[3], f[4], f[5]], f[6], f[7] if f.size() > 7 else 1.0])
	t0 = Time.get_ticks_msec()
	szene = (load("res://src/militaer.tscn") as PackedScene).instantiate() as Node3D
	root.add_child(szene)
	cam = Camera3D.new()
	cam.far = 4500.0
	root.add_child(cam)
	if OS.has_environment("SCHNELL"): # nur für die eigene Durchsicht
		root.msaa_3d = Viewport.MSAA_DISABLED
		RenderingServer.directional_shadow_atlas_set_size(2048, true)
		root.positional_shadow_atlas_size = 2048
		var e: Environment = szene.env.environment
		e.ssao_enabled = false
		e.ssil_enabled = false
		e.ssr_enabled = false
		e.glow_enabled = false


func _stelle(c: Array) -> void:
	if cam.attributes:
		cam.attributes.exposure_multiplier = (c[3] if c.size() > 3 else 1.0) * float(OS.get_environment("BEL") if OS.has_environment("BEL") else "0.5")
	cam.fov = c[2]
	cam.look_at_from_position(Vector3(c[0][0], c[0][1], c[0][2]), Vector3(c[1][0], c[1][1], c[1][2]))


func _process(_d: float) -> bool:
	bild += 1
	if bild == 1:
		gross = root.size
		root.size = Vector2i(160, 100)
		print("Aufbau ", Time.get_ticks_msec() - t0, " ms")
		cam.make_current()
		cam.attributes = szene.player.eye.attributes
		cam.attributes = CameraAttributesPractical.new() # feste Belichtung, damit Bilder vergleichbar sind
		szene.zeit.laeuft = false
		szene.zeit.stelle(stunde)
		szene.player.set_physics_process(false)
		szene.player.set_process(false)
		for l in szene.find_children("*", "CanvasLayer", true, false):
			l.visible = false
	if bild < 40:
		_stelle(cams[0])
		return false
	var i := (bild - 40) / warte
	if i >= cams.size():
		OS.kill(OS.get_process_id()) # das geordnete Abräumen dauert mit Softwaregrafik Minuten
		return true
	_stelle(cams[i])
	var k := (bild - 40) % warte
	if k == warte - 2:
		root.size = gross
	if k == warte - 1:
		root.get_texture().get_image().save_jpg("%s_%d.jpg" % [out, i], 0.9)
		print(namen[i], " Aufrufe ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " Dreiecke ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
		root.size = Vector2i(160, 100)
	return false
