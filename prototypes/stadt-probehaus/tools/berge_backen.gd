extends SceneTree
## Macht aus den Rohdaten von tools/berge_gelaende.py Godot-Ressourcen in assets/berge/: godot --headless -s tools/berge_backen.gd -- <ordner>

func _init() -> void:
	var von: String = OS.get_cmdline_user_args()[0]
	var nach := "res://assets/berge/"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(nach))
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(von + "/berge.json"))
	for k: String in ["nah", "weit"]:
		var nx := int(d[k].nx)
		var nz := int(d[k].nz)
		var s := float(d[k].s)
		var h := FileAccess.get_file_as_bytes(von + "/%s_h.raw" % k)
		ResourceSaver.save(Image.create_from_data(nx, nz, false, Image.FORMAT_RF, h), nach + k + "_hoehe.res", ResourceSaver.FLAG_COMPRESS)
		var f := h.to_float32_array()
		var n := PackedFloat32Array()
		n.resize(nx * nz * 3)
		for z in nz:
			for x in nx:
				var a := z * nx + maxi(x - 1, 0)
				var b := z * nx + mini(x + 1, nx - 1)
				var o := maxi(z - 1, 0) * nx + x
				var u := mini(z + 1, nz - 1) * nx + x
				var v := Vector3(f[a] - f[b], 2.0 * s, f[o] - f[u]).normalized()
				var i := (z * nx + x) * 3
				n[i] = v.x
				n[i + 1] = v.y
				n[i + 2] = v.z
		var bild := Image.create_from_data(nx, nz, false, Image.FORMAT_RGBF, n.to_byte_array())
		bild.generate_mipmaps()
		bild.convert(Image.FORMAT_RGBH)
		ResourceSaver.save(bild, nach + k + "_normalen.res", ResourceSaver.FLAG_COMPRESS)
		var m := Image.create_from_data(nx, nz, false, Image.FORMAT_RGBA8, FileAccess.get_file_as_bytes(von + "/%s_m.raw" % k))
		m.generate_mipmaps()
		ResourceSaver.save(m, nach + k + "_maske.res", ResourceSaver.FLAG_COMPRESS)
		# Bäume als Bild mit vier Werten je Bildpunkt, damit die Datei gepackt und exportiert wird
		var b := FileAccess.get_file_as_bytes(von + "/%s_b.raw" % k)
		var zeile := 4096
		var voll := int(ceil(b.size() / 16.0 / zeile))
		b.resize(voll * zeile * 16)
		ResourceSaver.save(Image.create_from_data(zeile, voll, false, Image.FORMAT_RGBAF, b), nach + k + "_baeume.res", ResourceSaver.FLAG_COMPRESS)
	var q := Image.create_from_data(int(d.nah.nx), int(d.nah.nz), false, Image.FORMAT_RF, FileAccess.get_file_as_bytes(von + "/nah_s.raw"))
	q.convert(Image.FORMAT_RH)
	ResourceSaver.save(q, nach + "nah_seite.res", ResourceSaver.FLAG_COMPRESS)
	DirAccess.copy_absolute(von + "/berge.json", ProjectSettings.globalize_path(nach + "berge.json"))
	quit()
