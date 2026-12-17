class_name SpawnClearance
extends RefCounted
## Schiebt Startpunkte von Gegnern aus Autos heraus. Im Original standen manche Gegner so nah an
## einem Auto, dass sie mit den breiteren echten Modellen auf dem Dach landeten.

## Abstand zur Autokante in Metern (Körperradius plus Luft).
const MARGIN := 0.55


## Grundriss eines Autos aus den Leveldaten ([x, z, längs_z, farbe, art, wrack]) als Rechteck in XZ.
static func car_rect(car: Array) -> Rect2:
	var van: bool = car[4] == "van"
	var length := 5.0 if van else 4.4
	var width := 2.4 # breiteste echte Modelle (Taxi, SUV) statt 1,8 m des Platzhalters
	var size := Vector2(width, length) if int(car[2]) == 1 else Vector2(length, width)
	return Rect2(Vector2(car[0], car[1]) - size * 0.5, size)


## Liefert [param p] unverändert, oder den nächsten Punkt außerhalb aller Autos (+ [constant MARGIN]).
static func clear_of_cars(p: Vector2, cars: Array) -> Vector2:
	var out := p
	for c in cars:
		var r := car_rect(c).grow(MARGIN)
		if not r.has_point(out):
			continue
		var to_left := out.x - r.position.x
		var to_right := r.end.x - out.x
		var to_top := out.y - r.position.y
		var to_bottom := r.end.y - out.y
		var m := minf(minf(to_left, to_right), minf(to_top, to_bottom))
		if m == to_left:
			out.x = r.position.x - 0.01
		elif m == to_right:
			out.x = r.end.x + 0.01
		elif m == to_top:
			out.y = r.position.y - 0.01
		else:
			out.y = r.end.y + 0.01
	return out
