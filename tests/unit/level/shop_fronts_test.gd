extends GdUnitTestSuite
## ShopFronts.plan und layout_span: Auswahl der Läden, Zustände, Markisen und Aufteilung der Front.

const WIDTH_SHOP := 6.0
const WIDTH_NARROW := 2.0


func _front(x: float, w: float, kind: StringName) -> Dictionary:
	return {"a": Vector3(x, 0, -9), "c": Vector3(x + w, 0, -9), "n": Vector3(0, 0, 1), "kind": kind}


func _fronts(count: int) -> Array:
	var out := []
	for i in count:
		out.append(_front(i * 7.0, WIDTH_SHOP, &"shop" if i % 2 == 0 else &"shop2"))
	return out


func test_only_wide_shop_fronts_become_shops() -> void:
	var fronts := [_front(0, WIDTH_SHOP, &"shop"), _front(7, WIDTH_SHOP, &"garage"), _front(14, WIDTH_NARROW, &"shop2"), _front(20, WIDTH_SHOP, &"shop2")]
	var shops := ShopFronts.plan(fronts, 1)
	assert_int(shops.size()).is_equal(2)
	assert_int(int(shops[0]["slot"])).is_equal(1)
	assert_int(int(shops[1]["slot"])).is_equal(4)


func test_same_seed_gives_same_plan() -> void:
	var a := ShopFronts.plan(_fronts(20), 4711)
	var b := ShopFronts.plan(_fronts(20), 4711)
	for i in a.size():
		assert_int(int(a[i]["shop"])).is_equal(int(b[i]["shop"]))
		assert_str(a[i]["state"]).is_equal(b[i]["state"])
		assert_bool(a[i]["awning"]).is_equal(b[i]["awning"])


func test_neighbouring_shops_have_different_names() -> void:
	var shops := ShopFronts.plan(_fronts(ShopFronts.SHOPS.size()), 9)
	var seen := {}
	for s in shops:
		assert_bool(seen.has(s["shop"])).is_false()
		seen[s["shop"]] = true


func test_no_awning_on_boarded_shops_or_under_projecting_sign() -> void:
	var shops := ShopFronts.plan(_fronts(60), 3)
	for s in shops:
		if s["awning"]:
			assert_str(s["state"]).is_not_equal("boarded")
			assert_int(int(s["slot"]) % 3).is_not_equal(0)


func test_all_states_occur_in_a_long_street() -> void:
	var states := {}
	for s in ShopFronts.plan(_fronts(80), 5):
		states[s["state"]] = true
	for k in ShopFronts.STATES:
		assert_bool(states.has(k)).is_true()


func test_layout_keeps_window_and_door_inside_and_apart() -> void:
	for w in [ShopFronts.MIN_WIDTH, 3.0, 4.6, 6.0]:
		var span := ShopFronts.layout_span(w)
		var win: Vector2 = span["window"]
		var door: Vector2 = span["door"]
		assert_float(win.x).is_greater_equal(0.0)
		assert_float(win.y).is_greater(win.x + 0.5)
		assert_float(door.x).is_greater(win.y)
		assert_float(door.y).is_less_equal(w)
