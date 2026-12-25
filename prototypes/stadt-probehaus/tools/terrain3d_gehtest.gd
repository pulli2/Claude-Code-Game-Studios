extends SceneTree
## Geht mit der Spielfigur über das Bergland und prüft, dass sie auf dem Gelände bleibt: godot --headless -s tools/terrain3d_gehtest.gd

const WEGE := { ## Start und Ziel (Welt x, z)
	"dorfplatz": [[2790, -745], [2810, -725]],
	"piste blau": [[2952, -873], [2937, -889]],
	"wald": [[3010, -560], [3025, -548]],
	"grenze zweier gebiete": [[3064, -700], [3080, -700]],
	"einschnitt der ringstrasse": [[2424, -1182], [2436, -1190]],
	"flussufer": [[2300, 1424], [2300, 1452]],
}


func _init() -> void: _go.call_deferred()
func _go() -> void:
	var t := Bergland.neu()
	root.add_child(t)
	var fehler := 0
	var p := StadtPlayer.new()
	root.add_child(p)
	t.set_camera(p.eye)
	t.collision_target = p
	for n: String in WEGE:
		var a := Vector3(WEGE[n][0][0], 0, WEGE[n][0][1])
		var b := Vector3(WEGE[n][1][0], 0, WEGE[n][1][1])
		p.position = a + Vector3.UP * (Bergland.hoehe(t, a.x, a.z) + 0.3)
		p.velocity = Vector3.ZERO
		p.auto_dir = Vector3.ZERO
		for i in 30: await physics_frame
		p.auto_dir = (b - a).normalized()
		var weit := 0.0
		var i := 0
		while i < 900 and Vector2(p.position.x - b.x, p.position.z - b.z).length() > 0.6:
			await physics_frame
			i += 1
			weit = maxf(weit, absf(p.position.y - Bergland.hoehe(t, p.position.x, p.position.z)))
		var rest := Vector2(p.position.x - b.x, p.position.z - b.z).length()
		var ok := rest <= 0.6 and weit < 0.5
		fehler += 0 if ok else 1
		print("%s: %s, Rest %.1f m, größter Abstand zum Boden %.2f m, %.1f s" % [n, "ok" if ok else "FEHLER", rest, weit, i / 60.0])
	print("FEHLER ", fehler)
	OS.kill(OS.get_process_id())
