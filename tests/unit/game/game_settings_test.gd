extends GdUnitTestSuite
## Einstellungen: Standardwert Blut an, Speichern und Laden behalten den Schalter.

const PATH := "user://test_settings_blut.cfg"


func after_test() -> void:
	DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))


func test_blood_is_on_by_default_without_file() -> void:
	var s := GameSettings.new(PATH)
	s.load_settings()
	assert_bool(s.blood_enabled).is_true()


func test_blood_off_survives_save_and_load() -> void:
	var s := GameSettings.new(PATH)
	s.blood_enabled = false
	assert_int(s.save_settings()).is_equal(OK)
	var t := GameSettings.new(PATH)
	t.load_settings()
	assert_bool(t.blood_enabled).is_false()


func test_enemies_are_on_by_default_without_file() -> void:
	var s := GameSettings.new(PATH)
	s.load_settings()
	assert_bool(s.enemies_enabled).is_true()


func test_enemies_off_survives_save_and_load() -> void:
	var s := GameSettings.new(PATH)
	s.enemies_enabled = false
	assert_int(s.save_settings()).is_equal(OK)
	var t := GameSettings.new(PATH)
	t.load_settings()
	assert_bool(t.enemies_enabled).is_false()
	assert_bool(t.blood_enabled).is_true()
