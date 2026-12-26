extends SceneTree
## Film hinter der Schulter: Eine Figur sieht sich vor der Tour Étoile um, geht durch die Halle zum Empfang, redet, fährt mit dem
## Aufzug auf die Dachterrasse und schaut über Sunrock City.
## godot --fixed-fps 24 -s tools/turmfilm.gd -- <ordner> <breite> <von-bis Bilder> [jedes n-te]      Breite 0: nur Zeitplan für tools/ton.py
## Bilder vor "von" laufen ohne Zeichnen durch, ein abgebrochener Film lässt sich so fortsetzen.
var FPS := 24.0 ## sechstes Argument; muss zu --fixed-fps passen
const TX := -30.0 ## Mitte des Turms
const Z3 := 118.55 ## Höhe der Terrasse
const EILE := 1.0
## Ablauf: [Art, ...]  geh: Punkte in Stadtmetern; tu: Bewegung, Sekunden, Blickrichtung (Grad, 180 = Norden)
const ABLAUF := [
	["geh", "platz", [[-14.6, -6.1], [-20.0, -5.9], [-24.5, -6.3], [-27.6, -7.4]]],
	["tu", "umsehen", "umschauen", 10.0, 999.0],
	["geh", "eintreten", [[-27.6, -7.4], [-29.4, -5.0], [-30.0, -1.5], [-30.0, 3.5], [-30.2, 9.0], [-31.0, 12.95]]],
	["tu", "reden", "reden", 4.6, 180.0],
	["tu", "antwort", "stehen", 4.8, 180.0],
	["geh", "zum_aufzug", [[-31.0, 12.95], [-32.6, 13.0], [-33.5, 14.6], [-33.2, 16.6], [-31.9, 17.9], [-31.8, 20.1]]],
	["tu", "kabine", "stehen", 3.6, 0.0],
	["oben", "terrasse", [[-32.1, 7.84], [-30.2, 7.84], [-29.0, 7.5], [-28.25, 7.05]]],
	["tu", "ausblick", "stehen", 17.0, 0.0],
]
const UHR := [[0.0, 19.22], [0.30, 19.32], [0.73, 19.45], [1.0, 19.62]] ## Anteil am Film -> Uhrzeit

var s: StadtZentrum
var nd: Node3D
var ap: AnimationPlayer
var kam := Camera3D.new()
var brennweite := 60.0
var seite := false ## fünftes Argument „seite“: nach SEITE_AB Sekunden von der Seite zeigen
const SEITE_AB := 5.4
var teile := [] ## {art, name, von, bis, kurve, clip, blick}
var ruhig := Vector3.ZERO
var dreh := 0.0
var nah := 3.2
var letztes := ""


func _init() -> void: _go.call_deferred()


func _teile(tempo: float) -> float:
	var t := 0.0
	for q: Array in ABLAUF:
		var d := {"art": q[0], "name": q[1], "von": t}
		if q[0] == "tu":
			d.clip = q[2]
			d.blick = q[4]
			t += q[3]
		else:
			var c := Curve3D.new()
			c.bake_interval = 0.1
			var p := PackedVector3Array()
			for o: Array in q[2]: p.append(s.v(o[0], o[1], Z3 if q[0] == "oben" else 0.0))
			for i in p.size():
				var vor := p[maxi(i - 1, 0)]
				var nach := p[mini(i + 1, p.size() - 1)]
				var g := (nach - vor).normalized() * minf(1.2, minf(p[i].distance_to(vor) if i else 9.0, p[i].distance_to(nach) if i < p.size() - 1 else 9.0) * 0.4)
				c.add_point(p[i], -g, g)
			d.kurve = c
			d.warten = 1.7 if q[0] == "oben" else 0.0 # erst öffnen sich die Türen
			t += d.warten + c.get_baked_length() / tempo + 0.45 # Anlaufen und Abbremsen
		d.bis = t
		teile.append(d)
	return t


## Weg nach u Sekunden bei weichem Anlaufen und Abbremsen (je 0,45 s).
func _weg(u: float, tempo: float, laenge: float) -> float:
	var a := 0.45
	var ende := laenge / tempo + a
	u = clampf(u, 0.0, ende)
	if u < a: return tempo * u * u / a * 0.5
	if u > ende - a: return laenge - tempo * (ende - u) * (ende - u) / a * 0.5
	return tempo * (u - a * 0.5)


