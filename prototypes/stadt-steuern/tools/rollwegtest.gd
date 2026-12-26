extends SceneTree
## Sucht Hindernisse neben den Rollwegen: ragt etwas Festes in die Spannweite oder unter den Rumpf?
## godot --headless --fixed-fps 60 -s tools/rollwegtest.gd [-- strand]


func _init() -> void:
	_go.call_deferred()


func _go() -> void:
	var s: StadtFlughafen = (load("res://src/flughafen%s.tscn" % ("_strand" if "strand" in OS.get_cmdline_user_args() else "")) as PackedScene).instantiate()
	root.add_child(s)
	for i in 5:
		await physics_frame
	var raum := s.get_world_3d().direct_space_state
	var weg_: Array[RID] = []
	for p in s.flotte:
		weg_.append(p.get_rid())
		for n in p.find_children("*", "CollisionObject3D", true, false):
			weg_.append((n as CollisionObject3D).get_rid())
	var bad := 0
	for i in s.stand_anzahl():
		var art := s.stand_art(i)
		var p: Flugzeug = s.flotte.filter(func(q: Flugzeug) -> bool: return q.kind == art)[0]
		var b: float = p.d.flug.b
		for name_: String in ["hin", "heim"]:
			var ecken := s.rollweg_welt(i) if name_ == "hin" else s.abrollweg_welt(i)
			var pfad := Rollspur.new(ecken, Linienpilot.radius(p), 13.0)
			var schon := {}
			for x in range(0, int(pfad.laenge()), 3):
				var o := pfad.ort(x)
				var r := pfad.richtung(x)
				var lage := Transform3D(Basis.looking_at(r, Vector3.UP), o)
				# Tragfläche: Spannweite, ab Unterkante Triebwerk; Rumpf: schmal, ab 0,6 m
				for q: Array in [[Vector3(b + 2.0, 6.0, 4.0), 2.2 + 3.0], [Vector3(float(p.d.L) * 0.12 + 1.0, 2.0, 6.0), 1.6]]:
					var f := BoxShape3D.new()
					f.size = q[0]
					var a := PhysicsShapeQueryParameters3D.new()
					a.shape = f
					a.transform = lage.translated(Vector3.UP * float(q[1]))
					a.collision_mask = 1 | 2 | 4
					a.exclude = weg_
					for hit in raum.intersect_shape(a, 8):
						var n := hit.collider as Node3D
						var form: CollisionShape3D = n.shape_owner_get_owner(n.shape_find_owner(hit.shape))
						var k := "%s %s" % [n.get_path(), form.global_position.snapped(Vector3.ONE * 0.1)]
						if not schon.has(k):
							schon[k] = true
							bad += 1
							var w := s.to_local(form.global_position)
							print("Stand %d %s %-4s bei m %4d: %s  Ort (%.1f, %.1f) h %.1f  %s" % [i, art, name_, x, n.get_path(), w.x, -w.z, w.y, form.shape])
	print("Hindernisse: ", bad)
	quit(0)
