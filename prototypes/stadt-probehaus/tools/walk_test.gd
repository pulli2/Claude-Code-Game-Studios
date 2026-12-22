extends SceneTree
## Spieltest ohne Bild: godot --headless --fixed-fps 60 -s tools/walk_test.gd
var tour: StadtTour
var s: Node
var ok := true
func _init() -> void: _go.call_deferred()
func _go() -> void:
	s = (load("res://src/main.tscn") as PackedScene).instantiate()
	root.add_child(s)
	for i in 60: await physics_frame
	for b: RigidBody3D in s.loose:
		if b.basis.y.y < 0.9 and b.mass > 1.5: print("umgekippt: ", b.position)
	tour = StadtTour.new(s.player)
	tour.turn = 12.0
	while tour.tick(1.0 / 60.0): await physics_frame
	print("bedient unterwegs: ", tour.used, ", Fehler: ", tour.failed.size())
	var n := 0
	for m: Movable in s.movables:
		var a := m.target.transform
		var was := m.amount
		m.set_amount(1.0 - was)
		if not a.is_equal_approx(m.target.transform): n += 1
		m.set_amount(was)
	print("bewegliche Teile: ", n, " von ", s.movables.size())
	var fell := 0
	for b: RigidBody3D in s.loose:
		if b.position.y < -0.5: fell += 1; print("gefallen: ", b.position, b.get_child(b.get_child_count() - 1).name)
	print("lose Gegenstände: ", s.loose.size(), ", durchgefallen: ", fell)
	quit(1 if tour.failed.size() + fell else 0)
