extends GdUnitTestSuite
## Häuserzeilen von "Die Straße" nach der Regel des Originals.


func _layout() -> StreetLayout:
	var l := StreetLayout.new()
	l.compute(StreetLevelBuilder.load_data())
	return l


func test_level_data_loads() -> void:
	var d := StreetLevelBuilder.load_data()
	assert_str(d["name"]).is_equal("Die Straße")
	assert_int(d["enemies"].size()).is_equal(19)


func test_first_building_follows_original_rule() -> void:
	var l := _layout()
	var b: StreetLayout.Building = l.buildings[0]
	# i = 0: Breite 9 m, 3 Stockwerke, Fassade fBrick, Südseite (z −21 … −9)
	assert_vector(b.lo).is_equal(Vector3(-20, 0, -21))
	assert_vector(b.hi).is_equal(Vector3(-11, 9.6, -9))
	assert_str(String(b.facade)).is_equal("fBrick")
	assert_vector(b.front).is_equal(Vector3(0, 0, 1))


func test_rows_never_cover_the_street() -> void:
	var l := _layout()
	for b in l.buildings:
		var on_street_a := b.lo.z < 6.0 and b.hi.z > -6.0 and b.lo.x < 71.0 and b.hi.x > -20.0
		var on_street_b := b.lo.x < 86.0 and b.hi.x > 74.0 and b.lo.z < 104.0 and b.hi.z > 9.0
		assert_bool(on_street_a or on_street_b).is_false()


func test_rotated_rows_face_the_street() -> void:
	var l := _layout()
	for b in l.buildings:
		if b.lo.z >= 9.0 and b.hi.x <= 71.0 and b.lo.x >= 59.0:
			assert_vector(b.front).is_equal(Vector3(1, 0, 0))
		if b.lo.x >= 89.0:
			assert_vector(b.front).is_equal(Vector3(-1, 0, 0))


func test_balconies_only_in_first_section() -> void:
	var l := _layout()
	assert_int(l.balconies.size()).is_greater(0)
	for bal in l.balconies:
		assert_float(bal.x).is_greater(30.0)
		assert_float(absf(bal.z)).is_equal_approx(9.0, 0.001)
