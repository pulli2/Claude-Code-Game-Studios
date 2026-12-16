extends GdUnitTestSuite
## Platzhalter-Figur und Ragdoll: Knochen wie Mixamo, elf Körper, Kopf als Trefferzone markiert.


func test_rig_uses_mixamo_bone_names() -> void:
	var sk: Skeleton3D = auto_free(HumanoidRig.build(Color.OLIVE, &"rifle", 1))
	assert_int(sk.find_bone("mixamorig_Hips")).is_greater_equal(0)
	assert_int(sk.find_bone("mixamorig_RightHand")).is_greater_equal(0)
	assert_str(RagdollBuilder.bone_prefix(sk)).is_equal("mixamorig_")


func test_ragdoll_has_eleven_bodies_and_head_flag() -> void:
	var sk: Skeleton3D = auto_free(HumanoidRig.build(Color.OLIVE, &"rifle", 1))
	var sim := RagdollBuilder.build(sk)
	var bodies := sim.get_children().filter(func(c: Node) -> bool: return c is PhysicalBone3D)
	assert_int(bodies.size()).is_equal(11)
	var head: PhysicalBone3D = sim.get_node("PB_Head")
	assert_bool(head.get_meta("is_head")).is_true()
	assert_int(head.collision_layer).is_equal(RagdollBuilder.HITBOX_LAYER)


func test_hips_is_root_without_joint() -> void:
	var sk: Skeleton3D = auto_free(HumanoidRig.build(Color.OLIVE, &"rifle", 1))
	var sim := RagdollBuilder.build(sk)
	var hips: PhysicalBone3D = sim.get_node("PB_Hips")
	assert_int(hips.joint_type).is_equal(PhysicalBone3D.JOINT_TYPE_NONE)
