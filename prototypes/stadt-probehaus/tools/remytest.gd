extends SceneTree
## Prüft die Steuerung mit Remy von hinten in einer kleinen Übungshalle: Tempo, Drehung, Fußrutschen, Kamera an Wänden, Treppe,
## Sprung, Tür, Kiste, Klettern, Ich-Sicht.
## godot --headless --fixed-fps 60 -s tools/remytest.gd            nur Prüfung
## godot --fixed-fps 60 -s tools/remytest.gd -- <ordner> [film]    dazu Bilder, mit „film“ jedes zweite Bild
var w := Node3D.new()
var p: StadtPlayer
var fehler := 0
var ordner := ""
var film := false
var nr := 0
var tuer: Movable
var kiste: RigidBody3D
var schaukel: Spielgeraet
var tasten := {}


func _init() -> void: _go.call_deferred()


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() > 0:
		ordner = a[0]
		film = a.size() > 1
		root.size = Vector2i(1280, 720)
	root.add_child(w)
	_halle()
	p = StadtPlayer.new()
	w.add_child(p)
	if p.figur == null:
		print("Remys Modell fehlt")
		quit(1)
		return
	p.ich_sicht(false)
	p.eye.rotation.x = -0.12
	await _warte(60)
	await _bild("stehen")
	await _laufen()
	await _kamera()
	await _treppe()
	await _sprung()
	await _tuer()
	await _kiste()
	await _klettern()
	await _aufheben()
	await _schaukel()
	await _rutsche()
	await _ich()
	await _am_steuer()
	print("Fehler: ", fehler)
	quit(mini(fehler, 1))


func _pruefe(ok: bool, was: String) -> void:
	print("ok      " if ok else "FEHLER  ", was)
	fehler += 0 if ok else 1


# --- Eingabe und Zeit ------------------------------------------------------------------------------------------------
func _taste(k: Key, an: bool) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = k
	e.keycode = k
	e.pressed = an
	tasten[k] = an
	Input.parse_input_event(e)


func _los() -> void:
	for k: Key in tasten:
		if tasten[k]:
			_taste(k, false)


func _warte(n: int, je := Callable()) -> void:
	for i in n:
		RenderingServer.render_loop_enabled = film # sonst zeichnet jeder Schritt ein Bild, das niemand sieht
		await physics_frame
		await process_frame
		if je.is_valid():
			je.call()
		if film and i % 2 == 0:
			await _speichere("%s/f_%05d.jpg" % [ordner, nr])
			nr += 1


func _speichere(datei: String) -> void:
	RenderingServer.render_loop_enabled = true
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(datei, 0.9)


func _bild(n: String) -> void:
	if ordner and not film:
		await process_frame
		await _speichere("%s/%s.jpg" % [ordner, n])


func _hin(o: Vector3, grad: float) -> void:
	_los()
	p.global_position = o
	p.rotation.y = deg_to_rad(grad)
	p.velocity = Vector3.ZERO
	p.figur.ruecken(o)
	await _warte(3)
	p.kamera.springen()
	await _warte(25)


# --- Prüfungen -------------------------------------------------------------------------------------------------------
func _laufen() -> void:
	for q: Array in [["gehen", [KEY_W], 70, 90, StadtPlayer.GEHEN, 0.0], ["rennen", [KEY_W, KEY_SHIFT], 40, 40, StadtPlayer.RUN, 0.0],
			["sprinten", [KEY_W, KEY_SHIFT], 150, 60, StadtPlayer.SPRINT, 0.0], ["umdrehen", [KEY_S], 70, 60, StadtPlayer.GEHEN, 180.0],
			["zur Seite", [KEY_D], 70, 60, StadtPlayer.GEHEN, -90.0]]:
		await _hin(Vector3(0, 0, 20), 0.0)
		for k: Key in q[1]:
			_taste(k, true)
		await _warte(q[2])
		var mess := {"v": 0.0, "fuss": []}
		await _warte(q[3], _messe.bind(mess))
		await _bild(q[0].replace(" ", "_"))
		var v: float = mess.v / q[3]
		_pruefe(absf(v - q[4]) < 0.15, "%s: Tempo %.2f m/s" % [q[0], v])
		_pruefe(absf(angle_difference(p.figur.blick_yaw, deg_to_rad(q[5]))) < 0.1, "%s: Körper zeigt nach %.0f Grad" % [q[0], rad_to_deg(p.figur.blick_yaw)])
		var r := _rutschen(mess)
		_pruefe(r[0] < 0.18 * v, "%s: stehender Fuß rutscht %.2f m/s, Ballen unten bei %.3f m" % [q[0], r[0], r[1]])
	_los()


