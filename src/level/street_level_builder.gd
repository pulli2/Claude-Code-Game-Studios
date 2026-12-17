class_name StreetLevelBuilder
extends RefCounted
## Baut das Level "Die Straße" aus den Leveldaten (assets/data/levels/k1_l1_strasse.json):
## Boden, Gehwege mit Bordstein-Rampen, Häuserzeilen, Balkone, Requisiten, Endhaus,
## Kulisse und das Navigationsnetz für die Gegner.

const LEVEL_PATH := "res://assets/data/levels/k1_l1_strasse.json"
## Seed für die Auswahl der Läden (Namen, Zustand, Markisen).
const SHOP_SEED := 4711
## Höhe des Erdgeschosses (Ladenzone) in Metern.
const GROUND_H := 3.0

var mats := LevelMaterials.new()
var _windows: FacadeWindows
## Pflanzen auf den Fensterbänken (ohne Kollision).
var _window_plants: Node3D
var props: Props
var layout := StreetLayout.new()
var data: Dictionary
## Erdgeschoss-Abschnitte der Fassaden: {"a", "c" (Enden), "n" (zur Straße), "kind"}.
var fronts: Array[Dictionary] = []


static func load_data(path: String = LEVEL_PATH) -> Dictionary:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		push_error("Leveldaten fehlen: " + path)
		return {}
	var parsed: Variant = JSON.parse_string(f.get_as_text())
	return parsed if parsed is Dictionary else {}


## Baut alles unter [param nav_region] (statische Geometrie) und [param decor] (ohne Kollision).
func build(level: Dictionary, nav_region: NavigationRegion3D, decor: Node3D) -> void:
	data = level
	props = Props.new(mats)
	layout.compute(level)
	var batch := MeshBatcher.new()
	var world := StaticBody3D.new()
	world.name = "Weltkollision"
	nav_region.add_child(world)

	_window_plants = Node3D.new()
	_window_plants.name = "Fensterpflanzen"
	decor.add_child(_window_plants)
	_ground(batch, world)
	_buildings(batch, world, layout.buildings)
	_backdrop(batch, world)
	_end_house(batch, world)
	_start_barrier(batch, world)
	_markings(batch)
	batch.commit(nav_region)

	var prop_root := Node3D.new()
	prop_root.name = "Requisiten"
	nav_region.add_child(prop_root)
	for c in level["cars"]:
		var col: Array = c[3]
		props.car(prop_root, c[0], c[1], int(c[2]) == 1, Color(col[0], col[1], col[2]), c[4], c[5])
	var k := 0
	for b in level["barrels"]:
		props.barrel(prop_root, b[0], b[1], k)
		k += 1
	for c in level["crates"]:
		props.crate(prop_root, c[0], c[1], c[2], c[3] if c.size() > 3 else 0.0)
	for s in level["sandbags"]:
		props.sandbags(prop_root, s[0], s[1], s[2])
	for d in level["dumpsters"]:
		props.dumpster(prop_root, d[0], d[1])
	for t in level["trees"]:
		props.tree(prop_root, t[0], t[1], int(t[0] * 3 + t[1] * 7))
	# Kulissenstraße hinter der Sperre: geparkte Autos und Laternen wie im Spielbereich
	for c in level.get("backdrop", {}).get("cars", []):
		var bcol: Array = c[3]
		props.car(prop_root, c[0], c[1], int(c[2]) == 1, Color(bcol[0], bcol[1], bcol[2]), c[4], c[5])
	var bl: Array = level.get("backdrop", {}).get("lamps", [])
	if bl.size() == 3:
		var lx: float = bl[0]
		var side := 0
		while lx > float(bl[1]):
			if side % 2 == 0:
				props.lamp(prop_root, lx, -7.6, Vector3.BACK)
			else:
				props.lamp(prop_root, lx, 7.6, Vector3.FORWARD)
			lx -= float(bl[2]) * 0.5
			side += 1
	for t in level.get("backdrop", {}).get("trees", []):
		props.tree(prop_root, t[0], t[1], int(t[0] * 3 + t[1] * 7))
	for bal in layout.balconies:
		props.balcony(prop_root, bal.x, bal.z, bal.y, bal.out)
	_lamps(prop_root)
	var fire: Array = level["fire"]["pos"]
	props.fire(decor, Vector3(fire[0], fire[1], fire[2]))
	_puddles(decor)
	var shops := ShopFronts.new(mats)
	shops.build(ShopFronts.plan(fronts, SHOP_SEED), decor)
	var dressing := StreetDressing.new()
	dressing.build(StreetDressing.plan(level, layout, fronts, lamp_spots()), prop_root, decor)


