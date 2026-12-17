class_name ShopInteriors
extends RefCounted
## Echte Ladenräume hinter den Schaufenstern: Fliesenboden, verputzte Wände, Decke mit
## Leuchtfeldern und Licht, Regale und Theken aus Holz/Metall (Foto-Texturen) und echte
## 3D-Waren (Poly-Haven-Modelle, CC0) je Ladenart. Die Fassade hat an Fenster und Tür eine
## Öffnung (siehe StreetLevelBuilder), das Glas davor ist durchsichtig.
##
## Koordinaten je Laden: u entlang der Fassade ab Ladenanfang [code]a[/code], y nach oben,
## t nach außen (Richtung Straße); der Raum liegt bei t < 0.

## Raumtiefe, Deckenhöhe und Fußbodenhöhe (Meter).
const DEPTH := 3.4
const CEIL := 2.9
const FLOOR_Y := 0.17
## Modelle für die Einrichtung (glTF, je Ordner eine oder mehrere Varianten).
const MODEL_DIR := "res://assets/models/shop/"
## Bilder für Speisekarte, Tafel, Plakate, Bildschirme.
const SIGN_DIR := "res://assets/textures/shop_signs/"

var _mats: LevelMaterials
var _cache: Dictionary = {}
var _scenes: Dictionary = {}

# je Laden gesetzt
var _batch: MeshBatcher
var _root: Node3D
var _a: Vector3
var _d: Vector3
var _n: Vector3
var _w: float
var _rng := RandomNumberGenerator.new()


func _init(mats: LevelMaterials) -> void:
	_mats = mats


## Baut den Raum eines Ladens. [param win]/[param door]: u-Bereiche von Fenster und Tür,
## [param style]: Einrichtung (siehe ShopFronts.SHOPS), [param lit]: Licht an.
func build(batch: MeshBatcher, root: Node3D, a: Vector3, d: Vector3, n: Vector3, w: float,
		win: Vector2, door: Vector2, info: Dictionary, lit: bool, seed_value: int, with_light: bool) -> void:
	_batch = batch
	_root = root
	_a = a
	_d = d
	_n = n
	_w = w
	_rng.seed = seed_value
	var u0 := 0.08
	var u1 := w - 0.08
	var wall_col: Color = info["wall"]
	# Raumhülle (Innenseiten)
	_face(_mat_floor(String(info["style"])), _p(u0, FLOOR_Y, -DEPTH), _p(u1, FLOOR_Y, -DEPTH), _p(u1, FLOOR_Y, 0), _p(u0, FLOOR_Y, 0), Vector3.UP, 1.2)
	_face(_mat_wall(wall_col), _p(u0, FLOOR_Y, -DEPTH), _p(u1, FLOOR_Y, -DEPTH), _p(u1, CEIL, -DEPTH), _p(u0, CEIL, -DEPTH), n, 2.0)
	_face(_mat_wall(wall_col), _p(u0, FLOOR_Y, 0), _p(u0, FLOOR_Y, -DEPTH), _p(u0, CEIL, -DEPTH), _p(u0, CEIL, 0), d, 2.0)
	_face(_mat_wall(wall_col), _p(u1, FLOOR_Y, -DEPTH), _p(u1, FLOOR_Y, 0), _p(u1, CEIL, 0), _p(u1, CEIL, -DEPTH), -d, 2.0)
	_face(_mat_ceiling(), _p(u0, CEIL, 0), _p(u1, CEIL, 0), _p(u1, CEIL, -DEPTH), _p(u0, CEIL, -DEPTH), Vector3.DOWN, 2.0)
	# Innenseite der Fassade oberhalb der Öffnungen und Sockelleiste
	_face(_mat_wall(wall_col), _p(u1, 2.35, -0.01), _p(u0, 2.35, -0.01), _p(u0, CEIL, -0.01), _p(u1, CEIL, -0.01), -n, 2.0)
	_lbox(_mat_dark(), u0, u1, FLOOR_Y, FLOOR_Y + 0.08, -DEPTH, -DEPTH + 0.015)
	# Leuchtfelder an der Decke
	var panel := _mat_panel(info["light"], lit)
	var k := 0.7
	while k < w - 0.5:
		_face(panel, _p(k - 0.3, CEIL - 0.02, -0.9), _p(k + 0.3, CEIL - 0.02, -0.9), _p(k + 0.3, CEIL - 0.02, -2.6), _p(k - 0.3, CEIL - 0.02, -2.6), Vector3.DOWN, 1.0)
		k += 1.6
	if lit and with_light:
		var l := OmniLight3D.new()
		l.light_color = info["light"]
		l.light_energy = 1.4
		l.omni_range = maxf(4.0, w * 0.9)
		l.omni_attenuation = 0.8
		l.shadow_enabled = false
		_root.add_child(l)
		l.global_position = _p(w * 0.5, CEIL - 0.35, -DEPTH * 0.5)
	match String(info["style"]):
		"counter":
			_bakery(win)
		"plants":
			_flowers(win)
		"cafe":
			_cafe(win)
		"mirrors":
			_barber(win, door)
		"fridges":
			_spaeti(win)
		"crates":
			_drinks(win)
		"shelves":
			_pharmacy(win, info)
		"magazines":
			_kiosk(win)
		"menu":
			_doner(win)
		"posters":
			_travel(win)
		"screens":
			_betting(win)