func _sohle(i: int) -> Vector3:
	var s := p.figur.skelett
	return s.global_transform * (p.figur.haltung.letzte["LeftToeBase" if i == 0 else "RightToeBase"] as Vector3)


func _messe(m: Dictionary) -> void:
	m.v += (p.velocity * Vector3(1, 0, 1)).length()
	m.fuss.append([_sohle(0), _sohle(1)])


## Tempo der Fußballen gegen den Boden, solange sie aufstehen (höchstens 1 cm über dem tiefsten Punkt). Liefert [m/s, tiefster Punkt].
func _rutschen(m: Dictionary) -> Array:
	var tief := INF
	for q: Array in m.fuss:
		tief = minf(tief, minf(q[0].y, q[1].y))
	var werte: Array[float] = []
	for i in range(1, m.fuss.size()):
		for k in 2:
			var a: Vector3 = m.fuss[i - 1][k]
			var b: Vector3 = m.fuss[i][k]
			if a.y < tief + 0.01 and b.y < tief + 0.01:
				werte.append(((b - a) * Vector3(1, 0, 1)).length() * 60.0)
	werte.sort()
	return [werte[werte.size() / 2] if werte else 99.0, tief]


func _frei() -> bool:
	var a := p.global_position + Vector3.UP * 1.5
	var q := PhysicsRayQueryParameters3D.create(a, p.eye.global_position, 1 | 2, [p.get_rid()])
	return p.get_world_3d().direct_space_state.intersect_ray(q).is_empty()


func _kamera() -> void:
	await _hin(Vector3(0, 0, 20), 0.0)
	_pruefe(absf(p.kamera.abstand - p.kamera.wunsch) < 0.05, "Kamera im Freien %.2f m hinter Remy" % p.kamera.abstand)
	await _hin(Vector3(8, 0, 28.9), 0.0) # Rücken zur Wand (z = 30)
	await _bild("wand_im_ruecken")
	_pruefe(p.eye.global_position.z < 29.9 and _frei(), "Wand im Rücken: Kamera %.2f m entfernt" % p.kamera.abstand)
	await _hin(Vector3(-12, 0, 20), 0.0) # kleiner Raum 3 x 3 m
	await _bild("kleiner_raum")
	var e := p.eye.global_position
	_pruefe(absf(e.x + 12) < 1.5 and absf(e.z - 20) < 1.5 and e.y < 2.5, "kleiner Raum: Kamera bleibt drin %s" % e)
	var raus := 0
	for i in 72: # einmal ringsum
		p.rotation.y += TAU / 72
		await _warte(1)
		e = p.eye.global_position
		raus += int(absf(e.x + 12) > 1.5 or absf(e.z - 20) > 1.5)
	_pruefe(raus == 0, "kleiner Raum ringsum: %d Bilder außerhalb" % raus)