## Positionen der Balkonschützen (stehen auf dem Balkon, 0,6 m vor der Fassade).
func balcony_spots() -> Array[Vector3]:
	var out: Array[Vector3] = []
	for bal in layout.balconies:
		out.append(Vector3(bal.x, bal.y, bal.z + bal.out.z * 0.6))
	return out


## Richtung zur Straße für einen Balkon.
func balcony_facing(i: int) -> Vector3:
	return layout.balconies[i].out


func _ground(batch: MeshBatcher, world: StaticBody3D) -> void:
	var g: Array = data["ground"]
	batch.box(mats.get_mat(&"asphalt"), Vector3(g[0], -0.3, g[1]), Vector3(g[2], 0, g[3]), Vector2(6, 6), 4)
	_collider(world, Vector3(g[0], -1.0, g[1]), Vector3(g[2], 0, g[3]))
	# Gehwege (15 cm hoch) – Kollision als Platte, Kanten als Rampen (Godot-Körper steigen keine Stufen)
	for s in data["sidewalks"]:
		var lo := Vector3(s[0], 0, s[1])
		var hi := Vector3(s[2], 0.15, s[3])
		batch.box(mats.get_mat(&"walk"), lo, hi, Vector2(2, 2), 4)
		_collider(world, lo, hi)
	for c in data["curbs"]:
		var a := Vector3(c["from"][0], 0, c["from"][1])
		var b := Vector3(c["to"][0], 0, c["to"][1])
		var street := float(c["street_side"])
		var along_x := absf(b.x - a.x) > absf(b.z - a.z)
		if along_x:
			batch.box(mats.get_mat(&"curb"), Vector3(minf(a.x, b.x), 0, a.z - 0.075), Vector3(maxf(a.x, b.x), 0.16, a.z + 0.075), Vector2(1, 1), 1 | 2 | 4 | 16 | 32)
			_ramp(world, Vector3(minf(a.x, b.x), 0, a.z), Vector3(maxf(a.x, b.x), 0, a.z), Vector3(0, 0, street))
		else:
			batch.box(mats.get_mat(&"curb"), Vector3(a.x - 0.075, 0, minf(a.z, b.z)), Vector3(a.x + 0.075, 0.16, maxf(a.z, b.z)), Vector2(1, 1), 1 | 2 | 4 | 16 | 32)
			_ramp(world, Vector3(a.x, 0, minf(a.z, b.z)), Vector3(a.x, 0, maxf(a.z, b.z)), Vector3(street, 0, 0))
	# Außenecke der Kurve: Gehweg als Fächer (Radius 15 um die Kurvenmitte)
	var cv: Dictionary = data["curve"]
	var cen := Vector2(cv["center"][0], cv["center"][1])
	var r := float(cv["radius"])
	var corner := Vector2(cv["outer_corner"][0], cv["outer_corner"][1])
	var n := 16
	var walk := mats.get_mat(&"walk")
	for i in n:
		var a0 := float(i) / n * PI * 0.5
		var a1 := float(i + 1) / n * PI * 0.5
		var p := Vector2(cen.x + sin(a0) * r, cen.y - cos(a0) * r)
		var q := Vector2(cen.x + sin(a1) * r, cen.y - cos(a1) * r)
		var y := 0.15
		batch.quad(walk, Vector3(corner.x, y, corner.y), Vector3(q.x, y, q.y), Vector3(p.x, y, p.y), Vector3(corner.x, y, corner.y), Vector3.UP,
			corner / 2.0, q / 2.0, p / 2.0, corner / 2.0)
		# Bordstein-Kante als schräge Rampe (Kollision)
		var mid := (p + q) * 0.5
		var nrm := (mid - cen).normalized()
		var seg := (q - p)
		var cs := CollisionShape3D.new()
		var shape := ConvexPolygonShape3D.new()
		var inner_p := p
		var inner_q := q
		var outer_p := p + nrm * 0.35
		var outer_q := q + nrm * 0.35
		shape.points = PackedVector3Array([
			Vector3(inner_p.x, 0, inner_p.y), Vector3(inner_q.x, 0, inner_q.y),
			Vector3(outer_p.x, 0.15, outer_p.y), Vector3(outer_q.x, 0.15, outer_q.y),
			Vector3(outer_p.x, 0, outer_p.y), Vector3(outer_q.x, 0, outer_q.y)])
		cs.shape = shape
		world.add_child(cs)
		batch.quad(mats.get_mat(&"curb"), Vector3(p.x, 0, p.y), Vector3(q.x, 0, q.y), Vector3(q.x, 0.16, q.y), Vector3(p.x, 0.16, p.y), Vector3(-nrm.x, 0, -nrm.y),
			Vector2(0, 0), Vector2(seg.length(), 0), Vector2(seg.length(), 0.16), Vector2(0, 0.16))
	# Kollision für den Fächer: grobe Platten
	var x := cen.x
	while x < corner.x:
		var dx := x + 0.5 - cen.x
		var ze := cen.y - sqrt(maxf(0.0, r * r - dx * dx))
		if ze > corner.y:
			_collider(world, Vector3(x, 0, corner.y), Vector3(x + 0.5, 0.15, maxf(corner.y, ze - 0.15)))
		x += 0.5


