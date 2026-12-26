extends SceneTree
## Stadtname am Flughafen: godot --headless -s tools/flugorttest.gd


func _init() -> void:
	_go.call_deferred()


func _go() -> void:
	var bad := 0
	for q: Array in [["{\"name\": \"Bad Neuenahr\"}", "Bad Neuenahr"], ["{\"name\": \"  \"}", "City"], ["{}", "City"], ["", "City"], ["[1]", "City"]]:
		if FlugOrt.lies(q[0]) != q[1]:
			bad += 1
			print("FEHLER  ", q, " ergibt ", FlugOrt.lies(q[0]))
	var s := (load("res://src/flughafen.tscn") as PackedScene).instantiate() as StadtFlughafen
	root.add_child(s)
	var mat := StandardMaterial3D.new()
	for q: Array in [["KURZ", 26.0], [FlugOrt.flughafen().to_upper(), 26.0], ["EIN AUSGESPROCHEN LANGER STADTNAME AM MEER AIRPORT", 26.0]]:
		var w: float = s._letters(q[0], Vector3(0, -40, 5), 0.0, 1.5, q[1], 0.12, mat)
		print(q[0], "  ", snappedf(w, 0.01), " m")
		if w > q[1] + 0.01 or w < 1.0:
			bad += 1
	print("Ergebnis: ", "alles in Ordnung" if bad == 0 else "%d Fehler" % bad)
	quit(bad)