func _treppe() -> void:
	await _hin(Vector3(-4, 0, 14.6), 0.0)
	_taste(KEY_W, true)
	var hoch := {"max": 0.0, "alt": p.figur.lage.y, "z": p.global_position.z}
	await _warte(110, func() -> void:
		hoch.max = maxf(hoch.max, absf(p.figur.lage.y - hoch.alt))
		hoch.alt = p.figur.lage.y)
	await _bild("treppe")
	var tempo: float = (hoch.z - p.global_position.z) / 110.0 * 60.0
	_pruefe(tempo > 1.5 and tempo < 2.3, "Treppe: im Schnitt %.2f m/s" % tempo)
	_los()
	_pruefe(p.global_position.y > 0.6, "Treppe: oben auf %.2f m" % p.global_position.y)
	_pruefe(hoch.max < 0.07, "Treppe: Kamera springt höchstens %.3f m je Bild" % hoch.max)
	await _hin(Vector3(-4, 0.55, 12.9), 90.0)
	await _warte(40)
	await _bild("treppe_stehen")
	for i in 2:
		var s := _sohle(i)
		var t := p.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(s + Vector3.UP * 0.4, s + Vector3.DOWN, 1, [p.get_rid()]))
		_pruefe(t and absf(s.y - t.position.y) < 0.06, "Treppe: Fuß %d steht %.3f m über der Stufe" % [i, s.y - t.position.y if t else 9.0])


func _sprung() -> void:
	await _hin(Vector3(0, 0, 20), 0.0)
	_taste(KEY_SPACE, true)
	await _warte(3)
	_taste(KEY_SPACE, false)
	await _warte(22)
	await _bild("sprung")
	_pruefe(p.global_position.y > 0.5, "Sprung: %.2f m hoch" % p.global_position.y)
	await _warte(40)
	await _bild("landung")
	await _warte(50)
	_taste(KEY_W, true)
	_taste(KEY_SHIFT, true)
	await _warte(60)
	_taste(KEY_SPACE, true)
	await _warte(3)
	_taste(KEY_SPACE, false)
	await _warte(20)
	await _bild("sprung_im_lauf")
	await _warte(60)
	_pruefe(p.is_on_floor(), "Sprung: wieder gelandet")
	_los()


func _tuer() -> void:
	await _hin(Vector3(5.0, 0, 10.65), 0.0) # Tür in der Wand z = 10, Remy davor
	p.rotation.y = deg_to_rad(70.0) # Kamera schaut an der Tür vorbei, Remy steht noch davor
	await _warte(1)
	var m := p.use()
	_pruefe(m == tuer, "Tür von der Figur aus bedient, ohne sie anzuschauen")
	await _warte(20)
	await _bild("tuer")
	var s := p.figur.skelett
	var h := INF
	for n: String in ["LeftHand", "RightHand"]:
		h = minf(h, (s.global_transform * p.figur.haltung.letzte[n]).distance_to(p.figur._ziel))
	_pruefe(h < 0.3, "Tür: Hand %.2f m vom Griffpunkt" % h)
	await _warte(60)


func _kiste() -> void:
	await _hin(Vector3(12, 0, 15.8), 0.0)
	p.eye.rotation.x = -0.35
	await _warte(10)
	var g := p.grab()
	_pruefe(g == kiste, "Kiste genommen")
	await _warte(60)
	await _bild("kiste")
	var vor := (kiste.global_position - p.global_position)
	_pruefe(vor.length() < 1.6 and vor.y > 0.8, "Kiste wird vor der Brust getragen: %s" % vor)
	_taste(KEY_S, true)
	await _warte(60)
	await _bild("kiste_rueckwaerts")
	_pruefe(absf(angle_difference(p.figur.blick_yaw, p.rotation.y)) < 0.1 and p.velocity.z > 1.0, "rückwärts mit Blick nach vorn")
	_los()
	_taste(KEY_D, true)
	await _warte(60)
	await _bild("kiste_seitwaerts")
	_los()
	await _warte(20)
	p.eye.rotation.x = -0.12
	p.grab()
	await _warte(12)
	await _bild("wurf")
	_pruefe(p.held == null and (kiste.global_position - p.global_position).length() > 0.9, "Kiste geworfen")