# ---------------------------------------------------------------- Einrichtungen

func _bakery(win: Vector2) -> void:
	_wall_shelves(0.25, _w - 0.25, [0.75, 1.2, 1.65, 2.1], _mat_wood(), 0.4)
	for y in [0.75, 1.2, 1.65, 2.1]:
		var su := 0.4
		while su < _w - 0.45:
			var pick := _rng.randi_range(0, 2)
			if pick == 0:
				_put("wicker_basket_01", 0, su + 0.15, y, -DEPTH + 0.2, 0.0, 0.8)
				for i in 3:
					_put("hamburger_buns", i, su + 0.06 + i * 0.09, y + 0.04, -DEPTH + 0.2, _rng.randf_range(0, TAU), 0.85)
				su += 0.36
			elif pick == 1:
				_put("wicker_basket_02", 0, su + 0.15, y, -DEPTH + 0.18, 0.0, 0.85)
				su += 0.36
			else:
				for i in 2:
					_put("croissant", 0, su + 0.06 + i * 0.13, y, -DEPTH + 0.2, _rng.randf_range(-0.4, 0.4))
				su += 0.3
	_glass_counter(0.5, _w - 0.5, -2.0, ["carrot_cake", "strawberry_chocolate_cake"])
	_put("CashRegister_01", 0, _w - 0.85, 0.99, -2.3, 0.0, 0.6)
	_ceiling_lamps("modern_ceiling_lamp_01", 1.3)
	_display_platform(win, _mat_wood())
	var u := win.x + 0.25
	while u < win.y - 0.25:
		var pick := _rng.randi_range(0, 3)
		if pick == 0:
			_put("wicker_basket_01", 0, u + 0.1, 0.56, -0.45, 0.0, 0.8)
			for i in 3:
				_put("croissant", 0, u + 0.02 + i * 0.08, 0.6, -0.45 + (i % 2) * 0.05, _rng.randf_range(-0.5, 0.5), 0.9)
			u += 0.42
		else:
			_put(["hamburger_buns", "carrot_cake", "strawberry_chocolate_cake", "croissant"][pick], _rng.randi_range(0, 2), u + 0.1, 0.56, -0.45, _rng.randf_range(-0.3, 0.3))
			u += 0.3


func _flowers(win: Vector2) -> void:
	var u := 0.3
	while u < _w - 0.75:
		_put("painted_wooden_shelves", 0, u + 0.26, FLOOR_Y, -DEPTH + 0.2, 0.0)
		for y in [0.38, 0.72, 1.06]:
			_put("potted_plant_04", 0, u + 0.14, FLOOR_Y + y, -DEPTH + 0.2, _rng.randf_range(0, TAU), 0.9)
			_put("anthurium_botany_01", _rng.randi_range(3, 5), u + 0.38, FLOOR_Y + y, -DEPTH + 0.2, _rng.randf_range(0, TAU), 0.8)
		u += 0.62
	u = 0.6
	while u < _w - 0.6:
		_put("potted_plant_01" if _rng.randf() < 0.5 else "potted_plant_02", 0, u, FLOOR_Y, -DEPTH + 0.85, _rng.randf_range(0, TAU))
		u += 0.95
	_put("planter_box_01", 0, _w * 0.5, FLOOR_Y, -1.6, 0.0)
	for i in 3:
		_put("anthurium_botany_01", i, _w * 0.5 - 0.3 + i * 0.3, FLOOR_Y + 0.36, -1.6, _rng.randf_range(0, TAU))
	_ceiling_lamps("modern_ceiling_lamp_01", 1.5)
	_display_platform(win, _mat_wood())
	u = win.x + 0.3
	while u < win.y - 0.25:
		var pick := _rng.randi_range(0, 4)
		if pick == 0:
			_put("ceramic_vase_01", 0, u, 0.56, -0.4, 0.0)
		elif pick == 1:
			_put("ceramic_vase_03", 0, u, 0.56, -0.4, 0.0)
		elif pick == 2:
			_put("wicker_basket_02", 0, u + 0.05, 0.56, -0.4, 0.0)
		else:
			_put("potted_plant_04", 0, u, 0.56, -0.4, _rng.randf_range(0, TAU))
		u += 0.32
	_put("potted_plant_02", 0, win.y - 0.4, FLOOR_Y, -1.0, 1.0)


