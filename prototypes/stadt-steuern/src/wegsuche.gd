class_name Wegsuche
extends RefCounted
## Sucht für ein Fahrzeug den freien Weg vom Stellplatz zu seiner Strecke, damit es aus jeder Halle und um Häuser und Bäume findet.

const ZELLE := 1.5


## Kürzester freier Weg in Weltkoordinaten, leer wenn es keinen gibt. hoehe: func(x, z) -> float, Boden in der Welt.
static func weg(f: CollisionObject3D, laenge: float, breite: float, ziel: Vector3, hoehe: Callable, rand := 24.0) -> PackedVector3Array:
	var a := Vector2(f.global_position.x, f.global_position.z)
	var b := Vector2(ziel.x, ziel.z)
	var feld := Rect2(a, Vector2.ZERO).expand(b).grow(rand)
	var n := Vector2i((feld.size / ZELLE).ceil())
	var netz := AStarGrid2D.new()
	netz.region = Rect2i(Vector2i.ZERO, n)
	netz.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	netz.update()
	var q := PhysicsShapeQueryParameters3D.new()
	var form := CylinderShape3D.new()
	form.radius = breite / 2.0 + 0.7
	form.height = 1.9
	q.shape = form
	q.collision_mask = 1 | 2
	q.exclude = [f.get_rid()]
	var raum := f.get_world_3d().direct_space_state
	var start := Vector2i((a - feld.position) / ZELLE)
	var ende := Vector2i((b - feld.position) / ZELLE)
	for x in n.x:
		for z in n.y:
			var p := feld.position + (Vector2(x, z) + Vector2.ONE * 0.5) * ZELLE
			q.transform = Transform3D(Basis.IDENTITY, Vector3(p.x, float(hoehe.call(p.x, p.y)) + 1.4, p.y))
			if Vector2i(x, z) != start and raum.intersect_shape(q, 4).any(func(h: Dictionary) -> bool: return (h.collider as Object).get_class() != "Terrain3D"): # der Hang selbst ist kein Hindernis
				netz.set_point_solid(Vector2i(x, z))
	netz.set_point_solid(ende, false)
	# die ersten Meter geradeaus aus dem Stellplatz
	var vor := -f.global_basis.z
	var aus := PackedVector3Array()
	var raus := a + Vector2(vor.x, vor.z) * (laenge * 0.5 + 3.5)
	var ab := Vector2i((raus - feld.position) / ZELLE)
	if not netz.region.has_point(ab) or netz.is_point_solid(ab):
		ab = start
	else:
		aus.append(Vector3(raus.x, hoehe.call(raus.x, raus.y), raus.y))
	var felder := netz.get_id_path(ab, ende)
	if felder.is_empty():
		return PackedVector3Array()
	for i in range(1, felder.size()):
		if i % 2 == 0 or i == felder.size() - 1:
			var p := feld.position + (Vector2(felder[i]) + Vector2.ONE * 0.5) * ZELLE
			aus.append(Vector3(p.x, hoehe.call(p.x, p.y), p.y))
	return aus


## Nächster Punkt unter den kommenden `weit` ab `ab`; p gilt als geschlossen.
static func naechster(p: PackedVector3Array, ab: int, weit: int, hier: Vector3) -> int:
	var best := ab
	var d := INF
	for j in weit:
		var k := (ab + j) % p.size()
		var e := flach(p[k], hier)
		if e < d:
			d = e
			best = k
	return best


static func flach(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()