## Schräge Kante (35 cm) von der Fahrbahn auf den Gehweg entlang a→b; [param to_street] zeigt zur Fahrbahn.
func _ramp(world: StaticBody3D, a: Vector3, b: Vector3, to_street: Vector3) -> void:
	var cs := CollisionShape3D.new()
	var shape := ConvexPolygonShape3D.new()
	var o := to_street * 0.35
	shape.points = PackedVector3Array([a, b, a + Vector3(0, 0.15, 0), b + Vector3(0, 0.15, 0), a + o, b + o])
	cs.shape = shape
	world.add_child(cs)


func _buildings(batch: MeshBatcher, world: StaticBody3D, list: Array[StreetLayout.Building]) -> void:
	for b in list:
		var mat := mats.get_mat(b.facade)
		var along_x := absf(b.front.z) > 0.5
		var u0 := b.lo.x if along_x else b.lo.z
		# Vorderseite erst ab dem ersten Stock; das Erdgeschoss baut _shopfront mit Öffnungen für die Läden
		var ff := _front_flag(b.front)
		var sides := _side_walls(batch, b, list)
		batch.box(mat, b.lo, b.hi, Vector2(3, 3), (1 | 2 | 16 | 32) & ~ff & ~sides, Color.WHITE, u0)
		_upper_wall(batch, b)
		batch.box(mats.get_mat(&"roof"), Vector3(b.lo.x, b.hi.y, b.lo.z), Vector3(b.hi.x, b.hi.y + 0.01, b.hi.z), Vector2(4, 4), 4)
		_collider(world, b.lo, b.hi)
		# Brüstung an der Vorderkante, Gesims über dem Erdgeschoss
		var t := 0.3
		var front_lo := b.lo
		var front_hi := b.hi
		if b.front.z < -0.5:
			front_hi.z = b.lo.z + t
		elif b.front.z > 0.5:
			front_lo.z = b.hi.z - t
		elif b.front.x < -0.5:
			front_hi.x = b.lo.x + t
		else:
			front_lo.x = b.hi.x - t
		batch.box(mats.get_mat(&"parapet"), Vector3(front_lo.x, b.hi.y, front_lo.z), Vector3(front_hi.x, b.hi.y + 0.8, front_hi.z), Vector2(2, 2))
		_cornice(batch, b)
		_shopfront(batch, b)
		_rooftop(batch, b)


