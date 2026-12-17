extends GdUnitTestSuite
## Streudeko der Straße: steht auf dem Gehweg, nicht auf Wegen, Gegnern, Gegenständen oder in Autos.

const FLOOR_KINDS := ["bin", "utility", "hydrant", "cardboard", "cardboard_pile", "tyre", "small_crate", "rubble", "tires", "sign"]


func _plan() -> Array[Dictionary]:
	var level := StreetLevelBuilder.load_data()
	var layout := StreetLayout.new()
	layout.compute(level)
	var b := StreetLevelBuilder.new()
	return StreetDressing.plan(level, layout, [], b.lamp_spots())


func test_plan_is_deterministic() -> void:
	var a := _plan()
	var b := _plan()
	assert_int(a.size()).is_equal(b.size())
	for i in a.size():
		assert_vector(a[i]["pos"]).is_equal(b[i]["pos"])


func test_floor_items_stand_on_sidewalks() -> void:
	var level := StreetLevelBuilder.load_data()
	for it in _plan():
		if it["kind"] in FLOOR_KINDS:
			assert_bool(StreetDressing.on_sidewalk(it["pos"], level["sidewalks"])).is_true()
			assert_float(it["pos"].y).is_equal_approx(0.15, 0.2)


func test_floor_items_keep_clear_of_enemies_items_and_cars() -> void:
	var level := StreetLevelBuilder.load_data()
	var taken := StreetDressing.occupied_points(level, StreetLevelBuilder.new().lamp_spots())
	for it in _plan():
		if not it["kind"] in FLOOR_KINDS:
			continue
		var p := Vector2(it["pos"].x, it["pos"].z)
		for q in taken:
			assert_float(p.distance_to(q)).is_greater_equal(StreetDressing.CLEAR)
		for c in level["cars"]:
			assert_bool(SpawnClearance.car_rect(c).has_point(p)).is_false()


func test_floor_items_stay_away_from_exit() -> void:
	for it in _plan():
		if it["kind"] in FLOOR_KINDS:
			assert_float(it["pos"].z).is_less_equal(StreetDressing.EXIT_Z)


func test_item_counts_stay_within_caps() -> void:
	var counts := {}
	for it in _plan():
		counts[it["kind"]] = int(counts.get(it["kind"], 0)) + 1
	for k in StreetDressing.CAPS:
		assert_int(int(counts.get(k, 0))).is_less_equal(int(StreetDressing.CAPS[k]))


func test_sidewalk_check_accepts_walk_and_rejects_road() -> void:
	var walks := [[-20, -9, 89, -6]]
	assert_bool(StreetDressing.on_sidewalk(Vector3(10, 0.15, -8), walks)).is_true()
	assert_bool(StreetDressing.on_sidewalk(Vector3(10, 0, -3), walks)).is_false()
