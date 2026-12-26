extends SceneTree
## Macht aus assets/ski/piste.raw (tools/ski_plan.py) die Pistenkarte assets/ski/piste.res: godot --headless -s tools/ski_backen.gd

func _init() -> void:
	var b := Image.create_from_data(561, 1201, false, Image.FORMAT_RGBAH, FileAccess.get_file_as_bytes("res://assets/ski/piste.raw"))
	print(ResourceSaver.save(ImageTexture.create_from_image(b), "res://assets/ski/piste.res", ResourceSaver.FLAG_COMPRESS))
	quit()