func _face_span(b: StreetLayout.Building) -> Array:
	# [Startpunkt, Richtung entlang der Fassade, Länge, Fassadenebene-Punkt]
	if absf(b.front.z) > 0.5:
		var z := b.lo.z if b.front.z < 0.0 else b.hi.z
		return [Vector3(b.lo.x, 0, z), Vector3.RIGHT, b.hi.x - b.lo.x]
	var x := b.lo.x if b.front.x < 0.0 else b.hi.x
	return [Vector3(x, 0, b.lo.z), Vector3.BACK, b.hi.z - b.lo.z]


func _cornice(batch: MeshBatcher, b: StreetLayout.Building) -> void:
	var span := _face_span(b)
	var p: Vector3 = span[0]
	var d: Vector3 = span[1]
	var l: float = span[2]
	var lo := p + Vector3(0, 3.0, 0)
	var hi := p + d * l + Vector3(0, 3.2, 0) + b.front * 0.25
	batch.box(mats.get_mat(&"concrete"), Vector3(minf(lo.x, hi.x), lo.y, minf(lo.z, hi.z)), Vector3(maxf(lo.x, hi.x), hi.y, maxf(lo.z, hi.z)), Vector2(2, 2))


## Bitmaske der Quaderseite, die in Richtung [param front] zeigt (siehe MeshBatcher.box).
static func _front_flag(front: Vector3) -> int:
	if front.z > 0.5:
		return 16
	if front.z < -0.5:
		return 32
	return 1 if front.x > 0.5 else 2


## Erdgeschoss-Fassade (0 bis GROUND_H) mit Aussparungen [param holes] = [[u0, u1, y0, y1], …]
## (u ab Fassadenanfang, nach u sortiert, ohne Überlappung).
func _ground_wall(batch: MeshBatcher, b: StreetLayout.Building, holes: Array) -> void:
	var span := _face_span(b)
	var p: Vector3 = span[0]
	var d: Vector3 = span[1]
	var l: float = span[2]
	var mat := mats.facade(b.facade, &"plain")
	var ff := _front_flag(b.front)
	var u_org := b.lo.x if absf(b.front.z) > 0.5 else b.lo.z
	var piece := func(u0: float, u1: float, y0: float, y1: float) -> void:
		if u1 - u0 < 0.001 or y1 - y0 < 0.001:
			return
		var q0 := p + d * u0
		var q1 := p + d * u1
		batch.box(mat, Vector3(minf(q0.x, q1.x), y0, minf(q0.z, q1.z)), Vector3(maxf(q0.x, q1.x), y1, maxf(q0.z, q1.z)), Vector2(3, 3), ff, Color.WHITE, u_org)
	var cur := 0.0
	for h in holes:
		piece.call(cur, h[0], 0.0, GROUND_H)
		piece.call(h[0], h[1], 0.0, h[2])
		piece.call(h[0], h[1], h[3], GROUND_H)
		cur = h[1]
	piece.call(cur, l, 0.0, GROUND_H)


## Fassade ab dem ersten Stock mit echten Fenstern (Öffnungen + FacadeWindows).
func _upper_wall(batch: MeshBatcher, b: StreetLayout.Building) -> void:
	var span := _face_span(b)
	var u_org := b.lo.x if absf(b.front.z) > 0.5 else b.lo.z
	_window_wall(batch, b, span[0], span[1], span[2], b.front, _front_flag(b.front), u_org, 1)


