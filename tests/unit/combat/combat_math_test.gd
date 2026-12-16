extends GdUnitTestSuite
## Rechenregeln aus dem Original (Schadensabfall, Kopftreffer, Gegner-Treffsicherheit, Explosion, Rüstung).


func test_damage_falloff_rifle_close_is_full() -> void:
	assert_float(CombatMath.damage_falloff(&"rifle", 5.0)).is_equal_approx(1.0, 0.0001)


func test_damage_falloff_rifle_far_is_clamped() -> void:
	# 1,1 − 100·0,008 = 0,3 → Untergrenze 0,55
	assert_float(CombatMath.damage_falloff(&"rifle", 100.0)).is_equal_approx(0.55, 0.0001)


func test_damage_falloff_shotgun_point_blank_is_boosted() -> void:
	# 1,45 − 0 = 1,45 → Obergrenze 1,3
	assert_float(CombatMath.damage_falloff(&"shotgun", 0.0)).is_equal_approx(1.3, 0.0001)


func test_damage_falloff_shotgun_at_ten_metres() -> void:
	assert_float(CombatMath.damage_falloff(&"shotgun", 10.0)).is_equal_approx(0.85, 0.0001)


func test_player_hit_damage_headshot_multiplies() -> void:
	var body := CombatMath.player_hit_damage(26.0, &"rifle", 10.0, false, 2.3)
	var head := CombatMath.player_hit_damage(26.0, &"rifle", 10.0, true, 2.3)
	assert_float(head).is_equal_approx(body * 2.3, 0.0001)


func test_enemy_hit_chance_is_clamped_to_max() -> void:
	assert_float(CombatMath.enemy_hit_chance(1.0, 1.18, 0.0, false, false)).is_equal_approx(0.85, 0.0001)


func test_enemy_hit_chance_scout_at_twenty_metres() -> void:
	# 0,6 · 1 · (1 − 20/50) = 0,36
	assert_float(CombatMath.enemy_hit_chance(0.6, 1.0, 20.0, false, false)).is_equal_approx(0.36, 0.0001)


func test_enemy_hit_chance_moving_and_airborne_reduce() -> void:
	# 0,36 − 0,12 − 0,1 = 0,14
	assert_float(CombatMath.enemy_hit_chance(0.6, 1.0, 20.0, true, true)).is_equal_approx(0.14, 0.0001)


func test_enemy_hit_chance_never_below_minimum() -> void:
	assert_float(CombatMath.enemy_hit_chance(0.5, 0.7, 60.0, true, true)).is_equal_approx(0.06, 0.0001)


func test_enemy_damage_uses_range_and_difficulty() -> void:
	assert_int(CombatMath.enemy_damage(Vector2(6, 9), 1.0, 0.0)).is_equal(6)
	assert_int(CombatMath.enemy_damage(Vector2(6, 9), 1.45, 1.0)).is_equal(13)


func test_enemy_damage_at_least_one() -> void:
	assert_int(CombatMath.enemy_damage(Vector2(1, 1), 0.5, 0.0)).is_equal(1)


func test_blast_damage_direct_hit() -> void:
	assert_float(CombatMath.blast_damage(2.0, 3.8, 100.0, 20.0, true)).is_equal(100.0)


func test_blast_damage_centre_and_edge() -> void:
	assert_float(CombatMath.blast_damage(0.0, 3.8, 100.0, 20.0, false)).is_equal_approx(100.0, 0.0001)
	assert_float(CombatMath.blast_damage(3.8, 3.8, 100.0, 20.0, false)).is_equal_approx(20.0, 0.0001)


func test_blast_damage_outside_radius_is_zero() -> void:
	assert_float(CombatMath.blast_damage(4.0, 3.8, 100.0, 20.0, false)).is_equal(0.0)


func test_absorb_armor_takes_sixty_percent() -> void:
	var r := CombatMath.absorb_armor(10.0, 50.0)
	assert_float(r.x).is_equal_approx(4.0, 0.0001)
	assert_float(r.y).is_equal_approx(44.0, 0.0001)


func test_absorb_armor_limited_by_remaining_armor() -> void:
	var r := CombatMath.absorb_armor(20.0, 5.0)
	assert_float(r.x).is_equal_approx(15.0, 0.0001)
	assert_float(r.y).is_equal_approx(0.0, 0.0001)


func test_spread_factor_combines() -> void:
	assert_float(CombatMath.spread_factor(true, false, false, false)).is_equal_approx(3.2, 0.0001)
	assert_float(CombatMath.spread_factor(false, true, true, true)).is_equal_approx(0.35, 0.0001)