func _klettern() -> void:
	await _hin(Vector3(18, 0, 11.2), 0.0)
	_taste(KEY_W, true)
	await _warte(110)
	await _bild("klettern")
	_pruefe(p.climbing and p.global_position.y > 0.8, "klettert: %.2f m hoch" % p.global_position.y)
	p.rotation.y += 1.2
	await _warte(12)
	await _bild("klettern_seite")
	_pruefe(p.climbing, "Klettern: Kamera dreht sich, Remy bleibt an der Wand")
	for i in 2:
		var h: Dictionary = p.figur.haltung.hand[i]
		var ist: Vector3 = p.figur.skelett.global_transform * p.figur.haltung.letzte["LeftHand" if i == 0 else "RightHand"]
		_pruefe(h.w > 0.9 and ist.distance_to(h.ziel) < 0.16, "Klettern: Hand %d liegt %.2f m am Haltepunkt" % [i, ist.distance_to(h.ziel)])
	_los()


func _aufheben() -> void:
	kiste.linear_velocity = Vector3.ZERO
	kiste.global_transform = Transform3D(Basis.IDENTITY, Vector3(-8, 0.15, 25))
	await _hin(Vector3(-8, 0, 25.75), 0.0)
	p.rotation.y = deg_to_rad(50.0)
	await _warte(5)
	var g := p.grab()
	_pruefe(g == kiste, "Kiste vom Boden genommen")
	await _warte(16)
	await _bild("aufheben")
	await _warte(60)
	_pruefe(kiste.global_position.y > 0.9, "Kiste vom Boden: %.2f m hoch" % kiste.global_position.y)
	p.grab()
	await _warte(40)


func _huefte() -> Vector3:
	var s := p.figur.skelett
	return s.global_transform * s.get_bone_global_pose(0).origin


func _schaukel() -> void:
	await _hin(Vector3(-8, 0, 14.0), 0.0)
	p.rotation.y = deg_to_rad(0.0)
	p.mount(schaukel)
	await _warte(12)
	await _bild("aufsitzen")
	_taste(KEY_W, true)
	await _warte(420)
	var bilder := {}
	var ab := {"max": 0.0}
	for i in 200:
		await _warte(1)
		var sitz: Vector3 = schaukel.target.global_transform * schaukel.seats[0]
		ab.max = maxf(ab.max, absf(_huefte().distance_to(sitz) - RemyFigur.SITZHOEHE))
		if not bilder.has("vor") and schaukel.speed < -0.8:
			bilder.vor = true
			p.rotation.y += 1.2
			await _warte(12)
			await _bild("schaukel_vor")
			_pruefe(absf(angle_difference(p.figur.blick_yaw, p.rotation.y)) > 1.0, "Schaukel: Kamera dreht sich, Remy bleibt sitzen")
			p.rotation.y -= 1.2
		elif not bilder.has("rueck") and schaukel.speed > 0.8:
			bilder.rueck = true
			await _warte(8)
			await _bild("schaukel_rueck")
	_pruefe(ab.max < 0.12, "Schaukel: Hüfte höchstens %.2f m neben dem Sitz" % ab.max)
	_los()
	p.use()
	await _warte(40)
	_pruefe(p.ride == null and p.is_on_floor(), "Schaukel: abgestiegen")


func _rutsche() -> void:
	p.slides = [PackedVector3Array([Vector3(-20, 2, 14), Vector3(-20, 1.9, 14.5), Vector3(-20, 0.5, 17), Vector3(-20, 0.3, 18)])]
	await _hin(Vector3(-20, 2.0, 13.75), 180.0)
	_taste(KEY_W, true)
	await _warte(45)
	await _bild("rutschen")
	_pruefe(p.sliding() or p.global_position.z > 17.0, "Rutsche: rutscht bei %s" % p.global_position)
	_los()
	await _warte(150)
	_pruefe(not p.sliding() and p.augenhoehe == StadtPlayer.EYE, "Rutsche: steht unten wieder auf")


