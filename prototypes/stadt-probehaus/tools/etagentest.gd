extends SceneTree
## Prüft die Etagen eines Hauses ohne Bild: godot --headless -s tools/etagentest.gd -- <haus>
## Erreichbarkeit jedes Raumes vom Treppenpodest (Türen offen, lose Dinge verschiebbar), Überschneidungen fester Möbel,
## schwebende oder umkippende lose Dinge, Türen und Schubladen, die beim Öffnen anstoßen, Teile ohne Funktion.
const CELL := 0.1

class Buehne extends StadtOrt:
	func _ready() -> void: base()
	func _process(_dt: float) -> void: pass

var space: PhysicsDirectSpaceState3D
var seen := {}
var probe := PhysicsShapeQueryParameters3D.new()
var ray := PhysicsRayQueryParameters3D.new()
var bad := 0

func _init() -> void: _go.call_deferred()

func _go() -> void:
	OS.set_environment("ROH", "1")
	var house := OS.get_cmdline_user_args()[0]
	var s := Buehne.new()
	root.add_child(s)
	var src := (load("res://assets/haus/strasse.glb") as PackedScene).instantiate() as Node3D
	var d: Dictionary
	for q: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://assets/haus/strasse.json")):
		if q.name == house: d = q
	var node := src.find_child(house, true, false) as Node3D
	node.get_parent().remove_child(node)
	for c in [node] + node.find_children("*", "", true, true): c.owner = null
	s.add_child(node)
	node.transform = Transform3D.IDENTITY
	s._dress(node, true)
	src.free()
	for t: Dictionary in d.treppen:
		s.flight(t.x0, t.x1, t.z0, t.z1)
	var fr := Transform3D.IDENTITY # ohne Drehung: Hauskoordinaten = Welt
	var st := StadtStockwerke.new(s, s.row, {house: {"frame": fr, "w": d.W}}, [house])
	st.build_all()
	var was: Array[Vector3] = []
	for b: RigidBody3D in s.loose:
		was.append(b.global_position)
	await physics_frame
	await physics_frame
	space = s.get_world_3d().direct_space_state
	_overlaps(st)
	_doors(st)
	for b: RigidBody3D in s.loose: b.sleeping = false
	for i in 100: await physics_frame
	for i in s.loose.size():
		var b: RigidBody3D = s.loose[i]
		var v := b.global_position - was[i]
		if b.global_basis.y.y < 0.85 or v.length() > 0.06:
			_say("lose: %s bei x %.2f y %.2f z %.2f verrutscht %.2f m (senkrecht %.2f), Neigung %.2f" % [_name(b), was[i].x, -was[i].z, was[i].y, v.length(), v.y, b.global_basis.y.y])
	var c := CapsuleShape3D.new()
	c.radius = 0.25
	c.height = 1.36
	probe.shape = c
	probe.collision_mask = 1
	ray.collision_mask = 1
	var hall: Array = d.raeume.get("hall", [1.0, 2.8, 1.8, 3.4])
	if OS.get_environment("SPUR"):
		ray.from = Vector3((hall[0] + hall[2]) / 2.0, st.floors[0].d.z + 0.5, -6.5)
		ray.to = ray.from + Vector3.DOWN * 3
		print(ray.from, space.intersect_ray(ray))
		probe.transform = Transform3D(Basis.IDENTITY, ray.from + Vector3.UP * 0.6)
		for h: Dictionary in space.intersect_shape(probe, 5): print(h.collider, h.collider.global_position, h.collider.get_parent().name)
	for f in st.floors:
		var h: Array = f.d.raeume.values()[0]
		var start := Vector3((hall[0] + hall[2]) / 2.0, f.d.z + 0.05, -6.5)
		if not d.raeume.has("hall"): start = Vector3(3.2, f.d.z + 0.05, -1.7)
		_flood(start)
		for r: String in f.d.raeume:
			var q: Array = f.d.raeume[r]
			var n := 0
			var total := 0
			var x: float = q[0] + 0.3
			while x < q[2] - 0.3:
				var y: float = q[1] + 0.3
				while y < q[3] - 0.3:
					total += 1
					if seen.has(_key(Vector3(x, f.d.z - 0.15, -y))) or seen.has(_key(Vector3(x, f.d.z + 0.15, -y))): n += 1
					y += CELL
				x += CELL
			var part := roundi(100.0 * n / maxi(total, 1))
			print("%s %d %-14s %3d %% begehbar" % ["FEHLT" if n < 3 else "ok   ", f.d.k, r, part])
			if n < 3: bad += 1
	print("Meldungen: ", bad)
	quit(0)