func _cafe(win: Vector2) -> void:
	var right := _w - 0.3
	if _w >= 4.2:
		_put("CoffeeCart_01", 0, _w - 1.3, FLOOR_Y, -DEPTH + 0.6, 0.0)
		right = _w - 2.5
	_wall_shelves(0.3, right, [1.15], _mat_wood(), 0.3)
	var u := 0.45
	while u < right - 0.2:
		_put("tea_set_01", _rng.randi_range(0, 3), u, 1.17, -DEPTH + 0.15, _rng.randf_range(0, TAU))
		u += 0.22
	_sign("chalk.jpg", 0.5, 1.62, 1.0, -DEPTH + 0.01)
	_put("wall_clock", 0, minf(right - 0.3, 2.2), 2.1, -DEPTH + 0.02, 0.0)
	# Tische mit Hockern und Tassen
	u = 0.9
	while u < _w - 0.8:
		_put("round_wooden_table_01", 0, u, FLOOR_Y, -1.5, 0.0, 0.62)
		_put("tea_set_01", 0, u - 0.12, FLOOR_Y + 0.63, -1.45, 0.4)
		_put("tea_set_01", 1, u + 0.15, FLOOR_Y + 0.63, -1.6, 2.0)
		_put("metal_stool_01", 0, u - 0.6, FLOOR_Y, -1.5, 0.0, 0.8)
		_put("metal_stool_01", 0, u + 0.6, FLOOR_Y, -1.5, 0.0, 0.8)
		u += 1.9
	_ceiling_lamps("modern_ceiling_lamp_01", 1.4)
	_display_platform(win, _mat_wood())
	u = win.x + 0.3
	while u < win.y - 0.25:
		_put(["carrot_cake", "croissant", "strawberry_chocolate_cake"][_rng.randi_range(0, 2)], 0, u, 0.56, -0.45, 0.0)
		u += 0.34
	_put("standing_chalkboard_01", 0, win.y - 0.4, FLOOR_Y, -1.0, -0.3, 0.75)


func _barber(win: Vector2, _door: Vector2) -> void:
	var u := 0.75
	while u < _w - 0.7:
		# Spiegel mit Ablage an der Rückwand, Stuhl davor (Blick zur Wand)
		_put("ornate_mirror_01", 0, u, 1.05, -DEPTH + 0.015, 0.0, 1.35)
		_lbox(_mat_white(), u - 0.45, u + 0.45, 0.92, 0.95, -DEPTH, -DEPTH + 0.22)
		_put("multi_cleaner_bottle", 0, u - 0.3, 0.95, -DEPTH + 0.1, 0.4, 0.8)
		_put("wine_bottles_01", _rng.randi_range(0, 3), u + 0.3, 0.95, -DEPTH + 0.1, 0.0, 0.5)
		_put("BarberShopChair_01", 0, u, FLOOR_Y, -DEPTH + 1.1, PI)
		u += 1.25
	_put("wall_clock", 0, _w * 0.5, 2.3, -DEPTH + 0.02, 0.0)
	_put("metal_stool_01", 0, win.x + 0.9, FLOOR_Y, -0.9, 0.0, 0.85)
	_put("potted_plant_01", 0, win.x + 0.35, FLOOR_Y, -0.45, 0.3)
	_ceiling_tubes()


func _spaeti(win: Vector2) -> void:
	var fridge_end := minf(_w - 0.2, 2.0)
	var u := 0.2
	while u < fridge_end - 0.8:
		_fridge(u, u + 0.8)
		u += 0.85
	if _w - u > 0.7:
		_shop_shelf(u + 0.05, _w - 0.2)
	_counter(0.4, minf(_w - 0.4, 2.2), -1.7, _mat_wood())
	_put("CashRegister_01", 0, 0.75, 0.99, -1.95, 0.0, 0.6)
	var c := 1.2
	while c < minf(_w - 0.5, 2.1):
		_put("cigarette_pack", 0, c, 0.99, -1.9, _rng.randf_range(-0.3, 0.3), 1.2)
		c += 0.12
	_put("newspapers", 0, minf(_w - 0.7, 1.9), 0.99, -1.45, 0.2)
	_ceiling_tubes()
	_display_platform(win, _mat_dark())
	u = win.x + 0.25
	while u < win.y - 0.35:
		_put("plastic_crate_01", 0, u + 0.15, 0.56, -0.5, 0.0)
		for i in 3:
			_put("wine_bottles_01", _rng.randi_range(0, 3), u + 0.07 + i * 0.08, 0.82, -0.5, 0.0)
		u += 0.5
		if u < win.y - 0.4:
			_put("wicker_basket_01", 0, u + 0.18, 0.56, -0.45, 0.0)
			_fruit(u + 0.18, 0.6, -0.45)
			u += 0.45


