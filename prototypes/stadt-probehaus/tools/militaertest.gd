extends SceneTree
## Prüfung des Stützpunkts ohne Bild: godot --headless --fixed-fps 60 -s tools/militaertest.gd
## Fester Boden auf allen Wegen, nichts steckt ineinander, Spieler kommt durch Tor und Hallentor, Fahrzeuge fahren und bleiben aufrecht.
var fehler := 0
var s: Node3D
var st: MilStuetzpunkt


func _init() -> void:
	_go.call_deferred()


func pruefe(gut: bool, was: String) -> void:
	if not gut:
		fehler += 1
	print("ok      " if gut else "FEHLER  ", was)


func strahl(a: Vector3, b: Vector3, ebene := 1, ohne: Array[RID] = []) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(a, b, ebene)
	q.exclude = ohne
	return root.world_3d.direct_space_state.intersect_ray(q)


func _go() -> void:
	s = (load("res://src/militaer.tscn") as PackedScene).instantiate() as Node3D
	root.add_child(s)
	st = s.stuetzpunkt
	for i in 5:
		await physics_frame
	var luecken := 0
	for x in range(-165, 370, 7):
		for z in range(-245, 250, 7):
			if x > 165 and absi(z) > 5:
				continue
			if strahl(Vector3(x, 0.6 + st.boden.hoehe(x, z), z), Vector3(x, -2.0, z)).is_empty() and strahl(Vector3(x, 30, z), Vector3(x, -2.0, z)).is_empty():
				luecken += 1
	pruefe(luecken == 0, "Boden ohne Lücken (%d)" % luecken)
	var eng := []
	for f in st.fahrzeuge:
		for c: CollisionShape3D in f.find_children("*", "CollisionShape3D", false, false):
			var q := PhysicsShapeQueryParameters3D.new()
			q.shape = c.shape
			q.transform = c.global_transform.translated(Vector3.UP * 0.12)
			q.margin = -0.05
			q.collision_mask = 3
			q.exclude = [f.get_rid()]
			for t in root.world_3d.direct_space_state.intersect_shape(q, 4):
				eng.append("%s %s gegen %s" % [f.titel, f.position.round(), t.collider.name if not t.collider is MilFahrzeug else t.collider.titel])
	pruefe(eng.is_empty(), "Fahrzeuge stehen frei %s" % [eng])
	var schwebt := []
	for p in st.soldaten.stehende:
		var ohne: Array[RID] = []
		for b in p.find_children("*", "CollisionObject3D", true, false):
			ohne.append(b.get_rid())
		var t := strahl(p.global_position + Vector3.UP * 0.5, p.global_position + Vector3.DOWN * 3, 3, ohne)
		if t.is_empty() or absf(t.position.y - p.global_position.y - (0.46 if p.find_children("*", "AnimationPlayer", true, false)[0].current_animation.begins_with("sitzen") else 0.0)) > 0.07: # Bank 0,46 m
			schwebt.append([p.position.snapped(Vector3.ONE * 0.1), t.get("position", Vector3.INF).y])
	pruefe(schwebt.is_empty(), "Soldaten stehen auf dem Boden %s" % [schwebt])
	# Spieler läuft durch das Tor, die Straße entlang und in eine offene Halle
	for w: Array in [["Tor bis Kreuzung", Vector3(200, 0.1, -0.4), Vector3(80, 0, -5.2), 14.0], ["in die Halle", Vector3(-80, 0.1, -124), Vector3(-116, 0, -124), 8.0]]:
		var k := CharacterBody3D.new()
		var c := CollisionShape3D.new()
		var kap := CapsuleShape3D.new()
		kap.radius = 0.3
		kap.height = 1.8
		c.shape = kap
		c.position.y = 0.9
		k.add_child(c)
		s.add_child(k)
		k.position = w[1]
		var t := 0.0
		while t < w[3] * 1.4 and Vector2(k.position.x - w[2].x, k.position.z - w[2].z).length() > 0.6:
			var r: Vector3 = (w[2] - k.position)
			r.y = 0
			k.velocity = r.normalized() * 7.0 + Vector3.UP * (k.velocity.y - 0.16)
			k.move_and_slide()
			t += 1.0 / 60.0
			await physics_frame
		pruefe(Vector2(k.position.x - w[2].x, k.position.z - w[2].z).length() < 0.7 and absf(k.position.y) < 0.3, "Zu Fuß: %s, Ende %s" % [w[0], k.position.snapped(Vector3.ONE * 0.1)])
		k.free()
	for f in st.fahrzeuge: # der Panzer auf dem Übungsgelände fährt allein
		if f.fahrer:
			var da := {}
			var steil := 1.0
			for i in 3600:
				await physics_frame
				steil = minf(steil, f.basis.y.y)
				if i % 30 == 0:
					for k in f.fahrer.strecke.size():
						if f.global_position.distance_to(f.fahrer.strecke[k]) < 5.0:
							da[k] = true
			pruefe(da.size() > f.fahrer.strecke.size() * 0.95 and steil > 0.8, "Übungsrunde in 60 s: %d von %d Punkten, größte Neigung %.0f Grad" % [da.size(), f.fahrer.strecke.size(), rad_to_deg(acos(steil))])
			f.fahrer = null
	# je ein Fahrzeug jeder Art auf freier Fläche: 6 s Gas, 3 s Bremse
	var frei := 0
	var gefahren := {}
	for f in st.fahrzeuge:
		if gefahren.has(f.name.rstrip("0123456789")) or gefahren.has(f.titel):
			continue
		gefahren[f.titel] = true
		f.stellen(Vector3(-52 + 9.0 * (frei % 2), 0.0, 118 - 0.0 * frei), 0.0)
		f.selbst_steuern(true)
		var a := f.global_position
		var schnell := 0.0
		for i in 240:
			f.eingabe({"gas": 1.0, "lenken": 0.0, "bremse": 0.0}, 1.0 / 60.0)
			await physics_frame
			schnell = maxf(schnell, f.tempo)
		var weg := a.distance_to(f.global_position)
		for i in 150:
			f.eingabe({"gas": 0.0, "lenken": 0.0, "bremse": 1.0}, 1.0 / 60.0)
			await physics_frame
		pruefe(weg > 8.0 and f.basis.y.y > 0.97 and absf(f.tempo) < 0.5 and absf(f.global_position.y) < 0.4, "%s: %.0f m in 4 s, %.0f km/h, Höhe %.2f, Rest %.1f m/s, Lage %.2f" % [f.titel, weg, schnell * 3.6, f.global_position.y, f.tempo, f.basis.y.y])
		f.selbst_steuern(false)
		f.stellen(Vector3(500 + frei * 20, -0.2, 300), 0.0)
		frei += 1
	print("Fehler: ", fehler)
	OS.kill(OS.get_process_id())
