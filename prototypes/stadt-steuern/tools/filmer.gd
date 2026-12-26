extends RefCounted
## Schreibt beim Abspielen eines Ablaufs 15 Bilder je Spielsekunde: <ordner>/<szene>/%04d.jpg. Braucht --fixed-fps 60.
## Zwischen den Bildern wird nicht gezeichnet. Ohne Bildschirm (--headless) zählt er nur, so lässt sich ein Ablauf schnell proben.

var jedes := int(OS.get_environment("TAKT")) if OS.has_environment("TAKT") else 4 ## jedes vierte Bild der 60 je Sekunde; TAKT=40 für eine Vorschau

var baum: SceneTree
var ordner := ""
var spieler: StadtPlayer
var anzeige := OS.has_environment("ANZEIGE") ## sonst ohne Tasten und Texte, wie im Kino
var szene := "" ## leer = nicht aufnehmen
var n := 0
var trocken := DisplayServer.get_name() == "headless"
var _i := 0


func _init(t: SceneTree, wohin: String) -> void:
	baum = t
	ordner = wohin
	var g := OS.get_environment("B")
	baum.root.size = Vector2i(int(g), int(g) * 9 / 16) if g != "" else Vector2i(1280, 720)
	RenderingServer.render_loop_enabled = trocken


## Einstellungen für die Aufnahme ohne Grafikkarte: feste Belichtung, kleinere Schatten.
func einrichten(p: StadtPlayer, hell := 0.8) -> void:
	baum.root.msaa_3d = Viewport.MSAA_DISABLED
	baum.root.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA
	spieler = p
	baum.root.scaling_3d_scale = 0.8 # Anzeige bleibt scharf, das Bild rechnet ein Drittel schneller
	RenderingServer.directional_shadow_atlas_set_size(2048, true)
	baum.root.positional_shadow_atlas_size = 2048
	p.eye.attributes = CameraAttributesPractical.new()
	p.eye.attributes.exposure_multiplier = hell
	p.ich_sicht(false)


func los(name_: String) -> void:
	szene = name_
	n = 0
	_i = 0
	if spieler and not anzeige:
		spieler.hud.visible = false
	DirAccess.make_dir_recursive_absolute("%s/%s" % [ordner, name_])
	if not trocken: # Schatten und Sonden setzen sich
		RenderingServer.render_loop_enabled = true
		for i in 6:
			await baum.process_frame
		RenderingServer.render_loop_enabled = false


func halt() -> void:
	if szene != "":
		print("Szene %s: %d Bilder, %.1f s" % [szene, n, _i / 60.0])
	szene = ""


## Nach jedem Physikschritt rufen.
func takt() -> void:
	if szene == "":
		return
	_i += 1
	if _i % jedes != 0:
		return
	if not trocken:
		RenderingServer.render_loop_enabled = true
		await RenderingServer.frame_post_draw
		baum.root.get_texture().get_image().save_jpg("%s/%s/%04d.jpg" % [ordner, szene, n], 0.92)
		RenderingServer.render_loop_enabled = false
	n += 1
