extends GdUnitTestSuite
## Anpassung von Mixamo-Animationen: Knochennamen und "In Place".


func _anim() -> Animation:
	var a := Animation.new()
	a.length = 1.0
	var t := a.add_track(Animation.TYPE_POSITION_3D)
	a.track_set_path(t, NodePath("Skeleton3D:mixamorig_Hips"))
	a.position_track_insert_key(t, 0.0, Vector3(0.0, 0.96, 0.0))
	a.position_track_insert_key(t, 1.0, Vector3(0.1, 0.97, 1.44))
	var r := a.add_track(Animation.TYPE_ROTATION_3D)
	a.track_set_path(r, NodePath("Skeleton3D:mixamorig_LeftArm"))
	a.rotation_track_insert_key(r, 0.0, Quaternion.IDENTITY)
	return a


func test_retarget_renames_bones_to_target_prefix() -> void:
	var out := MixamoLibrary.retarget(_anim(), "mixamorig1_", false)
	assert_str(String(out.track_get_path(0))).is_equal("Skeleton3D:mixamorig1_Hips")
	assert_str(String(out.track_get_path(1))).is_equal("Skeleton3D:mixamorig1_LeftArm")


func test_retarget_strips_root_motion_keeps_height() -> void:
	var out := MixamoLibrary.retarget(_anim(), "mixamorig1_", true)
	var last: Vector3 = out.track_get_key_value(0, 1)
	assert_float(last.x).is_equal_approx(0.0, 0.0001)
	assert_float(last.z).is_equal_approx(0.0, 0.0001)
	assert_float(last.y).is_equal_approx(0.97, 0.0001)


func test_retarget_does_not_change_source() -> void:
	var src := _anim()
	MixamoLibrary.retarget(src, "x_", true)
	assert_str(String(src.track_get_path(0))).is_equal("Skeleton3D:mixamorig_Hips")


func test_missing_files_fall_back_to_placeholder() -> void:
	var cfg := CharacterModelData.new()
	cfg.folder = "res://does/not/exist"
	cfg.character_files = ["Ch05_nonPBR.fbx"]
	cfg.animation_files = {"idle": "Rifle Idle.fbx"}
	assert_bool(MixamoLibrary.is_available(cfg)).is_false()
