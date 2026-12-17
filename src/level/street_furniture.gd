class_name StreetFurniture
extends RefCounted
## Stadtmöblierung und Kleinkram für "Die Straße", damit die Straße bewohnt wirkt:
## an der Bordsteinkante Bänke, Poller, Fahrradbügel, Briefkästen, Litfaßsäulen, eine
## Bushaltestelle, Pflanzkübel und Absperrgitter; auf der Fahrbahn geparkte Autos, Warnbaken
## und Absperrungen; überall Müllsäcke, Flaschen, Becher, Glasscherben, Papier und Laub.
##
## [method plan] liefert reine Daten (deterministisch, testbar). [method make] baut ein Teil.
## Kleinkram (Scherben, Papier, Laub, Flaschen) wird gesammelt als MultiMesh gezeichnet.

## Abstand der Möbel zur Bordsteinkante (auf dem Gehweg) und Breite des Gehwegs.
const CURB_IN := 0.65
const WALK_W := 3.0
## Schritt entlang der Bordsteinkante.
const STEP_MIN := 3.5
const STEP_MAX := 6.5
## Abstand zu Gegnern, Gegenständen, Laternen, Bäumen (zusätzlich zum Platzbedarf).
const CLEAR := 1.0
## Fahrbahnteile halten mehr Abstand zu Gegnern und Wegen, damit der Spielfluss frei bleibt.
const ROAD_CLEAR := 2.5
const EXIT_Z := 98.0
const CURB_WEIGHTS := {
	"none": 12, "bench": 14, "bollards": 12, "bike_rack": 9, "mailbox": 5, "litfass": 5,
	"planter": 10, "crowd_barrier": 9, "trashbags": 10, "bus_shelter": 6,
}
const CAPS := {"bus_shelter": 1, "litfass": 2, "mailbox": 2, "parked_car": 4, "bike_rack": 5}
## Platzbedarf (Radius) am Boden.
const FOOTPRINT := {
	"bench": 1.3, "bollards": 1.6, "bike_rack": 1.3, "mailbox": 0.35, "litfass": 0.8, "planter": 0.7,
	"crowd_barrier": 1.2, "trashbags": 0.8, "bus_shelter": 2.6, "parked_car": 2.4, "red_barrier": 1.2,
	"drum": 0.45,
}
## Mengen für den Kleinkram.
const LITTER_COUNT := 70
const SHARD_COUNT := 160
const PAPER_COUNT := 140
const LEAF_COUNT := 520

## Modellfächer: [Fach, Größe, nach Höhe, Kollision (Box) oder ZERO, Schatten].
const MODELS := {
	"trashbag": ["props/trashbag", 0.75, true, Vector3.ZERO, false],
	"crowd_barrier": ["props/metal_barrier", 1.1, true, Vector3(2.1, 1.1, 0.5), true],
	"red_barrier": ["props/red_barrier", 0.95, true, Vector3(1.85, 0.95, 0.6), true],
	"drum": ["props/oil_barrel", 1.05, true, Vector3(0.6, 1.05, 0.6), true],
	"bollard": ["props/bollard", 0.95, true, Vector3.ZERO, false],
	"jerrycan": ["props/clutter", 0.45, true, Vector3.ZERO, false],
}
## Kleinkram-Fächer für die MultiMeshes: [Fach, Größe nach Höhe].
const SCATTER := {
	"bottle": ["props/litter", 0.3],
	"shard": ["props/shards", 0.03],
}

var _mats := LevelMaterials.new()
var _cache: Dictionary = {}


# ---------------------------------------------------------------- Planung

## Plant alles zusätzlich zu [param placed] (bereits geplante Streudeko).
## [param taken] sind belegte Bodenpunkte (siehe [method StreetDressing.occupied_points]).
static func plan(level: Dictionary, taken: Array[Vector2], placed: Array[Dictionary]) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var counts := {}
	var walks: Array = level.get("sidewalks", [])
	var cars: Array = level.get("cars", [])
	var route := route_points(level)
	_plan_shelter(out, level, taken, placed, counts)
	var ci := 0
	for c in level.get("curbs", []):
		ci += 1
		var a := Vector3(c["from"][0], 0, c["from"][1])
		var b := Vector3(c["to"][0], 0, c["to"][1])
		var street := float(c["street_side"])
		var along := (b - a).normalized()
		var n := Vector3(0, 0, street) if absf(along.x) > 0.5 else Vector3(street, 0, 0)
		var l := a.distance_to(b)
		var rng := RandomNumberGenerator.new()
		rng.seed = 9100 + ci * 17
		var t := rng.randf_range(2.0, 5.0)
		while t < l - 2.0:
			var kind := _pick(rng, counts)
			if kind != "none":
				var pos := a + along * t - n * CURB_IN
				pos.y = 0.15
				var item := {"kind": kind, "pos": pos, "yaw": _yaw_along(along), "size": 0.0, "pick": int(t) + ci}
				if kind in ["bench", "mailbox", "litfass"]:
					# Sitz- und Schauseite zum Gehweg
					item["yaw"] = atan2(-n.x, -n.z)
				if kind == "bus_shelter":
					# offen zur Straße, Rückwand zur Hauswand
					item["yaw"] = atan2(n.x, n.z)
					item["pos"] = a + along * t - n * 1.35 + Vector3(0, 0.15, 0)
				# bei Platzmangel etwas verschieben
				for shift in [0.0, 1.2, -1.2, 2.4]:
					var tp: Vector3 = item["pos"] + along * shift
					if _free(tp, kind, taken, cars, walks, placed, out, CLEAR):
						item["pos"] = tp
						counts[kind] = int(counts.get(kind, 0)) + 1
						out.append(item)
						break
			t += rng.randf_range(STEP_MIN, STEP_MAX)
	_plan_road(out, level, taken, route, placed, counts)
	_plan_scatter(out, level, taken, placed)
	return out


