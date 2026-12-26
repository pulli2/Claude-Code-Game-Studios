extends "res://tools/flughafenstrandtest.gd"
## Derselbe Rundgang in der großen Karte (Szene umland), dort liegt der Flughafen verschoben und gedreht.
## godot --headless --fixed-fps 60 -s tools/flughafenwelttest.gd -- <zufahrt|mittel|regio|klein|ankunft|hof|tower|knoepfe|fahren|flug|stand>


func _aufbau() -> StadtFlughafen:
	var ort := (load("res://src/umland.tscn") as PackedScene).instantiate() as StadtUmland
	root.add_child(ort)
	ort.flughafen.spieler.global_position = ort.flughafen.to_global(ort.flughafen.v(3.2, -11.0, 0.05))
	return ort.flughafen


## Zu Fuß vom Kreisverkehr in die Halle, dann am Meer entlang.
func _zufahrt() -> void:
	await _place(4.0, -45.0, 0.4)
	await _step(90) # der Boden der Straße entsteht erst in der Nähe der Figur
	await _place(4.0, -42.0, 0.4)
	await _route([[4.0, -34.0], [4.0, -26.0], [4.0, -20.0, "Vorfahrt", -0.15], [2.6, -14.0], [2.6, -10.4, "Gehweg", 0.0], [0.0, -8.0], [0.0, 2.6, "Halle", 0.0]])
	await _place(0.0, 610.0, 2.0)
	await _step(90)
	_check(p.is_on_floor(), "steht auf dem Strand " + _where())
	await _route([[20.0, 612.0], [60.0, 616.0, "Strand"]])
