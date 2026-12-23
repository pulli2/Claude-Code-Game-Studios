class_name StadtTour
extends RefCounted
## Läuft mit der echten Spielfigur durch alle Räume und öffnet unterwegs die Türen.
## Schritte: ["go", x, y], ["use", x, y, z] (Blick auf Teil und bedienen), ["look", x, y, z], ["mark", Name, x, y, z erwartet].

const ROUTE := [
	["go", 6.15, -0.75], ["use", 6.3, 0.17, 1.2], ["go", 6.2, 1.6], ["go", 6.15, 4.3], ["mark", "Café", 6.15, 4.3, 0.0],
	["go", 9.4, 5.1], ["go", 9.75, 6.4], ["go", 10.3, 7.55], ["use", 10.4, 8.25, 1.2], ["go", 10.4, 9.0], ["go", 7.0, 9.7],
	["mark", "Lager", 7.0, 9.7, 0.0], ["go", 7.4, 10.3], ["use", 7.7, 11.95, 1.2], ["use", 7.1, 11.95, 1.2], ["go", 7.4, 13.1], ["mark", "Hof", 7.4, 13.1, -0.02],
	["go", 8.5, 13.4], ["use", 8.62, 12.0, 1.25], ["use", 8.62, 12.0, 1.25], ["go", 9.5, 14.4], ["use", 10.4, 16.0, 2.2], ["use", 10.4, 16.0, 2.2], ["go", 12.5, 14.0],
	["use", 12.5, 13.03, 0.9], ["use", 12.5, 12.5, 1.02], ["go", 12.9, 14.9], ["use", 13.9, 16.0, 0.95], ["go", 11.9, 15.0], ["go", 8.6, 17.0], ["go", 7.42, 17.3], ["use", 7.1, 18.6, 1.05], ["use", 7.75, 18.6, 1.05],
	["go", 7.42, 20.3], ["mark", "Garten", 7.42, 20.3, -0.02], ["go", 5.0, 19.8], ["go", 2.85, 19.8], ["use", 2.85, 21.0, 0.45], ["go", 5.2, 20.0], ["go", 5.2, 22.4], ["go", 2.05, 22.5],
	["use", 1.7, 23.7, 1.0], ["use", 2.4, 23.7, 1.0], ["go", 2.05, 24.5], ["mark", "Schuppen", 2.05, 24.5, 0.06], ["use", 1.65, 25.91, 0.69], ["go", 2.05, 22.7], ["go", 4.6, 23.2], ["go", 6.4, 23.0],
	["use", 7.42, 24.2, 0.3], ["go", 9.4, 22.6], ["go", 10.6, 24.5], ["go", 11.95, 24.5], ["use", 12.05, 25.7, 0.75], ["go", 10.4, 24.5], ["go", 9.4, 22.6], ["go", 7.42, 21.6], ["go", 7.42, 17.2],
	["go", 7.4, 13.1], ["go", 7.4, 10.3], ["go", 10.4, 9.3], ["go", 10.35, 7.6], ["go", 9.75, 6.4], ["go", 9.4, 5.1], ["go", 6.25, 4.3], ["go", 6.2, 1.2],
	["go", 6.2, -0.9], ["go", 5.5, -1.0], ["use", 4.42, -0.06, 1.25], ["use", 4.42, -0.06, 1.25], ["go", 6.4, -2.9], ["go", 12.0, -2.9], ["go", 13.05, -1.3], ["use", 12.7, 0.25, 1.2], ["use", 13.4, 0.25, 1.2], ["go", 13.0, 1.6],
	["mark", "Hausflur", 13.0, 1.6, 0.0], ["go", 13.1, 5.0], ["go", 13.62, 6.3], ["go", 13.62, 10.7], ["go", 12.2, 10.8], ["go", 12.2, 6.75],
	["mark", "Podest 1. OG", 12.2, 6.75, 4.2], ["use", 11.5, 6.8, 5.3], ["go", 10.3, 6.75], ["mark", "Flur", 10.3, 6.75, 4.2],
	["go", 9.5, 6.6], ["use", 9.4, 5.75, 5.3], ["go", 9.4, 5.0], ["go", 8.45, 4.3], ["mark", "Küche", 8.45, 4.3, 4.2],
	["use", 8.0, 2.75, 4.7], ["use", 7.75, 2.75, 6.1], ["go", 8.4, 4.1], ["use", 7.4, 4.1, 5.3], ["go", 6.4, 4.1], ["go", 5.2, 3.6],
	["mark", "Salon", 5.2, 3.6, 4.2], ["go", 4.1, 5.0], ["use", 3.7, 5.75, 5.3], ["use", 4.5, 5.75, 5.3], ["go", 4.1, 6.6], ["go", 1.95, 6.7],
	["use", 2.0, 7.55, 5.3], ["go", 1.95, 8.8], ["mark", "Bad", 1.95, 8.8, 4.2], ["go", 1.95, 6.7], ["go", 6.95, 6.7], ["use", 7.0, 7.55, 5.3],
	["go", 6.95, 9.0], ["mark", "Arbeitszimmer", 6.95, 9.0, 4.2], ["go", 6.95, 6.7], ["go", 9.45, 6.7], ["go", 9.45, 4.9], ["go", 10.75, 4.25],
	["use", 11.45, 4.1, 5.3], ["go", 11.2, 4.2], ["go", 12.6, 4.25], ["mark", "Schlafzimmer", 12.6, 4.25, 4.2],
	["use", 12.75, 5.27, 5.3], ["use", 13.45, 5.27, 5.3], ["go", 10.9, 4.25], ["go", 11.05, 1.3], ["use", 10.5, 0.55, 5.4], ["use", 11.0, 0.55, 5.4],
	["go", 10.75, -0.45], ["mark", "Balkon", 10.75, -0.45, 4.2],
	["go", 10.85, 1.1], ["go", 11.05, 2.0], ["go", 10.75, 4.25], ["go", 9.4, 4.9], ["go", 9.45, 6.7], ["go", 12.0, 6.75], ["go", 13.62, 6.5], ["go", 13.62, 10.2], ["go", 12.2, 10.3],
	["go", 12.2, 6.75], ["mark", "Podest 2. OG", 12.2, 6.75, 7.6], ["use", 11.5, 6.8, 8.7], ["go", 10.3, 6.75], ["go", 9.5, 6.6], ["use", 9.4, 5.75, 8.7], ["go", 9.4, 5.0],
	["go", 8.7, 4.3], ["use", 8.05, 5.07, 8.5], ["go", 10.3, 4.2], ["mark", "Wohnküche", 10.3, 4.2, 7.6], ["use", 11.45, 4.1, 8.7], ["go", 11.2, 4.1], ["go", 12.45, 4.3], ["mark", "Kinderzimmer", 12.45, 4.3, 7.6],
	["use", 12.75, 2.7, 8.18], ["go", 11.2, 4.1], ["go", 10.3, 4.2], ["go", 8.2, 4.4], ["go", 6.2, 4.3], ["mark", "Wohnzimmer", 6.2, 4.3, 7.6], ["go", 4.9, 5.1], ["use", 3.7, 5.75, 8.7], ["use", 4.5, 5.75, 8.7],
	["go", 4.1, 5.1], ["go", 4.1, 6.6], ["go", 1.95, 6.7], ["use", 2.0, 7.55, 8.7], ["go", 1.95, 8.8], ["mark", "Familienbad", 1.95, 8.8, 7.6], ["use", 0.95, 8.35, 8.03], ["go", 1.95, 6.7],
	["go", 6.95, 6.7], ["use", 7.0, 7.55, 8.7], ["go", 6.95, 9.0], ["mark", "Elternzimmer", 6.95, 9.0, 7.6], ["go", 6.95, 6.7], ["go", 10.3, 6.75], ["go", 12.0, 6.75],
	["go", 13.62, 6.5], ["go", 13.62, 10.2], ["go", 12.2, 10.3], ["go", 12.2, 6.75], ["mark", "Podest 3. OG", 12.2, 6.75, 11.0],
	["use", 11.5, 6.8, 12.1], ["go", 10.3, 6.75], ["go", 9.5, 6.6], ["use", 9.4, 5.75, 12.1], ["go", 9.4, 5.0], ["go", 10.6, 4.2], ["mark", "Loftküche", 10.6, 4.2, 11.0], ["use", 11.45, 4.1, 12.1],
	["go", 11.2, 4.1], ["go", 12.6, 4.25], ["mark", "Musikzimmer", 12.6, 4.25, 11.0], ["use", 13.75, 3.3, 11.78], ["go", 11.2, 4.1], ["go", 9.4, 4.9], ["go", 9.45, 6.6],
	["use", 9.7, 7.55, 12.1], ["go", 9.65, 6.8], ["go", 9.65, 8.5], ["mark", "Dunkelkammer", 9.65, 8.5, 11.0], ["go", 9.65, 6.7], ["go", 6.95, 6.7], ["use", 7.0, 7.55, 12.1], ["go", 6.95, 8.7],
	["mark", "Malerin Schlafzimmer", 6.95, 8.7, 11.0], ["go", 6.95, 6.7], ["go", 5.8, 6.6], ["go", 5.7, 4.6], ["mark", "Atelier", 5.7, 4.6, 11.0], ["go", 3.1, 4.5], ["go", 1.75, 3.6], ["use", 1.0, 3.3, 11.45],
	["go", 3.1, 4.5], ["go", 3.1, 5.9], ["go", 1.95, 6.7], ["use", 2.0, 7.55, 12.1], ["go", 1.95, 8.8], ["mark", "Atelierbad", 1.95, 8.8, 11.0], ["use", 0.8, 10.6, 12.1],
]