## Eine Bushaltestelle am ersten passenden Platz der ersten Bordsteinkante.
static func _plan_shelter(out: Array[Dictionary], level: Dictionary, taken: Array[Vector2], placed: Array[Dictionary], counts: Dictionary) -> void:
	var curbs: Array = level.get("curbs", [])
	if curbs.is_empty():
		return
	for c in curbs:
		var a := Vector3(c["from"][0], 0, c["from"][1])
		var b := Vector3(c["to"][0], 0, c["to"][1])
		var along := (b - a).normalized()
		var street := float(c["street_side"])
		var n := Vector3(0, 0, street) if absf(along.x) > 0.5 else Vector3(street, 0, 0)
		var t := 14.0
		while t < a.distance_to(b) - 4.0:
			var p := a + along * t - n * 1.35 + Vector3(0, 0.15, 0)
			if _free(p, "bus_shelter", taken, level.get("cars", []), level.get("sidewalks", []), placed, out, CLEAR):
				out.append({"kind": "bus_shelter", "pos": p, "yaw": atan2(n.x, n.z), "size": 0.0, "pick": 0})
				counts["bus_shelter"] = 1
				return
			t += 1.0


## Punkte der Patrouillenwege (alle 1 m), damit nichts im Weg steht.
static func route_points(level: Dictionary) -> Array[Vector2]:
	var pts: Array[Vector2] = []
	for e in level.get("enemies", []):
		var r: Array = e.get("route", [])
		for i in range(r.size() - 1):
			var p := Vector2(r[i][0], r[i][1])
			var q := Vector2(r[i + 1][0], r[i + 1][1])
			var steps := int(ceil(p.distance_to(q)))
			for k in steps + 1:
				pts.append(p.lerp(q, float(k) / maxf(steps, 1)))
	return pts


## Ist der Parkplatz frei? Rechteck des Autos (4,4 × 1,8 m, 1 m Rand) gegen belegte Punkte
## und andere Autos.
static func car_spot_free(p: Vector3, along_z: bool, taken: Array[Vector2], cars: Array) -> bool:
	if p.z > EXIT_Z:
		return false
	var size := Vector2(1.8, 4.4) if along_z else Vector2(4.4, 1.8)
	var rect := Rect2(Vector2(p.x, p.z) - size * 0.5, size).grow(1.0)
	for q in taken:
		if rect.has_point(q):
			return false
	for c in cars:
		if SpawnClearance.car_rect(c).grow(1.0).intersects(rect):
			return false
	return true


## Liegt [param p] auf der Fahrbahn (nicht auf einem Gehweg, innerhalb des Straßenzugs)?
static func on_road(p: Vector3, level: Dictionary) -> bool:
	if StreetDressing.on_sidewalk(p, level.get("sidewalks", []), -0.3):
		return false
	var main := p.x > -16.0 and p.x < 86.0 and p.z > -6.0 and p.z < 6.0
	var side := p.x > 74.0 and p.x < 86.0 and p.z > -6.0 and p.z < 100.0
	return main or side


static func _plan_road(out: Array[Dictionary], level: Dictionary, taken: Array[Vector2], route: Array[Vector2], placed: Array[Dictionary], counts: Dictionary) -> void:
	var cars: Array = level.get("cars", [])
	var road_taken: Array[Vector2] = taken.duplicate()
	road_taken.append_array(route)
	# Geparkte Autos am Fahrbahnrand (Parkstreifen 1,3 m vor dem Bordstein)
	var spots := [
		[Vector3(27.0, 0, -4.7), 0], [Vector3(53.0, 0, 4.7), 0], [Vector3(-2.0, 0, 4.7), 0],
		[Vector3(32.0, 0, 4.7), 0], [Vector3(75.3, 0, 45.0), 1], [Vector3(84.7, 0, 60.0), 1],
		[Vector3(75.3, 0, 82.0), 1], [Vector3(84.7, 0, 20.0), 1],
	]
	var k := 0
	for s in spots:
		k += 1
		if int(counts.get("parked_car", 0)) >= int(CAPS["parked_car"]):
			break
		var p: Vector3 = s[0]
		if car_spot_free(p, int(s[1]) == 1, road_taken, cars):
			counts["parked_car"] = int(counts.get("parked_car", 0)) + 1
			out.append({"kind": "parked_car", "pos": p, "yaw": PI * 0.5 if int(s[1]) == 1 else 0.0, "size": 0.0, "pick": k * 3 + 1})
	# Warnbaken und Absperrungen rund um das brennende Wrack und die Kurve
	var rng := RandomNumberGenerator.new()
	rng.seed = 5150
	var groups := [Vector3(36.0, 0, -3.8), Vector3(44.0, 0, 0.4), Vector3(14.0, 0, 2.6), Vector3(79.0, 0, 16.0), Vector3(81.0, 0, 70.0), Vector3(-6.0, 0, -2.0)]
	for g in groups:
		for i in 3:
			var kind := "drum" if i != 1 else ("red_barrier" if rng.randf() < 0.6 else "crowd_barrier")
			var p: Vector3 = g + Vector3(rng.randf_range(-1.6, 1.6), 0, rng.randf_range(-1.2, 1.2))
			if on_road(p, level) and _road_free(p, kind, road_taken, cars, placed, out):
				out.append({"kind": kind, "pos": p, "yaw": rng.randf_range(-0.6, 0.6) + (PI * 0.5 if g.x > 73.0 else 0.0), "size": 0.0, "pick": i})


