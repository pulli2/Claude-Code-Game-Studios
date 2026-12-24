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
var weg := 0.0 ## gefahrene Strecke, bestimmt die Stellung des Triebwerks
var stangen := {} ## Teile des Dampftriebwerks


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
	if d.has("treib"):
		for e: String in ["r", "l"]:
			stangen[e] = {}
			for k: String in ["kuppel", "treib", "kreuz", "gegen", "schwing", "schwinge", "schieber"]:
				stangen[e][k] = teil(k + "_" + e)
		triebwerk()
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


## Dreht alle Räder um die gefahrene Strecke weiter und stellt die Stangen einer Dampflok.
func rollen(strecke: float) -> void:
	weg += strecke
	for l: Array in raeder:
		for r: Array in l:
			(r[0] as Node3D).rotate_object_local(Vector3.RIGHT, -strecke / float(r[1]))
	if stangen:
		triebwerk()


func triebwerk() -> void:
	var r: float = d.rtreib
	var k: float = d.kurbel
	var l: float = d.stange
	for e: String in ["r", "l"]:
		var s: Dictionary = stangen[e]
		var t := (PI / 2 if e == "r" else PI) - weg / r
		var p := Vector2(cos(t), sin(t)) * k
		(s.kuppel as Node3D).position = v(0, p.x, r + p.y)
		var y := p.x + sqrt(l * l - p.y * p.y)
		(s.treib as Node3D).transform = Transform3D(Basis(Vector3.RIGHT, asin(-p.y / l)), v(0, p.x, r + p.y))
		(s.kreuz as Node3D).position = v(0, y, d.zyl[1])
		var g := t + 2.716
		(s.gegen as Node3D).transform = Transform3D(Basis(Vector3.RIGHT, g - PI / 2), v(0, p.x, r + p.y))
		var q := p + Vector2(cos(g), sin(g)) * 0.22 + Vector2(0, r)
		var o := Vector2(1.6, 1.42) # Drehpunkt der Schwinge
		var c := o - q
		var w := c.angle() - acos(clampf((1.55 * 1.55 + c.length_squared() - 0.52 * 0.52) / (2.0 * 1.55 * c.length()), -1, 1))
		var f := q + Vector2(cos(w), sin(w)) * 1.55
		(s.schwing as Node3D).transform = Transform3D(Basis(Vector3.RIGHT, w), v(0, q.x, q.y))
		var a := (f - o).angle() + PI / 2
		(s.schwinge as Node3D).rotation = Vector3(a, 0, 0)
		(s.schieber as Node3D).position = v(0, 1.62 - a * 0.16, 1.45)