func _ich() -> void:
	await _hin(Vector3(0, 0, 20), 0.0)
	_taste(KEY_V, true)
	_taste(KEY_V, false)
	await _warte(5)
	await _bild("ich_sicht")
	_pruefe(p.ich and p.eye.position.is_equal_approx(Vector3(0, StadtPlayer.EYE, 0)), "V: Ich-Sicht auf Augenhöhe")
	_taste(KEY_V, true)
	_taste(KEY_V, false)
	await _warte(5)
	_pruefe(not p.ich and p.eye.position.z > 2.0, "V: wieder von hinten")


## Fahrerplatz in der Ich-Sicht: Arme und Beine sind zu sehen, der Kopf nicht.
func _am_steuer() -> void:
	await _hin(Vector3(0, 0, 20), 0.0)
	p.ich_sicht(true)
	var augen := Transform3D(Basis.IDENTITY, Vector3(0, 1.25, 20))
	for i in 40:
		p.figur.setze(augen, true)
		await _warte(1)
	p.eye.top_level = true
	p.eye.global_transform = augen * Transform3D(Basis(Vector3.RIGHT, -0.75), Vector3.ZERO)
	await _warte(2)
	await _bild("am_steuer")
	var netze := {}
	for m: MeshInstance3D in p.figur.find_children("*", "MeshInstance3D", true, false):
		netze[String(m.name)] = m.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	_pruefe(netze.Body and netze.Tops and not netze.Hair, "Am Steuer: Körper zu sehen, Kopf nicht")
	p.eye.top_level = false
	p.figur.steh_auf()
	_pruefe(not p.figur._netze.any(func(m: MeshInstance3D) -> bool: return m.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_ON), "Ausgestiegen: Ich-Sicht wieder nur mit Schatten")
	p.ich_sicht(false)
	await _warte(2)


# --- Übungshalle -----------------------------------------------------------------------------------------------------
func _kasten(o: Vector3, g: Vector3, farbe: Color, ebene := 1) -> StaticBody3D:
	var b := StaticBody3D.new()
	b.collision_layer = ebene
	_form(b, g, farbe)
	w.add_child(b)
	b.position = o
	return b


func _form(b: Node3D, g: Vector3, farbe: Color) -> void:
	var s := CollisionShape3D.new()
	s.shape = BoxShape3D.new()
	(s.shape as BoxShape3D).size = g
	b.add_child(s)
	var m := MeshInstance3D.new()
	m.mesh = BoxMesh.new()
	(m.mesh as BoxMesh).size = g
	var mat := StandardMaterial3D.new()
	mat.albedo_color = farbe
	mat.roughness = 0.85
	mat.uv1_triplanar = true
	mat.uv1_world_triplanar = true
	var bild := GradientTexture2D.new()
	bild.fill = GradientTexture2D.FILL_SQUARE
	bild.gradient = Gradient.new()
	bild.gradient.set_color(0, Color(0.9, 0.9, 0.9))
	bild.gradient.set_color(1, Color(0.62, 0.62, 0.62))
	bild.gradient.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
	bild.gradient.set_offset(1, 0.97)
	mat.albedo_texture = bild
	m.material_override = mat
	b.add_child(m)


