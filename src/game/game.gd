class_name Game
extends Node3D
## Hauptszene: baut Umgebung, Level "Die Straße", Spieler, Gegner, Gegenstände, HUD und Menüs
## und führt den Spielablauf (Start → Spiel → Pause/Tod/Checkpoint → Ziel erreicht).

enum Phase { MENU, PLAY, PAUSED, DEAD, WON }

const WEAPON_FILES := ["pistol", "mg", "shotgun", "rocket"]
const DIFFICULTY_FILES := ["easy", "normal", "hard"]

## Bleibt beim Neustart des Levels erhalten.
static var difficulty_index: int = 1
static var skip_menu: bool = false

var phase: Phase = Phase.MENU
var level: Dictionary
var level_time: float = 0.0
var difficulty: DifficultyData
var player: Player
var director: AIDirector
var fx: Effects
var sfx: SfxBank
var hud: Hud
var menus: Menus
## Gespeicherte Spieler-Einstellungen (Blut an/aus).
var settings := GameSettings.new()
var builder: StreetLevelBuilder
var enemies: Array[Enemy] = []
var kills: int = 0
var _checkpoint: Dictionary = {}
var _checkpoints_done: Dictionary = {}
var _nav_region: NavigationRegion3D


func _ready() -> void:
	settings.load_settings()
	process_mode = Node.PROCESS_MODE_ALWAYS
	level = StreetLevelBuilder.load_data()
	if "--autostart" in OS.get_cmdline_user_args():
		skip_menu = true
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--difficulty="):
			difficulty_index = clampi(int(a.get_slice("=", 1)), 0, 2)
	difficulty = load("res://assets/data/difficulty/%s.tres" % DIFFICULTY_FILES[difficulty_index])
	_build_environment()
	_build_world()
	_spawn_player()
	_spawn_enemies()
	_spawn_items()
	_build_ui()
	if skip_menu:
		_start(difficulty_index)
	else:
		_enter_menu()


# --- Aufbau --------------------------------------------------------------------------

## Erste HDRI-Datei (Himmel-Panorama, z. B. von Poly Haven) aus res://assets/hdri/, sonst "".
func _find_hdri() -> String:
	var dir := DirAccess.open("res://assets/hdri")
	if dir == null:
		return ""
	for f in dir.get_files():
		var e := f.get_extension().to_lower()
		if e in ["exr", "hdr"] and ResourceLoader.exists("res://assets/hdri/" + f):
			return "res://assets/hdri/" + f
	return ""


func _build_environment() -> void:
	var e: Dictionary = level["environment"]
	var env := Environment.new()
	var sky := Sky.new()
	var sm := ProceduralSkyMaterial.new()
	sm.sky_top_color = Color(0.32, 0.5, 0.78)
	sm.sky_horizon_color = Color(0.74, 0.8, 0.88)
	sm.ground_horizon_color = Color(0.7, 0.74, 0.78)
	sm.ground_bottom_color = Color(0.3, 0.32, 0.34)
	sm.sun_angle_max = 18.0
	sky.sky_material = sm
	var hdri := _find_hdri()
	if hdri != "":
		var pm := PanoramaSkyMaterial.new()
		pm.panorama = load(hdri)
		pm.energy_multiplier = 1.0
		sky.sky_material = pm
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.9
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 1.0
	env.ssao_enabled = true
	env.ssao_radius = 1.2
	env.ssao_intensity = 1.6
	env.ssr_enabled = true
	env.ssr_max_steps = 48
	env.glow_enabled = true
	env.glow_intensity = 0.5
	env.glow_bloom = 0.06
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	var fc: Array = e["fog_color"]
	env.fog_light_color = Color(fc[0], fc[1], fc[2])
	var fr: Array = e["fog_range"]
	env.fog_depth_begin = fr[0]
	env.fog_depth_end = fr[1]
	env.fog_depth_curve = 1.6
	env.fog_density = 0.6
	if hdri != "":
		env.fog_sky_affect = 0.15
	env.adjustment_enabled = true
	env.adjustment_saturation = 1.05
	env.adjustment_contrast = 1.04
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.name = "Sonne"
	var sd: Array = e["sun_dir"]
	var dir := Vector3(sd[0], sd[1], sd[2]).normalized()
	sun.look_at_from_position(Vector3.ZERO, dir, Vector3.UP)
	var sc: Array = e["sun_color"]
	sun.light_color = Color(sc[0], sc[1], sc[2])
	sun.light_energy = e["sun_energy"]
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_max_distance = 140.0
	sun.shadow_blur = 1.2
	add_child(sun)