var p: StadtPlayer
var step := 0
var clock := 0.0
var failed: Array[String] = []
var used := 0
var turn := 4.0 ## Drehgeschwindigkeit (1/s)
var _phase := 0


func _init(player: StadtPlayer) -> void:
	p = player


static func at(a: Array, i := 1) -> Vector3:
	return Vector3(a[i], a[i + 2] if a.size() > i + 2 else 0.0, -a[i + 1])


func _aim(goal: Vector3, dt: float) -> float:
	var d := goal - p.eye.global_position
	var yaw := atan2(-d.x, -d.z)
	var pitch := atan2(d.y, Vector2(d.x, d.z).length())
	var k := 1.0 - exp(-turn * dt)
	p.rotation.y = lerp_angle(p.rotation.y, yaw, k)
	p.eye.rotation.x = lerpf(p.eye.rotation.x, pitch, k)
	return absf(angle_difference(p.rotation.y, yaw)) + absf(p.eye.rotation.x - pitch)


## Ein Physikschritt; gibt false zurück, wenn die Route fertig ist.
func tick(dt: float) -> bool:
	if step >= ROUTE.size():
		p.auto_dir = Vector3.ZERO
		return false
	var s: Array = ROUTE[step]
	clock += dt
	p.auto_dir = Vector3.ZERO
	match s[0]:
		"go":
			var d := at(s) - p.position
			d.y = 0
			var off := _aim(p.eye.global_position + d.normalized() * 3.0 + Vector3.DOWN * 0.25, dt)
			if d.length() < 0.12:
				_next()
			elif off < 1.0:
				p.auto_dir = d.normalized() * minf(1.0, d.length() * 2.5 + 0.25)
			if clock > 14.0:
				_fail("Weg %s blockiert bei (%.2f, %.2f, %.2f)" % [s, p.position.x, -p.position.z, p.position.y])
		"use":
			if _phase == 0 and _aim(at(s), dt) < 0.05:
				if p.use():
					used += 1
				else:
					var h := p._ray()
					_fail("nichts bedienbar bei %s, Blick trifft %s" % [s, "%s %s" % [(h.collider as Node).get_parent().name, h.position] if h else "nichts"])
					return true
				_phase = 1
				clock = 0.0
			elif _phase == 1 and clock > 0.95:
				_next()
			elif clock > 6.0:
				_fail("Blick auf %s nicht möglich" % [s])
		"mark":
			if absf(p.position.y - float(s[4])) > 0.12:
				failed.append("%s: Höhe %.2f statt %.2f" % [s[1], p.position.y, s[4]])
			print("erreicht: ", s[1], "  Höhe %.2f" % p.position.y)
			_next()
	return true


func _next() -> void:
	step += 1
	clock = 0.0
	_phase = 0


func _fail(t: String) -> void:
	failed.append(t)
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = (p.get_child(0) as CollisionShape3D).shape
	q.transform = Transform3D(Basis.IDENTITY, p.position + Vector3.UP * 0.95 + (at(ROUTE[step]) * Vector3(1, 0, 1) - p.position * Vector3(1, 0, 1)).normalized() * 0.06)
	q.exclude = [p.get_rid()]
	for r in p.get_world_3d().direct_space_state.intersect_shape(q):
		var o := r.collider as Node3D
		t += " | an %s/%s %s" % [o.get_parent().name, o.name, o.global_position]
	print("FEHLER ", t)
	if ROUTE[step][0] == "go":
		p.position = at(ROUTE[step]) + Vector3.UP * (p.position.y + 0.05)
	_next()