func _drinks(win: Vector2) -> void:
	var u := 0.3
	var k := 0
	while u < _w - 0.4:
		var stack := _rng.randi_range(3, 6)
		var big := k % 2 == 1
		for s in stack:
			if big:
				_put("plastic_crate_02", 0, u + 0.1, FLOOR_Y + s * 0.256, -DEPTH + 0.3, 0.0)
			else:
				_put("plastic_crate_01", 0, u, FLOOR_Y + s * 0.266, -DEPTH + 0.3, 0.0)
		u += 0.6 if big else 0.4
		k += 1
	u = 0.5
	while u < _w - 0.9:
		_put("wooden_crate_01", 0, u + 0.4, FLOOR_Y, -1.6, _rng.randf_range(-0.1, 0.1))
		for i in 5:
			_put("wine_bottles_01", _rng.randi_range(0, 3), u + 0.1 + i * 0.13, FLOOR_Y + 0.35, -1.6, 0.0)
		u += 1.3
	_ceiling_tubes()
	_display_platform(win, _mat_dark())
	u = win.x + 0.25
	while u < win.y - 0.3:
		_put("plastic_crate_01", 0, u + 0.15, 0.56, -0.5, 0.0)
		_put("plastic_crate_01", 0, u + 0.15, 0.825, -0.5, 0.0)
		u += 0.45


func _pharmacy(win: Vector2, info: Dictionary) -> void:
	if String(info["name"]).begins_with("Handy"):
		_phone_shop(win)
		return
	_wall_shelves(0.25, _w - 0.25, [0.5, 0.9, 1.3, 1.7, 2.1], _mat_white(), 0.35)
	for y in [0.5, 0.9, 1.3, 1.7]:
		var su := 0.35
		while su < _w - 0.35:
			var pick := _rng.randi_range(0, 3)
			match pick:
				0:
					_put("medical_box", 0, su + 0.12, y, -DEPTH + 0.18, 0.0, 0.45)
					su += 0.3
				1:
					for i in 3:
						_put("multi_cleaner_bottle", 0, su + 0.05 + i * 0.09, y, -DEPTH + 0.15, 0.0, 0.7)
					su += 0.3
				2:
					for i in 4:
						_put("medical_tape", 0, su + 0.03 + i * 0.055, y, -DEPTH + 0.15, 0.0, 1.0)
						_put("medical_tape", 0, su + 0.03 + i * 0.055, y + 0.026, -DEPTH + 0.15, 0.0, 1.0)
					su += 0.26
				_:
					for i in 3:
						_put("long_life_food", 0, su + 0.05 + i * 0.09, y, -DEPTH + 0.15, 0.0, 0.7)
					su += 0.3
	_sign("cross.jpg", _w * 0.5 - 0.3, 2.25, 0.6, -DEPTH + 0.36)
	_counter(0.5, _w - 0.6, -1.8, _mat_white())
	_put("CashRegister_01", 0, _w - 1.0, 0.99, -2.05, 0.0, 0.6)
	_ceiling_tubes()
	_display_platform(win, _mat_white())
	var u := win.x + 0.3
	while u < win.y - 0.3:
		_put("medical_box", 0, u, 0.56, -0.45, _rng.randf_range(-0.3, 0.3), 0.7)
		_put("multi_cleaner_bottle", 0, u + 0.25, 0.56, -0.35, 0.0)
		u += 0.5
	_put("potted_plant_02", 0, win.y - 0.35, 0.56, -0.5, 0.0, 0.7)


func _phone_shop(win: Vector2) -> void:
	var u := 0.25
	while u < _w - 0.7:
		_put("steel_frame_shelves_02", 0, u + 0.3, FLOOR_Y, -DEPTH + 0.27, 0.0)
		for y in [0.45, 0.95, 1.45]:
			var pick := _rng.randi_range(0, 2)
			if pick == 0:
				_put("television_02", 0, u + 0.3, FLOOR_Y + y, -DEPTH + 0.3, 0.0, 0.8)
			elif pick == 1:
				_put("gamepad", 0, u + 0.3, FLOOR_Y + y, -DEPTH + 0.3, 0.3, 0.6)
			else:
				for i in 3:
					_put("smartphone", 0, u + 0.15 + i * 0.15, FLOOR_Y + y, -DEPTH + 0.25, 0.0)
		u += 0.65
	var dw := minf(_w - 0.6, 2.0)
	_put("metal_office_desk", 0, _w * 0.5, FLOOR_Y, -1.8, PI, dw / 2.0)
	_put("classic_laptop", 0, _w * 0.5 - 0.3, FLOOR_Y + 0.79 * dw / 2.0, -1.8, PI, 0.7)
	_put("metal_stool_01", 0, _w * 0.5 + 0.3, FLOOR_Y, -2.5, 0.0, 0.8)
	_ceiling_tubes()
	_display_platform(win, _mat_white())
	u = win.x + 0.3
	while u < win.y - 0.3:
		_put("smartphone", 0, u, 0.56, -0.4, 0.0, 1.3)
		_put("smartphone", 0, u + 0.12, 0.56, -0.4, 0.0, 1.3)
		_put("gamepad", 0, u + 0.3, 0.56, -0.45, 0.2, 0.5)
		u += 0.55


