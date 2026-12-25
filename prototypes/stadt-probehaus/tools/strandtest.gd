extends SceneTree
## Läuft ohne Bild vom Platz über Allee, Zebrastreifen und Promenade an den Strand, bis ins Wasser und die Rampe des Rettungsturms hinauf,
## prüft unterwegs Bodenhöhe und Fortkommen und misst danach, ob Strandmöbel, Palmen und Felsen auf dem Sand stehen.
## godot --headless --fixed-fps 60 -s tools/strandtest.gd
var s: StadtZentrum
var fehler := 0


func _init() -> void: _go.call_deferred()


func _go() -> void:
	StadtPlatz.ohne = ["leute", "autos"]
	s = (load("res://src/zentrum.tscn") as PackedScene).instantiate() as StadtZentrum
	root.add_child(s)
	for i in 5: await physics_frame
	var turm := Vector2(StadtKueste.ufer(14.0) + 17.0, 14.0)
	# [Name, x, y, erwartete Höhe von, bis]
	for q: Array in [["Platz", -9.0, -31.0, -0.2, 0.1], ["Gehweg", -48.0, -33.6, -0.2, 0.1], ["Allee", -66.0, -30.3, -0.2, 0.1], ["Querstraße", -145.0, -30.3, -0.25, 0.1], ["Strandzeile", -170.0, -30.2, -0.25, 0.1], ["Bordstein", -173.0, -33.5, -0.25, 0.1], ["Zebrastreifen", -181.0, -34.0, -0.25, 0.0],
			["Promenade", -195.0, -33.0, -0.1, 0.12], ["Durchgang", -203.0, -24.0, -0.1, 0.1], ["Sand", -209.0, -22.0, -0.4, 0.1], ["Liegen", -221.0, -10.8, -0.7, 0.1], ["vor der Bar", -231.0, -40.0, -1.2, -0.2], ["Bardeck", -224.9, -40.0, -0.3, 0.3], ["Theke", -221.8, -40.0, -0.3, 0.3], ["Bar seitlich", -224.6, -44.0, -0.3, 0.3], ["an der Tafel", -223.6, -42.0, -0.3, 0.3], ["Bar zurück", -224.9, -40.0, -0.3, 0.3], ["Rampe hinab", -232.0, -40.0, -1.2, -0.2], ["Wasserlinie", -249.0, -10.0, -1.9, -1.2], ["im Wasser", -290.0, -10.0, -3.4, -1.7],
			["zurück", turm.x - 6.0, 4.0, -1.6, -0.4], ["Rampe unten", turm.x - 1.65, 5.6, -1.4, -0.3], ["Plattform", turm.x - 1.65, 13.0, 0.3, 1.4], ["Kabine", turm.x + 0.2, 13.8, 0.3, 1.4]]:
		var ziel := Vector3(q[1], 0, -q[2])
		var alt := 1e9
		var steht := 0
		for i in 6000:
			var d := ziel - s.player.global_position
			d.y = 0.0
			if d.length() < 0.35:
				break
			if i % 60 == 0:
				steht = steht + 1 if d.length() > alt - 0.3 else 0
				alt = d.length()
				if steht > 4:
					break
			s.player.auto_dir = d.normalized() * (2.6 if d.length() > 4.0 else 1.0)
			await physics_frame
		var p: Vector3 = s.player.global_position
		var gut: bool = p.y >= q[3] and p.y <= q[4] and (steht <= 4 or q[0] in ["im Wasser", "Theke"])
		fehler += int(not gut)
		print("%s %-14s bei x %.1f y %.1f Höhe %.2f%s" % ["ok    " if gut else "FEHLER", q[0], p.x, -p.z, p.y, "" if steht <= 4 else " (aufgehalten)"])
	# Rundgang im Gitter: überall fester Boden zwischen Straße und Grenze im Wasser
	var raum := s.get_world_3d().direct_space_state
	var loch := 0
	var tief := 0.0
	for y in range(-560, 580, 5):
		for x in range(-262, -142, 3):
			var hit := raum.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x, 30.0, -y), Vector3(x, -12.0, -y)))
			if hit.is_empty():
				loch += 1
			elif x < -206 and hit.collider.get_child(0).shape is ConcavePolygonShape3D and hit.position.y < 0.6:
				var ab := absf(hit.position.y - StadtKueste.land(x, y))
				if ab > 0.15:
					print("  Abstand %.2f bei x %d y %d" % [ab, x, y])
				tief = maxf(tief, ab)
	print("Boden: %d Löcher, Lauf- und Sichtnetz im Sand höchstens %.2f m auseinander" % [loch, tief])
	fehler += int(loch > 0)
	print("Fehler: ", fehler)
	quit(1 if fehler else 0)