static func _plan_scatter(out: Array[Dictionary], level: Dictionary, taken: Array[Vector2], placed: Array[Dictionary]) -> void:
	var walks: Array = level.get("sidewalks", [])
	var rng := RandomNumberGenerator.new()
	rng.seed = 2718
	# Rinnstein-Streifen (0,2–1,4 m vor dem Bordstein) und Gehwege
	var curbs: Array = level.get("curbs", [])
	for i in LITTER_COUNT + PAPER_COUNT + LEAF_COUNT:
		var kind := "bottle" if i < LITTER_COUNT else ("paper" if i < LITTER_COUNT + PAPER_COUNT else "leaf")
		var p := Vector3.ZERO
		if kind == "leaf" and rng.randf() < 0.6:
			# Laub unter den Bäumen
			var trees: Array = level.get("trees", [])
			var tr: Array = trees[rng.randi() % trees.size()]
			var ang := rng.randf() * TAU
			p = Vector3(tr[0], 0, tr[1]) + Vector3(cos(ang), 0, sin(ang)) * sqrt(rng.randf()) * 4.0
		elif rng.randf() < 0.5:
			var c: Dictionary = curbs[rng.randi() % curbs.size()]
			var a := Vector3(c["from"][0], 0, c["from"][1])
			var b := Vector3(c["to"][0], 0, c["to"][1])
			var along := (b - a).normalized()
			var n := Vector3(0, 0, float(c["street_side"])) if absf(along.x) > 0.5 else Vector3(float(c["street_side"]), 0, 0)
			p = a.lerp(b, rng.randf()) + n * rng.randf_range(0.15, 1.4)
		else:
			var w: Array = walks[rng.randi() % walks.size()]
			p = Vector3(rng.randf_range(w[0], w[2]), 0, rng.randf_range(w[1], w[3]))
		if p.z > EXIT_Z:
			continue
		p.y = 0.15 if StreetDressing.on_sidewalk(p, walks, -0.05) else 0.0
		out.append({"kind": kind, "pos": p, "yaw": rng.randf() * TAU, "size": rng.randf_range(0.7, 1.3), "pick": rng.randi() % 64})
	# Glasscherben vor Ladenfronten und rund um das Wrack
	for i in SHARD_COUNT:
		var p := Vector3.ZERO
		if i % 3 == 0:
			p = Vector3(40.0, 0, -1.6) + Vector3(rng.randf_range(-4, 4), 0, rng.randf_range(-3, 3))
		else:
			var w: Array = walks[rng.randi() % walks.size()]
			p = Vector3(rng.randf_range(w[0], w[2]), 0, rng.randf_range(w[1], w[3]))
		if p.z > EXIT_Z:
			continue
		p.y = 0.15 if StreetDressing.on_sidewalk(p, walks, -0.05) else 0.0
		out.append({"kind": "shard", "pos": p, "yaw": rng.randf() * TAU, "size": rng.randf_range(0.6, 1.6), "pick": i})
	# Müllsäcke neben Mülleimern und Containern, Kanister bei den Sandsäcken
	var near: Array[Vector3] = []
	for it in placed:
		if it["kind"] in ["bin", "cardboard_pile"]:
			near.append(it["pos"])
	for d in level.get("dumpsters", []):
		near.append(Vector3(d[0] + 1.6, 0.15, d[1]))
	for q in near:
		if rng.randf() < 0.6:
			var p: Vector3 = q + Vector3(rng.randf_range(-0.9, 0.9), 0, rng.randf_range(-0.6, 0.6))
			if StreetDressing.on_sidewalk(p, walks, 0.3):
				out.append({"kind": "trashbag", "pos": Vector3(p.x, 0.15, p.z), "yaw": rng.randf() * TAU, "size": 0.0, "pick": rng.randi() % 4})
	for s in level.get("sandbags", []):
		for j in 2:
			var p := Vector3(s[0] + rng.randf_range(-1.2, 1.2), 0, s[1] + (1.0 if j == 0 else -1.0) * rng.randf_range(0.8, 1.2))
			out.append({"kind": "jerrycan", "pos": p, "yaw": rng.randf() * TAU, "size": 0.0, "pick": j})


static func _free(pos: Vector3, kind: String, taken: Array[Vector2], cars: Array, walks: Array, placed: Array[Dictionary], planned: Array[Dictionary], clear: float) -> bool:
	if pos.z > EXIT_Z or not StreetDressing.on_sidewalk(pos, walks, 0.1):
		return false
	return _clear_of(pos, kind, taken, cars, placed, planned, clear)


static func _road_free(pos: Vector3, kind: String, taken: Array[Vector2], cars: Array, placed: Array[Dictionary], planned: Array[Dictionary]) -> bool:
	if pos.z > EXIT_Z:
		return false
	return _clear_of(pos, kind, taken, cars, placed, planned, ROAD_CLEAR)