func _kiosk(win: Vector2) -> void:
	var u := 0.25
	while u < _w - 1.1:
		_put("steel_frame_shelves_01", 0, u + 0.55, FLOOR_Y, -DEPTH + 0.27, 0.0)
		for y in [0.45, 0.95, 1.45, 1.92]:
			var su := u + 0.12
			var item: String = ["long_life_food", "russian_food_cans_01", "cigarette_pack", "wine_bottles_01"][_rng.randi_range(0, 3)]
			while su < u + 1.0:
				_put(item, _rng.randi_range(0, 3), su, FLOOR_Y + y, -DEPTH + 0.27, 0.0, 1.3 if item == "cigarette_pack" else 1.0)
				su += 0.1
		u += 1.15
	_counter(0.4, minf(_w - 0.4, 2.0), -1.6, _mat_wood())
	_put("CashRegister_01", 0, 0.75, 0.99, -1.85, 0.0, 0.6)
	_put("newspapers", 0, 1.35, 0.99, -1.45, 0.1)
	_put("newspapers", 0, 1.35, 1.13, -1.45, -0.2)
	_ceiling_tubes()
	_display_platform(win, _mat_wood())
	u = win.x + 0.3
	while u < win.y - 0.35:
		_put("newspapers", 0, u + 0.22, 0.56, -0.45, _rng.randf_range(-0.2, 0.2))
		u += 0.5
	var p := win.x + 0.2
	var i := 0
	while p < win.y - 0.2 and i < 8:
		_put("postcard_set_01", i, p, 1.7, -0.25, 0.0, 1.4)
		p += 0.26
		i += 1


func _doner(win: Vector2) -> void:
	var mw := minf(_w - 0.6, 3.2)
	_sign("menu.jpg", (_w - mw) * 0.5, 1.75, mw, -DEPTH + 0.01)
	_put("doner_grill", 0, _w * 0.3, FLOOR_Y + 0.6, -DEPTH + 0.45, 0.0, 0.85)
	_lbox(_mat_steel(), 0.2, _w - 0.2, FLOOR_Y, 0.6 + FLOOR_Y, -DEPTH, -DEPTH + 0.6)
	_counter(0.3, _w - 0.3, -2.3, _mat_steel())
	_put("CashRegister_01", 0, _w - 0.8, 0.99, -2.55, 0.0, 0.6)
	_put("wall_clock", 0, _w - 0.5, 2.3, -DEPTH + 0.02, 0.0, 0.8)
	_ceiling_tubes()
	_display_platform(win, _mat_steel())
	_put("potted_plant_04", 0, win.x + 0.3, 0.56, -0.4, 0.0)
	_put("metal_stool_01", 0, win.y - 0.4, FLOOR_Y, -1.2, 0.0, 0.85)


func _travel(win: Vector2) -> void:
	var u := 0.5
	var i := 0
	while u < _w - 0.6:
		_sign("poster_%d.jpg" % (i % 4), u, 1.0, 0.6, -DEPTH + 0.01)
		u += 0.85
		i += 1
	var dw := minf(_w - 0.6, 2.0)
	_put("metal_office_desk", 0, _w * 0.5, FLOOR_Y, -2.2, PI, dw / 2.0)
	_put("classic_laptop", 0, _w * 0.5 - 0.3, FLOOR_Y + 0.79 * dw / 2.0, -2.25, PI, 0.7)
	_put("metal_stool_01", 0, _w * 0.5 - 0.4, FLOOR_Y, -1.4, 0.0, 0.8)
	_put("metal_stool_01", 0, _w * 0.5 + 0.4, FLOOR_Y, -1.4, 0.0, 0.8)
	_put("wall_clock", 0, _w - 0.45, 2.3, -DEPTH + 0.02, 0.0, 0.8)
	_ceiling_lamps("modern_ceiling_lamp_01", 1.8)
	_display_platform(win, _mat_white())
	u = win.x + 0.3
	while u < win.y - 0.4:
		_put("briefcase", 0, u + 0.23, 0.56, -0.45, _rng.randf_range(-0.2, 0.2))
		u += 0.55
	var p := win.x + 0.2
	i = 0
	while p < win.y - 0.2 and i < 8:
		_put("postcard_set_01", i, p, 1.7, -0.25, 0.0, 1.4)
		p += 0.26
		i += 1
	_put("potted_plant_01", 0, win.y - 0.4, FLOOR_Y, -1.0, 0.0)


func _betting(win: Vector2) -> void:
	var u := 0.4
	var i := 0
	while u < _w - 1.0:
		_lbox(_mat_dark(), u - 0.03, u + 0.93, 1.47, 2.03, -DEPTH, -DEPTH + 0.06)
		_screen("screen_%d.jpg" % (i % 3), u, 1.5, 0.9, -DEPTH + 0.065, 0.5)
		u += 1.1
		i += 1
	u = 0.7
	while u < _w - 0.6:
		_lbox(_mat_steel(), u - 0.4, u + 0.4, 1.0, 1.04, -1.8, -1.4)
		_lbox(_mat_steel(), u - 0.04, u + 0.04, FLOOR_Y, 1.0, -1.64, -1.56)
		_put("metal_stool_01", 0, u - 0.2, FLOOR_Y, -1.1, 0.0, 0.9)
		_put("television_01", 0, u, 1.04, -1.6, PI, 0.5)
		u += 1.3
	_ceiling_tubes()


