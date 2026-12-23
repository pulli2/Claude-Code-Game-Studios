extends SceneTree
## Lädt einen Ort ohne Bild und meldet Fehler: -- <main|vorort|zentrum|schule>
func _init(): _go.call_deferred()
func _go():
	var t:=Time.get_ticks_msec()
	var s=(load("res://src/%s.tscn" % OS.get_cmdline_user_args()[0]) as PackedScene).instantiate()
	root.add_child(s)
	print("aufgebaut ",Time.get_ticks_msec()-t," Knoten ",root.get_tree().get_node_count()," Lampen ",s.lamps.size()," bewegl ",s.movables.size()," lose ",s.loose.size())
	for i in 5: await process_frame
	quit()
