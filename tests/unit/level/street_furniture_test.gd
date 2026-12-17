extends GdUnitTestSuite
## Stadtmöblierung: deterministisch, auf dem Gehweg, frei von Gegnern, Wegen, Autos und Ausgang.

const CURB_KINDS := ["bench", "bollards", "bike_rack", "mailbox", "litfass", "planter", "crowd_barrier", "trashbags", "bus_shelter"]


func _plan() -> Array[Dictionary]:
	var level := StreetLevelBuilder.load_data()
	var taken := StreetDressing.occupied_points(level, StreetLevelBuilder.new().lamp_spots())
	return StreetFurniture.plan(level, taken, [])


func test_plan_is_deterministic() -> void:
	var a := _plan()
	var b := _plan()
	assert_int(a.size()).is_equal(b.size())
	for i in a.size():
		assert_vector(a[i]["pos"]).is_equal(b[i]["pos"])


func test_curb_furniture_stands_on_sidewalks_clear_of_enemies() -> void:
	var level := StreetLevelBuilder.load_data()
	var taken := StreetDressing.occupied_points(level, StreetLevelBuilder.new().lamp_spots())
	var n := 0
	for it in _plan():
		if not it["kind"] in CURB_KINDS or it["pos"].y < 0.1:
			continue
		n += 1
		assert_bool(StreetDressing.on_sidewalk(it["pos"], level["sidewalks"])).is_true()
		var p := Vector2(it["pos"].x, it["pos"].z)
		for e in level["enemies"]:
			assert_float(p.distance_to(Vector2(e["x"], e["z"]))).is_greater_equal(StreetFurniture.CLEAR)
		for c in level["cars"]:
			assert_bool(SpawnClearance.car_rect(c).has_point(p)).is_false()
	assert_int(n).is_greater(15)


func test_parked_cars_keep_patrol_routes_and_cars_free() -> void:
	var level := StreetLevelBuilder.load_data()
	var route := StreetFurniture.route_points(level)
	for it in _plan():
		if it["kind"] != "parked_car":
			continue
		var along_z := absf(float(it["yaw"])) > 0.1
		var size := Vector2(1.8, 4.4) if along_z else Vector2(4.4, 1.8)
		var r := Rect2(Vector2(it["pos"].x, it["pos"].z) - size * 0.5, size)
		for q in route:
			assert_bool(r.has_point(q)).is_false()
		for c in level["cars"]:
			assert_bool(SpawnClearance.car_rect(c).intersects(r)).is_false()


func test_car_spot_rejects_occupied_point() -> void:
	var taken: Array[Vector2] = [Vector2(10, 4.7)]
	assert_bool(StreetFurniture.car_spot_free(Vector3(10, 0, 4.7), false, taken, [])).is_false()
	assert_bool(StreetFurniture.car_spot_free(Vector3(20, 0, 4.7), false, taken, [])).is_true()


func test_route_points_cover_patrol_segment() -> void:
	var level := {"enemies": [{"x": 0, "z": 0, "route": [[0, 0], [0, 4]]}]}
	var pts := StreetFurniture.route_points(level)
	assert_int(pts.size()).is_equal(5)
	assert_vector(pts[4]).is_equal(Vector2(0, 4))


func test_nothing_near_exit() -> void:
	for it in _plan():
		assert_float(it["pos"].z).is_less_equal(StreetFurniture.EXIT_Z + 4.5)


func test_caps_are_respected() -> void:
	var counts := {}
	for it in _plan():
		counts[it["kind"]] = int(counts.get(it["kind"], 0)) + 1
	for k in StreetFurniture.CAPS:
		assert_int(int(counts.get(k, 0))).is_less_equal(int(StreetFurniture.CAPS[k]))


func test_builds_bench_with_collision() -> void:
	var f := StreetFurniture.new()
	var n := f.make({"kind": "bench", "pos": Vector3.ZERO, "yaw": 0.0, "size": 0.0, "pick": 0})
	assert_object(n).is_instanceof(StaticBody3D)
	n.free()
