class_name Flugzeug
extends RigidBody3D
## Ein fliegbares Passagierflugzeug: Modell, Türen, Sitze, Ruder, Fahrwerk, Triebwerke und Flugphysik.
## Maße und Flugdaten stehen in assets/haus/flugzeuge.json (blender/flugzeuge.py). Ursprung am Boden unter dem Schwerpunkt.

signal boarded(who: Node)
signal crashed

const HULL := 8 ## Kollisionsebene des fliegenden Rumpfs
const REST := 0.14 ## Einfederung im Stand (m)
const PROBE := 1.6

static var _data := {}
static var _parts := {}

var d := {}
var model: FlugModell
var scene: Node3D
var parts := {} ## Name -> Node3D
var base := {} ## Ruhelage der bewegten Teile
var movables: Array[Movable] = []
var doors: Array[FlugTeil] = []
var seats: Array[Dictionary] = [] ## pos, art, teil
var walk: StaticBody3D ## begehbare Kollision, nur im Stand aktiv
var occupied := false
var autopilot: Autopilot

# Schnittstelle zum Einsteigen (docs/steuern.md)
var titel := ""
var laenge := 10.0
var hoehe := 4.0 ## doppelte Höhe der Rumpfmitte: darum dreht sich die Außenkamera
var plaetze: Array[Dictionary] = []
var spieler: FahrSpieler
var lotse := Callable() ## (Flugzeug) -> String: Flugverkehr übernimmt; leer = klappt, sonst Grund
var bahn := {} ## Bahn für den einfachen Autopiloten, wenn kein Flugverkehr läuft
var spur: Rollspur ## Weg am Boden, dem das Flugzeug folgt

# Bedienung (Eingaben -1..1 oder 0..1)
var stick := Vector2.ZERO ## x Querruder, y Höhenruder (positiv = Nase hoch)
var pedal := 0.0
var throttle := 0.0
var reverse := false
var flap_goal := 0.0
var gear_down := true
var brake := 0.0
var spoiler_goal := 0.0
var running: Array[bool] = []
var parked := true ## Feststellbremse
var pushing := 0.0 ## Rücksetzen durch den Schlepper (m/s)
var push_turn := 0.0

# Zustand
var ctl := {"quer": 0.0, "hoehe": 0.0, "seite": 0.0, "klappen": 0.0, "fahrwerk": 1.0, "stoer": 0.0, "schub": 0.0}
var spool: Array[float] = []
var on_ground := true
var wheels_down := 0
var height := 0.0 ## Höhe über Grund
var ground_offset := 0.0 ## Platzhöhe für die Anzeige
var load_factor := 1.0
var broken := false
var touchdown := 0.0 ## Sinkrate beim letzten Aufsetzen
var fuel := 1.0
var _legs: Array[Dictionary] = []
var _hold := Vector2.ZERO ## gehaltene Längs- und Querneigung
var _holding := Vector2i.ZERO
var _i := Vector2.ZERO
var _spin := 0.0
var _roll := 0.0
var _was_ground := true
var _lights := {}
var _time := 0.0
var _screens: FlugAnzeige
var kind := ""
var lights_on := false
var _bulbs: Array[MeshInstance3D] = []
var _beams: Array[SpotLight3D] = []
var _sound: AudioStreamPlayer3D


static func data(kind: String) -> Dictionary:
	if _data.is_empty():
		_data = JSON.parse_string(FileAccess.get_file_as_string("res://assets/haus/flugzeuge.json"))
	return _data[kind]


static func part(n: String) -> Mesh:
	if _parts.is_empty():
		var src := (load("res://assets/haus/flugteile.glb") as PackedScene).instantiate()
		FlugMaterial.dress(src)
		for m: MeshInstance3D in src.find_children("*", "MeshInstance3D", true, false):
			_parts[String(m.name)] = m.mesh
		src.free()
	return _parts[n]


static func at(a: Array) -> Vector3:
	return Vector3(a[0], a[2], -a[1])


func setup(type: String) -> void:
	kind = type
	d = data(kind)
	add_to_group("flugzeuge")
	add_to_group(FahrSpieler.GRUPPE)
	name = kind
	model = FlugModell.new(d)
	mass = model.m
	center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	center_of_mass = Vector3(0, float(d.zc) - 0.25 * float(d.R), 0)
	inertia = model.inertia
	gravity_scale = 0.0 # Schwerkraft rechnen wir selbst mit, dann stimmt der Lastfaktor
	can_sleep = false
	linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	angular_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	collision_layer = HULL
	collision_mask = 1
	contact_monitor = true
	max_contacts_reported = 4
	freeze_mode = RigidBody3D.FREEZE_MODE_STATIC
	freeze = true
	for i in int(d.schub.n):
		running.append(false)
		spool.append(0.0)
	scene = (load("res://assets/haus/flug_%s.glb" % kind) as PackedScene).instantiate() as Node3D
	add_child(scene)
	FlugMaterial.dress(scene)
	for n: Node3D in scene.find_children("*", "Node3D", true, false):
		parts[String(n.name)] = n
		base[String(n.name)] = n.transform
	_hull()
	_walkable()
	_moving()
	_seats()
	_cabin_lights()
	_gear_setup()
	_ranges()
	titel = d.titel
	laenge = d.L
	hoehe = float(d.zc) * 2.0
	for i in seats.size():
		var vorn: bool = seats[i].art == "sitz_pilot"
		plaetze.append({"name": "Cockpit" if vorn else "Fahrgast", "art": "fahrer" if vorn else "mitfahrer", "pos": eye_at(i), "dreh": seats[i].dreh, "neigung": -0.10})


func _ready() -> void:
	_outside_lights()
	_sound = FlugKlang.loop_at(self, "propeller" if model.prop else "duese", 2500.0, 14.0 if model.m < 9000 else 30.0)
	_screens = FlugAnzeige.new()
	add_child(_screens)
	_screens.setup(self)


