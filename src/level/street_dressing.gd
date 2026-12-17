class_name StreetDressing
extends RefCounted
## Streudeko für "Die Straße": Mülleimer, Verteilerkästen, Kartons, Reifen, Schutt an den
## Hauswänden, Hydranten und Schilder an der Bordsteinkante, Klimageräte und Fallrohre an den
## Fassaden, Rollläden vor Garagen, Ladenschilder, Graffiti, Asphaltschäden, Kanaldeckel und
## Leitkegel vor der Startsperre. Möbel und Kleinkram plant und baut [StreetFurniture].
##
## [method plan] liefert reine Daten (testbar, gleiche Eingabe = gleiches Ergebnis),
## [method build] setzt sie mit den Modellen aus den Fächern um (siehe [ModelSlots]).
## Ist ein Fach leer, entfällt das Teil einfach – es gab dafür keinen Platzhalter.

## Abstand zu belegten Punkten (Gegner, Gegenstände, Bäume, Laternen, Kisten …).
const CLEAR := 1.5
## Abstand der Wanddeko zur Hauswand und der Bordsteindeko zur Wand.
const WALL_GAP := 0.45
const CURB_GAP := 2.55
## Schritt entlang der Fassade und Wahrscheinlichkeiten je Teil.
const STEP_MIN := 2.2
const STEP_MAX := 4.2
const WEIGHTS := {
	"none": 40, "cardboard": 12, "small_crate": 7, "tyre": 8, "bin": 10, "utility": 7,
	"cardboard_pile": 6, "rubble": 6, "tires": 5,
}
const CAPS := {"bin": 8, "utility": 6, "rubble": 3, "tires": 2, "cardboard_pile": 5, "hydrant": 3, "sign": 4}
## Nichts in der Nähe des Ausgangs (Endhaus).
const EXIT_Z := 99.0
const AIRCON_CHANCE := 0.25
const GRAFFITI_COUNT := 14
const ASPHALT_COUNT := 9

## Fach, Größe in Metern, nach Höhe eingepasst, Kollision (Box) oder Vector3.ZERO, Schatten.
const SPEC := {
	"bin": ["props/bin", 1.1, true, Vector3(0.7, 1.1, 0.7), true],
	"utility": ["props/utility_box", 1.15, true, Vector3(0.55, 1.15, 0.45), true],
	"hydrant": ["props/hydrant", 1.0, true, Vector3(0.3, 1.0, 0.3), true],
	"cardboard": ["props/cardboard", 0.52, false, Vector3.ZERO, false],
	"cardboard_pile": ["props/cardboard_pile", 1.3, false, Vector3.ZERO, true],
	"tyre": ["props/tyre", 0.6, false, Vector3.ZERO, false],
	"small_crate": ["props/small_crate", 0.83, false, Vector3.ZERO, false],
	"rubble": ["props/rubble", 2.4, false, Vector3(1.9, 0.6, 1.9), true],
	"tires": ["props/tires", 2.6, false, Vector3(2.2, 0.7, 1.4), true],
	"sign": ["props/sign", 2.9, true, Vector3(0.12, 2.9, 0.12), true],
	"cone": ["props/cone", 0.75, true, Vector3.ZERO, false],
	"aircon": ["props/aircon", 0.8, false, Vector3.ZERO, false],
	"gutter": ["props/gutter_pipe", 1.0, true, Vector3.ZERO, false],
	"funnel": ["props/gutter_top", 0.34, false, Vector3.ZERO, false],
	"shutter_window": ["props/rollershutter_door", 2.45, true, Vector3.ZERO, true],
	"shop_sign": ["props/shop_sign", 0.85, false, Vector3.ZERO, false],
	"manhole": ["props/manhole", 0.7, false, Vector3.ZERO, false],
}
## Platzbedarf am Boden (Radius) für den Abstandstest.
const FOOTPRINT := {"rubble": 1.4, "tires": 1.5, "cardboard_pile": 0.9, "bin": 0.6, "utility": 0.5}
const DECAL_DIR := "res://assets/textures/decals/"

var _mats: Dictionary = {}


