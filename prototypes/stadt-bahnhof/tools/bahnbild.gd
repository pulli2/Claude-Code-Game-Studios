extends SceneTree
## Prüfbilder des Bahnhofs von festen oder freien Punkten: godot -s tools/bahnbild.gd -- <ordner> <breite> <punkt> …
## Punkt: Name aus PUNKTE oder name:x:y:z:zielx:ziely:zielz[:öffnung[:sekunden]] in Bahnhofskoordinaten.

const PUNKTE := {
	"vorplatz": [-26, -34, 2.2, 4, 0, 9, 66], "halle": [0, 1.6, 1.7, 0, 20, 6.2, 76], "halle_oben": [-9, 18.3, 7.7, 5, 2, 5, 80],
}


func _init() -> void:
	_go.call_deferred()


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var w := int(a[1])
	root.size = Vector2i(w, w * 9 / 16)
	var t0 := Time.get_ticks_msec()
	var s := (load("res://src/bahnhof.tscn") as PackedScene).instantiate() as StadtBahnhof
	root.add_child(s)
	print("aufgebaut in ", Time.get_ticks_msec() - t0, " ms")
	var cam := Camera3D.new()
	cam.far = 4000.0
	cam.attributes = s._exposure()
	cam.attributes.auto_exposure_speed = 25.0 # mit --fixed-fps 30 in wenigen Bildern eingeschwungen
	s.add_child(cam)
	cam.make_current()
	for i in 4:
		await process_frame
	s.spieler.hud.visible = false
	for p in a.slice(2):
		var q: Array = [p.get_slice(":", 0)] + (Array(p.split(":")).slice(1).map(func(t: String) -> float: return float(t)) if ":" in p else PUNKTE[p])
		cam.position = s.v(q[1], q[2], q[3])
		var ziel := s.v(q[4], q[5], q[6])
		cam.look_at(ziel, Vector3.UP if absf((ziel - cam.position).normalized().y) < 0.99 else Vector3.FORWARD)
		cam.fov = q[7] if q.size() > 7 else 70.0
		for i in 5:
			await process_frame
		root.get_viewport().get_texture().get_image().save_png("%s/%s.png" % [a[0], q[0]])
	quit()