## Positionslichter an den Flügelspitzen, Blitzlicht oben und unten, Landescheinwerfer.
func _outside_lights() -> void:
	var tail := Vector3(0, float(d.zc) + float(d.R) * 0.5, float(d.L) - float(d.sc))
	var spots := [[at(d.lichter.nav_l), "licht_rot", 0.07], [at(d.lichter.nav_r), "licht_gruen", 0.07], [Vector3(0, float(d.zc) + float(d.R) + 0.03, 0), "licht_rot", 0.10], [Vector3(0, float(d.boden_z) - 0.9 if model.m > 9000 else float(d.zc) - float(d.R), 0), "licht_rot", 0.08]]
	for q: Array in spots:
		var m := MeshInstance3D.new()
		var s := SphereMesh.new()
		s.radius = q[2]
		s.height = float(q[2]) * 2.0
		s.radial_segments = 16
		s.rings = 8
		m.mesh = s
		m.position = q[0]
		m.material_override = FlugMaterial.get_mat(q[1])
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.visible = false
		add_child(m)
		_bulbs.append(m)
	for sx: float in [-1.0, 1.0]:
		var l := SpotLight3D.new()
		l.position = Vector3(sx * float(d.R) * 1.1, float(d.fluegel_z), -float(d.L) * 0.16)
		l.rotation.x = deg_to_rad(-5)
		l.spot_range = 160.0
		l.spot_angle = 16.0
		l.light_energy = 40.0
		l.visible = false
		add_child(l)
		_beams.append(l)


func set_lights(on: bool) -> void:
	lights_on = on
	for m in _bulbs:
		m.visible = on
	for l in _beams:
		l.visible = on


## Augpunkt eines Sitzplatzes.
func eye_at(i: int) -> Vector3:
	var s: Dictionary = seats[i]
	if s.art == "sitz_pilot":
		return eye(0 if s.pos.x < 0.0 else 1)
	return s.pos + Basis(Vector3.UP, s.dreh) * Vector3(0, 1.16, -0.05)


# --- Aufbau -----------------------------------------------------------------------------------------
func _shape(s: Shape3D, p: Vector3, b := Basis.IDENTITY) -> void:
	var c := CollisionShape3D.new()
	c.shape = s
	c.transform = Transform3D(b, p)
	add_child(c)


## Grober Rumpf für die Berührung mit Boden und Gebäuden im Flug.
func _hull() -> void:
	var r := float(d.R) * 0.95
	var aft := float(d.L) * (0.66 if d.name != "klein" else 0.55)
	for q: Array in [[0.02 * float(d.L), aft, 0.0, r], [aft - r, 0.97 * float(d.L), atan(r * 1.25 / (0.33 * float(d.L))), r * 0.45]]: # gerade vorn, hinten hochgezogen
		var body := CapsuleShape3D.new()
		body.radius = q[3]
		body.height = float(q[1]) - float(q[0])
		_shape(body, Vector3(0, float(d.zc) + (0.0 if q[2] == 0.0 else r * 0.55), (float(q[0]) + float(q[1])) / 2.0 - float(d.sc)), Basis(Vector3.RIGHT, PI / 2.0 - float(q[2])))
	for sx: float in [-1.0, 1.0]:
		var w := BoxShape3D.new()
		var span: float = float(d.flug.b) / 2.0 - float(d.R)
		w.size = Vector3(span, 0.25, float(d.flug.c) * 0.55)
		var tip: Array = d.lichter["nav_r"]
		_shape(w, Vector3(sx * (float(d.R) + span / 2.0), lerpf(float(d.fluegel_z), tip[2], 0.55), -float(tip[1]) * 0.45))


## Begehbare Hülle: Boden, Wände, Einbauten als genaue Form.
func _walkable() -> void:
	walk = StaticBody3D.new()
	walk.name = "Begehbar"
	add_child(walk)
	for n: String in parts:
		var m := parts[n] as MeshInstance3D
		if m == null or m.mesh == null:
			continue
		var solid := false
		for k: String in ["rumpf", "kabine", "cockpitschale", "pult", "kueche_", "toilette_", "verkleidung", "gondeln", "tragwerk"]:
			solid = solid or n == k or (k.ends_with("_") and n.begins_with(k))
		if solid:
			var c := CollisionShape3D.new()
			c.shape = m.mesh.create_trimesh_shape()
			c.transform = m.transform
			walk.add_child(c)
	for g: Dictionary in d.fahrwerk:
		var c := CollisionShape3D.new()
		var s := BoxShape3D.new()
		s.size = Vector3(float(g.r) * 2.0, float(g.r) * 2.0, float(g.r) * 2.0 * int(g.reihen))
		c.shape = s
		c.position = Vector3(g.x, g.r, -float(g.y))
		walk.add_child(c)


func _movable(m: MeshInstance3D, deg: float, slide: Vector3, axis: Vector3, hint: String, grow := 0.0) -> FlugTeil:
	var b := FlugTeil.new()
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	var a := m.mesh.get_aabb()
	s.size = (a.size + Vector3.ONE * grow).max(Vector3.ONE * 0.03)
	c.shape = s
	c.position = a.get_center()
	b.add_child(c)
	m.add_child(b)
	b.name = "Beweglich"
	b.setup(m, deg, slide)
	b.axis = axis
	b.hint = hint
	movables.append(b)
	return b


