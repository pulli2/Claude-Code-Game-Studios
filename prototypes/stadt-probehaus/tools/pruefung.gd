extends SceneTree
## Begehbarkeit und Physik ohne Bild: godot --headless -s tools/pruefung.gd -- <main|vorort|zentrum|schule>
## Flutet vom Start aus alle Flächen, die die Spielfigur erreicht (Türen gelten als offen, lose Dinge als verschiebbar),
## und meldet je Raum den begehbaren Anteil. Danach: umgekippte und durchgefallene lose Gegenstände.
const CELL := 0.1
const STEP := 0.36
var space: PhysicsDirectSpaceState3D
var seen := {}
var off := float(OS.get_environment("VERSATZ")) if OS.get_environment("VERSATZ") else 0.07
var probe := PhysicsShapeQueryParameters3D.new()
var ray := PhysicsRayQueryParameters3D.new()

func _init() -> void: _go.call_deferred()

func _go() -> void:
	var place := OS.get_cmdline_user_args()[0]
	var s := (load("res://src/%s.tscn" % place) as PackedScene).instantiate() as Node3D
	root.add_child(s)
	if place == "main":
		s.upper.build_all()
	var was: Array[Vector3] = []
	for b: RigidBody3D in s.loose:
		was.append(b.global_position)
		b.sleeping = false
	for i in (2 if OS.get_environment("KARTE") else 150): await physics_frame
	var bad := 0
	for i in s.loose.size():
		var b: RigidBody3D = s.loose[i]
		var d := b.global_position - was[i]
		if d.length() > 0.35 or b.global_basis.y.y < 0.85:
			bad += 1
			var mi := b.find_children("*", "MeshInstance3D", true, false)
			print("  verrutscht: %s bei %.1v, Weg %.2f m, Neigung %.2f" % [mi[0].name if mi else "Klotz", was[i], d.length(), b.global_basis.y.y])
	print("lose Gegenstände %d, verrutscht %d" % [s.loose.size(), bad])
	space = s.get_world_3d().direct_space_state
	var c := CapsuleShape3D.new()
	c.radius = 0.25
	c.height = 1.36 # Knie bis Scheitel, niedrige Kanten überwindet die Figur
	probe.shape = c
	probe.collision_mask = 1
	probe.exclude = [s.player.get_rid()]
	ray.collision_mask = 1
	ray.exclude = [s.player.get_rid()]
	var starts: Array[Vector3] = [s.player.global_position]
	for n in s.get_children():
		if n is StadtAufzug:
			starts.append(n.stops[1].frame * Vector3(0, 0.05, 0.6))
	for p in starts: _flood(p)
	print("begehbare Zellen ", seen.size())
	if OS.get_environment("KARTE"): # Umriss der erreichten Fläche entlang von Linien: x,y0,y1;x,y0,y1
		for line in OS.get_environment("KARTE").split(";"):
			var k := line.split(",")
			var y := float(k[1])
			while y < float(k[2]):
				ray.from = Vector3(float(k[0]), 1.0, -y)
				ray.to = ray.from + Vector3.DOWN * 2.0
				var hit := space.intersect_ray(ray)
				probe.transform = Transform3D(Basis.IDENTITY, Vector3(float(k[0]), (hit.position.y if hit else 0.0) + 1.1, -y))
				var o := space.intersect_shape(probe, 2)
				print("y %.1f Boden %s %s %s" % [y, "%.2f" % hit.position.y if hit else "-", "erreicht" if hit and seen.has(_key(Vector3(float(k[0]), hit.position.y, -y))) else "", " ".join(o.map(func(e: Dictionary) -> String: return "%s %s@%.2v" % [e.collider.get_parent().name, e.collider.name, e.collider.global_position]))])
				y += 0.2
		quit()
		return
	var missing := 0
	for r: Array in _rooms(place, s):
		var n := 0
		var total := 0
		var f: Transform3D = r[1]
		var q: Array = r[2]
		var x: float = q[0] + 0.3
		while x < q[2] - 0.3:
			var y: float = q[1] + 0.3
			while y < q[3] - 0.3:
				var p := f * Vector3(x, r[3], -y)
				total += 1
				var h: Variant = seen.get(_key(p + Vector3.UP * 0.12), seen.get(_key(p - Vector3.UP * 0.12)))
				if h != null: n += 1
				y += CELL
			x += CELL
		if n < 3: missing += 1
		print("%s %-28s %3d %%" % ["FEHLT" if n < 3 else "ok   ", r[0], roundi(100.0 * n / maxi(total, 1))])
	print("Räume nicht erreichbar: ", missing)
	quit(1 if missing else 0)

func _key(p: Vector3) -> Vector3i:
	return Vector3i(roundi(p.x / CELL), roundi(p.y / 0.8), roundi(p.z / CELL))

