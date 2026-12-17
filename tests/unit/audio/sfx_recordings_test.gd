extends GdUnitTestSuite
## SfxBank.recordings: fehlender Ordner liefert nichts, vorhandene Klangdateien werden geladen.

func test_missing_folder_returns_empty() -> void:
	assert_int(SfxBank.recordings("res://does/not/exist").size()).is_equal(0)


func test_loads_wav_files_from_folder() -> void:
	var dir := "user://sfx_test"
	DirAccess.make_dir_recursive_absolute(dir)
	var w := AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS
	w.mix_rate = 22050
	var data := PackedByteArray()
	data.resize(200)
	w.data = data
	w.save_to_wav(dir.path_join("a.wav"))
	w.save_to_wav(dir.path_join("b.wav"))
	var got := SfxBank.recordings(dir)
	assert_int(got.size()).is_equal(2)
	for f in ["a.wav", "b.wav"]:
		DirAccess.remove_absolute(dir.path_join(f))