## Freie Seitenwände (kein Nachbarhaus daneben) bekommen echte Fenster auf allen Geschossen,
## auch im Erdgeschoss; gibt die Bitmaske dieser Seiten zurück (die das Grundgerüst auslässt).
func _side_walls(batch: MeshBatcher, b: StreetLayout.Building, all: Array[StreetLayout.Building]) -> int:
	var mask := 0
	var sides := []
	if absf(b.front.z) > 0.5:
		sides = [[Vector3.RIGHT, 1], [Vector3.LEFT, 2]]
	else:
		sides = [[Vector3.BACK, 16], [Vector3.FORWARD, 32]]
	for sd in sides:
		var n: Vector3 = sd[0]
		if not _side_free(b, n, all):
			continue
		var p: Vector3
		var d: Vector3
		var l: float
		var u_org: float
		if absf(n.x) > 0.5:
			p = Vector3(b.hi.x if n.x > 0.0 else b.lo.x, 0, b.lo.z)
			d = Vector3.BACK
			l = b.hi.z - b.lo.z
			u_org = b.lo.z
		else:
			p = Vector3(b.lo.x, 0, b.hi.z if n.z > 0.0 else b.lo.z)
			d = Vector3.RIGHT
			l = b.hi.x - b.lo.x
			u_org = b.lo.x
		_window_wall(batch, b, p, d, l, n, int(sd[1]), u_org, 0)
		# Gesims über dem Erdgeschoss wie an der Vorderseite
		var g0 := p + Vector3(0, 3.0, 0)
		var g1 := p + d * l + Vector3(0, 3.2, 0) + n * 0.12
		batch.box(mats.get_mat(&"concrete"), Vector3(minf(g0.x, g1.x), g0.y, minf(g0.z, g1.z)), Vector3(maxf(g0.x, g1.x), g1.y, maxf(g0.z, g1.z)), Vector2(2, 2))
		mask |= int(sd[1])
	return mask


## true, wenn an der Seite [param n] kein anderes Haus anliegt.
static func _side_free(b: StreetLayout.Building, n: Vector3, all: Array[StreetLayout.Building]) -> bool:
	for o in all:
		if o == b:
			continue
		var gap := 0.0
		var overlap := 0.0
		if absf(n.x) > 0.5:
			gap = (o.lo.x - b.hi.x) if n.x > 0.0 else (b.lo.x - o.hi.x)
			overlap = minf(b.hi.z, o.hi.z) - maxf(b.lo.z, o.lo.z)
		else:
			gap = (o.lo.z - b.hi.z) if n.z > 0.0 else (b.lo.z - o.hi.z)
			overlap = minf(b.hi.x, o.hi.x) - maxf(b.lo.x, o.lo.x)
		if gap > -1.0 and gap < 1.5 and overlap > 1.0:
			return false
	return true


func _wall_piece(batch: MeshBatcher, mat: Material, p: Vector3, d: Vector3, u0: float, u1: float, y0: float, y1: float, ff: int, u_org: float) -> void:
	if u1 - u0 < 0.001:
		return
	var q0 := p + d * u0
	var q1 := p + d * u1
	batch.box(mat, Vector3(minf(q0.x, q1.x), y0, minf(q0.z, q1.z)), Vector3(maxf(q0.x, q1.x), y1, maxf(q0.z, q1.z)), Vector2(3, 3), ff, Color.WHITE, u_org)


