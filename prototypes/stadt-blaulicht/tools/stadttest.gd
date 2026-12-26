extends SceneTree
## Steht jedes Einsatzgebäude frei und erreichbar auf seinem Baufeld? godot --headless --fixed-fps 60 -s tools/stadttest.gd
## Prüft den Boden im Raster, fremde Körper auf dem Grundstück und läuft von der Straße durch den Haupteingang.

const WEGE := {"polizei": [[0.0, -29.5], [0.0, -21.0], [0.0, -16.0]], "feuerwehr": [[11.2, -29.5], [11.2, -14.0], [11.2, -6.5]], "krankenhaus": [[0.0, -59.0], [0.4, -40.0], [0.4, -24.0], [0.4, -18.0]],
	"bank": [[0.8, -29.5], [0.8, -16.0], [0.0, -12.5], [0.0, -9.0], [0.0, -5.0]], "supermarkt": [[-9.0, -29.5], [-9.0, -15.4], [-17.6, -13.0], [-17.6, -7.5], [-17.6, -4.6], [-17.6, -1.0]],
	"tankstelle": [[-26.0, -29.5], [-26.0, -17.0], [-20.5, -14.0], [-20.5, -0.8], [-8.2, -0.8], [-8.2, 5.6]], "ladepark": [[-26.5, -29.5], [-26.5, -10.3], [10.0, -10.3], [18.6, -6.6], [22.9, -6.2], [22.9, -3.2]]}
var fehler := 0


func _init() -> void:
	_go.call_deferred()


func _go() -> void:
	StadtPlatz.ohne = ["leute", "autos"]
	var s := (load("res://src/zentrum.tscn") as PackedScene).instantiate() as StadtZentrum
	root.add_child(s)
	for i in 5:
		await physics_frame
	var raum := s.get_world_3d().direct_space_state
	var wachen: Dictionary = s.get_node("wachen").wachen
	for n: String in wachen:
		var w: StadtWache = wachen[n]
		var halb: Vector2 = StadtWachen.ORTE[n][3] * Vector2(40, 30) - Vector2(4, 5)
		var loch := 0
		var fremd := {}
		for x in range(-int(halb.x), int(halb.x) + 1, 3):
			for y in range(-int(halb.y), int(halb.y) + 1, 3):
				var p := w.global_transform * w.at([x, y, 40.0])
				var hit := raum.intersect_ray(PhysicsRayQueryParameters3D.create(p, p + Vector3.DOWN * 45.0))
				if hit.is_empty():
					loch += 1
				elif not w.is_ancestor_of(hit.collider) and hit.position.y > 0.05:
					fremd[str(hit.collider.get_path()).right(60)] = [x, y, snappedf(hit.position.y, 0.01)]
		var weg: Array = WEGE[n]
		s.player.global_position = w.global_transform * w.at([weg[0][0], weg[0][1], 0.1])
		var an := 0
		for q: Array in weg.slice(1):
			var ziel := w.global_transform * w.at([q[0], q[1], 0.0])
			for i in 1500:
				var d := ziel - s.player.global_position
				d.y = 0.0
				if d.length() < 0.5:
					an += 1
					break
				s.player.auto_dir = d.normalized() * 2.0
				await physics_frame
		s.player.auto_dir = Vector3.ZERO
		var gut := loch == 0 and fremd.is_empty() and an == weg.size() - 1
		fehler += int(not gut)
		print("%s %-12s Löcher %d, Weg %d von %d, fremde Körper %s" % ["ok    " if gut else "FEHLER", n, loch, an, weg.size() - 1, fremd])
	print("Fehler: ", fehler)
	quit(1 if fehler else 0)
