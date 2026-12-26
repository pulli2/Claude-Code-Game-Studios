class_name MilRoute
extends RefCounted
## Runde für das Mitfahren: vom Stellplatz über das Vorfeld, die Hauptstraße, die Tankstelle und zurück.
## Den Weg vom jetzigen Ort bis zur Runde sucht Wegsuche.

const TEMPO := 7.5
## Ecken in Metern des Stützpunkts, rechts gefahren
const RUNDE := [[-14, 2.0], [54, 2.0], [67.6, 13], [67.4, 54], [71.5, 63], [82, 65.6], [94, 67.4], [112, 68], [125, 62.5], [133.0, 50], [133.4, 10], [122, -2.0], [70, -2.0], [-8, -2.0], [-36, -12],
	[-43.5, -28], [-43.5, -138], [-56, -149.0], [-72, -147], [-79, -134], [-79, -104], [-67, -72], [-62, -24], [-54, 1], [-40, 5]]


## Fahrer für f oder null, wenn von hier kein Weg zur Runde führt.
static func fahrer(ort: MilStuetzpunkt, f: MilFahrzeug) -> MilFahrer:
	var runde := ort.runde(RUNDE)
	var m := MilFahrer.new(runde, TEMPO)
	var p := ort.to_local(f.global_position)
	var best := 0
	var d := INF
	for i in runde.size():
		var weit := runde[i].distance_to(f.global_position)
		if weit < d:
			d = weit
			best = i
	if d < 4.0:
		return m
	if d > 260.0 or not Rect2(-160, -240, 320, 480).has_point(Vector2(p.x, p.z)):
		return null
	# Ziel ein Stück weiter auf der Runde, damit die Einfahrt nicht quer steht
	for k: int in [4, 8, 14, 0]:
		var weg := Wegsuche.weg(f, f.laenge, f.info.breite, runde[(best + k) % runde.size()], ort.bodenhoehe)
		if weg.size() > 1:
			m.anfahrt = weg
			m.danach = (best + k) % runde.size()
			return m
	return null
