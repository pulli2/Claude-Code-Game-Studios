extends SceneTree
## Schreibt das Gelände des Skigebiets als Raster für blender/ski/*.py und tools/ski_plan.py: godot --headless -s tools/ski_hoehen.gd -- <datei>
## float32, Zeilen lokal z von -1060 bis 140, Spalten lokal x von -260 bis 300, Raster 2 m (lokal wie in docs/berge.md).

func _init() -> void: _go.call_deferred()
func _go() -> void:
	var t := Bergland.neu()
	root.add_child(t)
	var a := PackedFloat32Array()
	for j in 601:
		for i in 281:
			a.append(Bergland.hoehe(t, 2790.0 - (-1060.0 + j * 2.0), -745.0 - 260.0 + i * 2.0))
	FileAccess.open(OS.get_cmdline_user_args()[0], FileAccess.WRITE).store_buffer(a.to_byte_array())
	print("Höhen ", a[0], " ", a.size())
	OS.kill(OS.get_process_id())