func _moving() -> void:
	for n: String in parts.keys():
		var m := parts[n] as MeshInstance3D
		if m == null or m.mesh == null:
			continue
		if n.begins_with("tuer_"):
			var t: Dictionary = d.tueren[int(n.get_slice("_", 1))]
			var b: FlugTeil
			if t.get("art", "") == "treppe":
				b = _movable(m, float(t.grad), Vector3.ZERO, Vector3.FORWARD, "Tür mit Treppe")
				(b.get_child(0) as CollisionShape3D).shape = m.mesh.create_trimesh_shape()
				(b.get_child(0) as CollisionShape3D).position = Vector3.ZERO
			else:
				b = _movable(m, 0.0, Vector3.ZERO, Vector3.UP, "Kabinentür")
				b.out = Vector3(float(t.seite) * 0.42, 0.02, 0)
				b.along = Vector3(0, 0, -(float(t.y1) - float(t.y0)) - 0.12)
			b.locked = func() -> String: return "Türen bleiben während der Fahrt geschlossen" if linear_velocity.length() > 0.5 and not freeze else ""
			doors.append(b)
		elif n.begins_with("fach_"):
			_movable(m, 78.0 if n.begins_with("fach_p") else -78.0, Vector3.ZERO, Vector3.BACK, "Gepäckfach")
		elif n.begins_with("wctuer"):
			_movable(m, 82.0, Vector3.ZERO, Vector3.UP, "Toilettentür")
		elif n == "cockpittuer":
			_movable(m, -96.0, Vector3.ZERO, Vector3.UP, "Cockpittür")
		elif n.begins_with("blende_"):
			var b := _movable(m, 0.0, Vector3(0, -float(d.blende), 0), Vector3.UP, "Sonnenblende")
			var c := b.get_child(0) as CollisionShape3D # greifbar von der Fenstermitte aus, auch wenn die Blende oben steckt
			(c.shape as BoxShape3D).size = Vector3(0.36, 0.46, 0.05)
			c.position = Vector3(0, -float(d.blende) * 0.5, 0)
		elif n.begins_with("schalter_start_"):
			var i := int(n.get_slice("_", 2))
			var b := _movable(m, 70.0, Vector3.ZERO, Vector3.BACK, "Triebwerk %d" % (i + 1), 0.02)
			b.used.connect(func(on: bool) -> void: start_engine(i, on))


func set_doors(a: float) -> void:
	for b in doors:
		b.set_amount(a)


func _seats() -> void:
	var lists := {}
	for q: Array in d.sitze:
		if not lists.has(q[0]):
			lists[q[0]] = []
		lists[q[0]].append(Transform3D(Basis(Vector3.UP, PI if q.size() > 4 and q[4] else 0.0), at([q[1], q[2], q[3]])))
	for p: Array in d.pilotensitze:
		if not lists.has("sitz_pilot"):
			lists["sitz_pilot"] = []
		lists["sitz_pilot"].append(Transform3D(Basis.IDENTITY, at([p[0], float(p[1]) - 0.0, p[2]])))
	for p: Array in d.get("wagen", []):
		if not lists.has("servierwagen"):
			lists["servierwagen"] = []
		lists["servierwagen"].append(Transform3D(Basis.IDENTITY, at(p)))
	for k: String in lists:
		var mesh := part(k)
		var box := mesh.get_aabb()
		# in Blöcken von 5 m stapeln, damit Detailstufen und Ausblenden je Abschnitt greifen
		var bins := {}
		for t: Transform3D in lists[k]:
			var key := floori(t.origin.z / 5.0)
			if not bins.has(key):
				bins[key] = []
			bins[key].append(t)
		for key: int in bins:
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = mesh
			mm.instance_count = bins[key].size()
			for i in bins[key].size():
				mm.set_instance_transform(i, bins[key][i])
			var g := MultiMeshInstance3D.new()
			g.multimesh = mm
			g.lod_bias = 0.6
			g.visibility_range_end = 45.0
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			g.name = "Sitze_%s_%d" % [k, key]
			add_child(g)
		for t: Transform3D in lists[k]:
			var b := FlugTeil.new()
			for part_: Array in ([[Vector3(box.size.x - 0.07, 0.50, 0.46), Vector3(0, 0.27, 0.0)], [Vector3(box.size.x - 0.07, 0.72, 0.20), Vector3(0, 0.80, 0.30)]] if k != "servierwagen" else [[box.size, box.get_center()]]):
				var c := CollisionShape3D.new()
				var s := BoxShape3D.new()
				s.size = part_[0]
				c.shape = s
				c.position = part_[1]
				b.add_child(c)
			var holder := Node3D.new()
			holder.transform = t
			add_child(holder)
			holder.add_child(b)
			b.setup(holder, 0.0, Vector3.ZERO)
			b.hint = "Hinsetzen" if k != "sitz_pilot" else "Pilotensitz"
			if k == "servierwagen":
				b.hint = ""
				b.angle = 0.0
				continue
			b.set_meta("sitz", seats.size())
			seats.append({"pos": t.origin, "art": k, "teil": b, "bild": k, "dreh": t.basis.get_euler().y})


func _cabin_lights() -> void:
	for z: Dictionary in d.kabine.zonen + d.get("licht_zonen", []):
		var n := maxi(1, roundi((float(z.s1) - float(z.s0)) / 3.2))
		for i in n:
			_lamp(Vector3(0, float(d.boden_z) + minf(1.75, float(z.decke[0][2]) - 0.3 if z.has("decke") else 1.75), float(z.s0) + (i + 0.5) * (float(z.s1) - float(z.s0)) / n - float(d.sc)), 0.55, 4.2)
	for q: Array in d.kabine.get("nass", []):
		_lamp(Vector3(0, float(d.boden_z) + 1.8, (float(q[0]) + float(q[1])) / 2.0 - float(d.sc)), 0.8, 3.6)
	var e: Array = d.auge[0]
	_lamp(Vector3(0, float(e[2]) + 0.35, -float(e[1]) + 0.35), 0.12, 2.2)


func _lamp(p: Vector3, energy: float, reach: float) -> void:
	var l := OmniLight3D.new()
	l.position = p
	l.light_energy = energy
	l.light_color = Color(1.0, 0.94, 0.86)
	l.omni_range = reach
	l.omni_attenuation = 0.8
	l.light_specular = 0.2
	l.distance_fade_enabled = true
	l.distance_fade_begin = 26.0
	l.distance_fade_length = 8.0
	add_child(l)


func _gear_setup() -> void:
	var nose := 0.0
	var main := 0.0
	for g: Dictionary in d.fahrwerk:
		if g.bug: nose = g.y
		else: main = g.y
	for g: Dictionary in d.fahrwerk:
		var share := -main / (nose - main) if g.bug else nose / (nose - main) / 2.0
		var load_ := model.m * FlugModell.G * share
		var stiff := load_ / REST
		_legs.append({"at": Vector3(g.x, 0, -float(g.y)), "stiff": stiff, "damp": 0.9 * 2.0 * sqrt(stiff * model.m * share) * 0.55, "share": share, "nose": g.bug, "name": g.name, "last": REST, "r": g.r, "axis": Vector3.RIGHT if g.achse == "x" else (Vector3.BACK if g.achse == "z" else Vector3.FORWARD), "deg": g.grad, "comp": REST})


