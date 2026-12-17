class_name ModelSlots
extends RefCounted
## "Modell-Fächer": Legt man ein echtes 3D-Modell (GLB, glTF oder FBX) in
## res://assets/models/<fach>/ (z. B. cars/sedan), ersetzt es automatisch den Platzhalter.
## Das Modell wird auf die Größe des Platzhalters skaliert, auf den Boden gestellt und
## mittig ausgerichtet; die Kollision bleibt die des Platzhalters (Navigation und Deckung bleiben gleich).
## Liegen mehrere Dateien im Fach, wird pro Objekt abwechselnd eine gewählt.

const ROOT := "res://assets/models"
const EXTENSIONS := ["glb", "gltf", "fbx", "blend"]

static var _files: Dictionary = {}


## Dateien in einem Fach (zwischengespeichert).
static func files(slot: String) -> PackedStringArray:
	if _files.has(slot):
		return _files[slot]
	var out := PackedStringArray()
	var dir := DirAccess.open(ROOT.path_join(slot))
	if dir:
		for f in dir.get_files():
			if f.get_extension().to_lower() in EXTENSIONS:
				out.append(ROOT.path_join(slot).path_join(f))
	out.sort()
	_files[slot] = out
	return out


## Erzeugt das Modell für [param slot], skaliert so, dass seine längste waagerechte Seite
## [param length] Meter misst (bei [param by_height] stattdessen die Höhe). Längsachse wird auf x gelegt.
## Gibt null zurück, wenn das Fach leer ist.
static func instance_fitted(slot: String, length: float, pick: int = 0, by_height: bool = false) -> Node3D:
	var list := files(slot)
	if list.is_empty():
		return null
	var ps := load(list[pick % list.size()]) as PackedScene
	if ps == null:
		return null
	var model := ps.instantiate() as Node3D
	if model == null:
		return null
	_lod(model)
	var holder := Node3D.new()
	holder.name = "Modell"
	holder.add_child(model)
	var box := _bounds(model, Transform3D.IDENTITY)
	if box.size == Vector3.ZERO:
		return holder
	# Längsachse nach x drehen
	if box.size.z > box.size.x:
		model.rotation.y = PI * 0.5
		box = _bounds(model, model.transform)
	var s := length / maxf(box.size.y if by_height else maxf(box.size.x, box.size.z), 0.001)
	holder.scale = Vector3.ONE * s
	var center := box.get_center()
	model.position -= Vector3(center.x, box.position.y, center.z)
	return holder


## Wie [method instance_fitted], aber auf Breite [param width] und Höhe [param height] gestreckt
## (z. B. Rollläden, deren Lamellen waagerecht laufen); die Tiefe behält die Originalgröße.
## Ursprung unten mittig, Vorderseite zeigt nach +z. Gibt null zurück, wenn das Fach leer ist.
static func instance_box(slot: String, width: float, height: float, pick: int = 0) -> Node3D:
	var holder := instance_fitted(slot, height, pick, true)
	if holder == null or holder.get_child_count() == 0:
		return holder
	var model := holder.get_child(0) as Node3D
	var box := _bounds(model, model.transform)
	if box.size.x <= 0.0 or box.size.y <= 0.0:
		return holder
	holder.scale = Vector3(width / box.size.x, height / box.size.y, 1.0)
	return holder


static func _bounds(n: Node, xf: Transform3D) -> AABB:
	var out := AABB()
	var first := true
	var stack: Array = [[n, xf]]
	while not stack.is_empty():
		var item: Array = stack.pop_back()
		var node: Node = item[0]
		var t: Transform3D = item[1]
		if node is VisualInstance3D:
			var b: AABB = t * (node as VisualInstance3D).get_aabb()
			out = b if first else out.merge(b)
			first = false
		for c in node.get_children():
			var ct := t
			if c is Node3D:
				ct = t * (c as Node3D).transform
			stack.append([c, ct])
	return out


## Feinere Modelle in der Ferne vereinfachen lassen (Godot erzeugt die LODs beim Import) und
## Schatten der Modelle beibehalten.
static func _lod(n: Node) -> void:
	if n is GeometryInstance3D:
		(n as GeometryInstance3D).lod_bias = 0.6
	for c in n.get_children():
		_lod(c)
