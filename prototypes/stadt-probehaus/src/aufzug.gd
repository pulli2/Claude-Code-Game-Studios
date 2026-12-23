class_name StadtAufzug
extends Node
## Aufzug zwischen Halle und Obergeschoss: Ruftaste außen, Bedientafel innen. Die Kabinen unten und oben sind gleich gebaut;
## während der Fahrt bleiben die Türen zu, dann wechselt der Fahrgast samt Blickrichtung in die obere Kabine.

const RIDE := 4.0

var s: StadtOrt
var stops: Array[Dictionary] = [] ## je Halt: frame (Schwelle), doors [links, rechts], sign
var busy := false


func _init(place: StadtOrt, node: Node3D, down: Dictionary, up: Dictionary) -> void:
	s = place
	for d: Dictionary in [down, up]:
		var f: Transform3D = s.house_frame * Transform3D(Basis(Vector3.UP, d.rot), s.v(d.x, d.y, d.z))
		var doors: Array[Movable] = []
		for k: String in ["l", "r"]:
			var m := node.find_child("lifttuer_%s_%s" % [d.name, k], true, false) as MeshInstance3D
			for c in m.get_children(): # feste Kollision durch eine bewegliche ersetzen
				c.free()
			var door := Movable.new()
			var cs := CollisionShape3D.new()
			var b := BoxShape3D.new()
			b.size = m.mesh.get_aabb().size
			cs.shape = b
			cs.position = m.mesh.get_aabb().get_center()
			door.add_child(cs)
			m.add_child(door)
			door.setup(m, 0.0, Vector3(-0.54 if k == "l" else 0.54, 0, 0))
			door.collision_layer = 1 # nicht von Hand zu öffnen
			doors.append(door)
		var sign_ := Label3D.new()
		sign_.text = "E" if d == down else str(roundi(d.z / 3.7))
		sign_.font_size = 72
		sign_.pixel_size = 0.0016
		sign_.modulate = Color(1.0, 0.45, 0.2)
		sign_.outline_size = 0
		sign_.transform = f * Transform3D(Basis.IDENTITY, Vector3(0, 2.45, 0.056))
		s.add_child(sign_)
		var i := stops.size()
		stops.append({"frame": f, "doors": doors, "sign": sign_, "name": sign_.text})
		_button(f * Vector3(0.92, 1.12, 0.03), _call.bind(i))
		_button(f * Vector3(0.90, 1.27, -0.43), _ride.bind(i))
		var l := OmniLight3D.new() # Kabinenlicht
		l.position = f * Vector3(0, 2.2, -0.95)
		l.light_color = Color(1.0, 0.92, 0.8)
		l.omni_range = 3.2
		l.light_energy = 0.9
		l.distance_fade_enabled = true
		l.distance_fade_begin = 20.0
		s.add_child(l)


func _button(at: Vector3, action: Callable) -> void:
	var m := Movable.new()
	var c := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = Vector3(0.16, 0.7, 0.16)
	c.shape = b
	m.add_child(c)
	var t := Node3D.new()
	t.position = at
	s.add_child(t)
	t.add_child(m)
	m.setup(t, 0.0, Vector3.ZERO)
	m.used.connect(func(_on: bool) -> void: action.call())


func _doors(i: int, open: bool) -> void:
	for d: Movable in stops[i].doors:
		if (d.amount > 0.5) != open:
			d.toggle(1.1)


## Ruftaste: Türen öffnen und nach einer Weile wieder schließen.
func _call(i: int) -> void:
	if not busy:
		_doors(i, true)


func inside(i: int, p: Vector3) -> bool:
	var q: Vector3 = stops[i].frame.affine_inverse() * p
	return absf(q.x) < 0.95 and q.z < -0.12 and q.z > -1.85 and absf(q.y) < 1.0


func _ride(i: int) -> void:
	if busy or not inside(i, s.player.global_position):
		return
	busy = true
	var j := 1 - i
	_doors(i, false)
	await s.get_tree().create_timer(1.5).timeout
	for k in 8: # Stockwerksanzeige läuft
		var from: float = stops[i].frame.origin.y
		var to: float = stops[j].frame.origin.y
		stops[i].sign.text = "E" if lerpf(from, to, k / 7.0) < 3.0 else str(roundi(lerpf(from, to, k / 7.0) / 3.7))
		await s.get_tree().create_timer(RIDE / 8.0).timeout
	stops[i].sign.text = stops[i].name
	if inside(i, s.player.global_position):
		s.player.global_transform = stops[j].frame * (stops[i].frame.affine_inverse() * s.player.global_transform)
		s.player.velocity = Vector3.ZERO
	_doors(j, true)
	busy = false