static func _clear_of(pos: Vector3, kind: String, taken: Array[Vector2], cars: Array, placed: Array[Dictionary], planned: Array[Dictionary], clear: float) -> bool:
	var p := Vector2(pos.x, pos.z)
	var r := float(FOOTPRINT.get(kind, 0.4))
	for q in taken:
		if p.distance_to(q) < clear + r:
			return false
	for c in cars:
		if SpawnClearance.car_rect(c).grow(r + 0.5).has_point(p):
			return false
	for list in [placed, planned]:
		for o in list:
			var op: Vector3 = o["pos"]
			if absf(op.y - pos.y) < 0.1 and p.distance_to(Vector2(op.x, op.z)) < r + float(FOOTPRINT.get(o["kind"], StreetDressing.FOOTPRINT.get(o["kind"], 0.35))) + 0.3:
				return false
	return true


static func _pick(rng: RandomNumberGenerator, counts: Dictionary) -> String:
	var total := 0
	for k in CURB_WEIGHTS:
		total += int(CURB_WEIGHTS[k])
	var x := rng.randi_range(0, total - 1)
	for k in CURB_WEIGHTS:
		x -= int(CURB_WEIGHTS[k])
		if x < 0:
			if CAPS.has(k) and int(counts.get(k, 0)) >= int(CAPS[k]):
				return "none"
			return k
	return "none"


static func _yaw_along(d: Vector3) -> float:
	return atan2(-d.z, d.x)


## Kleinkram, der gesammelt als MultiMesh gezeichnet wird.
static func is_scatter(kind: String) -> bool:
	return kind in ["bottle", "shard", "paper", "leaf"]


## Liefert true, wenn [param kind] von diesem Modul gebaut wird.
static func handles(kind: String) -> bool:
	return is_scatter(kind) or MODELS.has(kind) or kind in ["bench", "bollards", "bike_rack", "mailbox", "litfass", "planter", "bus_shelter", "parked_car", "trashbags"]


# ---------------------------------------------------------------- Bauen

## Baut alle Teile dieses Moduls aus [param items]. Teile mit Kollision unter [param solid].
func build(items: Array[Dictionary], solid: Node3D, decor: Node3D) -> void:
	var scatter := {}
	for it in items:
		var kind: String = it["kind"]
		if not handles(kind):
			continue
		if is_scatter(kind):
			if not scatter.has(kind):
				scatter[kind] = []
			scatter[kind].append(it)
			continue
		var node := make(it)
		if node == null:
			continue
		(solid if node is StaticBody3D else decor).add_child(node)
	for kind in scatter:
		_build_scatter(kind, scatter[kind], decor)


## Baut ein einzelnes Teil (oder null, wenn das Modellfach leer ist).
func make(it: Dictionary) -> Node3D:
	var kind: String = it["kind"]
	var root: Node3D
	match kind:
		"bench":
			root = _bench()
		"bollards":
			root = _bollards(int(it.get("pick", 0)))
		"bike_rack":
			root = _bike_rack()
		"mailbox":
			root = _mailbox()
		"litfass":
			root = _litfass(int(it.get("pick", 0)))
		"planter":
			root = _planter()
		"bus_shelter":
			root = _bus_shelter()
		"parked_car":
			root = _parked_car(int(it.get("pick", 0)))
		"trashbags":
			root = _trashbag_pile(int(it.get("pick", 0)))
		_:
			root = _model(kind, int(it.get("pick", 0)))
	if root == null:
		return null
	root.name = kind
	root.position = it["pos"]
	root.rotation.y = it["yaw"]
	return root


func _model(kind: String, pick: int) -> Node3D:
	var spec: Array = MODELS[kind]
	var m := ModelSlots.instance_fitted(spec[0], spec[1], pick, spec[2])
	if m == null:
		return null
	if not spec[4]:
		_no_shadow(m)
	var col: Vector3 = spec[3]
	var root: Node3D = StaticBody3D.new() if col != Vector3.ZERO else Node3D.new()
	if col != Vector3.ZERO:
		_shape(root, col, Vector3(0, col.y * 0.5, 0))
	root.add_child(m)
	return root


func _bench() -> Node3D:
	var root := StaticBody3D.new()
	# echte Parkbank (Holz und Stahl, 2,45 m) im Fach props/bench, sonst die gebaute
	var m := ModelSlots.instance_fitted("props/bench", 0.87, 0, true)
	if m:
		root.add_child(m)
		_shape(root, Vector3(2.4, 0.9, 0.62), Vector3(0, 0.45, 0))
		return root
	var steel := _mat("steel_dark")
	var wood := _mat("bench_wood")
	for sx in [-0.75, 0.75]:
		_box(root, Vector3(0.06, 0.42, 0.5), Vector3(sx, 0.21, 0.02), steel)
		_box(root, Vector3(0.06, 0.48, 0.06), Vector3(sx, 0.62, -0.24), steel, Vector3(-0.2, 0, 0))
	for i in 3:
		_box(root, Vector3(1.8, 0.04, 0.13), Vector3(0, 0.44, -0.16 + i * 0.16), wood)
	for i in 2:
		_box(root, Vector3(1.8, 0.12, 0.035), Vector3(0, 0.62 + i * 0.17, -0.27 - i * 0.035), wood, Vector3(-0.2, 0, 0))
	_shape(root, Vector3(1.8, 0.9, 0.6), Vector3(0, 0.45, 0))
	return root


