class_name StreetLayout
extends RefCounted
## Berechnet die Häuserzeilen des Levels "Die Straße" genau nach der Regel des Originals
## (level1 → row/building): Breiten 9/12/15/18 m, 3–6 Stockwerke, Balkone an jedem
## vierten Haus. Ergebnis sind reine Daten (Quader in Weltkoordinaten), damit sie testbar sind.

const DEPTH := 12.0
const FLOOR_H := 3.0
const BALCONY_Y := 6.2


## Ein Haus. [member lo]/[member hi]: Quader in Weltkoordinaten; [member front]: Blickrichtung der Fassade.
class Building:
	var lo: Vector3
	var hi: Vector3
	var floors: int
	var facade: StringName
	var ground: StringName
	var front: Vector3
	var seed_value: int


## Ein Balkon: Mitte der Vorderkante an der Fassade, Höhe, Richtung zur Straße.
class Balcony:
	var x: float
	var z: float
	var y: float
	var out: Vector3


var buildings: Array[Building] = []
var balconies: Array[Balcony] = []


## Wendet alle Zeilen aus den Leveldaten an.
func compute(level: Dictionary) -> void:
	var rot: Dictionary = level.get("row_rotation", {"cx": 80, "cz": 9})
	var facades: Array = level["facades"]
	for row in level["building_rows"]:
		_row(row, facades, float(rot["cx"]), float(rot["cz"]))


func _row(row: Dictionary, facades: Array, cx: float, cz: float) -> void:
	var x := float(row["x0"])
	var x1 := float(row["x1"])
	var side := int(row["side"])
	var i := int(row["i0"])
	var with_balconies: bool = row.get("balconies", false)
	var rotated: bool = row.get("rotated", false)
	while x < x1 - 0.5:
		var w := minf(x1 - x, 9.0 + float((i * 7) % 4) * 3.0)
		var fl := 3 + (i * 5) % 4
		var has_balcony := with_balconies and i % 4 == 1 and x > 30.0 and w > 5.0
		var zf := float(side) * 9.0
		var z0 := zf if side > 0 else zf - DEPTH
		var z1 := zf + DEPTH if side > 0 else zf
		var b := Building.new()
		b.floors = fl
		b.facade = StringName(facades[i % facades.size()])
		b.ground = &"garage" if i % 3 == 2 else &"mix"
		b.seed_value = i * 13 + 7
		var h := fl * FLOOR_H + 0.6
		var front_local := Vector3(0, 0, -side)
		if rotated:
			b.lo = Vector3(cx - z1, 0, cz + x)
			b.hi = Vector3(cx - z0, h, cz + x + w)
			b.front = Vector3(-front_local.z, 0, front_local.x)
		else:
			b.lo = Vector3(x, 0, z0)
			b.hi = Vector3(x + w, h, z1)
			b.front = front_local
		buildings.append(b)
		if has_balcony and not rotated:
			var bal := Balcony.new()
			bal.x = x + w * 0.5
			bal.z = zf
			bal.y = BALCONY_Y
			bal.out = front_local
			balconies.append(bal)
		x += w
		i += 1
