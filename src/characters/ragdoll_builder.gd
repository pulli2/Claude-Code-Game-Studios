class_name RagdollBuilder
extends RefCounted
## Legt an einem beliebigen Mixamo-artigen Skelett (Knochen "…Hips", "…LeftArm" usw.)
## physikalische Knochen an. Solange die Figur lebt, dienen sie als Trefferzonen
## (Kopf, Rumpf, Arme, Beine); beim Tod wird die Simulation gestartet und die Figur
## fällt als Ragdoll – mit einem Stoß in Schussrichtung.

## Kollisionsebene der Trefferzonen/Ragdoll (Ebene 4 "trefferzonen").
const HITBOX_LAYER := 1 << 3
## Ragdoll kollidiert nur mit der Welt.
const WORLD_MASK := 1

## Körper: Knochen, Endknochen (für Länge/Richtung), Radius, Masseanteil, Schwenkwinkel, Drehwinkel.
const BODIES := [
	["Hips", "Spine1", 0.14, 0.18, 0.0, 0.0],
	["Spine1", "Neck", 0.15, 0.22, 25.0, 15.0],
	["Head", "HeadTop_End", 0.11, 0.08, 40.0, 35.0],
	["LeftArm", "LeftForeArm", 0.055, 0.04, 75.0, 35.0],
	["LeftForeArm", "LeftHand", 0.05, 0.03, 70.0, 10.0],
	["RightArm", "RightForeArm", 0.055, 0.04, 75.0, 35.0],
	["RightForeArm", "RightHand", 0.05, 0.03, 70.0, 10.0],
	["LeftUpLeg", "LeftLeg", 0.085, 0.1, 55.0, 15.0],
	["LeftLeg", "LeftFoot", 0.065, 0.07, 65.0, 5.0],
	["RightUpLeg", "RightLeg", 0.085, 0.1, 55.0, 15.0],
	["RightLeg", "RightFoot", 0.065, 0.07, 65.0, 5.0],
]


## Findet das Namenspräfix (z. B. "mixamorig_" oder "mixamorig1_") am Hüftknochen.
static func bone_prefix(sk: Skeleton3D) -> String:
	for i in sk.get_bone_count():
		var n := sk.get_bone_name(i)
		if n.ends_with("Hips"):
			return n.substr(0, n.length() - 4)
	return ""


## Baut den [PhysicalBoneSimulator3D] und gibt ihn zurück. [param total_mass] in kg.
static func build(sk: Skeleton3D, total_mass: float = 75.0, height_scale: float = 1.0) -> PhysicalBoneSimulator3D:
	var prefix := bone_prefix(sk)
	var sim := PhysicalBoneSimulator3D.new()
	sim.name = "Ragdoll"
	sk.add_child(sim)
	for def in BODIES:
		var bone_name: String = prefix + def[0]
		var end_name: String = prefix + def[1]
		var bi := sk.find_bone(bone_name)
		var ei := sk.find_bone(end_name)
		if bi < 0 or ei < 0:
			continue
		var bone_g := sk.get_bone_global_rest(bi)
		var end_g := sk.get_bone_global_rest(ei)
		# Endpunkt im lokalen Raum des Knochens
		var local_end := bone_g.affine_inverse() * end_g.origin
		var length := local_end.length()
		var dir := local_end / maxf(length, 0.001)
		# Abstand im Skelettraum (für Radius-Skalierung bei Figuren mit skaliertem Skelett)
		var bone_scale := bone_g.basis.get_scale().x
		var radius: float = def[2] * height_scale / maxf(bone_scale, 0.0001)

		var pb := PhysicalBone3D.new()
		pb.name = "PB_" + def[0]
		pb.bone_name = bone_name
		pb.mass = maxf(total_mass * def[3], 0.5)
		pb.collision_layer = HITBOX_LAYER
		pb.collision_mask = WORLD_MASK
		pb.linear_damp = 0.15
		pb.angular_damp = 1.2
		pb.friction = 0.9
		pb.body_offset = Transform3D(Basis(), local_end * 0.5)
		if def[4] <= 0.0:
			pb.joint_type = PhysicalBone3D.JOINT_TYPE_NONE
		else:
			pb.joint_type = PhysicalBone3D.JOINT_TYPE_CONE
			pb.set("joint_constraints/swing_span", def[4])
			pb.set("joint_constraints/twist_span", def[5])
			pb.set("joint_constraints/softness", 0.8)
			pb.set("joint_constraints/relaxation", 1.0)
			pb.set("joint_constraints/bias", 0.3)
		pb.joint_offset = Transform3D(Basis(), -local_end * 0.5)
		pb.set_meta("is_head", def[0] == "Head")
		var cs := CollisionShape3D.new()
		var cap := CapsuleShape3D.new()
		cap.radius = radius
		cap.height = maxf(length + radius * 0.5, radius * 2.0)
		cs.shape = cap
		if not dir.is_equal_approx(Vector3.UP) and not dir.is_equal_approx(Vector3.DOWN):
			cs.basis = Basis(Quaternion(Vector3.UP, dir))
		pb.add_child(cs)
		sim.add_child(pb)
	return sim


## Startet die Ragdoll. [param impulse] wirkt auf den getroffenen Knochen [param hit_body] und abgeschwächt auf die Hüfte.
static func activate(sim: PhysicalBoneSimulator3D, impulse: Vector3, hit_body: PhysicalBone3D = null) -> void:
	sim.active = true
	sim.physical_bones_start_simulation()
	for c in sim.get_children():
		if c is PhysicalBone3D:
			c.collision_mask = WORLD_MASK
	if hit_body and is_instance_valid(hit_body):
		hit_body.apply_central_impulse(impulse)
	var hips := sim.get_node_or_null("PB_Hips") as PhysicalBone3D
	if hips:
		hips.apply_central_impulse(impulse * 0.6)
