class_name Fahrzeug
extends CharacterBody3D
## Fahrbares Vorfeldfahrzeug: einfache Lenkung über die Vorderachse, drehende Räder, Anhänger, Wasserwerfer.

const G := 9.81

var info := {}
var kind := ""
var speed := 0.0
var steer := 0.0
var gas := 0.0 ## -1..1
var wheel := 0.0 ## -1..1, positiv = links
var driven := false
var titel := ""
var laenge := 5.0
var hoehe := 2.8
var plaetze: Array[Dictionary] = []
var spieler: FahrSpieler
var door: FlugTeil
var trailers: Array[Node3D] = []
var spray: GPUParticles3D
var monitor: Node3D
var _wheels: Array[Dictionary] = []
var _spin := 0.0


func setup(n: String, node: Node3D, d: Dictionary) -> void:
	kind = n
	name = n
	info = d
	node.owner = null
	if node.get_parent():
		node.get_parent().remove_child(node)
	node.transform = Transform3D.IDENTITY
	add_child(node)
	collision_layer = 0
	collision_mask = 1 | 2
	var size := Vector3(info.mass[0], info.mass[2], info.mass[1])
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = size - Vector3(0, 0.45, 0)
	c.shape = s
	c.position.y = size.y / 2.0 + 0.225
	add_child(c)
	var foot := CollisionShape3D.new() # trägt den Wagen, ohne an Bodenwellen hängen zu bleiben
	var q := BoxShape3D.new()
	q.size = Vector3(size.x * 0.8, 0.45, size.z * 0.7)
	foot.shape = q
	foot.position.y = 0.225
	add_child(foot)
	for m: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		var k := String(m.name)
		if k.begins_with("rad_"):
			var i := int(k.get_slice("_", 2))
			_wheels.append({"node": m, "base": m.transform, "r": info.achsen[i][1], "front": i == 0})
		elif k.begins_with("werfer"):
			monitor = m
	door = FlugTeil.new()
	var dc := CollisionShape3D.new()
	var ds := BoxShape3D.new()
	ds.size = size
	dc.shape = ds
	dc.position.y = size.y / 2.0
	door.add_child(dc)
	var holder := Node3D.new()
	add_child(holder)
	holder.add_child(door)
	door.setup(holder, 0.0, Vector3.ZERO)
	door.hint = String(info.titel) + " fahren"
	add_collision_exception_with(door)
	add_to_group(FahrSpieler.GRUPPE)
	titel = info.titel
	laenge = info.mass[1]
	hoehe = info.mass[2]
	plaetze = [{"name": "Fahrer", "art": "fahrer", "pos": eye(), "dreh": 0.0, "ausstieg": Vector3(-size.x / 2.0 - 0.6, 0.1, eye().z)}]
	if monitor:
		_make_spray()


func eye() -> Vector3:
	return FlughafenBau.at(info.sitz)


# --- Schnittstelle zum Einsteigen (docs/steuern.md) ---
func eingestiegen(s: FahrSpieler, _i: int) -> void:
	spieler = s
	door.collision_layer = 0


func selbst_steuern(an: bool) -> String:
	if not an:
		return "Dieser Wagen fährt nur, wenn du ihn fährst"
	driven = true
	return ""


func eingabe(e: Dictionary, dt: float) -> void:
	gas = e.gas
	wheel = -float(e.lenken)
	if e.bremse > 0.0:
		speed = move_toward(speed, 0.0, dt * 9.0)
		gas = 0.0


func darf_aussteigen() -> String:
	return "Erst anhalten" if absf(speed) > 1.0 else ""


func ausgestiegen(_s: FahrSpieler, _i: int) -> void:
	spieler = null
	driven = false
	gas = 0.0
	speed = 0.0
	spray_on(false)
	door.collision_layer = 2


func hilfe() -> Array:
	return [["W / S", "Gas / rückwärts"], ["A / D", "lenken"], ["Leertaste", "Bremse"], ["F", "Sonderfunktion"]]


func werte() -> Array:
	return [["Tempo", "%d km/h" % roundi(absf(speed) * 3.6)]]


func taste(k: Key) -> bool:
	if k != KEY_F:
		return false
	match kind:
		"feuerwehr":
			spray_on(not spray.emitting)
		"tankwagen":
			for p: Flugzeug in get_tree().get_nodes_in_group("flugzeuge"):
				if p.global_position.distance_to(global_position) < 34.0:
					p.fuel = 1.0
					spieler.hud.say("%s ist vollgetankt" % p.d.titel, 4)
					FlugKlang.play(self, "spuelung", -4.0)
					return true
			spieler.hud.say("Zum Tanken näher an ein Flugzeug fahren", 4)
		_:
			spieler.hud.say("Dieses Fahrzeug hat keine Sonderfunktion", 3)
	return true