## Wand mit Fensteröffnungen ab Geschoss [param first] (0 = Erdgeschoss) und den Fenstern dahinter.
func _window_wall(batch: MeshBatcher, b: StreetLayout.Building, p: Vector3, d: Vector3, l: float, n: Vector3, ff: int, u_org: float, first: int) -> void:
	var mat := mats.facade(b.facade, &"open")
	var top := b.hi.y
	var piece := func(u0: float, u1: float, y0: float, y1: float) -> void:
		if u1 - u0 < 0.001 or y1 - y0 < 0.001:
			return
		var q0 := p + d * u0
		var q1 := p + d * u1
		batch.box(mat, Vector3(minf(q0.x, q1.x), y0, minf(q0.z, q1.z)), Vector3(maxf(q0.x, q1.x), y1, maxf(q0.z, q1.z)), Vector2(3, 3), ff, Color.WHITE, u_org)
	var holes := FacadeWindows.holes(l, b.floors, first)
	var skipped := []
	if first == 0:
		# Seitenwand: im Erdgeschoss keine Fenster, deren Zimmer in einen Laden ragen würde
		var front_u := l if b.front.dot(d) > 0.0 else 0.0
		var keep := []
		for h in holes:
			var near := minf(absf(float(h[0]) - 0.6 - front_u), absf(float(h[1]) + 0.6 - front_u))
			if float(h[2]) > GROUND_H or near > ShopInteriors.DEPTH + 0.5:
				keep.append(h)
			else:
				skipped.append(h)
		holes = keep
	var plain := mats.facade(b.facade, &"plain")
	var k := first
	while k < b.floors:
		var y0 := k * GROUND_H
		var y1 := minf(y0 + GROUND_H, top)
		var cur := 0.0
		var row := []
		for h in holes + skipped:
			if absf(float(h[2]) - (y0 + FacadeWindows.HOLE_Y.x)) < 0.01:
				row.append(h)
		row.sort_custom(func(x: Array, z: Array) -> bool: return float(x[0]) < float(z[0]))
		for h in row:
			if h in skipped:
				# ganzes Feld ohne Fenster (glatte Wand ohne Stuckrahmen)
				var f0 := float(h[0]) - FacadeWindows.HOLE_U.x
				var f1 := minf(f0 + FacadeWindows.FIELD, l)
				piece.call(cur, f0, y0, y1)
				_wall_piece(batch, plain, p, d, f0, f1, y0, y1, ff, u_org)
				cur = f1
				continue
			piece.call(cur, h[0], y0, y1)
			piece.call(h[0], h[1], y0, h[2])
			piece.call(h[0], h[1], h[3], y1)
			cur = h[1]
		piece.call(cur, l, y0, y1)
		k += 1
	piece.call(0.0, l, b.floors * GROUND_H, top)
	if _windows == null:
		_windows = FacadeWindows.new(mats)
	_windows.build(batch, _window_plants, p, d, n, holes, b.seed_value + ff * 7919)


func _shopfront(batch: MeshBatcher, b: StreetLayout.Building) -> void:
	var span := _face_span(b)
	var p: Vector3 = span[0] + b.front * 0.04
	var d: Vector3 = span[1]
	var l: float = span[2]
	var holes: Array = []
	var rng := RandomNumberGenerator.new()
	rng.seed = b.seed_value
	var x := 0.4
	while x < l - 3.0:
		var seg := minf(l - 0.4 - x, 3.0 + float(rng.randi_range(0, 1)) * 3.0)
		var kind := b.ground
		if kind == &"mix":
			kind = [&"shop", &"shop2", &"garage"][rng.randi_range(0, 2)]
		var a := p + d * x
		var c := p + d * (x + seg)
		var n := b.front
		# Läden baut ShopFronts (Schaufenster, Tür, Schild); hier nur Garagen als Fläche
		if not (kind == &"shop" or kind == &"shop2") or (c - a).length() < ShopFronts.MIN_WIDTH:
			# Garagen und zu schmale Läden: glatte Wand, davor echte Rolltore (StreetDressing)
			kind = &"garage"
		else:
			var lay := ShopFronts.layout_span((c - a).length())
			var win: Vector2 = lay["window"]
			var door: Vector2 = lay["door"]
			holes.append([x + win.x, x + win.y, ShopFronts.SILL, ShopFronts.GLASS_TOP])
			holes.append([x + door.x, x + door.y, 0.0, ShopFronts.GLASS_TOP])
		fronts.append({"a": a - n * 0.04, "c": c - n * 0.04, "n": n, "kind": kind})
		x += seg + 0.6
	_ground_wall(batch, b, holes)


func _rooftop(batch: MeshBatcher, b: StreetLayout.Building) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = b.seed_value * 3 + 1
	var n := 1 + rng.randi_range(0, 2)
	for k in n:
		var cx := lerpf(b.lo.x + 1.0, b.hi.x - 1.0, rng.randf())
		var cz := lerpf(b.lo.z + 1.5, b.hi.z - 1.5, rng.randf())
		var h := b.hi.y
		if rng.randf() < 0.5:
			batch.box(mats.get_mat(&"concrete"), Vector3(cx - 0.4, h, cz - 0.4), Vector3(cx + 0.4, h + 1.4 + rng.randf() * 1.2, cz + 0.4))
		else:
			batch.box(mats.get_mat(&"metal"), Vector3(cx - 0.6, h, cz - 0.45), Vector3(cx + 0.6, h + 0.9, cz + 0.45))