func _say(t: String) -> void:
	bad += 1
	print("  ", t)

func _name(n: Node) -> String:
	if n is MeshInstance3D: return String(n.name)
	var m := n.find_children("*", "MeshInstance3D", true, false)
	return String(m[0].name) if m else String(n.get_parent().name)

## Feste Möbel (Kasten-Kollision), die ineinander oder in der Wand stecken.
func _overlaps(st: StadtStockwerke) -> void:
	var q := PhysicsShapeQueryParameters3D.new()
	q.collision_mask = 1 | 2
	for f in st.floors:
		for b: StaticBody3D in f.stuff.find_children("*", "StaticBody3D", true, false):
			var c := b.get_child(0) as CollisionShape3D
			if not c.shape is BoxShape3D: continue
			var box := BoxShape3D.new()
			box.size = (c.shape.size - Vector3(0.09, 0.09, 0.09)).max(Vector3.ONE * 0.01)
			q.shape = box
			q.transform = c.global_transform
			q.exclude = [b.get_rid()]
			for h: Dictionary in space.intersect_shape(q, 4):
				var o: Node = h.collider
				if b.get_parent().is_ancestor_of(o): continue
				var p := c.global_position
				_say("steckt ineinander (> 4,5 cm): %s bei x %.2f y %.2f z %.2f in %s" % [_name(b.get_parent()), p.x, -p.z, p.y, o.get_parent().name if o is Movable or String(o.get_parent().name).contains("_kern") or String(o.get_parent().name).contains("wand") else _name(o.get_parent())])

## Türen, die beim Aufgehen an feste Möbel stoßen.
func _doors(st: StadtStockwerke) -> void:
	var q := PhysicsShapeQueryParameters3D.new()
	q.collision_mask = 1
	for f in st.floors:
		for n: String in f.parts:
			var m: Movable = f.parts[n]
			if not (n.begins_with("dreh") or n.begins_with("zug")) or n.contains("hahn") or n.contains("hebel"): continue
			var c := m.get_child(0) as CollisionShape3D
			var box := BoxShape3D.new()
			var a: AABB = m.target.mesh.get_aabb()
			if n.begins_with("dreh"): # ohne den Teil am Band, der an der Zarge liegt
				a = AABB(a.position + Vector3(a.size.x * 0.3 if a.position.x > -0.1 else 0.0, 0, 0), Vector3(a.size.x * 0.7, a.size.y, minf(a.size.z, 0.08)))
			box.size = (a.size - Vector3(0.06, 0.08, 0.03)).max(Vector3.ONE * 0.01)
			q.shape = box
			for part: float in ([0.4, 0.7, 1.0] if n.contains("innentuer") else [1.0]):
				m.set_amount(part)
				q.transform = m.target.global_transform * Transform3D(Basis.IDENTITY, a.get_center())
				var hit := space.intersect_shape(q, 2)
				if not hit.is_empty():
					var p: Vector3 = m.target.global_position
					var o: Node = hit[0].collider
					_say("stößt an: %s bei x %.2f y %.2f z %.2f (%d %% offen) an %s" % [n, p.x, -p.z, p.y, roundi(part * 100), _name(o.get_parent())])
					break
			m.set_amount(1.0 if n.contains("innentuer") else 0.0)

func _key(p: Vector3) -> Vector3i:
	return Vector3i(roundi(p.x / CELL), roundi(p.y / 0.8), roundi(p.z / CELL))

func _flood(start: Vector3) -> void:
	var list: Array[Vector3] = [start]
	while not list.is_empty():
		var p: Vector3 = list.pop_back()
		for d: Vector3 in [Vector3(CELL, 0, 0), Vector3(-CELL, 0, 0), Vector3(0, 0, CELL), Vector3(0, 0, -CELL)]:
			var q := p + d
			q.x = roundf((q.x - 0.07) / CELL) * CELL + 0.07
			q.z = roundf((q.z - 0.07) / CELL) * CELL + 0.07
			if q.x < 0 or q.x > 13 or q.z > 0 or q.z < -12: continue
			ray.from = q + Vector3.UP * 0.5
			ray.to = q + Vector3.DOWN * 0.6
			var hit := space.intersect_ray(ray)
			if not hit or hit.normal.y < 0.65 or hit.position.y - p.y > 0.36: continue
			q.y = hit.position.y
			var k := _key(q)
			if seen.has(k): continue
			probe.transform = Transform3D(Basis.IDENTITY, q + Vector3.UP * 1.1)
			if space.intersect_shape(probe, 1).is_empty():
				seen[k] = true
				list.append(q)