## Innenausbau aus der Ferne nicht zeichnen.
func _ranges() -> void:
	for n: String in parts:
		var m := parts[n] as MeshInstance3D
		if m == null:
			continue
		var r := 0.0
		if n.begins_with("blende_") or n.begins_with("schalter") or n.begins_with("hebel") or n.begins_with("steuer") or n.begins_with("schirm") or n.begins_with("saeule"):
			r = 22.0
		elif n.begins_with("fach") or n.begins_with("wctuer") or n.begins_with("toilette") or n.begins_with("kueche") or n in ["kabinendecke", "pult", "cockpittuer", "faecher"]:
			r = 45.0
		if n in ["kabine", "cockpitschale"]: # Boden und Wände halten Sonne aus dem Unterrumpf
			m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
		elif n == "rumpf":
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
		if r > 0.0:
			m.visibility_range_end = r
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		if n.begins_with("scheiben") or n.begins_with("stoer"):
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.lod_bias = 0.8


# --- Betrieb -----------------------------------------------------------------------------------------
func start_engine(i: int, on: bool) -> void:
	running[i] = on


func engines_on() -> bool:
	return running.count(true) > 0


func eye(i := 0) -> Vector3:
	return at(d.auge[i])


## Blickpunkte für Prüfbilder (Blender-Achsen).
func views() -> Dictionary:
	var e: Array = d.auge[0]
	var z: float = d.boden_z
	var out := {"cockpit": [[0.0, float(e[1]) - 0.62, float(e[2]) + 0.12], [0.0, float(e[1]) + 1.0, float(e[2]) - 0.32], 78], "pilot": [e, [float(e[0]) * 0.55, float(e[1]) + 1.0, float(e[2]) - 0.20], 74]}
	for k: String in d.get("blicke", {}):
		var q: Array = d.blicke[k]
		out[k] = [[q[0], float(d.sc) - float(q[1]), z + float(q[2])], [q[3], float(d.sc) - float(q[4]), z + float(q[5])], 76]
	return out


## Übergibt das Flugzeug der Physik (Pilot oder Autopilot am Steuer) oder stellt es fest.
func set_live(on: bool) -> void:
	occupied = on
	freeze = not on
	walk.process_mode = Node.PROCESS_MODE_DISABLED if on else Node.PROCESS_MODE_INHERIT
	walk.collision_layer = 0 if on else 1
	if on:
		_hold = Vector2(pitch(), bank())
	else:
		linear_velocity = Vector3.ZERO
		angular_velocity = Vector3.ZERO


# --- Einsteigen, mitfliegen, selbst fliegen ------------------------------------------------------------
func boden() -> float:
	return global_position.y - (height if occupied else 0.0)


func eingestiegen(s: FahrSpieler, _i: int) -> void:
	spieler = s


## an: der Spieler fliegt. aus: der Autopilot übernimmt, am Stand, auf der Bahn oder mitten im Flug.
func selbst_steuern(an: bool) -> String:
	if an:
		autopilot = null
		spur = null
		pushing = 0.0
		if not occupied:
			set_live(true)
			boarded.emit(spieler)
		_hold = Vector2(pitch(), bank())
		return ""
	if lotse.is_valid():
		return lotse.call(self)
	return _platzrunde()


## Ohne Flugverkehr: Platzrunde ab der Bahn, in der Luft Rückkehr zur Landung.
func _platzrunde() -> String:
	if bahn.is_empty():
		return "Hier ist keine Startbahn in der Nähe"
	var rel := global_position - (bahn.pos as Vector3)
	var along := rel.dot(bahn.dir)
	var cross := absf(rel.dot((bahn.dir as Vector3).cross(Vector3.UP)))
	if on_ground and not (cross < 15.0 and along > -20.0 and along < 900.0 and (-global_basis.z).dot(bahn.dir) > 0.97):
		return "Der Autopilot startet auf der Bahn. N bringt dich dorthin."
	if not occupied:
		set_live(true)
	for i in running.size():
		start_engine(i, true)
	autopilot = Autopilot.new(bahn.pos, bahn.dir, bahn.len, bahn.side)
	autopilot.aufsetz = bahn.get("ziel", 300.0)
	autopilot.gleit = bahn.get("gleit", 0.0524)
	if not on_ground:
		autopilot.join()
	return ""


func begruessung() -> String:
	if not on_ground:
		return "Du fliegst selbst.   T: der Autopilot übernimmt"
	return "Du sitzt am Steuer. I startet die Triebwerke, P schiebt zurück, N springt zur Startbahn." if airspeed() < 1.0 else "Du rollst selbst: A und D lenken, Umschalt gibt Schub, Leertaste bremst."


func eingabe(e: Dictionary, dt: float) -> void:
	stick = stick.move_toward(e.stick, dt * 3.2)
	pedal = move_toward(pedal, e.pedal, dt * 2.5)
	brake = move_toward(brake, e.bremse, dt * 2.5)
	if pushing == 0.0:
		throttle = clampf(throttle + float(e.schub) * dt * 0.38, 0.0, 1.0)
	push_turn = -(e.stick as Vector2).x * 0.045


func _meldung(t: String, s := 3.0) -> void:
	if spieler:
		spieler.hud.say(t, s)


func taste(k: Key) -> bool:
	match k:
		KEY_F:
			flap_goal = minf(1.0, snappedf(flap_goal + 0.25, 0.25))
		KEY_V:
			flap_goal = maxf(0.0, snappedf(flap_goal - 0.25, 0.25))
		KEY_G:
			if not d.get("einziehbar", true):
				_meldung("Dieses Flugzeug hat ein festes Fahrwerk")
			elif on_ground:
				_meldung("Am Boden bleibt das Fahrwerk ausgefahren")
			else:
				gear_down = not gear_down
		KEY_X:
			spoiler_goal = 0.0 if spoiler_goal > 0.5 else 1.0
			reverse = spoiler_goal > 0.5
		KEY_I:
			var on := not engines_on()
			for i in running.size():
				start_engine(i, on)
			_meldung("Triebwerke laufen an" if on else "Triebwerke aus")
		KEY_P:
			if on_ground and airspeed() < 3.0:
				pushing = 0.0 if pushing != 0.0 else -1.9
				parked = pushing == 0.0
				throttle = 0.0
				_meldung("Zurückschieben: A und D lenken, P beendet" if pushing != 0.0 else "Schlepper ab, Parkbremse an", 5)
		KEY_L:
			set_lights(not lights_on)
		_:
			return false
	if spieler:
		FlugKlang.play(spieler.eye, "klack", -8.0, 10.0)
	return true