## Getränke-/Lebensmittelregal aus Stahl an der Rückwand.
func _shop_shelf(u0: float, u1: float) -> void:
	var u := u0
	while u + 0.6 <= u1 + 0.01:
		_put("steel_frame_shelves_02", 0, u + 0.3, FLOOR_Y, -DEPTH + 0.27, 0.0)
		for y in [0.45, 0.95, 1.45, 1.92]:
			var item: String = ["long_life_food", "russian_food_cans_01", "food_apple_01"][_rng.randi_range(0, 2)]
			var su := u + 0.08
			while su < u + 0.55:
				_put(item, _rng.randi_range(0, 3), su, FLOOR_Y + y, -DEPTH + 0.27, _rng.randf_range(0, TAU))
				su += 0.1
		u += 0.62


## Obst im Korb (Äpfel, Zitronen, Bananen).
func _fruit(u: float, y: float, t: float) -> void:
	_put("bananas", 0, u - 0.08, y, t, 0.5, 0.9)
	for i in 3:
		_put("food_apple_01", 0, u + 0.02 + i * 0.07, y, t + 0.05, _rng.randf_range(0, TAU))
	_put("lemon", 0, u + 0.08, y, t - 0.06, 0.0)


## Hängelampen über dem Raum (Modell), Abstand [param step].
func _ceiling_lamps(model: String, step: float) -> void:
	var u := step * 0.5 + 0.2
	while u < _w - 0.3:
		_put(model, 0, u, CEIL - 0.95 * 0.7, -DEPTH * 0.5, 0.0, 0.7)
		u += step


## Leuchtstoffröhren an der Decke.
func _ceiling_tubes() -> void:
	var u := 0.8
	while u < _w - 0.6:
		_put("mounted_fluorescent_lights", 0, u, CEIL - 0.04, -1.2, 0.0)
		_put("mounted_fluorescent_lights", 0, u, CEIL - 0.04, -2.4, 0.0)
		u += 1.4


# ---------------------------------------------------------------- Bauteile

## Wandregal über die Breite: Seitenwangen und Böden in Höhe [param levels].
func _wall_shelves(u0: float, u1: float, levels: Array, mat: Material, depth: float) -> void:
	var t0 := -DEPTH
	var t1 := -DEPTH + depth
	var top: float = levels[levels.size() - 1] + 0.05
	var u := u0
	while u <= u1 + 0.001:
		_lbox(mat, u - 0.02, u + 0.02, FLOOR_Y, top, t0, t1)
		u += maxf(0.9, (u1 - u0) / maxf(1.0, roundf((u1 - u0) / 1.0)))
	_lbox(mat, u1 - 0.02, u1 + 0.02, FLOOR_Y, top, t0, t1)
	for y in levels:
		_lbox(mat, u0, u1, y - 0.025, y, t0, t1)
	_lbox(mat, u0, u1, FLOOR_Y, 0.2, t1 - 0.02, t1)


## Verkaufstheke: Holz/Metall-Korpus mit heller Arbeitsplatte.
func _counter(u0: float, u1: float, t: float, mat: Material) -> void:
	_lbox(mat, u0, u1, FLOOR_Y, 0.95, t - 0.55, t)
	_lbox(_mat_top(), u0 - 0.03, u1 + 0.03, 0.95, 0.99, t - 0.58, t + 0.03)


## Kuchentheke: Korpus, Glasaufbau, Kuchen darin.
func _glass_counter(u0: float, u1: float, t: float, goods: Array) -> void:
	_counter(u0, u1, t, _mat_wood())
	var g := _mat_glass()
	_lbox(g, u0, u1, 0.99, 1.38, t - 0.5, t - 0.49)
	_lbox(g, u0, u1, 1.37, 1.38, t - 0.5, t - 0.02)
	_lbox(g, u0, u1, 0.99, 1.38, t - 0.03, t - 0.02)
	_lbox(g, u0, u0 + 0.01, 0.99, 1.38, t - 0.5, t - 0.02)
	_lbox(g, u1 - 0.01, u1, 0.99, 1.38, t - 0.5, t - 0.02)
	var u := u0 + 0.2
	while u < u1 - 0.15:
		_put(goods[_rng.randi_range(0, goods.size() - 1)], _rng.randi_range(0, 2), u, 0.99, t - 0.26, 0.0)
		u += 0.32


## Erhöhte Auslage direkt hinter der Scheibe (auf Höhe der Fensterbrüstung).
func _display_platform(win: Vector2, mat: Material) -> void:
	_lbox(mat, win.x + 0.02, win.y - 0.02, FLOOR_Y, 0.55, -0.85, -0.06)


