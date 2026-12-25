extends SceneTree
## Film aus der Sicht hinter der Schulter: eine Figur geht vom Brunnen am Café vorbei, über den Zebrastreifen und die Allee entlang.
## godot --fixed-fps 24 -s tools/spaziergang.gd -- <ordner> <breite> <von-bis Bilder> [jedes n-te]
## Bilder vor "von" laufen ohne Zeichnen durch, so lässt sich ein abgebrochener Film fortsetzen. Breite 0: nur Zeitplan.
const FPS := 24
const FIGUR := "m_shirt"
const WEG := [[-6.0, 23.0], [-5.9, 14.0], [-5.9, 4.0], [-5.8, -2.6], [-7.4, -8.6], [-9.5, -13.6], [-9.9, -16.6, -0.14], [-9.9, -29.4, -0.14], [-10.0, -31.6], [-10.8, -34.6], [-15.0, -35.4], [-24.0, -35.4], [-52.0, -35.0]]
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
	e.sky.process_mode = Sky.PROCESS_MODE_QUALITY # Himmelslicht in jedem Schritt vollständig, sonst hinkt es der gerafften Zeit nach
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
	# Der Film entsteht ohne Grafikkarte: feine Netze und Schatten nur dort, wo man sie bei Gehtempo sieht
	root.mesh_lod_threshold = 3.0
	for l: OmniLight3D in s.find_children("*", "OmniLight3D", true, false):
		l.light_size = 0.0
		if l.shadow_enabled:
			l.distance_fade_shadow = 10.0
			l.distance_fade_length = 5.0
	s.sun.directional_shadow_max_distance = 65.0
	s.sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	for m: MeshInstance3D in s.find_children("LOD?", "MeshInstance3D", true, false):
		var stufe := String(m.name).right(1).to_int()
		if (m.get_parent().get_node("LOD0") as MeshInstance3D).get_aabb().size.y > 5.0:
			m.visibility_range_begin = [0.0, 8.0, 28.0][stufe]
			m.visibility_range_end = [8.0, 28.0, 0.0][stufe]
	_entruempeln(s, p, von)
	var plan := {"dauer": gesamt / float(FPS), "brunnen": [], "schritte": [], "autos": {}, "fuss": [9.0, 9.0], "sinkt": [false, false]}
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
		s.sun.light_angular_distance = 0.0 # weiche Schattenränder nach Abstand kosten ohne Grafikkarte zwölf Sekunden je Bild
		if s.zeit.hoehe < 0.72: # die letzten Strahlen und das schwache Mondlicht ohne Schatten
			s.sun.shadow_enabled = false
			if s.zeit.hoehe > -0.9: s.sun.light_energy *= smoothstep(0.35, 0.72, s.zeit.hoehe) * 0.6
		e.tonemap_exposure = s.zeit.belichtung * lerpf(1.22, 1.0, smoothstep(18.8, 20.0, s.zeit.stunde))
		if breite == 0:
			for o: Dictionary in leute.leute:
				var ab := (o.node as Node3D).global_position
				if o != w and Vector2(ab.x - ziel.x, ab.z - ziel.z).length() < 0.75: print("nah an der Kamera: %.1f s" % t)
			_hoere(t, nd, kam, s, plan)
			if n % 48 == 0: print("%5.1f s  %s  Figur %s  geht %.2f  Kamera %s%s" % [t, s.zeit.uhr(), nd.position.snappedf(0.1), w.ist, ziel.snappedf(0.1), "  nah" if hit else ""])
			continue
		if n < von or (n - von) % takt: continue
		if not warm:
			warm = true
			for i in 4: RenderingServer.force_draw(false)
			root.size = Vector2i(breite, breite * 9 / 16)
			RenderingServer.force_draw(false)
		var t0 := Time.get_ticks_msec()
		RenderingServer.force_draw(true, 1.0 / FPS)
		root.get_texture().get_image().save_jpg("%s/f_%05d.jpg" % [a[0], n], 0.95)
		print("Bild %d  %d ms" % [n, Time.get_ticks_msec() - t0])
	if breite == 0:
		plan.autos = plan.autos.values()
		FileAccess.open("%s/zeitplan.json" % a[0], FileAccess.WRITE).store_string(JSON.stringify(plan))
	print("fertig")
	quit()


## Nimmt vor dem ersten Bild alles heraus, was vom Weg aus nie zu sehen ist: spart Gigabytes an Schattiererprogrammen.
func _entruempeln(s: StadtZentrum, weg: PackedVector3Array, von: int) -> void:
	# Wo die Kamera bei Bild "von" steht (Norden = +y): was dann hinter ihr liegt, kommt nicht mehr ins Bild
	var norden := INF
	for q: Vector2 in [Vector2(340, 4.5), Vector2(480, -4.0), Vector2(620, -12.6), Vector2(860, -22.0)]:
		if von >= q.x: norden = q.y + 4.0
	var orte := PackedVector3Array()
	for i in weg.size() - 1:
		for k in 8: orte.append(weg[i].lerp(weg[i + 1], k / 8.0))
	var weg_n := 0
	var alle := s.find_children("*", "GeometryInstance3D", true, false)
	for g: GeometryInstance3D in alle:
		var weit := INF
		var a := g.global_transform * g.get_aabb()
		for q in orte:
			weit = minf(weit, q.distance_to(q.clamp(a.position, a.end)))
		var groesse := a.size.length()
		if not g.is_visible_in_tree() and not g is Label3D and weit > 60.0 or g.visibility_range_end > 0.0 and weit > g.visibility_range_end + 4.0 or groesse < 2.5 and weit > 70.0 or (-a.end.z > norden and a.position.x > -40.0):
			if g.get_child_count() == 0 and not s.platz.leute.is_ancestor_of(g) and not s.platz.verkehr.is_ancestor_of(g):
				g.free()
				weg_n += 1
	print("entrümpelt: %d von %d" % [weg_n, alle.size()])


## Zeitplan für den Ton: wann ein Fuß aufsetzt, wie weit Brunnen und Autos entfernt sind (Seite -1 links bis 1 rechts).
func _hoere(t: float, figur: Node3D, kam: Camera3D, s: StadtZentrum, plan: Dictionary) -> void:
	var k := figur.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	for i in 2:
		var y := k.get_bone_global_pose(k.find_bone(["foot_L", "foot_R"][i])).origin.y
		if y > plan.fuss[i] + 0.0005 and plan.sinkt[i]: plan.schritte.append(snappedf(t, 0.001))
		plan.sinkt[i] = y < plan.fuss[i] - 0.0005 or (plan.sinkt[i] and y <= plan.fuss[i] + 0.0005)
		plan.fuss[i] = y
	var b := kam.global_transform.affine_inverse() * s.v(-1.5, clampf(-kam.global_position.z, 10.0, 24.0), 0.6)
	plan.brunnen.append([t, b.length(), clampf(b.normalized().x, -1.0, 1.0)])
	var i := 0
	for w: Dictionary in s.platz.verkehr.wagen:
		var d := kam.global_transform.affine_inverse() * (w.node as Node3D).global_position
		if d.length() < 70.0: plan.autos.get_or_add(i, []).append([t, d.length(), clampf(d.normalized().x, -0.9, 0.9), float(w.v)])
		i += 1
