extends SceneTree
## Prüft ohne Bild, ob Passanten durch Dinge, Autos oder ineinander laufen:
## godot --headless -s tools/passantentest.gd -- [Minuten]
## Rechnet Passanten und Verkehr in 0,1-s-Schritten durch und meldet jede Berührung nach Ort gezählt.
const DT := 0.1

func _init() -> void: _go.call_deferred()

func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var schritte := int((float(a[0]) if a else 3.0) * 60.0 / DT)
	var s := (load("res://src/zentrum.tscn") as PackedScene).instantiate() as StadtZentrum
	root.add_child(s)
	for i in 3: await physics_frame
	var leute := s.platz.leute
	var verkehr := s.platz.verkehr
	leute.set_process(false)
	verkehr.set_physics_process(false)
	for n: Node in s.get_children():
		if n is StadtLeben: # die Fußgänger der Innenstadt einmal um den Ort im zweiten Argument verteilen, sonst um die Plaza
			n.set_process(false)
			var c := Camera3D.new()
			s.add_child(c)
			var ort := a[1].split_floats(",") if a.size() > 1 else PackedFloat64Array([0.0, -40.0])
			c.position = s.v(ort[0], ort[1], 1.7)
			n.verteile(c, 100)
	var leben: StadtLeben
	for n: Node in s.get_children():
		if n is StadtLeben: leben = n
	var raum := s.get_world_3d().direct_space_state
	var q := PhysicsShapeQueryParameters3D.new()
	var k := CapsuleShape3D.new()
	k.radius = 0.22
	k.height = 1.3
	q.shape = k
	var aus: Array[RID] = [s.player.get_rid()]
	for b: PhysicsBody3D in leute.find_children("*", "AnimatableBody3D", true, false):
		aus.append(b.get_rid())
	q.exclude = aus
	var funde := {}
	var steht := {}
	for t in schritte:
		leben._ampel += DT
		verkehr.ampelzeit = leben._ampel
		leute._process(DT)
		verkehr._physics_process(DT)
		if t % 5: continue
		if t % 50 == 0: await physics_frame # Autos in der Physik nachziehen
		for i in leute.leute.size():
			var w: Dictionary = leute.leute[i]
			if not (w.node as Node3D).visible: continue
			var o := (w.node as Node3D).global_position
			if w.ist < 0.06: steht[i] = steht.get(i, 0) + 1
			if t % 50 == 0:
				q.transform = Transform3D(Basis.IDENTITY, o + Vector3.UP * 1.05)
				for h in raum.intersect_shape(q, 3):
					var g: Node = h.collider
					_dazu(funde, "%s/%s" % [g.get_parent().name, g.name], o)
			for j in range(i + 1, leute.leute.size()):
				if not (leute.leute[j].node as Node3D).visible: continue
				var d := (leute.leute[j].node as Node3D).global_position.distance_to(o)
				if d < 0.38: _dazu(funde, "Person %d und %d" % [i, j], o)
	for f: String in funde: print("BERÜHRT %4d mal  %s  bei %s" % [funde[f][0], f, funde[f][1]])
	for i: int in steht:
		if steht[i] > schritte / 5 * 0.4: print("STEHT %d %% der Zeit: Person %d bei %s" % [steht[i] * 500 / schritte, i, (leute.leute[i].node as Node3D).global_position.round()])
	print("fertig: %d Personen, %.1f Minuten, %d Befunde" % [leute.leute.size(), schritte * DT / 60.0, funde.size()])
	quit()


func _dazu(d: Dictionary, name: String, o: Vector3) -> void:
	if not d.has(name): d[name] = [0, o.snapped(Vector3.ONE * 0.1)]
	d[name][0] += 1