## Getränkekühlschrank mit Glastür, innen beleuchtet und gefüllt.
func _fridge(u0: float, u1: float) -> void:
	var t0 := -DEPTH
	var t1 := -DEPTH + 0.65
	var body := _mat_white()
	_lbox(body, u0, u1, FLOOR_Y, 2.05, t0, t0 + 0.03)
	_lbox(body, u0, u0 + 0.05, FLOOR_Y, 2.05, t0, t1)
	_lbox(body, u1 - 0.05, u1, FLOOR_Y, 2.05, t0, t1)
	_lbox(body, u0, u1, 1.85, 2.05, t0, t1)
	_lbox(body, u0, u1, FLOOR_Y, 0.2, t0, t1)
	_face(_mat_panel(Color(0.9, 0.97, 1.0), true), _p(u0 + 0.06, 1.84, t1 - 0.05), _p(u1 - 0.06, 1.84, t1 - 0.05), _p(u1 - 0.06, 1.84, t0 + 0.05), _p(u0 + 0.06, 1.84, t0 + 0.05), Vector3.DOWN, 1.0)
	for y in [0.2, 0.62, 1.04, 1.46]:
		_lbox(_mat_steel(), u0 + 0.05, u1 - 0.05, y, y + 0.015, t0 + 0.03, t1 - 0.04)
		var su := u0 + 0.1
		while su < u1 - 0.08:
			_put("wine_bottles_01", _rng.randi_range(0, 3), su, y + 0.015, t0 + 0.32, 0.0)
			su += 0.09
	_lbox(_mat_glass(), u0 + 0.05, u1 - 0.05, 0.2, 1.85, t1 - 0.02, t1)


## Bild an der Wand (Plakat, Speisekarte, Tafel), Breite [param width], Höhe aus dem Seitenverhältnis.
func _sign(file: String, u: float, y: float, width: float, t: float) -> void:
	var tex := _tex(file)
	if tex == null:
		return
	var h := width * float(tex.get_height()) / float(tex.get_width())
	var m := _cached("sign_" + file, func() -> Material:
		var sm := StandardMaterial3D.new()
		sm.albedo_texture = tex
		sm.roughness = 0.55
		return sm)
	_face(m, _p(u, y, t), _p(u + width, y, t), _p(u + width, y + h, t), _p(u, y + h, t), _n, -1.0)


## Leuchtender Bildschirm.
func _screen(file: String, u: float, y: float, width: float, t: float, h: float) -> void:
	var tex := _tex(file)
	if tex == null:
		return
	var m := _cached("screen_" + file, func() -> Material:
		var sm := StandardMaterial3D.new()
		sm.albedo_color = Color(0.02, 0.02, 0.02)
		sm.emission_enabled = true
		sm.emission_texture = tex
		sm.emission_energy_multiplier = 1.4
		sm.roughness = 0.15
		return sm)
	_face(m, _p(u, y, t), _p(u + width, y, t), _p(u + width, y + h, t), _p(u, y + h, t), _n, -1.0)


# ---------------------------------------------------------------- Modelle

## Stellt Modell [param name] (Variante [param variant]) bei (u, y, t) auf, Vorderseite zur Straße,
## um [param yaw] gedreht, Größe [param scale] (Modelle haben echte Maße).
func _put(name: String, variant: int, u: float, y: float, t: float, yaw: float, scale: float = 1.0) -> void:
	var ps := _scene(name, variant)
	if ps == null:
		return
	var node := ps.instantiate() as Node3D
	if node == null:
		return
	_root.add_child(node)
	var right := Vector3.UP.cross(_n)
	var basis := Basis(right, Vector3.UP, _n).rotated(Vector3.UP, yaw).scaled(Vector3.ONE * scale)
	node.global_transform = Transform3D(basis, _p(u, y, t))


func _scene(name: String, variant: int) -> PackedScene:
	if not _scenes.has(name):
		var list: Array[PackedScene] = []
		for f in ModelSlots.files("shop/" + name):
			var ps := load(f) as PackedScene
			if ps:
				list.append(ps)
		_scenes[name] = list
	var l: Array = _scenes[name]
	if l.is_empty():
		return null
	return l[absi(variant) % l.size()]


# ---------------------------------------------------------------- Geometrie

## Punkt im Ladenraum → Welt.
func _p(u: float, y: float, t: float) -> Vector3:
	return _a + _d * u + Vector3.UP * y + _n * t


## Viereck mit Normale [param normal]; Ecken in beliebigem Umlaufsinn. UV in Metern / [param tile]
## (negativ: Bild genau einmal über die Fläche).
func _face(mat: Material, p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3, normal: Vector3, tile: float) -> void:
	var uvs: Array[Vector2]
	if tile < 0.0:
		uvs = [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]
	else:
		var ax := (p1 - p0).normalized()
		var ay := (p3 - p0).normalized()
		uvs = []
		for p in [p0, p1, p2, p3]:
			uvs.append(Vector2((p - p0).dot(ax), -(p - p0).dot(ay)) / tile)
	if (p1 - p0).cross(p2 - p1).dot(normal) < 0.0:
		_batch.quad(mat, p0, p3, p2, p1, normal, uvs[0], uvs[3], uvs[2], uvs[1])
	else:
		_batch.quad(mat, p0, p1, p2, p3, normal, uvs[0], uvs[1], uvs[2], uvs[3])