func _boden(p: Vector3) -> float:
	var r := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.9, p - Vector3.UP * 0.9, 1)
	for i in 4:
		var h := s.get_world_3d().direct_space_state.intersect_ray(r)
		if not h: return p.y
		if s.platz.leute.is_ancestor_of(h.collider):
			r.exclude = r.exclude + [h.rid]
			continue
		return h.position.y
	return p.y


func _teil(t: float) -> Dictionary:
	for d: Dictionary in teile:
		if t < d.bis: return d
	return teile[-1]


func _clip(n: String, weich := 0.35) -> void:
	if letztes != n:
		letztes = n
		ap.play(n, weich)
	ap.speed_scale = EILE if n == "gehen" else 1.0


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var breite := int(a[1])
	var von := int(a[2].get_slice("-", 0))
	var bis := int(a[2].get_slice("-", 1))
	var takt := int(a[3]) if a.size() > 3 else 1
	seite = a.size() > 4 and a[4] == "seite"
	if a.size() > 5: FPS = float(a[5])
	s = (load("res://src/zentrum.tscn") as PackedScene).instantiate() as StadtZentrum
	root.add_child(s)
	s.zeit.laeuft = false
	s.player.process_mode = Node.PROCESS_MODE_DISABLED
	var e: Environment = s.env.environment
	RenderingServer.render_loop_enabled = false
	e.sky.process_mode = Sky.PROCESS_MODE_QUALITY
	var leute := s.platz.leute
	for w: Dictionary in leute.leute.duplicate(): # wer im Portal startet, stünde der Figur im Weg
		var c: Curve3D = w.weg
		if c.get_point_position(0).distance_to(s.v(-30.0, -1.5, 0.0)) < 1.0:
			leute.leute.erase(w)
			s.platz.verkehr.fussgaenger.erase(w.node)
			(w.node as Node3D).queue_free()
	nd = StadtRemy.figur()
	leute.add_child(nd)
	ap = nd.find_children("*", "AnimationPlayer", true, false)[0]
	ap.play("gehen")
	letztes = "gehen"
	var tempo: float = nd.get_meta("tempo") * EILE
	var dauer := _teile(tempo)
	var gesamt := int(dauer * FPS)
	var empfang := leute.steht("f_kostuem", "zuhoeren", s.v(-30.95, 15.3, 0.0), 0.0)
	var ea := empfang.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	leute.steht("m_anzug", "reden", s.v(TX + 9.3, 7.0, Z3), 75.0)
	leute.steht("f_kleid", "zuhoeren", s.v(TX + 10.4, 6.8, Z3), -75.0)
	leute.steht("m_sakko", "handy", s.v(TX + 5.6, 8.0, 0.0), -60.0, 2)
	kam.near = 0.06
	kam.far = 4500.0
	kam.fov = 60.0
	root.add_child(kam)
	kam.make_current()
	root.size = Vector2i(384, 216)
	root.mesh_lod_threshold = 3.0
	for l: OmniLight3D in s.find_children("*", "OmniLight3D", true, false):
		l.light_size = 0.0
		if l.shadow_enabled:
			l.distance_fade_shadow = 10.0
			l.distance_fade_length = 5.0
	s.sun.shadow_enabled = seite
	s.sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	var hallentuer: Array[Movable] = []
	for m: Movable in s.find_children("*", "Movable", true, false):
		if String(m.target.name).contains("hallentuer") and m.global_position.distance_to(s.v(TX, 2.2, 1.0)) < 4.0: hallentuer.append(m)
	var lift: StadtAufzug
	for l: StadtAufzug in s.find_children("*", "StadtAufzug", true, false):
		if l.stops[0].frame.origin.distance_to(s.v(-31.8, 19.0, 0.0)) < 1.0: lift = l
	print("Türen %d, Aufzug %s, Film %.1f s, %d Bilder" % [hallentuer.size(), lift != null, dauer, gesamt])
	for d: Dictionary in teile: print("  %-11s %5.1f bis %5.1f s, Bild %d" % [d.name, d.von, d.bis, d.von * FPS])
	_entruempeln(von, bis)
	var plan := {"dauer": gesamt / float(FPS), "brunnen": [], "schritte": [], "autos": {}, "fuss": [9.0, 9.0], "sinkt": [false, false], "teile": [], "innen": []}
	for d: Dictionary in teile: plan.teile.append([d.name, d.von, d.bis])
	var ereignis := {}
	var einmal := func(k: String, jetzt: bool, tun: Callable) -> void:
		if jetzt and not ereignis.has(k):
			ereignis[k] = true
			tun.call()
	var warm := false
	var vorher := ""
	for n in mini(bis, gesamt):
		await process_frame
		var t := float(n) / FPS
		var d := _teil(t)
		var u: float = t - d.von
		var schnitt: bool = d.name != vorher and d.name in ["terrasse"] or n == 0
		# --- Figur
		if d.art == "tu":
			_clip(d.clip)
			if d.blick < 900.0:
				nd.rotation.y = lerp_angle(nd.rotation.y, deg_to_rad(d.blick), 1.0 - exp(-4.5 / FPS))
		else:
			var c: Curve3D = d.kurve
			var l := c.get_baked_length()
			var w := _weg(u - d.warten, tempo, l)
			var p := c.sample_baked(w, true)
			var r := c.sample_baked(minf(w + 0.25, l)) - c.sample_baked(maxf(w - 0.25, 0.0))
			p.y = _boden(p)
			nd.position = p if schnitt else Vector3(p.x, lerpf(nd.position.y, p.y, 0.4), p.z)
			var ziel := atan2(r.x, r.z)
			nd.rotation.y = ziel if schnitt else lerp_angle(nd.rotation.y, ziel, 1.0 - exp(-7.0 / FPS))
			_clip("stehen" if u < d.warten or w > l - 0.12 else "gehen", 0.3)
			if letztes == "gehen": # beim Anlaufen und Abbremsen laufen auch die Beine langsamer, sonst rutschen die Füße
				ap.speed_scale = EILE * clampf((_weg(u - d.warten + 0.5 / FPS, tempo, l) - _weg(u - d.warten - 0.5 / FPS, tempo, l)) * FPS / tempo, 0.3, 1.0)
		# --- Türen, Empfang, Aufzug
		einmal.call("tuer_auf", d.name == "eintreten" and nd.position.z < 0.9, func() -> void: for m in hallentuer: m.toggle(1.2))
		einmal.call("tuer_zu", nd.position.z < -9.5, func() -> void: for m in hallentuer: m.toggle(1.6))
		einmal.call("frau_hoert", d.name == "reden", func() -> void: ea.play("stehen", 0.4))
		einmal.call("frau_redet", d.name == "antwort" and u > 0.3, func() -> void: ea.play("reden", 0.4))
		einmal.call("frau_fertig", d.name == "zum_aufzug", func() -> void: ea.play("stehen", 0.5))
		einmal.call("lift_auf", d.name == "zum_aufzug" and nd.position.z < -15.2, func() -> void: lift._doors(0, true))
		einmal.call("lift_zu", d.name == "kabine" and u > 1.4, func() -> void: lift._doors(0, false))
		einmal.call("oben_auf", d.name == "terrasse" and u > 0.5, func() -> void: lift._doors(1, true))
		einmal.call("oben_zu", d.name == "ausblick" and u > 1.0, func() -> void: lift._doors(1, false))
		for k: String in ereignis:
			if ereignis[k] is bool: ereignis[k] = snappedf(t, 0.001) # für den Ton
		_kamera(d, u, t, schnitt or d.name != vorher and d.name in ["antwort", "ausblick"])
		vorher = d.name
		# --- Uhr und Licht
		var x := t / dauer
		for i in UHR.size() - 1:
			if x >= UHR[i][0]: s.zeit.stunde = remap(x, UHR[i][0], UHR[i + 1][0], UHR[i][1], UHR[i + 1][1])
		if seite: s.zeit.stunde = 13.5 # bei Tag ist der Gang besser zu beurteilen
		s.zeit._stellen()
		s.sun.light_angular_distance = 0.0
		if not seite: s.sun.shadow_enabled = false
		if s.zeit.hoehe > -0.9 and not seite: s.sun.light_energy *= smoothstep(0.35, 0.72, s.zeit.hoehe) * 0.6
		var innen := smoothstep(1.0, 5.0, -nd.position.z) if d.name in ["eintreten", "reden", "antwort", "zum_aufzug", "kabine"] else 0.0
		e.tonemap_exposure = s.zeit.belichtung * lerpf(lerpf(1.22, 1.0, smoothstep(18.8, 20.0, s.zeit.stunde)), 0.92, innen)
		if d.name in ["terrasse", "ausblick"]: e.tonemap_exposure *= 1.45
		if breite == 0:
			var kapsel := PhysicsShapeQueryParameters3D.new()
			var form := CapsuleShape3D.new()
			form.radius = 0.2
			form.height = 1.2
			kapsel.shape = form
			kapsel.transform.origin = nd.position + Vector3.UP * 0.95
			kapsel.collision_mask = 3
			for h: Dictionary in s.get_world_3d().direct_space_state.intersect_shape(kapsel, 4):
				print("%.1f s berührt %s" % [t, (h.collider as Node).get_parent().name])
			for o: Dictionary in leute.leute:
				var ab := (o.node as Node3D).global_position
				if ab.distance_to(nd.position) < 0.7: print("Berührung %.1f s" % t)
				if Vector2(ab.x - kam.position.x, ab.z - kam.position.z).length() < 0.7 and absf(ab.y - kam.position.y) < 3.0: print("nah an der Kamera: %.1f s" % t)
			_hoere(t, plan, innen)
			if n % 36 == 0: print("%5.1f s %-10s %s Figur %s Blick %4d  Kamera %s nah %.2f" % [t, d.name, s.zeit.uhr(), nd.position.snappedf(0.1), rad_to_deg(nd.rotation.y), kam.position.snappedf(0.1), nah])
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
		plan.ereignis = ereignis
		FileAccess.open("%s/zeitplan.json" % a[0], FileAccess.WRITE).store_string(JSON.stringify(plan))
	print("fertig")
	quit()