func _build_world() -> void:
	_nav_region = NavigationRegion3D.new()
	_nav_region.name = "Level"
	var nm := NavigationMesh.new()
	nm.agent_radius = 0.5
	nm.agent_height = 1.8
	nm.agent_max_climb = 0.3
	nm.agent_max_slope = 40.0
	nm.cell_size = 0.25
	nm.cell_height = 0.1
	nm.geometry_parsed_geometry_type = NavigationMesh.PARSED_GEOMETRY_STATIC_COLLIDERS
	nm.geometry_collision_mask = 1
	# Dächer und Balkone nicht ins Netz (dort läuft niemand)
	nm.filter_baking_aabb = AABB(Vector3(-25, -1, -70), Vector3(205, 4.0, 230))
	_nav_region.navigation_mesh = nm
	add_child(_nav_region)
	var decor := Node3D.new()
	decor.name = "Kulisse"
	add_child(decor)
	builder = StreetLevelBuilder.new()
	builder.build(level, _nav_region, decor)
	_nav_region.bake_navigation_mesh(false)
	director = AIDirector.new()
	director.name = "KI"
	add_child(director)
	fx = Effects.new()
	fx.name = "Effekte"
	fx.blood_enabled = settings.blood_enabled
	add_child(fx)
	sfx = SfxBank.new()
	sfx.name = "Klang"
	add_child(sfx)


func _spawn_player() -> void:
	var weapons: Array[WeaponData] = []
	for f in WEAPON_FILES:
		weapons.append(load("res://assets/data/weapons/%s.tres" % f))
	player = Player.new()
	player.setup(weapons, difficulty, director, fx, sfx)
	add_child(player)
	var s: Array = level["spawn"]
	player.place(Vector3(s[0], s[1] + 0.2, s[2]), s[3])
	var lo: Dictionary = level["loadout"]
	player.give_loadout(lo["weapons"], lo["current"])
	player.died.connect(_on_player_died)


func _spawn_enemies() -> void:
	if not settings.enemies_enabled:
		return
	var model_cfg: CharacterModelData = load("res://assets/data/characters/mixamo_soldiers.tres")
	var types := {&"scout": load("res://assets/data/enemies/scout.tres"), &"heavy": load("res://assets/data/enemies/heavy.tres")}
	var list: Array = level["enemies"].duplicate(true)
	var be: Dictionary = level["balcony_enemy"]
	var spots := builder.balcony_spots()
	for i in spots.size():
		var out := builder.balcony_facing(i)
		var yaw := atan2(out.z, out.x)
		list.append({"type": be["type"], "x": spots[i].x, "y": spots[i].y, "z": spots[i].z, "idle": be["idle"],
			"yaw0": yaw, "yaw": yaw, "sweep": be["sweep"], "stationary": true, "hearing_height": be["hearing_height"]})
	var idx := 0
	for spec in list:
		var e := Enemy.new()
		var t: EnemyData = types.get(StringName(spec["type"]), types[&"scout"])
		spec["y"] = float(spec.get("y", 0.0)) + 0.2
		if not spec.get("stationary", false):
			var free := SpawnClearance.clear_of_cars(Vector2(spec["x"], spec["z"]), level["cars"])
			spec["x"] = free.x
			spec["z"] = free.y
		e.setup(t, difficulty, model_cfg, spec, idx, player, director, fx, sfx, func() -> float: return level_time)
		add_child(e)
		director.register(e)
		enemies.append(e)
		e.killed.connect(_on_enemy_killed)
		idx += 1


func _spawn_items() -> void:
	for it in level["items"]:
		var p := Pickup.new()
		p.setup(it[0], Vector3(it[1], 0.15, it[2]), _try_pickup)
		add_child(p)


func _build_ui() -> void:
	hud = Hud.new()
	add_child(hud)
	hud.player = player
	var q: Dictionary = level["quest"]
	hud.quest_text = q["text"]
	hud.quest_target = Vector3(q["target"][0], 0, q["target"][1])
	hud.total_enemies = enemies.size()
	player.hurt.connect(hud.damage_from)
	player.hit_confirmed.connect(hud.hit_marker)
	menus = Menus.new()
	add_child(menus)
	for i in 3:
		var d: DifficultyData = load("res://assets/data/difficulty/%s.tres" % DIFFICULTY_FILES[i])
		menus.difficulty_texts[i] = d.description
	menus.start_requested.connect(_start)
	menus.resume_requested.connect(_resume)
	menus.restart_requested.connect(_restart)
	menus.checkpoint_requested.connect(_respawn_at_checkpoint)
	menus.quit_requested.connect(func() -> void: get_tree().quit())
	menus.blood_enabled = settings.blood_enabled
	menus.blood_toggled.connect(func(on: bool) -> void:
		settings.blood_enabled = on
		settings.save_settings()
		fx.blood_enabled = on)
	menus.enemies_enabled = settings.enemies_enabled
	menus.enemies_toggled.connect(func(on: bool) -> void:
		settings.enemies_enabled = on
		settings.save_settings()
		# Level neu aufbauen; aus der Pause direkt weiterspielen, sonst zurück ins Startmenü
		skip_menu = phase == Phase.PAUSED
		get_tree().paused = false
		get_tree().reload_current_scene())


# --- Ablauf ----------------------------------------------------------------------------

