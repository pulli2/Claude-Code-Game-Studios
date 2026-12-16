extends GdUnitTestSuite
## Salven-Taktung: Pausen, Salvenlänge, Magazin und Nachladen.


func _data(heavy: bool) -> EnemyData:
	return load("res://assets/data/enemies/%s.tres" % ("heavy" if heavy else "scout"))


func _count_shots(b: BurstFire, seconds: float, may: bool = true) -> int:
	var n := 0
	var t := 0.0
	while t < seconds:
		n += b.update(0.01, may)
		t += 0.01
	return n


func test_no_shots_without_target() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	var b := BurstFire.new(_data(false), rng)
	assert_int(_count_shots(b, 5.0, false)).is_equal(0)


func test_scout_fires_one_or_two_per_burst() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	var b := BurstFire.new(_data(false), rng)
	# Startverzögerung ≤ 1,6 s, dann 1. Salve; bis 2,0 s höchstens 2 Schuss
	var n := _count_shots(b, 2.0)
	assert_int(n).is_between(1, 2)


func test_heavy_fires_full_burst() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	var b := BurstFire.new(_data(true), rng)
	var n := _count_shots(b, 2.4)
	assert_int(n).is_equal(5)


func test_magazine_empties_and_reload_refills() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	var d := _data(true)
	var b := BurstFire.new(d, rng)
	b.rounds = 2
	_count_shots(b, 3.0)
	assert_bool(b.needs_reload()).is_true()
	b.start_reload()
	assert_int(_count_shots(b, d.reload_time - 0.1)).is_equal(0)
	_count_shots(b, 0.3)
	assert_int(b.rounds).is_equal(d.magazine)