func _bollards(pick: int) -> Node3D:
	var root := Node3D.new()
	for i in 3:
		var x := (i - 1) * 1.4
		var body := StaticBody3D.new()
		body.position = Vector3(x, 0, 0)
		var m := ModelSlots.instance_fitted("props/bollard", 0.95, pick + i, true)
		if m:
			body.add_child(m)
		else:
			_cyl(body, 0.06, 0.95, Vector3(0, 0.475, 0), _mat("steel_dark"))
			_cyl(body, 0.062, 0.06, Vector3(0, 0.82, 0), _mat("reflect"))
		var cs := CollisionShape3D.new()
		var sh := CylinderShape3D.new()
		sh.radius = 0.08
		sh.height = 0.95
		cs.shape = sh
		cs.position.y = 0.475
		body.add_child(cs)
		root.add_child(body)
	return root


func _bike_rack() -> Node3D:
	var root := StaticBody3D.new()
	var m := ModelSlots.instance_fitted("props/bike_rack", 2.1)
	if m:
		root.add_child(m)
		_shape(root, Vector3(2.1, 0.75, 0.12), Vector3(0, 0.375, 0))
		return root
	var steel := _mat("galvanized")
	for i in 3:
		var x := (i - 1) * 0.9
		for sz in [-0.3, 0.3]:
			_cyl(root, 0.025, 0.8, Vector3(x, 0.4, sz), steel)
		_cyl(root, 0.025, 0.6, Vector3(x, 0.8, 0), steel, Vector3(PI * 0.5, 0, 0))
	_shape(root, Vector3(2.0, 0.8, 0.12), Vector3(0, 0.4, 0))
	return root


func _mailbox() -> Node3D:
	var root := StaticBody3D.new()
	var m := ModelSlots.instance_fitted("props/post_box", 1.25, 0, true)
	if m:
		root.add_child(m)
		_shape(root, Vector3(0.5, 1.25, 0.45), Vector3(0, 0.625, 0))
		return root
	var yellow := _mat("post_yellow")
	_cyl(root, 0.045, 0.85, Vector3(0, 0.425, 0), _mat("steel_dark"))
	_box(root, Vector3(0.52, 0.5, 0.36), Vector3(0, 1.1, 0), yellow)
	_cyl(root, 0.26, 0.36, Vector3(0, 1.35, 0), yellow, Vector3(PI * 0.5, 0, 0), 0.5)
	_box(root, Vector3(0.3, 0.025, 0.02), Vector3(0, 1.22, 0.185), _mat("steel_dark"))
	_shape(root, Vector3(0.52, 1.5, 0.4), Vector3(0, 0.75, 0))
	return root


func _litfass(pick: int) -> Node3D:
	var root := StaticBody3D.new()
	var m := ModelSlots.instance_fitted("props/litfass", 3.4, pick, true)
	if m:
		root.add_child(m)
		var mcs := CollisionShape3D.new()
		var msh := CylinderShape3D.new()
		msh.radius = 0.62
		msh.height = 3.4
		mcs.shape = msh
		mcs.position.y = 1.7
		root.add_child(mcs)
		return root
	var green := _mat("litfass_green")
	_cyl(root, 0.7, 0.3, Vector3(0, 0.15, 0), green)
	var posters := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = 0.62
	c.bottom_radius = 0.62
	c.height = 2.3
	c.cap_top = false
	c.cap_bottom = false
	posters.mesh = c
	posters.material_override = _poster_mat(pick)
	posters.position.y = 1.45
	root.add_child(posters)
	_cyl(root, 0.72, 0.12, Vector3(0, 2.66, 0), green)
	var dome := MeshInstance3D.new()
	var s := SphereMesh.new()
	s.radius = 0.68
	s.height = 0.5
	s.is_hemisphere = true
	dome.mesh = s
	dome.material_override = green
	dome.position.y = 2.72
	root.add_child(dome)
	var cs := CollisionShape3D.new()
	var sh := CylinderShape3D.new()
	sh.radius = 0.7
	sh.height = 3.0
	cs.shape = sh
	cs.position.y = 1.5
	root.add_child(cs)
	return root


func _planter() -> Node3D:
	var root := StaticBody3D.new()
	var box := ModelSlots.instance_fitted("shop/planter_box_01", 1.4)
	if box:
		# Holzkübel (Poly Haven) mit echten Pflanzen
		root.add_child(box)
		var top := 0.425 * 1.4 / 0.913
		for i in 3:
			var plant := ModelSlots.instance_fitted("shop/anthurium_botany_01", 0.5, i + 1)
			if plant:
				plant.position = Vector3(-0.42 + i * 0.42, top - 0.04, 0)
				plant.rotation.y = float(i) * 1.7
				root.add_child(plant)
		_shape(root, Vector3(1.4, top, 0.64), Vector3(0, top * 0.5, 0))
		return root
	var conc := _mats.get_mat(&"concrete")
	_box(root, Vector3(1.4, 0.55, 0.7), Vector3(0, 0.275, 0), conc)
	_box(root, Vector3(1.28, 0.04, 0.58), Vector3(0, 0.52, 0), _mat("soil"))
	# vertrocknete Stauden aus gekreuzten Flächen
	var rng := RandomNumberGenerator.new()
	rng.seed = 77
	for i in 5:
		var tuft := MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(0.5, 0.45)
		tuft.mesh = q
		tuft.material_override = _mat("dry_grass")
		tuft.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		tuft.position = Vector3(-0.45 + i * 0.22, 0.75, rng.randf_range(-0.12, 0.12))
		tuft.rotation.y = rng.randf() * PI
		root.add_child(tuft)
	_shape(root, Vector3(1.4, 0.55, 0.7), Vector3(0, 0.275, 0))
	return root