## Plant alle Teile. [param fronts] kommt vom Levelbauer (Erdgeschoss-Abschnitte),
## [param lamps] sind die Laternenplätze ([Position, Richtung]).
static func plan(level: Dictionary, layout: StreetLayout, fronts: Array, lamps: Array) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var taken := occupied_points(level, lamps)
	var cars: Array = level.get("cars", [])
	var walks: Array = level.get("sidewalks", [])
	var counts := {}
	for b in layout.buildings:
		var span := face_span(b)
		var start: Vector3 = span[0]
		var d: Vector3 = span[1]
		var l: float = span[2]
		var rng := RandomNumberGenerator.new()
		rng.seed = b.seed_value * 31 + 5
		# Boden an der Hauswand
		var t := 1.2 + rng.randf() * 1.5
		while t < l - 1.2:
			var kind := _pick(rng, counts)
			if kind != "none":
				var pos := start + d * t + b.front * (WALL_GAP + float(FOOTPRINT.get(kind, 0.35)) * 0.6)
				pos.y = 0.15
				if _free(pos, kind, taken, cars, walks, out):
					counts[kind] = int(counts.get(kind, 0)) + 1
					out.append({"kind": kind, "pos": pos, "yaw": _face_yaw(b.front) + rng.randf_range(-0.4, 0.4), "size": 0.0})
					if kind == "tyre" and rng.randf() < 0.5:
						out.append({"kind": "tyre", "pos": pos + Vector3(0, 0.165, 0), "yaw": rng.randf() * TAU, "size": 0.0})
			t += rng.randf_range(STEP_MIN, STEP_MAX)
		# Bordsteinkante: Hydrant oder Schild
		var curb_kind := ""
		var r := rng.randf()
		if r < 0.18:
			curb_kind = "hydrant"
		elif r < 0.3:
			curb_kind = "sign"
		if curb_kind != "" and int(counts.get(curb_kind, 0)) < int(CAPS[curb_kind]):
			var cpos := start + d * (l * rng.randf_range(0.3, 0.7)) + b.front * CURB_GAP
			cpos.y = 0.15
			if _free(cpos, curb_kind, taken, cars, walks, out):
				counts[curb_kind] = int(counts.get(curb_kind, 0)) + 1
				out.append({"kind": curb_kind, "pos": cpos, "yaw": _face_yaw(b.front.rotated(Vector3.UP, PI * 0.5)), "size": 0.0})
		# Fassade: Fallrohr am Hausanfang, Klimageräte in den Obergeschossen
		var top := b.hi.y - 0.5
		var pipe := start + d * 0.25 + b.front * 0.1
		out.append({"kind": "gutter", "pos": pipe, "yaw": 0.0, "size": top})
		out.append({"kind": "funnel", "pos": pipe + Vector3(0, top - 0.05, 0), "yaw": _face_yaw(b.front), "size": 0.0})
		for f in range(1, b.floors):
			if rng.randf() > AIRCON_CHANCE:
				continue
			var y := float(f) * StreetLayout.FLOOR_H + 1.2
			# zwischen zwei Fenstern (Feldgrenze alle 3 m), nie vor einem Fenster
			var gaps := int(floor((l - 0.5) / FacadeWindows.FIELD))
			if gaps < 1:
				continue
			var at := start + d * (FacadeWindows.FIELD * float(rng.randi_range(1, gaps))) + b.front * 0.19
			if _near_balcony(Vector3(at.x, y, at.z), layout):
				continue
			out.append({"kind": "aircon", "pos": Vector3(at.x, y, at.z), "yaw": _face_yaw(b.front), "size": 0.0})
	_plan_fronts(out, fronts, taken)
	_plan_street(out, level, cars)
	out.append_array(StreetFurniture.plan(level, taken, out))
	return out


## Belegte Punkte am Boden: Start, Gegner, Gegenstände, Fässer, Kisten, Container, Bäume, Laternen.
static func occupied_points(level: Dictionary, lamps: Array) -> Array[Vector2]:
	var pts: Array[Vector2] = []
	var sp: Array = level.get("spawn", [0, 0, 0])
	pts.append(Vector2(sp[0], sp[2]))
	for e in level.get("enemies", []):
		pts.append(Vector2(e["x"], e["z"]))
	for it in level.get("items", []):
		pts.append(Vector2(it[1], it[2]))
	for key in ["barrels", "crates", "dumpsters", "trees"]:
		for p in level.get(key, []):
			pts.append(Vector2(p[0], p[1]))
	for s in level.get("sandbags", []):
		for k in [-1.0, 0.0, 1.0]:
			pts.append(Vector2(s[0] + k * s[2] * 0.4, s[1]))
	for l in lamps:
		pts.append(Vector2(l[0].x, l[0].z))
	return pts


## Fassadenlinie eines Hauses: [Startpunkt, Richtung entlang der Fassade, Länge].
static func face_span(b: StreetLayout.Building) -> Array:
	if absf(b.front.z) > 0.5:
		var z := b.lo.z if b.front.z < 0.0 else b.hi.z
		return [Vector3(b.lo.x, 0, z), Vector3.RIGHT, b.hi.x - b.lo.x]
	var x := b.lo.x if b.front.x < 0.0 else b.hi.x
	return [Vector3(x, 0, b.lo.z), Vector3.BACK, b.hi.z - b.lo.z]