func hook(node: Node3D) -> void:
	trailers.append(node)
	node.top_level = true


func place(p: Vector3, yaw: float) -> void:
	global_transform = Transform3D(Basis(Vector3.UP, yaw), p)
	var back := global_position + global_basis.z * 1.55
	for t in trailers:
		t.global_transform = Transform3D(global_basis, back + global_basis.z * 2.3)
		back = t.global_position + global_basis.z * 1.55


func spray_on(on: bool) -> void:
	if spray:
		spray.emitting = on


func _make_spray() -> void:
	spray = GPUParticles3D.new()
	var m := ParticleProcessMaterial.new()
	m.direction = Vector3(0, 0.28, -1)
	m.spread = 1.6
	m.initial_velocity_min = 27.0
	m.initial_velocity_max = 30.0
	m.gravity = Vector3(0, -9.81, 0)
	m.scale_min = 0.5
	m.scale_max = 1.2
	var grow := CurveTexture.new()
	var cu := Curve.new()
	cu.add_point(Vector2(0, 0.10))
	cu.add_point(Vector2(1, 1.0))
	grow.curve = cu
	m.scale_curve = grow
	spray.process_material = m
	var quad := QuadMesh.new()
	quad.size = Vector2(1.5, 1.5)
	var mat := StandardMaterial3D.new()
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	mat.albedo_color = Color(0.86, 0.92, 0.96, 0.20)
	var g := GradientTexture2D.new()
	g.fill = GradientTexture2D.FILL_RADIAL
	g.fill_from = Vector2(0.5, 0.5)
	g.fill_to = Vector2(0.5, 0.0)
	g.gradient = Gradient.new()
	g.gradient.set_color(0, Color.WHITE)
	g.gradient.set_color(1, Color(1, 1, 1, 0))
	mat.albedo_texture = g
	quad.material = mat
	spray.draw_pass_1 = quad
	spray.amount = 900
	spray.lifetime = 3.0
	spray.visibility_aabb = AABB(Vector3(-20, -8, -90), Vector3(40, 40, 95))
	spray.emitting = false
	monitor.add_child(spray)
	spray.position = Vector3(0, 0.1, -1.35)


func _physics_process(dt: float) -> void:
	if not driven:
		gas = 0.0
		if absf(speed) < 0.01 and is_on_floor():
			return
	var top: float = info.vmax
	if gas == 0.0:
		speed = move_toward(speed, 0.0, dt * (2.0 if driven else 6.0))
	elif signf(gas) != signf(speed) and absf(speed) > 0.2:
		speed = move_toward(speed, 0.0, dt * 7.0)
	else:
		speed = move_toward(speed, gas * top * (1.0 if gas > 0 else 0.35), dt * lerpf(3.0, 0.9, absf(speed) / top))
	steer = move_toward(steer, wheel * deg_to_rad(lerpf(34.0, 9.0, clampf(absf(speed) / 16.0, 0, 1))), dt * 1.2)
	rotation.y += speed * tan(steer) / float(info.lenk) * dt
	var down := velocity.y - G * dt if not is_on_floor() else -0.5
	velocity = -global_basis.z * speed + Vector3.UP * down
	move_and_slide()
	for i in get_slide_collision_count():
		var hit := get_slide_collision(i)
		if absf(hit.get_normal().y) < 0.5:
			speed = move_toward(speed, 0.0, absf(speed) * absf(hit.get_normal().dot(global_basis.z)))
	_spin += speed * dt
	for w in _wheels:
		var b: Transform3D = w.base
		(w.node as Node3D).transform = Transform3D(Basis(Vector3.UP, steer if w.front else 0.0) * Basis(Vector3.RIGHT, -_spin / float(w.r)), b.origin)
	var hitch := global_position + global_basis.z * 1.55
	for t in trailers:
		var d := hitch - t.global_position
		var yaw := atan2(-d.x, -d.z)
		t.global_transform = Transform3D(Basis(Vector3.UP, yaw), hitch - Vector3(d.x, 0, d.z).normalized() * 2.3 + Vector3.UP * (global_position.y - hitch.y))
		hitch = t.global_position + t.global_basis.z * 1.55
		for m: Node3D in t.find_children("rad_*", "MeshInstance3D", true, false):
			m.rotate_object_local(Vector3.RIGHT, -speed * dt / 0.23)