func hilfe() -> Array:
	return [["W / S", "Nase runter / hoch"], ["A / D", "rollen, am Boden lenken"], ["Q / R", "Seitenruder links / rechts"], ["Umschalt / Strg", "mehr / weniger Schub"],
		["F / V", "Klappen aus / ein"], ["G", "Fahrwerk"], ["Leertaste", "Bremse"], ["X", "Störklappen, am Boden Schubumkehr"], ["P", "vom Gate zurückschieben"],
		["N", "zur Startbahn oder zum Stand"], ["I", "Triebwerke an / aus"], ["L", "Außenlichter"]]


func werte() -> Array:
	var rows: Array = [["Fahrt", "%d kt" % roundi(airspeed() * 1.944)], ["Höhe", "%d ft" % roundi(maxf(0.0, global_position.y - ground_offset) / 0.3048)]]
	if autopilot:
		rows.append(["Autopilot", autopilot.titel(), Color(0.45, 1.0, 0.55)])
	if spieler == null or not spieler.steuert():
		return rows
	rows += [["Steigen", "%+d ft/min" % (roundi(linear_velocity.y * 196.85 / 50.0) * 50)], ["Kurs", "%03d°" % roundi(heading())],
		["Schub", ("UMKEHR " if reverse and on_ground else "") + "%d %%" % roundi(throttle * 100)], ["Klappen", "%d %%" % roundi(ctl.klappen * 100)],
		["Fahrwerk", "fest" if not d.get("einziehbar", true) else ("aus" if ctl.fahrwerk > 0.95 else ("ein" if ctl.fahrwerk < 0.05 else "fährt"))]]
	if parked:
		rows.append(["Bremse", "Parkbremse"])
	return rows + _landehilfe(FlugAnzeige.runway)


## Hilfe für die Landung von Hand: Abstand, seitliche Ablage und Höhe gegen den Gleitweg von 3 Grad.
func _landehilfe(b: Dictionary) -> Array:
	if on_ground or b.is_empty():
		return []
	const GUT := Color(0.45, 1.0, 0.55)
	const AB := Color(1.0, 0.75, 0.3)
	var rel := global_position - (b.pos as Vector3)
	var weit := -rel.dot(b.dir)
	var out: Array = [["Landebahn", "%.1f km" % (Vector2(rel.x, rel.z).length() / 1000.0)]]
	if weit < 0.0 or weit > 14000.0:
		return out
	var quer := rel.dot((b.dir as Vector3).cross(Vector3.UP))
	if absf(quer) < weit * 0.6 + 200.0:
		out.append(["Mitte", "passt" if absf(quer) < maxf(12.0, weit * 0.012) else "%d m nach %s" % [roundi(absf(quer)), "links" if quer > 0.0 else "rechts"], GUT if absf(quer) < maxf(12.0, weit * 0.012) else AB])
		var hoch := rel.y - (weit + float(b.get("ziel", 300.0))) * float(b.get("gleit", 0.0524))
		out.append(["Höhe zur Bahn", "passt" if absf(hoch) < maxf(8.0, weit * 0.010) else "%d m zu %s" % [roundi(absf(hoch)), "hoch" if hoch > 0.0 else "tief"], GUT if absf(hoch) < maxf(8.0, weit * 0.010) else AB])
	return out


func warnung() -> String:
	return "STRÖMUNGSABRISS: Nase runter, Schub" if occupied and not on_ground and model.stall > 0.05 else ""


func darf_aussteigen() -> String:
	if airspeed() > 0.6 or occupied and not on_ground:
		return "Erst landen und anhalten, dann aufstehen"
	return "Bitte sitzen bleiben, bis wir am Stand sind" if autopilot and autopilot.unterwegs() else ""


func ausgestiegen(_s: FahrSpieler, _i: int) -> void:
	spieler = null
	if occupied:
		pushing = 0.0
		parked = true
		throttle = 0.0
		autopilot = null
		spur = null
		set_live(false)
		for i in running.size():
			start_engine(i, false)


## Wo man nach dem Aufstehen steht: im Gang, bei der kleinen Maschine vor der Tür.
func ausstieg(i: int) -> Transform3D:
	var s := seats[i]
	var out: Vector3
	if kind == "klein": # niedrige Kabine
		doors[0].set_amount(1.0)
		doors[0].hint = "Einsteigen"
		var t: Dictionary = d.tueren[0]
		out = to_global(Vector3(float(t.x) - 2.3, 0.05, -(float(t.y0) + float(t.y1)) / 2.0 + 0.2))
	else:
		out = to_global(_gang(s))
	return Transform3D(Basis(Vector3.UP, global_rotation.y + (PI if s.art == "sitz_pilot" else 0.0)), out + Vector3.UP * 0.03)


## Freie Stelle im Gang neben oder hinter dem Sitz.
func _gang(s: Dictionary) -> Vector3:
	var q: Vector3 = s.pos
	if s.art == "sitz_pilot":
		var w: Array = d.waende[0].tuer if d.waende[0].tuer != null else [0, 0, 0]
		return Vector3((float(w[0]) + float(w[1])) / 2.0, float(d.boden_z), float(d.waende[0].s) - float(d.sc) + 0.55)
	var best := 99.0
	var x := 0.0
	for g: Array in d.kabine.gang:
		var m := (float(g[0]) + float(g[1])) / 2.0
		if absf(m - q.x) < best:
			best = absf(m - q.x)
			x = m
	return Vector3(x, float(d.boden_z), q.z)


