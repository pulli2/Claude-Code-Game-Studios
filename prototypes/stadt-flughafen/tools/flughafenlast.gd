extends SceneTree
## Zählt Dreiecke und Zeichenaufrufe der Flughafenszene nach Herkunft (ohne Grafikkarte):
## godot --headless -s tools/flughafenlast.gd


func _initialize() -> void:
	var s := (load("res://src/%s.tscn" % (OS.get_environment("SZENE") if OS.get_environment("SZENE") else "flughafen")) as PackedScene).instantiate()
	root.add_child(s)
	await process_frame
	var sums := {}
	for g: Node in s.find_children("*", "GeometryInstance3D", true, false):
		var tri := 0
		var calls := 0
		var count := 1
		var mesh: Mesh
		if g is MultiMeshInstance3D:
			mesh = (g as MultiMeshInstance3D).multimesh.mesh
			count = (g as MultiMeshInstance3D).multimesh.instance_count
		elif g is MeshInstance3D:
			mesh = (g as MeshInstance3D).mesh
		if mesh == null:
			continue
		for i in mesh.get_surface_count():
			var a := mesh.surface_get_arrays(i)
			tri += (a[Mesh.ARRAY_INDEX].size() if a[Mesh.ARRAY_INDEX] else a[Mesh.ARRAY_VERTEX].size()) / 3
			calls += 1
		var gi := g as GeometryInstance3D
		var path := String(s.get_path_to(g))
		var key := path.get_slice("/", 0).rstrip("0123456789") + " | " + String(g.name).rstrip("0123456789_").left(26) + (" x%d" % count if count > 1 else "") + (" Sicht %d" % gi.visibility_range_end if gi.visibility_range_end > 0 else "") + (" ohneSchatten" if gi.cast_shadow == 0 else "")
		if not sums.has(key):
			sums[key] = [0, 0]
		sums[key][0] += tri * count
		sums[key][1] += calls
	var by_tri := sums.keys()
	by_tri.sort_custom(func(a: String, b: String) -> bool: return sums[a][0] > sums[b][0])
	for k: String in by_tri.slice(0, 34):
		print("%9d Dreiecke %5d Aufrufe  %s" % [sums[k][0], sums[k][1], k])
	print("---")
	by_tri.sort_custom(func(a: String, b: String) -> bool: return sums[a][1] > sums[b][1])
	for k: String in by_tri.slice(0, 22):
		print("%9d Dreiecke %5d Aufrufe  %s" % [sums[k][0], sums[k][1], k])
	quit()
