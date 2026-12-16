extends GdUnitTestSuite
## Gegner dürfen nicht in oder auf Autos starten.

const CAR_X := [46.0, 3.0, 0, [0.75, 0.2, 0.15], "sedan", false]
const CAR_Z := [84.0, 46.0, 1, [0.5, 0.3, 0.6], "sedan", false]


func test_point_inside_car_is_pushed_out() -> void:
	var p := SpawnClearance.clear_of_cars(Vector2(46.3, 2.6), [CAR_X])
	assert_bool(SpawnClearance.car_rect(CAR_X).grow(SpawnClearance.MARGIN).has_point(p)).is_false()
	# kürzester Weg: zur Fahrbahnmitte hin (z kleiner)
	assert_float(p.x).is_equal_approx(46.3, 0.001)
	assert_float(p.y).is_less(3.0)


func test_point_outside_is_unchanged() -> void:
	var p := Vector2(46.0, 5.2)
	assert_vector(SpawnClearance.clear_of_cars(p, [CAR_X])).is_equal(p)


func test_rotated_car_uses_long_side_on_z() -> void:
	var r := SpawnClearance.car_rect(CAR_Z)
	assert_float(r.size.y).is_greater(r.size.x)
	var p := SpawnClearance.clear_of_cars(Vector2(84.2, 47.0), [CAR_Z])
	assert_bool(r.grow(SpawnClearance.MARGIN).has_point(p)).is_false()