## Steht oder geht jemand gerade in der Kabine?
func an_bord(p: Vector3) -> bool:
	var q := to_local(p)
	return absf(q.x) < float(d.R) and q.y > float(d.boden_z) - 0.4 and q.y < float(d.boden_z) + 2.4 and q.z > -float(d.sc) and q.z < float(d.L) - float(d.sc)


func pitch() -> float:
	return asin(clampf(-global_basis.z.y, -1.0, 1.0))


## Querneigung, positiv = rechter Flügel tiefer.
func bank() -> float:
	return atan2(-global_basis.x.y, global_basis.y.y)


func heading() -> float:
	return fposmod(rad_to_deg(atan2(-global_basis.z.x, global_basis.z.z)), 360.0)


func airspeed() -> float:
	return linear_velocity.length()


func reset_to(t: Transform3D) -> void:
	global_transform = t
	linear_velocity = Vector3.ZERO
	angular_velocity = Vector3.ZERO
	throttle = 0.0
	flap_goal = 0.0
	ctl.klappen = 0.0
	gear_down = true
	ctl.fahrwerk = 1.0
	spoiler_goal = 0.0
	reverse = false
	broken = false
	parked = true
	pushing = 0.0
	spur = null
	on_ground = true
	_was_ground = true
	for i in running.size():
		running[i] = false
		spool[i] = 0.0
	for l in _legs:
		l.last = REST
	reset_physics_interpolation()


func _process(dt: float) -> void:
	_time += dt
	_animate(dt)
	if lights_on: # Zusammenstoß-Warnlicht blinkt
		for i in [2, 3]:
			_bulbs[i].visible = fposmod(_time + i * 0.5, 1.2) < 0.12
	var n := 0.0
	for i in spool.size():
		if running[i]:
			n = maxf(n, 0.25 + 0.75 * absf(spool[i]))
	if n > 0.0 and not _sound.playing:
		_sound.play()
	_sound.volume_db = lerpf(_sound.volume_db, linear_to_db(maxf(n * 0.8, 0.0001)), minf(1.0, dt * 1.5))
	_sound.pitch_scale = lerpf(_sound.pitch_scale, 0.55 + n * 0.65, minf(1.0, dt * 1.2))
	if n == 0.0 and _sound.volume_db < -60.0:
		_sound.stop()


func _physics_process(dt: float) -> void:
	var n := 0.0
	for i in running.size(): # Hochlauf und Trägheit der Triebwerke
		var goal := 0.0
		if running[i] and fuel > 0.0:
			goal = -throttle if reverse and on_ground else throttle
			goal = signf(goal) * maxf(0.0, absf(goal))
		var rate := (0.9 if model.prop else 0.30) * dt
		spool[i] = move_toward(spool[i], goal, rate)
		n += spool[i] if running[i] else 0.0
	ctl.schub = n / running.size()
	ctl.klappen = move_toward(ctl.klappen, flap_goal, dt / 9.0)
	ctl.fahrwerk = move_toward(ctl.fahrwerk, 1.0 if gear_down or not d.get("einziehbar", true) else 0.0, dt / 7.0)
	ctl.stoer = move_toward(ctl.stoer, spoiler_goal, dt / 0.8)
	if occupied and engines_on():
		fuel = maxf(0.0, fuel - absf(ctl.schub) * dt / 5400.0)


func _integrate_forces(s: PhysicsDirectBodyState3D) -> void:
	if freeze:
		return
	var dt := s.step
	var b := s.transform.basis
	var v := b.inverse() * s.linear_velocity
	var w := b.inverse() * s.angular_velocity
	height = _ground_clearance(s)
	if autopilot:
		autopilot.steer(self, dt)
	_control(v, w, dt)
	var alt := s.transform.origin.y - ground_offset
	var use := ctl
	if not engines_on():
		use = ctl.duplicate()
		use.schub = -0.045 / 0.955
	var out := model.loads(v, w, use, alt, height + float(d.fluegel_z))
	load_factor = model.lift / (model.m * FlugModell.G)
	s.apply_central_force(b * out[0] + Vector3.DOWN * model.m * FlugModell.G)
	s.apply_torque(b * out[1])
	_wheels(s, dt)
	if spur and on_ground: # Rollweg: Lage und Richtung folgen genau der Spur
		spur.weiter(dt)
		parked = false
		pushing = -maxf(spur.v, 0.01) if spur.rueck else 0.0
		var soll := spur.ort(spur.s)
		var kurs := spur.richtung(spur.s)
		var ab := soll - s.transform.origin
		ab.y = 0.0
		var vor := kurs * spur.v * (-1.0 if spur.rueck else 1.0) + (ab * 2.5).limit_length(1.5)
		s.linear_velocity = Vector3(vor.x, s.linear_velocity.y, vor.z)
		var nase := Vector3(-b.z.x, 0, -b.z.z).normalized()
		s.angular_velocity = Vector3(s.angular_velocity.x, clampf(spur.v * spur.kruemmung + nase.signed_angle_to(kurs, Vector3.UP) * 2.0, -0.3, 0.3), s.angular_velocity.z)
		pedal = clampf(-atan(spur.kruemmung * float(d.L) * 0.45) / deg_to_rad(62.0), -1.0, 1.0) * (-1.0 if spur.rueck else 1.0)
	elif pushing != 0.0 and on_ground: # Schlepper: führt das Bugrad, Geschwindigkeit fest
		var fwd := -b.z
		s.linear_velocity = Vector3(fwd.x * pushing, s.linear_velocity.y, fwd.z * pushing)
		s.angular_velocity = Vector3(s.angular_velocity.x, push_turn, s.angular_velocity.z)
	for i in s.get_contact_count():
		var hit := s.get_contact_local_velocity_at_position(i).dot(s.get_contact_local_normal(i))
		if hit < -5.0 or s.linear_velocity.length() > 28.0:
			if not broken:
				broken = true
				crashed.emit.call_deferred()