func _flood(start: Vector3) -> void:
	var list: Array[Vector3] = [start]
	while not list.is_empty():
		var p: Vector3 = list.pop_back()
		for d: Vector3 in [Vector3(CELL, 0, 0), Vector3(-CELL, 0, 0), Vector3(0, 0, CELL), Vector3(0, 0, -CELL)]:
			var q := p + d
			q.x = roundf((q.x - off) / CELL) * CELL + off # nie genau auf Bauteilkanten
			q.z = roundf((q.z - off) / CELL) * CELL + off
			if absf(q.x) > 75 or absf(q.z) > 75:
				continue
			ray.from = q + Vector3.UP * 0.5
			ray.to = q + Vector3.DOWN * 0.6
			var hit := space.intersect_ray(ray)
			if not hit: # genau auf einer Fuge zwischen zwei Platten
				ray.from += Vector3(0.03, 0, 0.03)
				ray.to += Vector3(0.03, 0, 0.03)
				hit = space.intersect_ray(ray)
			if not hit or hit.normal.y < 0.65 or hit.position.y - p.y > STEP:
				continue
			q.y = hit.position.y
			var k := _key(q)
			if seen.has(k):
				continue
			probe.transform = Transform3D(Basis.IDENTITY, q + Vector3.UP * (0.42 + 0.68))
			if space.intersect_shape(probe, 1).is_empty():
				seen[k] = q.y
				list.append(q)

func _rooms(place: String, s: Node3D) -> Array:
	var out := []
	if place == "main":
		for d: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://assets/haus/strasse.json")):
			var f := Transform3D(Basis(Vector3.UP, d.rot), Vector3(d.x, 0, -d.y))
			for k: String in d.raeume:
				out.append([d.name + " " + k, f, d.raeume[k], 0.0 if k in ["shop", "store", "hall"] else d.F[1]])
			var file := "res://assets/haus/stock/%s.json" % d.name # Obergeschosse
			if FileAccess.file_exists(file):
				for e: Dictionary in JSON.parse_string(FileAccess.get_file_as_string(file)):
					for k: String in e.raeume:
						out.append(["%s %d. OG %s" % [d.name, e.k, k], f, e.raeume[k], e.z])
	elif place == "vorort":
		for n: Array in [["klinker", s.KLINKER_X], ["flachdach", s.FLACH_X]]:
			for k: String in s.data[n[0]].raeume:
				var r: Array = s.data[n[0]].raeume[k]
				out.append([n[0] + " " + k, Transform3D(Basis.IDENTITY, Vector3(n[1], 0, 0)), r, r[4]])
	elif place == "schule":
		for n: String in ["schule", "kindergarten"]:
			for k: String in s.data[n].raeume:
				var r: Array = s.data[n].raeume[k]
				out.append([n + " " + k, s.frames[n], r, r[4]])
		for q: Array in [["schule", "Schulhof", [2, 14, 30, 36], s.G], ["schule", "Spielfeld", [33, 27, 46, 37], s.G], ["kindergarten", "Garten", [1, 19, 22, 25], s.G], ["kindergarten", "Terrasse", [11, 11.5, 23, 13.3], -0.05],
				["spielplatz", "Turmanlage", [2, 3, 14, 11], 0.02], ["spielplatz", "Schaukeln", [18, 3, 25, 8], 0.02], ["spielplatz", "Karussell", [18, 12, 25, 17], 0.02], ["spielplatz", "Plattform", [5.2, 6.2, 6.8, 7.8], 1.52]]:
			out.append([q[0] + " " + q[1], s.frames[q[0]], q[2], q[3]])
	else:
		for q: Array in [["deco", "Halle", [-6, 4, 6, 14], 0.0], ["deco", "Terrasse", [-12, 6.6, 12, 8.6], -1.0], ["glas", "Halle", [-5, 6, 5, 14], 0.0], ["glas", "Aussicht", [-5, 10.5, 5, 14.5], -1.0],
				["kontor", "Halle", [-6, 1, 6, 11], 0.0], ["kontor", "Redaktion", [-13, 1, 7, 9.5], -1.0], ["kontor", "Chefzimmer", [8.4, 1, 13.6, 9.5], -1.0],
				["wohnturm", "Halle", [-4, 1, 4, 7], 0.0], ["wohnturm", "Etagenflur", [-10, 7.5, 10, 9.2], -1.0], ["wohnturm", "Wohnen", [-3, 1, 6, 7], -1.0], ["wohnturm", "Schlafen", [-9, 1, -4, 4.4], -1.0], ["wohnturm", "Bad", [-9, 4.8, -4, 7], -1.0],
				["wohnturm", "Balkon", [3.2, -1.6, 6.6, 0.1], -1.0]]:
			var t: Array = s.TOWERS[q[0]]
			out.append([q[0] + " " + q[1], Transform3D(Basis(Vector3.UP, t[2]), Vector3(t[0], 0, -t[1])), q[2], s.data[q[0]].oben if q[3] < 0 else 0.0])
	return out
