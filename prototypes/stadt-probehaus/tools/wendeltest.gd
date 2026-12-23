extends SceneTree
## Prüft die Wendeltreppe des Kinos mit der echten Spielfigur: Foyer -> 1. OG -> 2. OG und zurück, dazu freie Kopfhöhe.
## godot --headless --audio-driver Dummy -s tools/wendeltest.gd     Ziel: "Wendeltreppe in Ordnung"

class Buehne extends StadtOrt:
	func _ready() -> void: base()
	func _process(_dt: float) -> void: pass

const C := Vector2(1.52, 1.66) # st.WENDEL
var p: StadtPlayer
var bad := 0

func _init() -> void: _go.call_deferred()

func _go() -> void:
	OS.set_environment("ROH", "1")
	var s := Buehne.new()
	root.add_child(s)
	var src := (load("res://assets/haus/strasse.glb") as PackedScene).instantiate() as Node3D
	var node := src.find_child("kino", true, false) as Node3D
	node.get_parent().remove_child(node)
	for c in [node] + node.find_children("*", "", true, true): c.owner = null
	s.add_child(node)
	node.transform = Transform3D.IDENTITY
	s._dress(node, true)
	src.free()
	var st := StadtStockwerke.new(s, s.row, {"kino": {"frame": Transform3D.IDENTITY, "w": 11.4}}, ["kino"])
	st.build_all()
	p = StadtPlayer.new()
	root.add_child(p)
	p.position = Vector3(3.4, 0.05, -0.95)
	for i in 30: await physics_frame
	print("Start ", p.position)
	await _to(2.15, 0.95, 0.0)
	_say("Antritt", 0.0)
	for r: float in [0.57, 0.50, 0.64]: # Mitte, innen, außen am Geländer
		await _spiral(0, 800, r)
		await _spiral(800, 815, 0.75)
		await _to(1.45, 3.2, 5.4)
		_say("1. OG erreicht, Radius %.2f" % r, 5.4)
		await _to(1.35, 2.55, 5.4)
		await _spiral(825, 1405, r)
		await _to(3.0, 1.25, 9.0)
		_say("2. OG erreicht, Radius %.2f" % r, 9.0)
		await _spiral(1410, 840, r)
		await _to(1.45, 3.2, 5.4)
		_say("zurück im 1. OG, Radius %.2f" % r, 5.4)
		await _to(1.55, 2.55, 5.4)
		await _spiral(800, 5, r)
		await _to(2.15, 0.95, 0.0)
		await _to(3.2, 1.0, 0.0)
		_say("zurück im Foyer, Radius %.2f" % r, 0.0)
		await _to(2.15, 0.95, 0.0)
	_head()
	await _fence()
	print("Wendeltreppe in Ordnung" if bad == 0 else "Fehler: %d" % bad)
	quit(0)

func _say(t: String, z: float) -> void:
	var ok := absf(p.position.y - z) < 0.12
	if not ok: bad += 1
	print("%s %s: x %.2f y %.2f z %.2f" % ["ok   " if ok else "FEHLT", t, p.position.x, -p.position.z, p.position.y])

## Geht zum Punkt x, y (Hauskoordinaten).
func _to(x: float, y: float, _z: float) -> bool:
	for i in 400:
		var d := Vector3(x - p.position.x, 0, -y - p.position.z)
		if d.length() < 0.07: break
		p.auto_dir = d.normalized() * minf(1.0, d.length() * 6.0)
		await physics_frame
	p.auto_dir = Vector3.ZERO
	await physics_frame
	return true

func _spiral(a: float, b: float, r: float) -> void:
	var s := signf(b - a)
	var w := a
	while (b - w) * s > 0.0:
		w += s * 6.0
		var q := deg_to_rad(w)
		var goal := Vector3(C.x + r * cos(q), 0, -(C.y + r * sin(q)))
		for i in 60:
			var d := goal - p.position
			d.y = 0.0
			if d.length() < 0.10: break
			p.auto_dir = d.normalized()
			await physics_frame
			if i == 59:
				bad += 1
				print("  hängt bei %d Grad, x %.2f y %.2f z %.2f" % [w, p.position.x, -p.position.z, p.position.y])
				return
	p.auto_dir = Vector3.ZERO

## Lichte Höhe über der Lauffläche in der Laufmitte.
func _head() -> void:
	var space := root.get_world_3d().direct_space_state
	var least := 99.0
	var at := 0
	for i in range(0, 1440, 5):
		var z := 5.4 * i / 800.0 if i < 800 else (5.4 if i < 840 else minf(9.0, 5.4 + 3.6 * (i - 840) / 560.0))
		var q := deg_to_rad(i)
		var a := Vector3(C.x + 0.55 * cos(q), z + 0.1, -(C.y + 0.55 * sin(q)))
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(a, a + Vector3.UP * 5, 1))
		if hit and hit.position.y - z < least:
			least = hit.position.y - z
			at = i
	print("kleinste Kopfhöhe %.2f m bei %d Grad" % [least, at])
	if least < 1.95: bad += 1

## Versucht, auf beiden Etagen durch das Geländer in das Auge zu laufen.
func _fence() -> void:
	for z: float in [5.4, 9.0]:
		for a in range(0, 360, 20):
			var q := deg_to_rad(a)
			var from := Vector3(C.x + 1.45 * cos(q), z + 0.06, -(C.y + 1.45 * sin(q)))
			if from.x < 0.7 or from.z > -0.8: continue
			if (z < 6.0 and a >= 60 and a <= 140) or (z > 6.0 and (a >= 300 or a <= 10)): continue # Austritte
			p.position = from
			p.velocity = Vector3.ZERO
			p.auto_dir = Vector3(-cos(q), 0, sin(q))
			for i in 50: await physics_frame
			if Vector2(p.position.x - C.x, -p.position.z - C.y).length() < 1.2 or p.position.y < z - 0.1:
				bad += 1
				print("  Lücke im Geländer: z %.1f, %d Grad" % [z, a])
	p.auto_dir = Vector3.ZERO
