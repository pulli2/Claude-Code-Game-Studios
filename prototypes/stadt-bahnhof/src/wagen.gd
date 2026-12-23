class_name BahnWagen
extends Node3D
## Ein Schienenfahrzeug aus blender/zuege.py: Modell, Materialien, Stromabnehmer, Radsätze.
## Lage im Fahrzeug: x rechts, y nach vorn, z über Schienenoberkante; in Godot zeigt „vorn“ nach -Z.

const HAUS := "res://assets/haus/zug_%s.glb"
const ANGABEN := "res://assets/haus/zug_%s.json"
const ARM_U := 1.45
const ARM_O := 1.75
const WIPPE_Y := -0.3 ## Lage der Wippe gegenüber dem Drehpunkt

static var _json := {}
static var roh := false ## nur für Prüfbilder: GLB ohne Import lesen

var art: String
var d: Dictionary
var modell: Node3D
var gestelle: Array[Node3D] = []
var raeder: Array = [] ## je Drehgestell eine Liste von [Node3D, Radius]
var strom: Array = [] ## je Stromabnehmer [Unterarm, Oberarm, Wippe]
var strom_hub: Array[float] = []


static func v(x: float, y: float, z: float) -> Vector3:
	return Vector3(x, z, -y)


static func angaben(n: String) -> Dictionary:
	if not _json.has(n):
		_json[n] = JSON.parse_string(FileAccess.get_file_as_string(ANGABEN % n))
	return _json[n]


func setup(n: String) -> void:
	art = n
	name = n
	d = angaben(n)
	modell = _roh(HAUS % n) if roh else (load(HAUS % n) as PackedScene).instantiate()
	add_child(modell)
	BahnMaterial.dress(modell)
	for i in d.dg.size():
		var g := teil("dg_%d" % i)
		gestelle.append(g)
		var l := []
		for k in d.achsen[i][0].size():
			l.append([teil("rad_%d_%d" % [i, k]), float(d.achsen[i][1])])
		raeder.append(l)
	for i in (d.get("strom", []) as Array).size():
		strom.append([teil("strom_u_%d" % i), teil("strom_o_%d" % i), teil("strom_w_%d" % i)])
		strom_hub.append(0.0)
		buegel(i, 0.12)


static func _roh(p: String) -> Node3D:
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	doc.append_from_file(p, st)
	return doc.generate_scene(st) as Node3D


func teil(n: String) -> Node3D:
	return modell.find_child(n, true, false) as Node3D


## Stellt Stromabnehmer i so, dass die Schleifleiste `h` Meter über dem Drehpunkt liegt.
func buegel(i: int, h: float) -> void:
	strom_hub[i] = h
	var a: Array = d.strom[i]
	var o := v(0, a[0], a[1])
	var b := Basis(Vector3.UP, 0.0 if a[2] > 0 else PI)
	var hh := maxf(h - 0.11, 0.02)
	var q := Vector2(WIPPE_Y, hh)
	var l := q.length()
	var g := acos(clampf((ARM_U * ARM_U + l * l - ARM_O * ARM_O) / (2.0 * ARM_U * l), -1.0, 1.0))
	var w := q.angle() - g # Unterarm zeigt nach vorn oben
	if w < 0.0:
		w = q.angle() + g
	var knie := Vector2(cos(w), sin(w)) * ARM_U
	var r := q - knie
	var s: Array = strom[i]
	(s[0] as Node3D).transform = Transform3D(b * Basis(Vector3.RIGHT, w), o)
	(s[1] as Node3D).transform = Transform3D(b * Basis(Vector3.RIGHT, atan2(-r.y, -r.x)), o + b * v(0, knie.x, knie.y))
	(s[2] as Node3D).transform = Transform3D(b, o + b * v(0, q.x, q.y))


## Dreht alle Räder um die gefahrene Strecke weiter.
func rollen(strecke: float) -> void:
	for l: Array in raeder:
		for r: Array in l:
			(r[0] as Node3D).rotate_object_local(Vector3.RIGHT, -strecke / float(r[1]))