func _ground_clearance(s: PhysicsDirectBodyState3D) -> float:
	var from := s.transform.origin + Vector3.UP * 3.0
	var q := PhysicsRayQueryParameters3D.create(from, from + Vector3.DOWN * 4000.0, 1, [get_rid(), walk.get_rid()])
	var hit := s.get_space_state().intersect_ray(q)
	return from.y - hit.position.y - 3.0 if hit else 4000.0


## Steuerung: Knüppel gibt Drehraten vor, losgelassen hält das Flugzeug seine Lage. Die Ruderwirkung wächst mit dem Staudruck.
func _control(v: Vector3, w: Vector3, dt: float) -> void:
	var sp := maxf(v.length(), 1.0)
	var p := pitch()
	var r := bank()
	if on_ground and sp < model.stall_speed(ctl.klappen) * 0.75:
		_hold = Vector2(p, 0.0)
		_i = Vector2.ZERO
		ctl.hoehe = move_toward(ctl.hoehe, stick.y, dt * 3.0)
		ctl.quer = move_toward(ctl.quer, stick.x, dt * 3.0)
	else:
		var rates := Vector2(deg_to_rad(3.2 if model.m > 50000 else (4.5 if model.m > 9000 else 8.0)), deg_to_rad(12.0 if model.m > 100000 else (17.0 if model.m > 9000 else 38.0)))
		var rate_p: float
		if absf(stick.y) > 0.04:
			rate_p = stick.y * rates.x * (1.0 if stick.y > 0 else 0.85)
			_hold.x = p + rate_p * 0.25
		else:
			_hold.x = clampf(_hold.x, deg_to_rad(-25), deg_to_rad(30))
			rate_p = clampf((_hold.x - p) * 1.1, -rates.x, rates.x)
			if model.stall > 0.08 and not on_ground: # losgelassen gibt die Maschine beim Überziehen nach
				rate_p = -rates.x * 0.6
				_hold.x = p
		if on_ground and absf(stick.y) <= 0.04:
			rate_p = clampf(-p * 0.8, -0.03, 0.03)
			_hold.x = p
		# Kurvenflug: Nase nachführen, damit die Höhe bleibt
		var turn := clampf(FlugModell.G / maxf(sp, 25.0) * (1.0 / maxf(cos(r), 0.45) - cos(r)), 0.0, 0.2) if not on_ground else 0.0
		var rate_r: float
		if absf(stick.x) > 0.04:
			rate_r = stick.x * rates.y
			if absf(r) > deg_to_rad(62) and signf(stick.x) == signf(r):
				rate_r = 0.0
			_hold.y = r + rate_r * 0.1
		else:
			if autopilot == null and absf(_hold.y) < deg_to_rad(7): # nahe der Waagerechten ausrichten
				_hold.y = move_toward(_hold.y, 0.0, dt * 0.05)
			rate_r = clampf((_hold.y - r) * 1.2, -rates.y, rates.y)
		if on_ground:
			rate_r = clampf(-r * 1.5, -0.1, 0.1)
			_hold.y = 0.0
		var q := 0.5 * FlugModell.density(global_position.y - ground_offset) * sp * sp * model.S
		var need_p := model.inertia.x / (q * model.c * 1.05)
		var need_r := model.inertia.z / (q * model.b * 0.055)
		var ep := rate_p + turn - w.x
		_i.x = clampf(_i.x + ep * dt * 1.6 * need_p * 1.6, -0.9, 0.9)
		if on_ground and absf(stick.y) <= 0.04:
			_i.x = move_toward(_i.x, 0.0, dt)
		var damp_r := 0.50 * model.b * 0.5 / maxf(sp, 12.0) / 0.055 # Dämpfung vorwegnehmen
		ctl.hoehe = clampf(ep * 2.6 * need_p + _i.x + (0.9 * (model.alpha - (0.55 - model.cl0) / model.cla) + 22.0 * w.x * model.c * 0.5 / maxf(sp, 12.0)) / 1.05 * (1.0 - model.stall), -1.0, 1.0)
		ctl.quer = clampf((rate_r + w.z) * 2.4 * need_r + rate_r * damp_r, -1.0, 1.0)
	var coordinated := clampf(-model.beta * 1.2 - w.y * 0.35 * signf(1.0), -0.6, 0.6) if not on_ground else 0.0
	# Seitenruder: Pedal plus Gierdämpfer; im Kurvenflug gehört eine Gierrate dazu
	if not on_ground:
		var want := -FlugModell.G / maxf(sp, 25.0) * sin(r) * cos(p)
		coordinated = clampf(model.beta * 1.5 + (w.y - want) * 1.6, -0.7, 0.7)
	ctl.seite = move_toward(ctl.seite, clampf(pedal + coordinated, -1.0, 1.0), dt * 3.0)


func _wheels(s: PhysicsDirectBodyState3D, dt: float) -> void:
	wheels_down = 0
	if ctl.fahrwerk < 0.95:
		on_ground = false
		_was_ground = false
		return
	var t := s.transform
	var space := s.get_space_state()
	var com := t.origin + t.basis * center_of_mass
	var sp := s.linear_velocity.length()
	if parked and throttle > 0.08 and engines_on():
		parked = false
	for l in _legs:
		var p: Vector3 = t * (l.at as Vector3)
		var up := t.basis.y
		var q := PhysicsRayQueryParameters3D.create(p + up * PROBE, p - up * REST, 1, [get_rid(), walk.get_rid()])
		var hit := space.intersect_ray(q)
		if not hit:
			l.last = 0.0
			l.comp = 0.0
			continue
		wheels_down += 1
		var comp: float = REST - (p - hit.position).dot(up)
		var rate: float = clampf((comp - float(l.last)) / dt, -4.0, 4.0)
		l.last = comp
		l.comp = comp
		var n: float = maxf(0.0, float(l.stiff) * comp * (1.0 + maxf(0.0, comp - REST) * 3.0) + float(l.damp) * rate)
		var arm: Vector3 = hit.position - t.origin
		var vel := s.linear_velocity + s.angular_velocity.cross(hit.position - com)
		var fwd := -t.basis.z
		if l.nose:
			var lim := deg_to_rad(lerpf(62.0, 3.0, clampf(sp / 38.0, 0.0, 1.0)))
			fwd = fwd.rotated(up, -clampf(pedal + stick.x, -1.0, 1.0) * lim)
		fwd = (fwd - hit.normal * fwd.dot(hit.normal)).normalized()
		var side := fwd.cross(hit.normal)
		var ms := model.m * float(l.share)
		var f_side := clampf(-vel.dot(side) * ms / dt * 0.22, -0.75 * n, 0.75 * n)
		var grip := 0.012
		if not l.nose:
			grip += 0.40 * (1.0 if parked else brake)
		var f_long := clampf(-vel.dot(fwd) * ms / dt * 0.22, -grip * n, grip * n)
		s.apply_force(hit.normal * n + side * f_side + fwd * f_long, arm)
	if wheels_down > 1 and not _was_ground:
		touchdown = -s.linear_velocity.y
		if touchdown > 6.5 and not broken:
			broken = true
			crashed.emit.call_deferred()
	on_ground = wheels_down > 1
	_was_ground = on_ground