## Liegt der Punkt auf einem Gehweg (mit Rand)?
static func on_sidewalk(p: Vector3, walks: Array, margin: float = 0.2) -> bool:
	for w in walks:
		if p.x > float(w[0]) + margin and p.x < float(w[2]) - margin and p.z > float(w[1]) + margin and p.z < float(w[3]) - margin:
			return true
	return false


static func _free(pos: Vector3, kind: String, taken: Array[Vector2], cars: Array, walks: Array, placed: Array[Dictionary]) -> bool:
	if pos.z > EXIT_Z or not on_sidewalk(pos, walks):
		return false
	var p := Vector2(pos.x, pos.z)
	var r := float(FOOTPRINT.get(kind, 0.35))
	for q in taken:
		if p.distance_to(q) < CLEAR + r:
			return false
	for c in cars:
		if SpawnClearance.car_rect(c).grow(r + 0.3).has_point(p):
			return false
	for o in placed:
		var op: Vector3 = o["pos"]
		if absf(op.y - pos.y) < 1.0 and p.distance_to(Vector2(op.x, op.z)) < r + float(FOOTPRINT.get(o["kind"], 0.35)) + 0.4:
			return false
	return true


static func _pick(rng: RandomNumberGenerator, counts: Dictionary) -> String:
	var total := 0
	for k in WEIGHTS:
		total += int(WEIGHTS[k])
	var x := rng.randi_range(0, total - 1)
	for k in WEIGHTS:
		x -= int(WEIGHTS[k])
		if x < 0:
			if CAPS.has(k) and int(counts.get(k, 0)) >= int(CAPS[k]):
				return "none"
			return k
	return "none"


static func _near_balcony(p: Vector3, layout: StreetLayout) -> bool:
	for bal in layout.balconies:
		if absf(p.x - bal.x) < 2.2 and absf(p.z - bal.z) < 1.0 and absf(p.y - bal.y) < 2.5:
			return true
	return false


## Drehung um y, damit die Vorderseite (+z des Modells) nach [param n] zeigt.
static func _face_yaw(n: Vector3) -> float:
	return atan2(n.x, n.z)


static func _plan_fronts(out: Array[Dictionary], fronts: Array, _taken: Array[Vector2]) -> void:
	var k := 0
	for f in fronts:
		var a: Vector3 = f["a"]
		var c: Vector3 = f["c"]
		var n: Vector3 = f["n"]
		var seg := a.distance_to(c)
		var d := (c - a).normalized()
		k += 1
		if a.z > EXIT_Z and c.z > EXIT_Z:
			continue
		if f["kind"] == &"garage":
			# ein Rollladen je 3 m
			var parts := maxi(1, int(round(seg / 3.0)))
			var w := seg / parts
			for i in parts:
				var mid := a + d * (w * (i + 0.5)) + n * 0.15
				out.append({"kind": "shutter_window", "pos": mid, "yaw": _face_yaw(n), "size": 2.45, "width": minf(w - 0.4, 2.7), "pick": 1 if (k + i) % 3 == 0 else 0})
		else:
			if k % 3 == 0:
				var s := a + d * 0.45 + n * 0.45 + Vector3(0, 2.45, 0)
				out.append({"kind": "shop_sign", "pos": s, "yaw": _face_yaw(n) + PI * 0.5, "size": 0.0, "pick": k})
			if k % 2 == 0 and seg >= 3.0:
				var g := a + d * (seg * 0.5) + n * 0.08 + Vector3(0, 1.35, 0)
				out.append({"kind": "graffiti", "pos": g, "yaw": _face_yaw(n), "size": 1.4 + float(k % 4) * 0.25, "pick": k})
	# Graffiti-Zahl begrenzen (gleichmäßig ausdünnen)
	var gi: Array[int] = []
	for i in out.size():
		if out[i]["kind"] == "graffiti":
			gi.append(i)
	if gi.size() > GRAFFITI_COUNT:
		var keep := {}
		for j in GRAFFITI_COUNT:
			keep[gi[int(float(j) * gi.size() / GRAFFITI_COUNT)]] = true
		for i in range(gi.size() - 1, -1, -1):
			if not keep.has(gi[i]):
				out.remove_at(gi[i])


