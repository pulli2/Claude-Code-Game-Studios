extends SceneTree
## Prüft die Innenstadt ohne Bild: stehen Dinge auf den Gehwegrunden, Parkwegen oder Fahrspuren, halten Autos bei Rot, fahren sie ineinander?
## godot --headless -s tools/vierteltest.gd -- [Minuten]
const DT := 0.1

var funde := {}


func _init() -> void:
	_go.call_deferred()


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var schritte := int((float(a[0]) if a else 3.0) * 60.0 / DT)
	var s := (load("res://src/zentrum.tscn") as PackedScene).instantiate() as StadtZentrum
	root.add_child(s)
	print("aufgebaut ", Time.get_ticks_msec(), " ms, ", OS.get_static_memory_usage() / 1000000, " MB")
	var leben: StadtLeben
	for n: Node in s.get_children():
		if n is StadtLeben:
			leben = n
	var leute := s.platz.leute
	var verkehr := s.platz.verkehr
	leben.set_process(false)
	leute.set_process(false)
	verkehr.set_physics_process(false)
	for i in 3:
		await physics_frame
	var aus: Array[RID] = [s.player.get_rid()]
	for b: PhysicsBody3D in leute.find_children("*", "AnimatableBody3D", true, false) + verkehr.find_children("*", "AnimatableBody3D", true, false):
		aus.append(b.get_rid())
	var mensch := CapsuleShape3D.new()
	mensch.radius = 0.24
	mensch.height = 1.4
	var gesehen := {}
	var meter := 0.0
	for r: Array in leben._runden:
		if gesehen.has(r[1]):
			continue
		gesehen[r[1]] = true
		var c: Curve3D = r[1] if r[1] is Curve3D else leben._kurve(r[1])
		meter += c.get_baked_length()
		var d := 0.0
		while d < c.get_baked_length():
			var p := c.sample_baked(d)
			for h in _trifft(s, mensch, Transform3D(Basis.IDENTITY, p + Vector3.UP * 1.0), aus):
				_dazu("GEHWEG %s %s" % ["Park/Markt" if r[1] is Curve3D else "Runde", _teil(h, p)], p, Vector2(p.x, -p.z) - (r[0] as Vector2))
			d += 0.4
	print("Gehwege: %d Runden, %.0f m" % [gesehen.size(), meter])
	var wagen := BoxShape3D.new()
	wagen.size = Vector3(1.9, 1.0, 4.4)
	for w: Dictionary in verkehr.wege:
		var d := 0.0
		while d < w.laenge[-1] - 1.0:
			var p: Vector3 = verkehr._punkt(w, d, 0)[0]
			var q: Vector3 = verkehr._punkt(w, minf(d + 0.5, w.laenge[-1] - 0.02), 0)[0]
			if p.distance_to(q) > 0.1:
				for h in _trifft(s, wagen, Transform3D(Basis.looking_at(q - p), p + Vector3.UP * 0.85), aus):
					_dazu("FAHRWEG %s %s" % [w.name, _teil(h, p)], p, Vector2.ZERO)
			d += 1.5
		print("Fahrweg %s: %.0f m, %d Ampeln" % [w.name, w.laenge[-1], w.ampeln.size()])
	# Verkehr mit Ampeln
	var vorher := {}
	var rot := 0
	var steht := {}
	for t in schritte:
		leben._ampel += DT
		verkehr.ampelzeit = leben._ampel
		verkehr._physics_process(DT)
		leute._process(DT)
		if t % 50 == 0:
			await physics_frame
		for i in verkehr.wagen.size():
			var w: Dictionary = verkehr.wagen[i]
			if w.node.position == Vector3.ZERO or not w.node.visible: # wartet auf die Einfahrt
				continue
			if w.v < 0.1:
				steht[i] = steht.get(i, 0) + 1
			var vorn: float = w.s + w.node.laenge * 0.5
			if vorher.has(i) and vorn > vorher[i] and vorn - vorher[i] < 3.0:
				for q: Array in w.weg.ampeln:
					if vorher[i] < q[0] + 0.5 and vorn >= q[0] + 0.5 and not StadtViertel.gruen(leben._ampel - 3.0, q[2], q[1]) and not StadtViertel.gruen(leben._ampel, q[2], q[1]):
						rot += 1
						print("rot: %s v %.1f Phase %.1f quer %s ab %.1f -> %.1f Linie %.1f" % [w.weg.name, w.v, fposmod(leben._ampel + q[2] + (22.0 if q[1] else 0.0), 44.0), q[1], vorher[i], vorn, q[0]])
						_dazu("ROT überfahren " + w.weg.name, w.node.position, Vector2.ZERO)
			vorher[i] = vorn
			if t % 5 == 0:
				for j in range(i + 1, verkehr.wagen.size()):
					var u: Dictionary = verkehr.wagen[j]
					var ab: Vector3 = w.node.position - u.node.position
					if ab.length_squared() < 9.0 and u.node.visible and _schneidet(w.node, u.node):
						_dazu("AUTOS %s/%s" % [w.weg.name, u.weg.name], w.node.position, Vector2.ZERO)
	for f: String in funde:
		print("%4d mal  %s  zuerst bei (%.1f, %.1f), im Feld %s" % [funde[f][0], f, funde[f][1].x, -funde[f][1].z, funde[f][2]])
	for i: int in steht:
		if steht[i] > schritte * 0.65:
			print("STEHT %d %%: %s bei %s" % [steht[i] * 100 / schritte, verkehr.wagen[i].weg.name, verkehr.wagen[i].node.position.round()])
	print("fertig: %d Autos, %d mal Rot überfahren, %d Befunde" % [verkehr.wagen.size(), rot, funde.size()])
	quit()


func _trifft(s: Node3D, form: Shape3D, lage: Transform3D, aus: Array[RID]) -> Array:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = form
	q.transform = lage
	q.exclude = aus
	return s.get_world_3d().direct_space_state.intersect_shape(q, 4)


func _teil(h: Dictionary, _p: Vector3) -> String:
	var b := h.collider as CollisionObject3D
	var f := b.shape_owner_get_shape(b.shape_find_owner(h.shape), 0)
	return "%s %s" % [b.get_parent().name, (f as BoxShape3D).size.snapped(Vector3.ONE * 0.01) if f is BoxShape3D else f.get_class()]


## Schneiden sich zwei Wagen von oben gesehen (Trennachsen)?
func _schneidet(a: StadtStrassenAuto, b: StadtStrassenAuto) -> bool:
	for n: Vector3 in [a.basis.x, a.basis.z, b.basis.x, b.basis.z]:
		var d := absf((a.position - b.position).dot(n))
		var r := 0.0
		for w in [a, b]:
			r += absf(w.basis.x.dot(n)) * w.breite * 0.46 + absf(w.basis.z.dot(n)) * w.laenge * 0.48
		if d > r:
			return false
	return true


func _dazu(name: String, p: Vector3, feld: Vector2) -> void:
	if not funde.has(name):
		funde[name] = [0, p, feld.snapped(Vector2.ONE * 0.1)]
	funde[name][0] += 1