## Quader im Ladenraum (u, y, t-Bereiche), alle sechs Seiten.
func _lbox(mat: Material, u0: float, u1: float, y0: float, y1: float, t0: float, t1: float) -> void:
	var tile := 1.0
	_face(mat, _p(u0, y0, t1), _p(u1, y0, t1), _p(u1, y1, t1), _p(u0, y1, t1), _n, tile)
	_face(mat, _p(u1, y0, t0), _p(u0, y0, t0), _p(u0, y1, t0), _p(u1, y1, t0), -_n, tile)
	_face(mat, _p(u0, y1, t1), _p(u1, y1, t1), _p(u1, y1, t0), _p(u0, y1, t0), Vector3.UP, tile)
	_face(mat, _p(u0, y0, t0), _p(u1, y0, t0), _p(u1, y0, t1), _p(u0, y0, t1), Vector3.DOWN, tile)
	_face(mat, _p(u1, y0, t1), _p(u1, y0, t0), _p(u1, y1, t0), _p(u1, y1, t1), _d, tile)
	_face(mat, _p(u0, y0, t0), _p(u0, y0, t1), _p(u0, y1, t1), _p(u0, y1, t0), -_d, tile)


# ---------------------------------------------------------------- Materialien

func _cached(key: String, make: Callable) -> Material:
	if not _cache.has(key):
		_cache[key] = make.call()
	return _cache[key]


func _tex(file: String) -> Texture2D:
	var path := SIGN_DIR + file
	return load(path) as Texture2D if ResourceLoader.exists(path) else null


func _pbr(folder: StringName, tint: Color, fallback: Color, rough: float) -> Material:
	var m: StandardMaterial3D = _mats._from_files(folder)
	if m == null:
		m = StandardMaterial3D.new()
		m.albedo_color = fallback
		m.roughness = rough
		return m
	m.albedo_color = tint
	return m


## Boden je Ladenart: Parkett, Laminat, Marmor oder Fliesen (Poly Haven).
const FLOORS := {
	"counter": &"floor_diagonal_parquet", "cafe": &"floor_diagonal_parquet", "plants": &"floor_diagonal_parquet",
	"posters": &"floor_laminate_floor_02", "magazines": &"floor_laminate_floor_02", "screens": &"floor_laminate_floor_02",
	"shelves": &"floor_marble_01",
}


func _mat_floor(style: String) -> Material:
	var id: StringName = FLOORS.get(style, &"shop_floor")
	return _cached("floor_%s" % id, func() -> Material: return _pbr(id, Color(1, 1, 1), Color(0.6, 0.6, 0.58), 0.4))


func _mat_wall(col: Color) -> Material:
	return _cached("wall_%s" % col.to_html(), func() -> Material:
		return _pbr(&"facade_painted_plaster_wall", col.lightened(0.45), col, 0.9))


func _mat_ceiling() -> Material:
	return _cached("ceiling", func() -> Material: return _pbr(&"facade_white_plaster_02", Color(0.95, 0.95, 0.93), Color(0.9, 0.9, 0.88), 0.9))


func _mat_wood() -> Material:
	return _cached("wood", func() -> Material: return _pbr(&"shop_wood", Color(1, 0.95, 0.9), Color(0.45, 0.3, 0.18), 0.6))


func _mat_top() -> Material:
	return _cached("top", func() -> Material:
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(0.9, 0.89, 0.86)
		m.roughness = 0.25
		return m)


func _mat_white() -> Material:
	return _cached("white", func() -> Material:
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(0.92, 0.92, 0.9)
		m.roughness = 0.35
		m.metallic = 0.1
		return m)


func _mat_dark() -> Material:
	return _cached("dark", func() -> Material:
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(0.12, 0.12, 0.13)
		m.roughness = 0.4
		m.metallic = 0.4
		return m)


func _mat_steel() -> Material:
	return _cached("steel", func() -> Material:
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(0.72, 0.73, 0.74)
		m.roughness = 0.28
		m.metallic = 0.9
		return m)


func _mat_mirror() -> Material:
	return _cached("mirror", func() -> Material:
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(0.85, 0.88, 0.9)
		m.roughness = 0.02
		m.metallic = 1.0
		return m)


## Glas der Theken und Kühlschränke (durchsichtig, spiegelnd).
func _mat_glass() -> Material:
	return _cached("glass", func() -> Material: return glass_material(0.12))


## Leuchtfeld an der Decke; [param on] = false: Laden ist dunkel.
func _mat_panel(col: Color, on: bool) -> Material:
	return _cached("panel_%s_%s" % [col.to_html(), on], func() -> Material:
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(0.95, 0.95, 0.95)
		m.emission_enabled = on
		m.emission = col
		m.emission_energy_multiplier = 2.5
		return m)


## Durchsichtiges Glas (Schaufenster, Theken). [param alpha]: Deckkraft.
static func glass_material(alpha: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = Color(0.75, 0.82, 0.86, alpha)
	m.roughness = 0.03
	m.metallic = 0.0
	m.metallic_specular = 0.9
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m