func _bus_shelter() -> Node3D:
	var root := StaticBody3D.new()
	# echtes Modell (Glaswände, Werbeplakat, Sitzbank), offene Seite nach +z
	var model := ModelSlots.instance_fitted("props/bus_shelter", 3.39)
	if model:
		root.add_child(model)
		_shape(root, Vector3(3.3, 2.0, 0.1), Vector3(0, 1.1, -0.55))
		_shape(root, Vector3(0.1, 2.0, 1.1), Vector3(-1.65, 1.1, 0))
		_shape(root, Vector3(0.1, 2.0, 1.1), Vector3(1.65, 1.1, 0))
		_shape(root, Vector3(3.4, 0.1, 1.3), Vector3(0, 2.15, 0))
		return root
	var steel := _mat("galvanized")
	var glass := _mat("shelter_glass")
	var w := 4.0
	var d := 1.4
	for sx in [-w * 0.5, w * 0.5]:
		for sz in [-d * 0.5, d * 0.5]:
			_box(root, Vector3(0.07, 2.4, 0.07), Vector3(sx, 1.2, sz), steel)
	_box(root, Vector3(w + 0.3, 0.1, d + 0.4), Vector3(0, 2.45, 0.1), steel)
	# Rückwand aus Glas (Rückseite = -z, zur Hauswand hin offen ist die Vorderseite +z)
	_box(root, Vector3(w, 1.9, 0.02), Vector3(0, 1.2, -d * 0.5), glass)
	_box(root, Vector3(0.02, 1.9, d * 0.8), Vector3(-w * 0.5, 1.2, -d * 0.1), glass)
	# Werbevitrine an der rechten Seite, beleuchtet
	var ad := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(0.12, 1.75, 1.2)
	ad.mesh = bm
	ad.material_override = _ad_mat()
	ad.position = Vector3(w * 0.5, 1.15, -0.05)
	root.add_child(ad)
	var bench := _bench()
	for c in bench.get_children():
		if c is CollisionShape3D:
			c.queue_free()
	bench.position = Vector3(-0.6, 0, -d * 0.5 + 0.35)
	bench.scale = Vector3(0.9, 1, 0.9)
	var holder := Node3D.new()
	for c in bench.get_children():
		bench.remove_child(c)
		holder.add_child(c)
	holder.transform = bench.transform
	root.add_child(holder)
	bench.free()
	_shape(root, Vector3(w, 2.0, 0.1), Vector3(0, 1.2, -d * 0.5))
	_shape(root, Vector3(0.1, 2.0, d), Vector3(-w * 0.5, 1.2, 0))
	_shape(root, Vector3(0.2, 1.8, 1.2), Vector3(w * 0.5, 1.15, -0.05))
	_shape(root, Vector3(1.8, 0.9, 0.6), Vector3(-0.6, 0.45, -d * 0.5 + 0.35))
	return root


func _parked_car(pick: int) -> Node3D:
	var slot := "cars/sedan"
	var m := ModelSlots.instance_fitted(slot, 4.4, pick)
	if m == null:
		return null
	var root := StaticBody3D.new()
	_shape(root, Vector3(4.4, 0.85, 1.8), Vector3(0, 0.67, 0))
	_shape(root, Vector3(2.3, 0.5, 1.6), Vector3(-0.2, 1.3, 0))
	root.add_child(m)
	return root


func _trashbag_pile(pick: int) -> Node3D:
	var root := Node3D.new()
	var rng := RandomNumberGenerator.new()
	rng.seed = 300 + pick
	for i in 3 + pick % 3:
		var m := ModelSlots.instance_fitted("props/trashbag", rng.randf_range(0.6, 0.8), pick + i, true)
		if m == null:
			m = ModelSlots.instance_fitted("props/trash", 0.7, pick + i, true)
		if m == null:
			return null
		_no_shadow(m)
		m.position = Vector3(rng.randf_range(-0.7, 0.7), 0, rng.randf_range(-0.35, 0.35))
		m.rotation.y = rng.randf() * TAU
		root.add_child(m)
	return root


func _build_scatter(kind: String, items: Array, decor: Node3D) -> void:
	var parts := _scatter_parts(kind)
	if parts.is_empty():
		return
	# je Variante ein MultiMesh
	for v in parts.size():
		var part: Array = parts[v]
		var mesh: Mesh = part[0]
		var fit: Transform3D = part[1]
		var xs: Array[Transform3D] = []
		for it in items:
			if int(it["pick"]) % parts.size() != v:
				continue
			var s: float = it["size"]
			var lift := 0.004 + float(int(it["pick"]) % 7) * 0.0008
			var basis := Basis(Vector3.UP, it["yaw"]).scaled(Vector3.ONE * s)
			if kind == "bottle" and int(it["pick"]) % 3 != 0:
				# die meisten Flaschen liegen
				basis = basis * Basis(Vector3.BACK, PI * 0.5)
				lift += 0.035 * s
			xs.append(Transform3D(basis, it["pos"] + Vector3(0, lift, 0)) * fit)
		if xs.is_empty():
			continue
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = mesh
		mm.instance_count = xs.size()
		for i in xs.size():
			mm.set_instance_transform(i, xs[i])
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.name = "%s_%d" % [kind, v]
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visibility_range_end = 70.0
		if part.size() > 2 and part[2] != null:
			mi.material_override = part[2]
		decor.add_child(mi)


