extends GdUnitTestSuite
## Zustandsmaschine der Gegner: Ruhe → Verdacht → Kampf → Deckung/Flanke → Suche.

const DT := 0.1


func _brain(idle: StringName = &"look") -> EnemyBrain:
	var rng := RandomNumberGenerator.new()
	rng.seed = 1
	var b := EnemyBrain.new(rng)
	b.idle_kind = idle
	return b


func _senses(level_time: float = 10.0) -> EnemySenses:
	var s := EnemySenses.new()
	s.level_time = level_time
	s.player_position = Vector3(20, 0, 0)
	return s


func _run(b: EnemyBrain, s: EnemySenses, seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		b.update(DT, s)
		t += DT


func test_idle_ignores_player_during_calm_time() -> void:
	var b := _brain()
	var s := _senses(1.0)
	s.sees_player = true
	s.player_distance = 3.0
	s.player_angle = 0.0
	b.update(DT, s)
	assert_int(b.state).is_equal(EnemyBrain.State.IDLE)


func test_calm_time_ends_early_when_player_fired() -> void:
	var b := _brain()
	var s := _senses(1.0)
	s.player_has_fired = true
	s.sees_player = true
	s.player_distance = 3.0
	b.update(DT, s)
	assert_int(b.state).is_equal(EnemyBrain.State.COMBAT)


func test_near_player_alerts_instantly() -> void:
	var b := _brain()
	var s := _senses()
	s.sees_player = true
	s.player_distance = 6.0
	s.player_angle = 2.5  # hinter dem Gegner
	b.update(DT, s)
	assert_int(b.state).is_equal(EnemyBrain.State.COMBAT)
	assert_bool(b.just_alerted).is_true()


func test_busy_enemy_notices_later_up_close() -> void:
	var b := _brain(&"smoke")
	var s := _senses()
	s.sees_player = true
	s.player_distance = 6.0
	s.player_angle = 2.5
	b.update(DT, s)
	assert_int(b.state).is_equal(EnemyBrain.State.IDLE)


func test_distant_player_in_cone_builds_suspicion_first() -> void:
	var b := _brain()
	var s := _senses()
	s.sees_player = true
	s.player_distance = 35.0
	s.player_angle = 0.2
	b.update(DT, s)
	assert_int(b.state).is_equal(EnemyBrain.State.SUSPICIOUS)
	assert_float(b.suspicion).is_less(1.0)
	_run(b, s, 3.0)
	assert_int(b.state).is_equal(EnemyBrain.State.COMBAT)


func test_player_outside_cone_is_not_seen_at_range() -> void:
	var b := _brain()
	var s := _senses()
	s.sees_player = true
	s.player_distance = 20.0
	s.player_angle = 2.0
	_run(b, s, 2.0)
	assert_int(b.state).is_equal(EnemyBrain.State.IDLE)


func test_gunshot_in_hearing_range_alerts() -> void:
	var b := _brain()
	var s := _senses()
	s.heard_noise = true
	s.noise_position = Vector3(5, 0, 5)
	b.update(DT, s)
	assert_int(b.state).is_equal(EnemyBrain.State.COMBAT)
	assert_vector(b.last_known_position).is_equal(Vector3(5, 0, 5))


func test_ally_alert_wakes_after_delay() -> void:
	var b := _brain()
	var s := _senses()
	s.ally_alerted = true
	s.ally_alert_position = Vector3(1, 0, 1)
	b.update(DT, s)
	assert_int(b.state).is_equal(EnemyBrain.State.IDLE)
	s.ally_alerted = false
	_run(b, s, 1.5)
	assert_int(b.state).is_equal(EnemyBrain.State.COMBAT)


func test_being_hit_alerts_even_during_calm_time() -> void:
	var b := _brain()
	var s := _senses(0.5)
	s.was_hit = true
	s.damage_from = Vector3(3, 0, 0)
	b.update(DT, s)
	assert_int(b.state).is_equal(EnemyBrain.State.COMBAT)


func test_hit_in_combat_requests_cover() -> void:
	var b := _brain()
	b.alert(Vector3.ZERO)
	var s := _senses()
	s.sees_player = true
	s.was_hit = true
	b.update(DT, s)
	assert_bool(b.wants_cover).is_true()
	b.set_cover_point(true, Vector3(2, 0, 2))
	assert_int(b.state).is_equal(EnemyBrain.State.TAKE_COVER)
	assert_vector(b.move_target).is_equal(Vector3(2, 0, 2))


func test_cover_returns_to_combat_after_timer() -> void:
	var b := _brain()
	b.alert(Vector3.ZERO)
	b.set_cover_point(true, Vector3(2, 0, 2))
	var s := _senses()
	_run(b, s, 3.2)
	assert_int(b.state).is_equal(EnemyBrain.State.COMBAT)


func test_no_cover_found_stays_in_combat() -> void:
	var b := _brain()
	b.alert(Vector3.ZERO)
	b.set_cover_point(false)
	assert_int(b.state).is_equal(EnemyBrain.State.COMBAT)


func test_stationary_enemy_never_takes_cover_or_flanks() -> void:
	var b := _brain()
	b.stationary = true
	b.alert(Vector3.ZERO)
	b.set_cover_point(true, Vector3(2, 0, 2))
	assert_int(b.state).is_equal(EnemyBrain.State.COMBAT)
	assert_bool(b.order_flank(Vector3(5, 0, 5))).is_false()


func test_flank_order_and_return() -> void:
	var b := _brain()
	b.alert(Vector3.ZERO)
	assert_bool(b.order_flank(Vector3(5, 0, 5))).is_true()
	assert_int(b.state).is_equal(EnemyBrain.State.FLANK)
	var s := _senses()
	s.sees_player = true
	s.player_distance = 30.0  # sieht den Spieler, aber weit weg: Flanke läuft bis zur Zeitgrenze
	_run(b, s, EnemyBrain.FLANK_TIME + 0.2)
	assert_int(b.state).is_equal(EnemyBrain.State.COMBAT)


func test_lost_player_leads_to_search_then_suspicious() -> void:
	var b := _brain()
	b.alert(Vector3(10, 0, 0))
	var s := _senses()
	_run(b, s, EnemyBrain.LOSE_TARGET_TIME + 0.3)
	assert_int(b.state).is_equal(EnemyBrain.State.SEARCH)
	assert_bool(b.has_move_target).is_true()
	_run(b, s, EnemyBrain.SEARCH_TIME + 0.3)
	assert_int(b.state).is_equal(EnemyBrain.State.SUSPICIOUS)


func test_search_resumes_combat_when_player_seen() -> void:
	var b := _brain()
	b.alert(Vector3(10, 0, 0))
	var s := _senses()
	_run(b, s, EnemyBrain.LOSE_TARGET_TIME + 0.3)
	s.sees_player = true
	b.update(DT, s)
	assert_int(b.state).is_equal(EnemyBrain.State.COMBAT)


func test_dead_brain_does_nothing() -> void:
	var b := _brain()
	b.die()
	var s := _senses()
	s.was_hit = true
	b.update(DT, s)
	assert_int(b.state).is_equal(EnemyBrain.State.DEAD)


func test_suspicion_rate_faster_when_close() -> void:
	assert_float(EnemyBrain.suspicion_rate(10.0, false)).is_greater(EnemyBrain.suspicion_rate(35.0, false))
	assert_float(EnemyBrain.suspicion_rate(10.0, true)).is_less(EnemyBrain.suspicion_rate(10.0, false))
