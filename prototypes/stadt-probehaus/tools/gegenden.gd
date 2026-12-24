extends SceneTree
## Schaubilder je Gegend mit Nahaufnahme: godot -s tools/gegenden.gd -- <ausgabe> <zone,zone> <breite>
var rng := RandomNumberGenerator.new()
var into: Node3D
var noise := FastNoiseLite.new()
var hoehe: Callable
func _init() -> void: go.call_deferred()
func h(x: float, z: float) -> float: return hoehe.call(x, z)
func setz(art: String, x: float, z: float, s := 1.0, tief := 0.0) -> void:
	var n := StadtPflanzen.neu(art)
	n.transform = Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * s), Vector3(x, h(x, z) - tief, z))
	into.add_child(n)
func go() -> void:
	var a := OS.get_cmdline_user_args(); var br := int(a[2])
	root.size = Vector2i(br, br * 9 / 16); root.msaa_3d = Viewport.MSAA_4X
	RenderingServer.directional_shadow_atlas_set_size(8192, true)
	var w := WorldEnvironment.new(); var e := Environment.new(); var sk := Sky.new(); var pm := PanoramaSkyMaterial.new()
	pm.panorama = load("res://assets/hdri/sky.hdr"); sk.sky_material = pm; e.sky = sk
	e.background_mode = Environment.BG_SKY; e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; e.ambient_light_energy = 1.25
	e.tonemap_mode = Environment.TONE_MAPPER_AGX; e.tonemap_exposure = 1.12; e.ssao_enabled = true; e.adjustment_enabled = true; e.adjustment_saturation = 1.08; e.adjustment_contrast = 1.05
	e.fog_enabled = true; e.fog_density = 0.0011; e.fog_light_color = Color(0.62, 0.70, 0.80); e.fog_sky_affect = 0.0
	w.environment = e; root.add_child(w)
	var s := DirectionalLight3D.new(); s.light_color = Color(1, .92, .80); s.light_energy = 3.0; s.shadow_enabled = true; s.light_angular_distance = 0.5
	s.directional_shadow_max_distance = 90; s.shadow_bias = 0.03; root.add_child(s)
	s.look_at_from_position(Vector3(-0.51, 0.743, 0.43) * 50, Vector3.ZERO)
	var cam := Camera3D.new(); cam.near = .05; cam.far = 1500; root.add_child(cam)
	noise.frequency = 0.05; noise.seed = 3
	for zone: String in a[1].split(","):
		into = Node3D.new(); root.add_child(into); rng.seed = 7
		var blicke: Array = call(zone)
		cam.make_current()
		for v: Array in blicke: # Name, Bildwinkel, Standort, Ziel; Höhe des Standorts zählt über dem Boden
			if a.size() > 3 and not v[0] in a[3].split(","): continue
			cam.fov = v[1]; cam.look_at_from_position(Vector3(v[2].x, h(v[2].x, v[2].z) + v[2].y, v[2].z), v[3])
			await create_timer(0.05).timeout
			for i in 2: await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png("%s/%s.png" % [a[0], v[0]])
			print(v[0], " Dreiecke ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " Aufrufe ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
		into.free()
	OS.kill(OS.get_process_id())
func rausch(x: float, z: float, f := 1.0) -> float: return noise.get_noise_2d(x * f, z * f)
func streu(arten: Array, zahl: int, r: Rect2, s0: float, s1: float, wo := Callable(), tief := 0.01) -> void:
	for i in zahl:
		var x := rng.randf_range(r.position.x, r.end.x); var z := rng.randf_range(r.position.y, r.end.y)
		if not wo.is_valid() or wo.call(x, z): setz(arten[rng.randi() % arten.size()], x, z, rng.randf_range(s0, s1), tief)
func strand() -> Array: # Meer liegt bei -z
	var ufer := func(x: float) -> float: return -16.0 + 3.4 * rausch(x, 7.0, 0.55) + 1.1 * sin(x * 0.27 + 0.8) + 0.5 * sin(x * 0.71)
	hoehe = func(x: float, z: float) -> float:
		var d: float = z - ufer.call(x)
		var y := StadtGelaende.PEGEL + (d * 0.085 if d < 0.0 else 1.35 * (1.0 - exp(-d * 0.055)))
		y += maxf(0.0, rausch(x, z) + 0.25) * 1.5 * smoothstep(12.0, 23.0, d)
		return maxf(y, -6.0) + (rausch(x, z, 13.0) * 0.045 + rausch(x + 9, z, 29.0) * 0.030) * smoothstep(4.0, 8.0, d) + rausch(x, z, 2.5) * 0.035
	into.add_child(StadtGelaende.strand(Rect2(-40, -46, 80, 58), 0.20, hoehe, ufer))
	into.add_child(StadtGelaende.strand(Rect2(-160, -46, 120, 58), 1.0, hoehe, ufer).get_child(0).duplicate())
	into.add_child(StadtGelaende.strand(Rect2(40, -46, 120, 58), 1.0, hoehe, ufer).get_child(0).duplicate())
	for q in [["kokospalme_b", -7.5, -1.5, 1.0], ["kokospalme_a", -10.5, 1.0, 1.0], ["kokospalme_c", 7.0, 0.0, 1.0], ["kokospalme_a", 10.8, -2.0, 0.92], ["kokospalme_b", 19.0, -3.0, 0.95], ["kokospalme_c", -21.0, -2.0, 1.0], ["kokospalme_a", 30.0, -3.0, 1.0], ["kokospalme_c", 41.0, -3.0, 0.95], ["kokospalme_b", -33.0, -3.0, 1.0], ["kokospalme_a", 55.0, -3.0, 1.0]]: setz(q[0], q[1], q[2], q[3], 0.08)
	streu(["strandhafer_a", "strandhafer_b", "strandhafer_c"], 620, Rect2(-26, -2.5, 52, 12), 0.65, 1.15, func(x: float, z: float) -> bool: return noise.get_noise_2d(x * 1.6 + 50, z * 1.6) > 0.02 and absf(x - 0.8) > 1.3 + 0.12 * (9.0 - z), 0.02)
	into.add_child(StadtWiese.neu(Rect2(-24, -3, 48, 13), hoehe, func(x: float, z: float) -> float: return clampf((noise.get_noise_2d(x * 1.6 + 50, z * 1.6) - 0.02) * 1.6, 0, 0.35) * (1.0 if absf(x - 0.8) > 1.2 + 0.12 * (9.0 - z) else 0.0), "trocken"))
	for q in [["agave_blau", -3.6, 5.0, 1.0], ["agave_bunt", 4.0, 5.6, 1.1], ["agave_blau", 5.6, 3.2, 1.15], ["agave_bunt", -5.4, 3.6, 1.0]]: setz(q[0], q[1], q[2], q[3], 0.03)
	for q in [["fels_findling_a", 13.0, -15.0, 1.1, 0.25], ["fels_findling_c", 11.2, -13.6, 0.9, 0.12], ["fels_block_a", 15.8, -17.5, 0.9, 0.3], ["fels_findling_b", -17.5, -17.0, 0.9, 0.15], ["fels_findling_c", -15.4, -15.6, 0.7, 0.1], ["fels_findling_b", 3.4, 2.0, 0.4, 0.06]]: setz(q[0], q[1], q[2], q[3], q[4])
	for i in 420: # Spülsaum
		var x := rng.randf_range(-22, 22); var z: float = ufer.call(x) + rng.randfn(4.7, 0.9)
		setz(["klein_kiesel_a", "klein_kiesel_b", "klein_kiesel_c", "klein_kiesel_a", "klein_kiesel_c", "klein_muschel"][rng.randi() % 6], x, z, rng.randf_range(0.25, 0.9), 0.004)
	for i in 9: setz("klein_ast_" + ["a", "b", "c"][i % 3], rng.randf_range(-16, 16), -11.0 + rng.randf_range(-1, 3), rng.randf_range(0.5, 1.0), 0.02)
	setz("klein_muschel", 0.75, float(ufer.call(0.75)) + 3.5, 1.1, 0.0)
	var u: float = ufer.call(1.0)
	return [["strand", 58, Vector3(0.8, 1.7, 10.5), Vector3(0.2, 2.9, -8)], ["ufer_nah", 55, Vector3(2.4, 1.25, u + 6.2), Vector3(-1.2, -0.5, u - 1.5)]]
func promenade() -> Array:
	hoehe = func(x: float, z: float) -> float: return 0.055 + rausch(x, z, 2.0) * 0.03 * smoothstep(3.0, 6.0, absf(x))
	var palmen: Array[Vector2] = []
	for i in 9: for sgn in [-1, 1]:
		palmen.append(Vector2(sgn * 4.6, -4.0 - i * 10.0))
		if i % 2 == 0: palmen.append(Vector2(sgn * 10.5, -7.0 - i * 10.0))
	var beet := func(x: float, z: float) -> float: # Erde um Stämme und Stauden
		var k := 0.0
		for p in palmen:
			var q := Vector2((x - p.x) * 1.0, z - p.y + (2.4 if absf(p.x) < 6 else 0.0)); var ry := 3.4 if absf(p.x) < 6 else 0.9
			k = maxf(k, 1.0 - smoothstep(0.75, 1.15, Vector2(q.x / (1.25 if absf(p.x) < 6 else 0.9), q.y / ry).length() + rausch(x, z, 9.0) * 0.18))
		return k
	for r: Rect2 in [Rect2(-60, -110, 57.45, 125), Rect2(2.55, -110, 57.45, 125)]:
		into.add_child(StadtGelaende.boden(r, 0.4, hoehe, ["wiese", "erde"], [1.8, 1.6], [Vector3(0.24, 0.40, 0.17), Vector3(0.40, 0.42, 0.44)], beet))
	for r: Rect2 in [Rect2(-30.56, -74, 28, 84), Rect2(2.56, -74, 28, 84)]:
		into.add_child(StadtWiese.neu(r, hoehe, func(x: float, z: float) -> float: return (1.0 - float(beet.call(x, z)) * 1.3) * (0.86 + rausch(x, z, 3.0) * 0.5), "rasen"))
	var weg := StadtGelaende.weg(5.0, 130.0); weg.position.z = -50; into.add_child(weg)
	for i in 9:
		for sgn in [-1, 1]:
			setz("faecherpalme_a" if (i + sgn) % 3 else "faecherpalme_b", sgn * 4.6, -4.0 - i * 10.0, rng.randf_range(0.94, 1.05), 0.04)
			if i % 2 == 0: setz("dattelpalme", sgn * 10.5, -7.0 - i * 10.0, 1.0, 0.04)
			else: setz("fels_laterne", sgn * 3.05, -9.2 - i * 10.0, 1.0)
			for k in 3: setz(["zwergpalme", "agave_blau", "agave_bunt"][k], sgn * (4.1 + rng.randf() * 1.0), -6.2 - i * 10.0 - k * 1.6, rng.randf_range(0.85, 1.05))
	for i in 64: # Parkrand im Hintergrund
		var x := rng.randf_range(24, 58) * (1 if i % 2 else -1); setz(["linde_strasse_a", "ahorn_strasse_a", "buche_park_a", "pinie_a"][rng.randi() % 4], x, rng.randf_range(-105, -14), rng.randf_range(0.8, 1.15), 0.05)
	var frei := func(x: float, z: float) -> bool: return absf(x) > 2.85 and float(beet.call(x, z)) < 0.2
	streu(["loewenzahn_a", "loewenzahn_b", "loewenzahn_b", "scharbockskraut_a"], 170, Rect2(-14, -26, 28, 31), 0.6, 0.95, frei, 0.02)
	streu(["klein_kiesel_a", "klein_kiesel_b", "klein_kiesel_c"], 900, Rect2(-6, -26, 12, 30), 0.3, 0.9, func(x: float, z: float) -> bool: return float(beet.call(x, z)) > 0.6, 0.004)
	var alt := hoehe; hoehe = func(x: float, _z: float) -> float: return 0.045 - 0.055 * pow(absf(x) / 2.5, 2.0) - 0.028 # Halme und Steinchen in der Rinne
	into.add_child(StadtWiese.neu(Rect2(-2.5, -30, 5, 36), hoehe, func(x: float, z: float) -> float: return 0.30 * smoothstep(0.10, 0.45, rausch(x, z, 5.0)) if absf(x) > 2.36 else 0.0, "wald"))
	streu(["klein_kiesel_a"], 70, Rect2(-2.45, -20, 4.9, 24), 0.12, 0.3, func(x: float, _z: float) -> bool: return absf(x) > 2.05, -0.022)
	hoehe = alt
	return [["promenade", 62, Vector3(-0.8, 1.7, 5.0), Vector3(0.6, 5.0, -18)], ["weg_nah", 52, Vector3(1.0, 1.15, 2.2), Vector3(2.75, 0.0, -0.5)]]
func garten() -> Array:
	const WX := 3.0
	hoehe = func(x: float, z: float) -> float: return rausch(x, z, 0.4) * 0.5 * smoothstep(1.0, 5.0, absf(x - WX))
	var kahl := func(x: float, z: float) -> float: return clampf(0.12 + rausch(x, z, 2.2) * 0.9, 0, 1)
	for r: Rect2 in [Rect2(-60, -90, 60 + WX - 0.8, 105), Rect2(WX + 0.8, -90, 57, 105)]:
		into.add_child(StadtGelaende.boden(r, 0.5, hoehe, ["wiese", "erde"], [1.8, 1.8], [Vector3(0.24, 0.40, 0.17), Vector3(0.40, 0.42, 0.42)], kahl))
	var frei := func(x: float, z: float) -> bool: return absf(x - WX) > 1.05
	into.add_child(StadtWiese.neu(Rect2(-29, -68, 60, 76), hoehe, func(x: float, z: float) -> float: return (0.92 - float(kahl.call(x, z)) * 0.7) if absf(x - WX) > 0.90 else 0.0, "rasen"))
	into.add_child(StadtWiese.neu(Rect2(-29, -68, 60, 76), hoehe, func(x: float, z: float) -> float: return smoothstep(0.05, 0.40, rausch(x + 31, z, 1.5)) * 0.8 * smoothstep(1.0, 2.0, absf(x - WX)) * smoothstep(0.9, 2.0, Vector2(x + 1.1, z - 0.2).length()), "wiese", 2))
	var weg := StadtGelaende.weg(1.5, 80.0); weg.position = Vector3(WX, -0.045, -34); into.add_child(weg)
	for i in 5: for j in 6: setz(["apfelbaum", "kirschbaum", "orangenbaum"][i % 3], -11.0 + i * 5.6 + rng.randf_range(-.3, .3), -7.0 - j * 6.5, rng.randf_range(0.92, 1.08), 0.03)
	for i in 7: setz("hecke_frei", -18.0 + i * 2.0, -4.6, 1.0, 0.03)
	streu(["loewenzahn_a", "loewenzahn_b", "scharbockskraut_a", "scharbockskraut_b", "ampfer"], 420, Rect2(-14, -22, 28, 25), 0.65, 1.1, frei, 0.02)
	streu(["loewenzahn_a", "loewenzahn_b", "scharbockskraut_b"], 16, Rect2(-2.2, -1.2, 2.0, 1.9), 0.9, 1.15)
	return [["garten", 56, Vector3(2.8, 1.75, 3.0), Vector3(-0.2, 2.1, -9)], ["gras_nah", 50, Vector3(-0.5, 0.62, 1.6), Vector3(-1.3, 0.0, -0.5)]]
func landstrasse() -> Array:
	var spur := func(z: float) -> float: return 1.6 + 2.6 * sin(z * 0.045 - 0.35)
	var rille := func(x: float, z: float) -> float: # Fahrspuren eines Feldwegs
		var d := absf(x - float(spur.call(z)))
		return 1.0 - smoothstep(0.24, 0.55, absf(d - 0.85) + rausch(x, z, 6.0) * 0.18)
	hoehe = func(x: float, z: float) -> float: return maxf(0, -z - 30) * 0.10 + rausch(x, z, 0.5) * 1.6 - 0.07 * float(rille.call(x, z)) + rausch(x, z, 9.0) * 0.03
	var kahl := func(x: float, z: float) -> float: return maxf(float(rille.call(x, z)), clampf(0.16 + rausch(x + 90, z, 1.4) * 1.1, 0, 1))
	into.add_child(StadtGelaende.boden(Rect2(-30, -40, 60, 52), 0.25, hoehe, ["wiese", "erde"], [1.9, 2.0], [Vector3(0.40, 0.50, 0.24), Vector3(0.60, 0.60, 0.57)], kahl))
	for r: Rect2 in [Rect2(-120, -160, 240, 120), Rect2(-120, -40, 90, 52), Rect2(30, -40, 90, 52)]: into.add_child(StadtGelaende.boden(r, 1.5, hoehe, ["wiese", "erde"], [1.9, 2.0], [Vector3(0.46, 0.60, 0.30), Vector3(0.62, 0.66, 0.50)], kahl))
	into.add_child(StadtWiese.neu(Rect2(-40, -72, 80, 80), hoehe, func(x: float, z: float) -> float: return 0.75 * (1.0 - smoothstep(0.35, 0.85, float(kahl.call(x, z)))), "wiese"))
	into.add_child(StadtWiese.neu(Rect2(-40, -72, 80, 80), hoehe, func(x: float, z: float) -> float: return 0.60 * smoothstep(-0.2, 0.3, rausch(x, z + 60, 1.2)) * (1.0 - float(rille.call(x, z))), "trocken", 2))
	for q in [["pinie_a", -6.0, -9.0, 1.0], ["pinie_b", 4.8, -7.0, 1.0], ["pinie_a", 13.0, -20.0, 1.05], ["pinie_b", -15.0, -21.0, 1.1]]: setz(q[0], q[1], q[2], q[3], 0.1)
	for i in 34:
		var x := rng.randf_range(-70, 70); var z := rng.randf_range(-130, -32)
		if absf(x - float(spur.call(z))) > 3.0: setz(["pinie_a", "pinie_b"][i % 2], x, z, rng.randf_range(0.85, 1.15), 0.1)
	for q in [["fels_block_b", 8.0, -4.6, 0.7], ["fels_findling_c", -3.4, -4.4, 0.8], ["fels_findling_b", -9.0, -5.5, 0.9]]: setz(q[0], q[1], q[2], q[3], 0.08)
	streu(["klein_kiesel_a", "klein_kiesel_b", "klein_kiesel_c"], 700, Rect2(-10, -20, 20, 24), 0.3, 1.0, func(x: float, z: float) -> bool: return float(kahl.call(x, z)) > 0.5, 0.004)
	streu(["loewenzahn_a", "loewenzahn_b", "ampfer"], 90, Rect2(-10, -16, 20, 19), 0.8, 1.2, func(x: float, z: float) -> bool: return float(kahl.call(x, z)) < 0.3)
	return [["landstrasse", 60, Vector3(0, 1.7, 5), Vector3(0, 4.6, -12)]]
func wald() -> Array:
	hoehe = func(x: float, z: float) -> float: return maxf(0, -z - 12) * 0.22 + rausch(x, z, 0.8) * 1.8 + absf(x) * 0.03 + rausch(x, z, 7.0) * 0.05
	var moos := func(x: float, z: float) -> float: return clampf(0.62 + rausch(x + 40, z, 1.7) * 1.4, 0, 1)
	into.add_child(StadtGelaende.boden(Rect2(-80, -130, 160, 144), 0.5, hoehe, ["nadelstreu", "waldboden"], [2.0, 2.8], [Vector3(0.42, 0.40, 0.37), Vector3(0.34, 0.44, 0.27)], moos, Vector2(0.50, 0.62)))
	into.add_child(StadtWiese.neu(Rect2(-36, -62, 72, 70), hoehe, func(x: float, z: float) -> float: return 0.75 * smoothstep(-0.12, 0.30, rausch(x + 40, z, 1.7) + rausch(x, z, 5.0) * 0.4), "wald"))
	for q in [["fichte_a", -7.0, -8.0, 1.0], ["fichte_b", 7.5, -9.5, 1.0], ["kiefer_a", 3.2, -14.0, 1.0], ["kiefer_b", -3.5, -17.0, 1.05], ["fichte_jung", 3.6, -4.6, 0.75], ["fichte_jung", -3.6, -7.0, 0.55], ["fichte_jung", 5.4, -6.5, 0.45]]: setz(q[0], q[1], q[2], q[3], 0.1)
	for i in 230:
		var x := rng.randf_range(-62, 62); var z := rng.randf_range(-115, -10)
		if absf(x) > 5.0 or z < -34: setz(["fichte_a", "fichte_b", "fichte_a", "kiefer_a", "kiefer_b"][rng.randi() % 5], x, z, rng.randf_range(0.8, 1.2), 0.1)
	for q in [["fels_moos_a", -3.4, -3.2, 0.85], ["fels_moos_c", -5.4, -4.4, 1.0], ["fels_moos_b", 5.6, -3.2, 0.9], ["fels_moos_d", 1.6, -11.0, 1.1], ["fels_wand", 14.0, -20.0, 1.0], ["fels_stumpf", -0.9, -4.6, 0.8], ["fels_stumpf", 7.0, -14.5, 1.0]]: setz(q[0], q[1], q[2], q[3], 0.12)
	streu(["farn_a", "farn_b", "farn_c"], 420, Rect2(-18, -30, 36, 33), 0.7, 1.25, func(x: float, z: float) -> bool: return rausch(x + 40, z, 1.7) > -0.10 and absf(x - 0.4) > 0.9, 0.03)
	streu(["klein_ast_a", "klein_ast_b", "klein_ast_c"], 120, Rect2(-14, -26, 28, 29), 0.6, 1.2, Callable(), 0.02)
	streu(["klein_rinde_a", "klein_rinde_b"], 60, Rect2(-10, -18, 20, 21), 0.35, 0.9)
	for q in [["farn_b", -1.9, 0.6, 1.0], ["farn_a", 2.9, -0.4, 1.1], ["farn_c", 2.3, 0.5, 1.0], ["farn_a", -2.9, -0.9, 1.1], ["klein_ast_a", 1.0, -0.6, 1.0]]: setz(q[0], q[1], q[2], q[3], 0.03)
	return [["wald", 60, Vector3(0.4, 1.7, 4.5), Vector3(0, 3.8, -11)], ["waldboden_nah", 52, Vector3(1.4, 1.1, 1.8), Vector3(0.2, 0.0, -1.6)]]