# --- Bewegte Teile ------------------------------------------------------------------------------------
func _turn(n: String, axis: Vector3, rad: float, shift := Vector3.ZERO) -> void:
	if parts.has(n):
		(parts[n] as Node3D).transform = (base[n] as Transform3D) * Transform3D(Basis(axis, rad), shift)


func _animate(dt: float) -> void:
	var c: Dictionary = d.ruder
	var fl: float = ctl.klappen
	for n: String in c:
		var l := n.ends_with("_l")
		match c[n]:
			"klappe":
				var depth: float = float(d.flug.c) * 0.05
				_turn(n, Vector3.RIGHT, deg_to_rad(34.0) * fl * fl * (1.15 - 0.15 * fl), Vector3(0, -depth * 0.35 * fl, depth * minf(1.0, fl * 1.6)))
			"querruder":
				_turn(n, Vector3.RIGHT, deg_to_rad(20.0) * (float(ctl.quer) if l else -float(ctl.quer)) + deg_to_rad(6.0) * fl)
			"stoer":
				var side := maxf(0.0, -float(ctl.quer) if l else float(ctl.quer)) * (0.35 if airspeed() > 20 else 0.0)
				_turn(n, Vector3.RIGHT, -deg_to_rad(50.0) * maxf(float(ctl.stoer), side))
			"hoehenruder":
				_turn(n, Vector3.RIGHT, -deg_to_rad(22.0) * float(ctl.hoehe))
			"seitenruder":
				_turn(n, Vector3.RIGHT, deg_to_rad(25.0) * float(ctl.seite))
	# Triebwerke
	for i in spool.size():
		var n := "dreh_%d" % i
		if parts.has(n):
			var turns := (0.18 + 0.82 * absf(spool[i])) if running[i] else 0.0
			var w: float = lerpf(float(get_meta("rpm%d" % i, 0.0)), turns, minf(1.0, dt * (0.6 if turns > 0 else 0.25)))
			set_meta("rpm%d" % i, w)
			(parts[n] as Node3D).rotate_object_local(Vector3.FORWARD, w * dt * (26.0 if model.prop else 34.0) * (1.0 if i % 2 else 1.0))
	# Fahrwerk: erst Klappen auf, dann Beine
	var g: float = ctl.fahrwerk
	var leg := 1.0 - smoothstep(0.18, 0.92, g)
	var sp := linear_velocity.dot(-global_basis.z)
	for l in _legs:
		var n := "bein_" + String(l.name)
		var sag := clampf(float(l.comp) - REST, -REST, 0.25) if g > 0.95 else -REST
		if not parts.has(n):
			continue
		var node := parts[n] as Node3D
		node.transform = Transform3D(Basis.IDENTITY, Vector3(0, sag, 0)) * (base[n] as Transform3D) * Transform3D(Basis(l.axis, deg_to_rad(float(l.deg)) * leg), Vector3.ZERO)
		if l.nose and g > 0.95:
			var lim := deg_to_rad(lerpf(62.0, 3.0, clampf(airspeed() / 38.0, 0.0, 1.0)))
			node.rotate_object_local(Vector3.UP, -clampf(pedal + stick.x, -1.0, 1.0) * lim if occupied else 0.0)
		for w: Node3D in node.get_children():
			if String(w.name).begins_with("rad_") and (on_ground or absf(_roll) > 0.1):
				w.rotate_object_local(Vector3.RIGHT, -(sp if on_ground else _roll) / float(l.r) * dt)
	_roll = sp if on_ground else move_toward(_roll, 0.0, dt * 12.0)
	var lid := smoothstep(0.0, 0.16, g)
	var main_lid := lid * (1.0 - smoothstep(0.93, 1.0, g))
	_turn("bugklappe_r", Vector3.FORWARD, -deg_to_rad(88.0) * lid)
	_turn("bugklappe_l", Vector3.FORWARD, deg_to_rad(88.0) * lid)
	_turn("schacht_r", Vector3.FORWARD, deg_to_rad(82.0) * main_lid)
	_turn("schacht_l", Vector3.FORWARD, -deg_to_rad(82.0) * main_lid)
	# Cockpit
	for n in ["steuer_l", "steuer_r"]:
		if parts.has(n):
			var yoke: bool = d.cockpit.art != "stick"
			var tilt := Basis(Vector3.RIGHT, deg_to_rad(16.0) * stick.y) * Basis(Vector3.FORWARD, deg_to_rad(16.0) * stick.x)
			var wheel_ := Basis(Vector3.FORWARD, deg_to_rad(65.0) * stick.x)
			(parts[n] as Node3D).transform = (base[n] as Transform3D) * Transform3D(wheel_ if yoke else tilt, Vector3(0, 0, 0.12 * stick.y) if yoke else Vector3.ZERO)
	for i in spool.size():
		_turn("hebel_schub_%d" % i, Vector3.RIGHT, deg_to_rad(28.0) - deg_to_rad(62.0) * throttle)
	_turn("hebel_klappen", Vector3.RIGHT, deg_to_rad(-26.0) + deg_to_rad(56.0) * flap_goal)
	_turn("hebel_fahrwerk", Vector3.RIGHT, deg_to_rad(-24.0) if gear_down else deg_to_rad(24.0))