## Verfolgerkamera; beim Umsehen kreist sie einmal um die Figur, am Empfang und am Aufzug steht sie fest, oben fährt sie an der Figur vorbei.
func _kamera(d: Dictionary, u: float, t: float, schnitt: bool) -> void:
	if seite and d.name == "platz" and t > SEITE_AB: # Gangprobe: Kamera fährt auf gleicher Höhe neben der Figur her
		var q := nd.position + Vector3(sin(nd.rotation.y), 0, cos(nd.rotation.y)) * 0.15
		kam.look_at_from_position(q + Vector3(cos(nd.rotation.y), 0, -sin(nd.rotation.y)).normalized() * -3.3 + Vector3.UP * 1.05, q + Vector3.UP * 0.92)
		kam.fov = 42.0
		return
	kam.fov = brennweite # der Standort wirkt erst im nächsten Bild, der Bildwinkel sofort: sonst blitzt bei jedem Schnitt ein falsches Bild auf
	if schnitt:
		ruhig = nd.position
		dreh = nd.rotation.y
	ruhig = ruhig.lerp(nd.position, 1.0 - exp(-7.0 / FPS))
	match d.name:
		"antwort": # über die Schulter der Empfangsdame
			var z := smoothstep(0.0, 4.8, u)
			kam.look_at_from_position(s.v(-32.0, 16.45 - 0.2 * z, 1.74), s.v(-31.15, 13.0, 1.44))
			brennweite = 34.0
			dreh = PI
			return
		"zum_aufzug":
			if u < 0.05: dreh = PI
		"kabine": # von der Halle in die Kabine
			kam.look_at_from_position(s.v(-31.55, 16.0 + 0.15 * u, 1.62), s.v(-31.8, 20.0, 1.40))
			brennweite = 50.0
			return
		"terrasse":
			var z := smoothstep(0.0, d.bis - d.von, u)
			kam.look_at_from_position(s.v(lerpf(-26.0, -25.7, z), lerpf(6.75, 7.3, z), Z3 + 1.65), s.v(-31.2, 7.84, Z3 + 1.35).lerp(nd.position + Vector3.UP * 1.35, smoothstep(d.warten, d.warten + 1.2, u)))
			brennweite = 60.0
			return
		"ausblick":
			var z := smoothstep(-2.0, 6.0, u) # hinter ihm, dann durch die Lücke in der Brüstung hinaus und hinunter auf den Platz schauen
			var y := smoothstep(7.5, 16.5, u)
			var h := nd.position
			var o := h + Vector3(0.60, 1.78, -1.90).lerp(Vector3(0.50, 1.82, -1.45), z)
			var b := h + Vector3(5.0, 0.6, 24.0).lerp(Vector3(2.0, -1.0, 24.0), z)
			o = o.lerp(h + Vector3(0.05, 3.25, 0.7), smoothstep(6.0, 10.5, u)).lerp(h + Vector3(2.5, 7.0, 14.0), smoothstep(9.0, 17.0, u))
			b = b.lerp(s.v(-17.0, -70.0, 0.0), y)
			kam.look_at_from_position(o, b)
			brennweite = 60.0
			return
	var folgen := 1.7 if d.art == "geh" else 0.6
	dreh = lerp_angle(dreh, nd.rotation.y, 1.0 - exp(-folgen / FPS))
	var kreis := 0.0
	var kipp := 0.0
	if d.name == "umsehen":
		kreis = TAU * smoothstep(0.02, 0.98, u / (d.bis - d.von))
		kipp = 1.0 - absf(cos(kreis * 0.5))
	var blick := dreh + kreis + deg_to_rad(7.0 * sin(t * 0.21) - 3.0) * (1.0 if d.name != "reden" else 1.0 - smoothstep(0.0, 1.5, u))
	if d.name == "reden":
		blick += deg_to_rad(16.0) * smoothstep(0.0, 1.5, u)
	var f := Vector3(sin(blick), 0, cos(blick))
	var rechts := Vector3(-f.z, 0, f.x)
	var schulter := ruhig + Vector3.UP * 1.62 + rechts * lerpf(0.50, 0.62, kipp)
	var weit := 3.25 if d.name != "reden" else lerpf(3.25, 2.35, smoothstep(0.0, 1.5, u))
	var ziel := schulter - f * weit + Vector3.UP * (0.24 + 0.05 * sin(t * 0.5) - 0.75 * kipp)
	var ray := PhysicsRayQueryParameters3D.create(schulter, ziel, 1)
	var hit := s.get_world_3d().direct_space_state.intersect_ray(ray)
	var frei := schulter.distance_to(ziel)
	if hit and not s.platz.leute.is_ancestor_of(hit.collider): frei = maxf(0.6, schulter.distance_to(hit.position) - 0.15)
	nah = minf(frei, lerpf(nah, frei, 1.0 - exp(-3.0 / FPS))) # schnell heran, weich zurück
	kam.look_at_from_position(schulter + (ziel - schulter).normalized() * nah, schulter + f * 6.0 - Vector3.UP * 0.25 + Vector3.UP * 2.6 * kipp)
	brennweite = 60.0