func _halle() -> void:
	var u := WorldEnvironment.new()
	u.environment = Environment.new()
	u.environment.background_mode = Environment.BG_SKY
	u.environment.sky = Sky.new()
	u.environment.sky.sky_material = ProceduralSkyMaterial.new()
	u.environment.tonemap_mode = Environment.TONE_MAPPER_AGX
	w.add_child(u)
	var l := DirectionalLight3D.new()
	l.rotation_degrees = Vector3(-48, 35, 0)
	l.shadow_enabled = true
	w.add_child(l)
	var grau := Color(0.55, 0.56, 0.58)
	_kasten(Vector3(0, -0.5, 0), Vector3(80, 1, 80), grau)
	_kasten(Vector3(4, 1.5, 30.1), Vector3(20, 3, 0.2), Color(0.6, 0.45, 0.35))
	for q: Array in [[Vector3(-13.6, 1.25, 20), Vector3(0.2, 2.5, 3.4)], [Vector3(-10.4, 1.25, 20), Vector3(0.2, 2.5, 3.4)],
			[Vector3(-12, 1.25, 18.4), Vector3(3, 2.5, 0.2)], [Vector3(-12, 1.25, 21.6), Vector3(3, 2.5, 0.2)], [Vector3(-12, 2.6, 20), Vector3(3.4, 0.2, 3.4)]]:
		_kasten(q[0], q[1], Color(0.7, 0.68, 0.62))
	for i in 8:
		var vorn := 13.6 - i * 0.29
		_kasten(Vector3(-4, (i + 1) * 0.085, (vorn + 7.6) / 2.0), Vector3(2, (i + 1) * 0.17, vorn - 7.6), Color(0.5, 0.5, 0.52))
	# Wand mit Tür
	_kasten(Vector3(3.3, 1.3, 10), Vector3(2.4, 2.6, 0.2), Color(0.66, 0.55, 0.45))
	_kasten(Vector3(6.7, 1.3, 10), Vector3(2.4, 2.6, 0.2), Color(0.66, 0.55, 0.45))
	_kasten(Vector3(5, 2.35, 10), Vector3(1.0, 0.5, 0.2), Color(0.66, 0.55, 0.45))
	var angel := Node3D.new()
	w.add_child(angel)
	angel.position = Vector3(4.5, 1.05, 10)
	tuer = Movable.new()
	angel.add_child(tuer)
	_form(tuer, Vector3(0.98, 2.08, 0.05), Color(0.35, 0.22, 0.14))
	tuer.position = Vector3(0.5, 0, 0)
	tuer.setup(angel, 95.0, Vector3.ZERO)
	# Kiste auf einem Tisch
	_kasten(Vector3(12, 0.4, 14.8), Vector3(1.4, 0.8, 0.7), Color(0.4, 0.3, 0.2))
	kiste = RigidBody3D.new()
	kiste.collision_layer = 4
	kiste.collision_mask = 1 | 2 | 4
	kiste.mass = 3.0
	_form(kiste, Vector3(0.36, 0.28, 0.28), Color(0.75, 0.55, 0.3))
	w.add_child(kiste)
	kiste.position = Vector3(12, 0.96, 14.95)
	# Schaukel und Rutsche
	var halter := Node3D.new()
	halter.name = "pendel_sitz"
	w.add_child(halter)
	halter.position = Vector3(-8, 2.4, 12.5)
	var brett := MeshInstance3D.new()
	brett.mesh = BoxMesh.new()
	(brett.mesh as BoxMesh).size = Vector3(0.5, 0.04, 0.2)
	halter.add_child(brett)
	brett.position.y = -1.9
	for x: float in [-0.24, 0.24]:
		var kette := MeshInstance3D.new()
		kette.mesh = BoxMesh.new()
		(kette.mesh as BoxMesh).size = Vector3(0.015, 1.9, 0.015)
		halter.add_child(kette)
		kette.position = Vector3(x, -0.95, 0)
	schaukel = Spielgeraet.new()
	halter.add_child(schaukel)
	schaukel.setup(halter, 0.0, Vector3.ZERO)
	schaukel.axis = Vector3.RIGHT
	schaukel.prepare("pendel", AABB(Vector3(-0.25, -1.92, -0.1), Vector3(0.5, 1.92, 0.2)))
	_kasten(Vector3(-20, 0.95, 13.4), Vector3(1.2, 1.9, 1.2), Color(0.5, 0.5, 0.52))
	var bahn := _kasten(Vector3(-20, 1.17, 15.75), Vector3(0.7, 0.05, 2.9), Color(0.8, 0.5, 0.15), 0)
	bahn.rotation.x = atan2(1.4, 2.5)
	# Kletterwand
	_kasten(Vector3(18, 2, 9.9), Vector3(2, 4, 0.2), Color(0.3, 0.45, 0.6), 1 | StadtPlayer.CLIMB_LAYER)
