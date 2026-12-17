extends GdUnitTestSuite
## Waffen und Munition des Spielers: Aufheben, Obergrenzen, Magazin, Nachladen, Wechseln.


func _arsenal() -> PlayerArsenal:
	var w: Array[WeaponData] = []
	for f in ["rocket", "pistol", "shotgun", "mg"]:
		w.append(load("res://assets/data/weapons/%s.tres" % f))
	var a := PlayerArsenal.new(w)
	a.give_weapon(&"pistol", 0)
	a.current = a.index_of(&"pistol")
	return a


func test_weapons_sorted_by_slot() -> void:
	var a := _arsenal()
	assert_str(String(a.weapons[0].id)).is_equal("pistol")
	assert_str(String(a.weapons[3].id)).is_equal("rocket")


func test_pistol_has_unlimited_reserve() -> void:
	var a := _arsenal()
	assert_int(a.reserve_of(a.weapon())).is_equal(-1)
	assert_int(a.magazine[&"pistol"]).is_equal(12)


func test_pickup_mg_gives_ninety_rounds() -> void:
	var a := _arsenal()
	assert_bool(a.give_weapon(&"mg", 90)).is_true()
	assert_int(a.magazine[&"mg"]).is_equal(30)
	assert_int(a.reserve[&"mg"]).is_equal(60)


func test_second_pickup_only_adds_ammo() -> void:
	var a := _arsenal()
	a.give_weapon(&"mg", 90)
	assert_bool(a.give_weapon(&"mg", 90)).is_false()
	assert_int(a.reserve[&"mg"]).is_equal(150)


func test_ammo_cap() -> void:
	var a := _arsenal()
	a.give_weapon(&"shotgun", 14)
	assert_int(a.add_ammo(&"shells", 100)).is_equal(53)
	assert_int(a.reserve[&"shells"]).is_equal(60)
	assert_int(a.add_ammo(&"shells", 8)).is_equal(0)


func test_consume_and_auto_reload() -> void:
	var a := _arsenal()
	a.give_weapon(&"shotgun", 14)
	a.switch_to(a.index_of(&"shotgun"))
	a.tick(1.0)
	for i in 7:
		assert_bool(a.can_fire()).is_true()
		a.consume()
		a.tick(1.0)
	# 7. Schuss leert das Magazin → Nachladen läuft automatisch (2,4 s)
	assert_float(a.reload_left).is_greater(0.0)
	a.tick(3.0)
	assert_int(a.magazine[&"shotgun"]).is_equal(7)
	assert_int(a.reserve[&"shells"]).is_equal(0)


func test_cannot_switch_to_unowned() -> void:
	var a := _arsenal()
	assert_bool(a.switch_to(a.index_of(&"rocket"))).is_false()


func test_cycle_skips_empty_weapons() -> void:
	var a := _arsenal()
	a.give_weapon(&"rocket", 1)
	a.magazine[&"rocket"] = 0
	a.give_weapon(&"mg", 90)
	assert_bool(a.cycle(1)).is_true()
	assert_str(String(a.weapon().id)).is_equal("mg")
	assert_bool(a.cycle(1)).is_true()
	assert_str(String(a.weapon().id)).is_equal("pistol")