## Räumt weg, was in diesem Abschnitt nie zu sehen ist: spart Gigabytes an Schattiererprogrammen.
func _entruempeln(von: int, bis: int) -> void:
	var orte := PackedVector3Array()
	var oben := false
	for d: Dictionary in teile:
		if d.bis * FPS < von or d.von * FPS > bis or not d.has("kurve"): continue
		if d.art == "oben": oben = true
		for k in 12: orte.append((d.kurve as Curve3D).sample_baked((d.kurve as Curve3D).get_baked_length() * k / 11.0))
	if orte.is_empty(): # nur ein Standbild-Abschnitt: Ende des Weges davor
		for d: Dictionary in teile:
			if d.has("kurve") and d.bis * FPS <= von: orte = PackedVector3Array([(d.kurve as Curve3D).sample_baked(999.0)])
	var weg_n := 0
	var alle := s.find_children("*", "GeometryInstance3D", true, false)
	for g: GeometryInstance3D in alle:
		var a := g.global_transform * g.get_aabb()
		var weit := INF
		for q in orte: weit = minf(weit, q.distance_to(q.clamp(a.position, a.end)))
		var groesse := a.size.length()
		if g.visibility_range_end > 0.0 and weit > g.visibility_range_end + 6.0 or groesse < 2.5 and weit > (150.0 if oben else 60.0) or groesse < 0.7 and weit > 45.0 or not g.is_visible_in_tree() and not g is Label3D and weit > 60.0:
			if g.get_child_count() == 0 and not s.platz.leute.is_ancestor_of(g) and not s.platz.verkehr.is_ancestor_of(g):
				g.free()
				weg_n += 1
	print("entrümpelt: %d von %d" % [weg_n, alle.size()])


func _hoere(t: float, plan: Dictionary, innen: float) -> void:
	var k := nd.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	for i in 2:
		var y := k.get_bone_global_pose(k.find_bone(["mixamorig_LeftFoot", "mixamorig_RightFoot"][i])).origin.y * 0.49
		if y > plan.fuss[i] + 0.0005 and plan.sinkt[i] and letztes == "gehen": plan.schritte.append(snappedf(t, 0.001))
		plan.sinkt[i] = y < plan.fuss[i] - 0.0005 or (plan.sinkt[i] and y <= plan.fuss[i] + 0.0005)
		plan.fuss[i] = y
	plan.innen.append([t, innen])
	var b := kam.global_transform.affine_inverse() * s.v(-1.5, 12.0, 0.6)
	plan.brunnen.append([t, b.length(), clampf(b.normalized().x, -1.0, 1.0)])
	var i := 0
	for w: Dictionary in s.platz.verkehr.wagen:
		var d := kam.global_transform.affine_inverse() * (w.node as Node3D).global_position
		if d.length() < 70.0: plan.autos.get_or_add(i, []).append([t, d.length(), clampf(d.normalized().x, -0.9, 0.9), float(w.v)])
		i += 1