## Die Straße läuft hinter der Startsperre weiter (nur zum Ansehen, der Spieler kommt nicht hin):
## Fahrbahn, Gehwege, Bordsteine und Häuserzeilen aus „backdrop“ in den Leveldaten. Die Häuser
## haben Kollision, damit nichts hindurchfliegt; die Sperre bleibt das Ende des Spielbereichs.
func _backdrop(batch: MeshBatcher, world: StaticBody3D) -> void:
	var bd: Dictionary = data.get("backdrop", {})
	if bd.is_empty():
		return
	var g: Array = bd["ground"]
	batch.box(mats.get_mat(&"asphalt"), Vector3(g[0], -0.3, g[1]), Vector3(g[2], 0, g[3]), Vector2(6, 6), 4)
	_collider(world, Vector3(g[0], -1.0, g[1]), Vector3(g[2], 0, g[3]))
	for w in bd["sidewalks"]:
		batch.box(mats.get_mat(&"walk"), Vector3(w[0], 0, w[1]), Vector3(w[2], 0.15, w[3]), Vector2(2, 2), 4)
		# Bordstein an der Fahrbahnseite
		var zc: float = w[1] if absf(w[1]) < absf(w[3]) else w[3]
		batch.box(mats.get_mat(&"curb"), Vector3(w[0], 0, zc - 0.075), Vector3(w[2], 0.16, zc + 0.075), Vector2(1, 1), 1 | 2 | 4 | 16 | 32)
	# Mittelmarkierung
	var mx: float = g[2] - 3.0
	while mx > g[0]:
		batch.box(mats.get_mat(&"white"), Vector3(mx - 3.0, 0, -0.1), Vector3(mx, 0.012, 0.1), Vector2(1, 1), 4)
		mx -= 6.0
	var far := StreetLayout.new()
	far.compute({"building_rows": bd["building_rows"], "facades": data["facades"], "row_rotation": data.get("row_rotation", {})})
	_buildings(batch, world, far.buildings)


func _end_house(batch: MeshBatcher, world: StaticBody3D) -> void:
	var e: Dictionary = data["end_house"]
	var lo := Vector3(e["x0"], 0, e["z0"])
	var hi := Vector3(e["x1"], float(e["floors"]) * 3.0 + 0.6, e["z1"])
	# Vorderseite (−z, zur Straße): Erdgeschoss glatt mit Tür, darüber echte Fenster; freie Seiten ebenso
	var house := StreetLayout.Building.new()
	house.lo = lo
	house.hi = hi
	house.floors = int(e["floors"])
	house.facade = &"fBrickL"
	house.front = Vector3.FORWARD
	house.seed_value = 4711
	var sides := _side_walls(batch, house, layout.buildings)
	batch.box(mats.get_mat(&"fBrickL"), lo, hi, Vector2(3, 3), (1 | 2 | 16) & ~sides, Color.WHITE, lo.x)
	batch.box(mats.facade(&"fBrickL", &"plain"), lo, Vector3(hi.x, GROUND_H, hi.z), Vector2(3, 3), 32, Color.WHITE, lo.x)
	_window_wall(batch, house, Vector3(lo.x, 0, lo.z), Vector3.RIGHT, hi.x - lo.x, Vector3.FORWARD, 32, lo.x, 1)
	batch.box(mats.get_mat(&"roof"), Vector3(lo.x, hi.y, lo.z), Vector3(hi.x, hi.y + 0.01, hi.z), Vector2(4, 4), 4)
	_collider(world, lo, hi)
	var dx := float(e["door_x"])
	# Tür (dunkles Holz) mit Rahmen und grüner Lampe darüber
	batch.box(mats.get_mat(&"concrete"), Vector3(dx - 1.1, 0, lo.z - 0.12), Vector3(dx + 1.1, 2.6, lo.z), Vector2(1, 1), 1 | 2 | 4 | 32)
	var door := StandardMaterial3D.new()
	door.albedo_color = Color(0.22, 0.14, 0.08)
	door.roughness = 0.7
	batch.box(door, Vector3(dx - 0.8, 0.0, lo.z - 0.16), Vector3(dx + 0.8, 2.3, lo.z - 0.12), Vector2(1, 1), 32)
	batch.box(mats.get_mat(&"lamp_green"), Vector3(dx - 0.6, 2.85, lo.z - 0.2), Vector3(dx + 0.6, 3.05, lo.z - 0.08))