static func _plan_street(out: Array[Dictionary], level: Dictionary, cars: Array) -> void:
	# Leitkegel vor der Startsperre
	var sb: Dictionary = level.get("start_barrier", {"x": -17, "z0": -6, "z1": 6})
	var z := float(sb["z0"]) + 1.5
	var i := 0
	while z <= float(sb["z1"]) - 1.5:
		out.append({"kind": "cone", "pos": Vector3(float(sb["x"]) + 3.5 + (i % 2) * 0.4, 0, z), "yaw": float(i) * 0.7, "size": 0.0, "pick": i})
		z += 1.8
		i += 1
	# Kanaldeckel und Asphaltschäden auf der Fahrbahn
	var rng := RandomNumberGenerator.new()
	rng.seed = 4711
	var spots: Array[Vector3] = []
	for k in 40:
		var p := Vector3(rng.randf_range(-12.0, 66.0), 0, rng.randf_range(-4.5, 4.5)) if k % 3 != 2 else Vector3(rng.randf_range(76.0, 84.0), 0, rng.randf_range(16.0, 96.0))
		var clear := true
		for c in cars:
			if SpawnClearance.car_rect(c).grow(0.8).has_point(Vector2(p.x, p.z)):
				clear = false
		for q in spots:
			if q.distance_to(p) < 6.0:
				clear = false
		if clear:
			spots.append(p)
	for k in spots.size():
		if k < 4:
			out.append({"kind": "manhole", "pos": spots[k] + Vector3(0, -0.055, 0), "yaw": 0.0, "size": 0.0, "pick": k})
		elif k < 4 + ASPHALT_COUNT:
			out.append({"kind": "asphalt", "pos": spots[k] + Vector3(0, 0.006, 0), "yaw": rng.randf() * TAU, "size": rng.randf_range(2.5, 4.0), "pick": k})


## Setzt den Plan um: Teile mit Kollision unter [param solid] (gehen ins Navigationsnetz ein),
## reine Optik unter [param decor].
func build(items: Array[Dictionary], solid: Node3D, decor: Node3D) -> void:
	var pick := 0
	for it in items:
		pick += 1
		var kind: String = it["kind"]
		if not SPEC.has(kind) and StreetFurniture.handles(kind):
			continue
		if kind == "graffiti" or kind == "asphalt":
			_quad(decor, it)
			continue
		var spec: Array = SPEC[kind]
		var size: float = it["size"] if float(it["size"]) > 0.0 and kind != "gutter" else spec[1]
		var m: Node3D
		if it.has("width"):
			m = ModelSlots.instance_box(spec[0], float(it["width"]), size, int(it.get("pick", pick)))
		else:
			m = ModelSlots.instance_fitted(spec[0], size, int(it.get("pick", pick)), spec[2])
		if m == null:
			continue
		if not spec[4]:
			_no_shadow(m)
		var col: Vector3 = spec[3]
		var root: Node3D
		if col != Vector3.ZERO:
			var body := StaticBody3D.new()
			var cs := CollisionShape3D.new()
			var box := BoxShape3D.new()
			box.size = col
			cs.shape = box
			cs.position.y = col.y * 0.5
			body.add_child(cs)
			root = body
			solid.add_child(root)
		else:
			root = Node3D.new()
			decor.add_child(root)
		root.name = kind
		root.position = it["pos"]
		root.rotation.y = it["yaw"]
		if kind == "gutter":
			# ein 1-m-Rohrstück auf Haushöhe strecken
			m.scale.y *= float(it["size"])
		root.add_child(m)
	StreetFurniture.new().build(items, solid, decor)


func _quad(decor: Node3D, it: Dictionary) -> void:
	var graffiti: bool = it["kind"] == "graffiti"
	var tex_path := DECAL_DIR + ("graffiti_%02d.png" % (int(it["pick"]) % 16) if graffiti else "asphalt_damage_%d.png" % (int(it["pick"]) % 4))
	if not ResourceLoader.exists(tex_path):
		return
	var mi := MeshInstance3D.new()
	var q := QuadMesh.new()
	var s: float = it["size"]
	q.size = Vector2(s, s) if graffiti else Vector2(s, s * 0.25)
	mi.mesh = q
	mi.material_override = _decal_mat(tex_path, not graffiti)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.position = it["pos"]
	if graffiti:
		mi.rotation.y = it["yaw"]
	else:
		mi.rotation = Vector3(-PI * 0.5, it["yaw"], 0)
	mi.name = it["kind"]
	decor.add_child(mi)


func _decal_mat(path: String, with_normal: bool) -> StandardMaterial3D:
	if _mats.has(path):
		return _mats[path]
	var m := StandardMaterial3D.new()
	m.albedo_texture = load(path)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.roughness = 0.9
	m.render_priority = 1
	var nor := path.get_basename() + "_nor_gl.png"
	if with_normal and ResourceLoader.exists(nor):
		m.normal_enabled = true
		m.normal_texture = load(nor)
	_mats[path] = m
	return m


static func _no_shadow(n: Node) -> void:
	if n is GeometryInstance3D:
		(n as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for c in n.get_children():
		_no_shadow(c)