func _enter_menu() -> void:
	phase = Phase.MENU
	get_tree().paused = true
	hud.visible = false
	menus.show_start(level["name"], level["short"])
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func _start(diff: int) -> void:
	if diff != difficulty_index:
		difficulty_index = diff
		skip_menu = true
		get_tree().paused = false
		get_tree().reload_current_scene()
		return
	phase = Phase.PLAY
	get_tree().paused = false
	menus.hide_all()
	hud.visible = true
	player.input_enabled = true
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	hud.hint(level["title"] + " – " + level["goal"], 4.5)


func _resume() -> void:
	phase = Phase.PLAY
	get_tree().paused = false
	menus.hide_all()
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _restart() -> void:
	skip_menu = true
	get_tree().paused = false
	get_tree().reload_current_scene()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("pause"):
		if phase == Phase.PLAY:
			phase = Phase.PAUSED
			get_tree().paused = true
			menus.show_pause()
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		elif phase == Phase.PAUSED:
			_resume()
	elif phase == Phase.PLAY and event is InputEventMouseButton and event.pressed and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _physics_process(dt: float) -> void:
	if phase != Phase.PLAY:
		return
	level_time += dt
	hud.time_s = level_time
	hud.kills = kills
	var p := player.global_position
	for cp in level["checkpoints"]:
		var z: Array = cp["zone"]
		if not _checkpoints_done.has(cp["id"]) and p.x > z[0] and p.x < z[2] and p.z > z[1] and p.z < z[3]:
			_checkpoints_done[cp["id"]] = true
			_save_checkpoint(cp)
	var ex: Dictionary = level["exit"]
	if p.z > ex["z_min"] and absf(p.x - float(ex["x"])) < float(ex["half_width"]):
		_win()


func _save_checkpoint(cp: Dictionary) -> void:
	if difficulty.checkpoint_heal > 0 and player.hp < difficulty.checkpoint_heal:
		player.heal(int(difficulty.checkpoint_heal - player.hp))
	var fwd := -player.global_transform.basis.z
	_checkpoint = {"pos": player.global_position, "yaw": atan2(fwd.z, fwd.x), "hp": player.hp}
	hud.hint("Checkpoint: " + String(cp["label"]), 2.0)


func _on_player_died() -> void:
	phase = Phase.DEAD
	player.input_enabled = false
	await get_tree().create_timer(1.1).timeout
	if phase != Phase.DEAD:
		return
	get_tree().paused = true
	menus.show_dead(not _checkpoint.is_empty())
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func _respawn_at_checkpoint() -> void:
	player.revive(_checkpoint["pos"], _checkpoint["yaw"], maxf(float(_checkpoint["hp"]), 60.0))
	for e in enemies:
		if e.is_alive():
			e.brain.suspicion = 0.0
	_resume()
	player.input_enabled = true


func _win() -> void:
	phase = Phase.WON
	player.input_enabled = false
	get_tree().paused = true
	var d: Dictionary = level["done"]
	menus.show_win(d["title"], d["text"], kills, enemies.size(), level_time)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func _on_enemy_killed(e: Enemy) -> void:
	kills += 1
	# Beute (Original: 40 % Munition bei leichten, Medipack bei schweren Gegnern)
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(e.name)
	var kind := ""
	if e.data.heavy:
		kind = "m"
	elif rng.randf() < 0.4:
		kind = "a" if rng.randf() < 0.5 else "z"
	if kind != "" and e.global_position.y < 1.0:
		var p := Pickup.new()
		p.setup(kind, e.global_position + Vector3(0.4, 0.15, 0.2), _try_pickup)
		call_deferred("add_child", p)


## Regeln beim Aufheben (Original: Gegenstände in update()). Gibt false zurück, wenn nichts passiert.
func _try_pickup(kind: String) -> bool:
	var a := player.arsenal
	var msg := ""
	match kind:
		"M":
			a.give_weapon(&"mg", 90)
			a.switch_to(a.index_of(&"mg"))
			msg = "Maschinengewehr! (Taste 2)"
		"G":
			a.give_weapon(&"shotgun", 14)
			a.switch_to(a.index_of(&"shotgun"))
			msg = "Schrotflinte! (Taste 3)"
		"R":
			a.give_weapon(&"rocket", 4)
			a.switch_to(a.index_of(&"rocket"))
			msg = "Raketenwerfer! (Taste 4)"
		"a":
			if a.add_ammo(&"mg", 45) <= 0:
				return false
			msg = "+45 MG-Munition"
		"z":
			if a.add_ammo(&"shells", 8) <= 0:
				return false
			msg = "+8 Schrotpatronen"
		"r":
			if a.add_ammo(&"rockets", 3) <= 0:
				return false
			msg = "+3 Raketen"
		"m":
			if not player.heal(difficulty.medkit_heal):
				return false
			msg = "+%d Gesundheit" % difficulty.medkit_heal
		"A":
			player.add_armor(50.0)
			msg = "+50 Schutzweste"
	player.show_current_weapon()
	sfx.play(&"pickup", -4.0)
	hud.hint(msg, 1.6)
	return true
