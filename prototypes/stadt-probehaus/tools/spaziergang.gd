extends SceneTree
## Film aus der Sicht hinter der Schulter: eine Figur geht vom Brunnen am Café vorbei, über den Zebrastreifen und die Allee entlang.
## godot --fixed-fps 24 -s tools/spaziergang.gd -- <ordner> <breite> <von-bis Bilder> [jedes n-te]
## Bilder vor "von" laufen ohne Zeichnen durch, so lässt sich ein abgebrochener Film fortsetzen. Breite 0: nur Zeitplan.
const FPS := 24
const FIGUR := "m_shirt"
const WEG := [[-5.2, 23.0], [-4.9, 14.0], [-4.9, 4.0], [-5.4, -2.6], [-7.4, -8.6], [-9.0, -13.6], [-9.0, -16.6, -0.14], [-9.0, -29.4, -0.14], [-9.0, -31.6], [-10.0, -34.6], [-15.0, -35.4], [-24.0, -35.4], [-52.0, -35.0]]
const UHR := [18.45, 20.9] ## Beginn und Ende

func _init() -> void: _go.call_deferred()

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var breite := int(a[1])
	var von := int(a[2].get_slice("-", 0))
	var bis := int(a[2].get_slice("-", 1))
	var takt := int(a[3]) if a.size() > 3 else 1
	var gesamt := 52 * FPS
	var s := (load("res://src/zentrum.tscn") as PackedScene).instantiate() as StadtZentrum
	root.add_child(s)
	s.zeit.laeuft = false
	s.player.process_mode = Node.PROCESS_MODE_DISABLED
	var e: Environment = s.env.environment
	RenderingServer.render_loop_enabled = false
	var p := PackedVector3Array()
	for q: Array in WEG: p.append(s.v(q[0], q[1], q[2] if q.size() > 2 else StadtPlatz.G))
	var leute := s.platz.leute
	var w := leute.geht(FIGUR, p, 0.0, false, 0.0, 1)
	w.eile = 1.28
	s.platz.verkehr.fussgaenger.append(w.node)
	var kam := Camera3D.new()
	kam.near = 0.06
	kam.far = 4500.0
	kam.fov = 60.0
	root.add_child(kam)
	kam.make_current()
	var raum := s.get_world_3d().direct_space_state
	var ruhig: Vector3 = w.node.position
	var dreh: float = w.node.rotation.y
	root.size = Vector2i(384, 216)
	var warm := false
	for n in mini(bis, gesamt):
		await process_frame
		var t := float(n) / FPS
		var nd := w.node as Node3D
		ruhig = ruhig.lerp(nd.position, 1.0 - exp(-7.0 / FPS))
		dreh = lerp_angle(dreh, nd.rotation.y, 1.0 - exp(-1.7 / FPS))
		var blick := dreh + deg_to_rad(9.0 * sin(t * 0.21) - 3.0)
		var f := Vector3(sin(blick), 0, cos(blick))
		var rechts := Vector3(-f.z, 0, f.x)
		var schulter := ruhig + Vector3.UP * 1.62 + rechts * 0.50
		var ziel := schulter - f * 3.25 + Vector3.UP * (0.24 + 0.05 * sin(t * 0.5))
		var ray := PhysicsRayQueryParameters3D.create(schulter, ziel, 1)
		var hit := raum.intersect_ray(ray)
		if hit and not leute.is_ancestor_of(hit.collider): ziel = hit.position + (schulter - ziel).normalized() * 0.15
		kam.look_at_from_position(ziel, schulter + f * 6.0 - Vector3.UP * 0.25)
		s.zeit.stunde = lerpf(UHR[0], UHR[1], smoothstep(0.0, 1.0, t / 52.0))
		s.zeit._stellen()
		e.tonemap_exposure = s.zeit.belichtung
		if breite == 0:
			if n % 48 == 0: print("%5.1f s  %s  Figur %s  geht %.2f  Kamera %s%s" % [t, s.zeit.uhr(), nd.position.snappedf(0.1), w.ist, ziel.snappedf(0.1), "  nah" if hit else ""])
			continue
		if n < von or (n - von) % takt: continue
		if not warm:
			warm = true
			for i in 12: RenderingServer.force_draw(false)
			root.size = Vector2i(breite, breite * 9 / 16)
			RenderingServer.force_draw(false)
		var t0 := Time.get_ticks_msec()
		RenderingServer.force_draw(false, 1.0 / FPS)
		root.get_texture().get_image().save_jpg("%s/f_%05d.jpg" % [a[0], n], 0.95)
		print("Bild %d  %d ms" % [n, Time.get_ticks_msec() - t0])
	print("fertig")
	quit()