func _start_barrier(batch: MeshBatcher, world: StaticBody3D) -> void:
	var s: Dictionary = data["start_barrier"]
	var x := float(s["x"])
	var z := float(s["z0"]) - 3.0
	var k := 0
	while z < float(s["z1"]) + 3.0:
		var m := ModelSlots.instance_fitted("props/barrier", 1.95, k)
		if m:
			m.rotation.y = PI * 0.5
			m.position = Vector3(x, 0, z + 0.95)
			world.add_child(m)
		else:
			batch.box(mats.get_mat(&"concrete"), Vector3(x - 0.3, 0, z), Vector3(x + 0.3, 1.0, z + 1.9), Vector2(2, 2))
			batch.box(mats.get_mat(&"white"), Vector3(x - 0.31, 0.55, z), Vector3(x + 0.31, 0.7, z + 1.9), Vector2(2, 2), 1 | 2, Color(0.9, 0.2, 0.15))
		z += 2.0
		k += 1
	_collider(world, Vector3(x - 0.3, 0, float(s["z0"]) - 3.0), Vector3(x + 0.3, 6.0, float(s["z1"]) + 3.0))


func _markings(batch: MeshBatcher) -> void:
	var white := mats.get_mat(&"white")
	var x := 0.0
	while x < 68.0:
		batch.box(white, Vector3(x, 0, -0.1), Vector3(x + 3, 0.012, 0.1), Vector2(1, 1), 4)
		x += 6.0
	var cv: Dictionary = data["curve"]
	var cen := Vector2(cv["center"][0], cv["center"][1])
	for i in 6:
		var a0 := (i * 2 + 0.25) / 12.0 * PI * 0.5
		var a1 := (i * 2 + 1.25) / 12.0 * PI * 0.5
		var p := func(a: float, rr: float) -> Vector3: return Vector3(cen.x + sin(a) * rr, 0.012, cen.y - cos(a) * rr)
		batch.quad(white, p.call(a0, 8.9), p.call(a1, 8.9), p.call(a1, 9.1), p.call(a0, 9.1), Vector3.UP, Vector2.ZERO, Vector2.RIGHT, Vector2.ONE, Vector2.DOWN)
	var z := 16.0
	while z < 98.0:
		batch.box(white, Vector3(79.9, 0, z), Vector3(80.1, 0.012, z + 3), Vector2(1, 1), 4)
		z += 6.0


func _lamps(parent: Node3D) -> void:
	for l in lamp_spots():
		props.lamp(parent, l[0].x, l[0].z, l[1])


## Laternenplätze: [Position, Richtung zur Fahrbahn].
func lamp_spots() -> Array:
	var out := []
	var lx := 6.0
	while lx < 70.0:
		out.append([Vector3(lx, 0, -7.6), Vector3.BACK])
		if lx + 9.0 < 70.0:
			out.append([Vector3(lx + 9.0, 0, 7.6), Vector3.FORWARD])
		lx += 18.0
	var z := 20.0
	while z < 100.0:
		out.append([Vector3(72.4, 0, z), Vector3.RIGHT])
		out.append([Vector3(87.6, 0, z + 9.0), Vector3.LEFT])
		z += 18.0
	return out


func _puddles(decor: Node3D) -> void:
	var b := MeshBatcher.new()
	for p in data["puddles"]:
		b.box(mats.get_mat(&"puddle"), Vector3(p[0] - p[2] * 0.5, 0.0, p[1] - p[3] * 0.5), Vector3(p[0] + p[2] * 0.5, 0.008, p[1] + p[3] * 0.5), Vector2(2, 2), 4)
	b.commit(decor, false)


func _collider(world: StaticBody3D, lo: Vector3, hi: Vector3) -> void:
	var cs := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = hi - lo
	cs.shape = s
	cs.position = (lo + hi) * 0.5
	world.add_child(cs)