## Varianten eines Kleinkram-Typs: [Mesh, Einpass-Transform, Material oder null].
func _scatter_parts(kind: String) -> Array:
	if _cache.has(kind):
		return _cache[kind]
	var out := []
	match kind:
		"paper", "leaf":
			for v in 4:
				var q := QuadMesh.new()
				q.size = Vector2(0.28, 0.2) if kind == "paper" else Vector2(0.11, 0.08)
				q.orientation = PlaneMesh.FACE_Y
				out.append([q, Transform3D.IDENTITY, _flat_mat(kind, v)])
		_:
			var spec: Array = SCATTER[kind]
			for f in ModelSlots.files(spec[0]):
				var scene := (load(f) as PackedScene)
				if scene == null:
					continue
				var inst := scene.instantiate() as Node3D
				var box := ModelSlots._bounds(inst, Transform3D.IDENTITY)
				var mesh_xf := _first_mesh(inst, Transform3D.IDENTITY)
				if mesh_xf.is_empty():
					inst.free()
					continue
				var s := float(spec[1]) / maxf(box.size.y if kind == "bottle" else maxf(box.size.x, box.size.z) * 0.3, 0.0001)
				var fit: Transform3D = Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * s), Vector3.ZERO) * Transform3D(Basis.IDENTITY, -Vector3(box.get_center().x, box.position.y, box.get_center().z)) * mesh_xf[1]
				out.append([mesh_xf[0], fit, null])
				inst.free()
	_cache[kind] = out
	return out


static func _first_mesh(n: Node, xf: Transform3D) -> Array:
	var t := xf
	if n is Node3D:
		t = xf * (n as Node3D).transform
	if n is MeshInstance3D and (n as MeshInstance3D).mesh:
		return [(n as MeshInstance3D).mesh, t]
	for c in n.get_children():
		var r := _first_mesh(c, t)
		if not r.is_empty():
			return r
	return []


# ---------------------------------------------------------------- Materialien

func _mat(id: String) -> StandardMaterial3D:
	if _cache.has("m_" + id):
		return _cache["m_" + id]
	var m := StandardMaterial3D.new()
	match id:
		"steel_dark":
			m.albedo_color = Color(0.16, 0.17, 0.18)
			m.metallic = 0.6
			m.roughness = 0.5
		"galvanized":
			m.albedo_color = Color(0.6, 0.62, 0.63)
			m.metallic = 0.8
			m.roughness = 0.42
		"reflect":
			m.albedo_color = Color(0.95, 0.95, 0.95)
			m.roughness = 0.3
		"post_yellow":
			m.albedo_color = Color(0.98, 0.76, 0.05)
			m.metallic = 0.2
			m.roughness = 0.45
		"litfass_green":
			m.albedo_color = Color(0.14, 0.24, 0.18)
			m.metallic = 0.4
			m.roughness = 0.55
		"bench_wood":
			m = _mats.get_mat(&"wood").duplicate()
			m.albedo_color = Color(0.82, 0.68, 0.52)
		"soil":
			m.albedo_color = Color(0.17, 0.13, 0.09)
			m.roughness = 1.0
		"dry_grass":
			m.albedo_texture = _tuft_tex()
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
			m.cull_mode = BaseMaterial3D.CULL_DISABLED
			m.roughness = 1.0
		"shelter_glass":
			m.albedo_color = Color(0.7, 0.8, 0.85, 0.22)
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			m.metallic = 0.3
			m.roughness = 0.05
	_cache["m_" + id] = m
	return m


func _flat_mat(kind: String, v: int) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	var img := Image.create(64, 64, false, Image.FORMAT_RGBA8)
	var rng := RandomNumberGenerator.new()
	rng.seed = 40 + v
	if kind == "paper":
		var base: Color = [Color(0.86, 0.85, 0.8), Color(0.78, 0.74, 0.62), Color(0.88, 0.88, 0.86), Color(0.62, 0.5, 0.36)][v]
		for y in 64:
			for x in 64:
				var c: Color = base * rng.randf_range(0.9, 1.05)
				if v != 3 and y % 8 == 3 and x > 8 and x < 56 and rng.randf() < 0.8:
					c = c.darkened(0.45)
				c.a = 1.0
				img.set_pixel(x, y, c)
	else:
		var base: Color = [Color(0.42, 0.3, 0.12), Color(0.55, 0.38, 0.13), Color(0.33, 0.24, 0.12), Color(0.5, 0.45, 0.2)][v]
		for y in 64:
			for x in 64:
				var dx := (x - 32) / 30.0
				var dy := (y - 32) / 20.0
				var inside := dx * dx + dy * dy < 1.0
				var c: Color = base * rng.randf_range(0.85, 1.1)
				if absf(y - 32) < 1.2:
					c = c.darkened(0.3)
				c.a = 1.0 if inside else 0.0
				img.set_pixel(x, y, c)
	img.generate_mipmaps()
	m.albedo_texture = ImageTexture.create_from_image(img)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.roughness = 0.95
	return m


func _tuft_tex() -> Texture2D:
	var img := Image.create(64, 64, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	var rng := RandomNumberGenerator.new()
	rng.seed = 12
	for b in 26:
		var x0 := rng.randf_range(10, 54)
		var lean := rng.randf_range(-12, 12)
		var h := rng.randf_range(25, 60)
		var c := Color(0.48, 0.42, 0.25).lerp(Color(0.32, 0.33, 0.18), rng.randf())
		for k in int(h):
			var t := k / h
			var x := int(x0 + lean * t * t)
			if x >= 0 and x < 64:
				img.set_pixel(x, 63 - k, c)
	return ImageTexture.create_from_image(img)


## Plakatwand: zufällige Plakate mit Schriftzeilen, teils überklebt und abgerissen.
func _poster_mat(pick: int) -> StandardMaterial3D:
	var key := "poster_%d" % (pick % 3)
	if _cache.has(key):
		return _cache[key]
	var img := _poster_image(1024, 512, 600 + pick % 3, 4)
	var m := StandardMaterial3D.new()
	img.generate_mipmaps()
	m.albedo_texture = ImageTexture.create_from_image(img)
	m.roughness = 0.85
	_cache[key] = m
	return m


func _ad_mat() -> StandardMaterial3D:
	if _cache.has("ad"):
		return _cache["ad"]
	var img := _poster_image(256, 384, 811, 1)
	img.generate_mipmaps()
	var m := StandardMaterial3D.new()
	var tex := ImageTexture.create_from_image(img)
	m.albedo_texture = tex
	m.emission_enabled = true
	m.emission_texture = tex
	m.emission_energy_multiplier = 0.6
	m.roughness = 0.2
	_cache["ad"] = m
	return m


static func _poster_image(w: int, h: int, seed_value: int, cols: int) -> Image:
	var img := Image.create(w, h, false, Image.FORMAT_RGB8)
	img.fill(Color(0.8, 0.78, 0.72))
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	var palette := [Color(0.82, 0.18, 0.14), Color(0.1, 0.2, 0.45), Color(0.95, 0.8, 0.2), Color(0.12, 0.12, 0.12),
		Color(0.9, 0.9, 0.88), Color(0.2, 0.5, 0.35), Color(0.85, 0.45, 0.1), Color(0.55, 0.15, 0.4)]
	var cw := w / cols
	for col in cols:
		var y := 0
		while y < h:
			var ph := rng.randi_range(h / 4, h / 2)
			var bg: Color = palette[rng.randi() % palette.size()]
			var ink: Color = Color(0.95, 0.94, 0.9) if bg.get_luminance() < 0.5 else Color(0.08, 0.08, 0.1)
			var x0 := col * cw + rng.randi_range(0, 6)
			var x1 := mini((col + 1) * cw - rng.randi_range(0, 6), w)
			img.fill_rect(Rect2i(x0, y, x1 - x0, mini(ph, h - y)), bg)
			# Überschrift und Textzeilen als Balken
			var ly := y + ph / 8
			img.fill_rect(Rect2i(x0 + cw / 8, ly, (x1 - x0) * 3 / 4, ph / 9), ink)
			ly += ph / 5
			# Bildfläche
			if rng.randf() < 0.6:
				var pic: Color = palette[rng.randi() % palette.size()].lerp(Color(0.5, 0.5, 0.5), 0.3)
				img.fill_rect(Rect2i(x0 + cw / 6, ly, (x1 - x0) * 2 / 3, ph / 3), pic)
				ly += ph / 3 + ph / 20
			while ly < y + ph - ph / 10:
				var lw := int((x1 - x0) * rng.randf_range(0.35, 0.75))
				img.fill_rect(Rect2i(x0 + cw / 8, ly, lw, maxi(2, ph / 40)), ink)
				ly += ph / 16
			y += ph
	# Alterung: Flecken und Rauschen
	for i in w * h / 6:
		var x := rng.randi() % w
		var y2 := rng.randi() % h
		img.set_pixel(x, y2, img.get_pixel(x, y2) * rng.randf_range(0.82, 1.0))
	return img


# ---------------------------------------------------------------- Helfer

func _box(parent: Node3D, size: Vector3, pos: Vector3, mat: Material, rot := Vector3.ZERO) -> void:
	var mi := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = size
	mi.mesh = b
	mi.material_override = mat
	mi.position = pos
	mi.rotation = rot
	parent.add_child(mi)


func _cyl(parent: Node3D, r: float, h: float, pos: Vector3, mat: Material, rot := Vector3.ZERO, sweep := 1.0) -> void:
	var mi := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = r
	c.bottom_radius = r
	c.height = h
	c.radial_segments = 16 if sweep >= 1.0 else 12
	mi.mesh = c
	mi.material_override = mat
	mi.position = pos
	mi.rotation = rot
	parent.add_child(mi)


static func _shape(parent: Node3D, size: Vector3, pos: Vector3) -> void:
	var cs := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = size
	cs.shape = b
	cs.position = pos
	parent.add_child(cs)


static func _no_shadow(n: Node) -> void:
	if n is GeometryInstance3D:
		(n as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for c in n.get_children():
		_no_shadow(c)
