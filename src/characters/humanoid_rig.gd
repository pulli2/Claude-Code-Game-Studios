class_name HumanoidRig
extends RefCounted
## Baut eine Platzhalter-Figur: ein [Skeleton3D] mit denselben Knochennamen wie Mixamo
## (mixamorig_Hips, mixamorig_LeftArm, …) und einfachen Körperteilen aus Grundformen.
## Weil die Knochen wie bei Mixamo heißen, laufen Ragdoll, Trefferzonen und Animationen
## später unverändert mit Chris' echten Mixamo-Soldaten.
##
## Die Figur schaut wie Mixamo-Figuren in +Z. Linke Körperseite = +X.

const PREFIX := "mixamorig_"

## Knochen: Name, Elternknochen, Ruhelage relativ zum Elternknochen.
const BONES := [
	["Hips", "", Vector3(0, 0.98, 0)],
	["Spine", "Hips", Vector3(0, 0.10, 0)],
	["Spine1", "Spine", Vector3(0, 0.12, 0)],
	["Spine2", "Spine1", Vector3(0, 0.13, 0)],
	["Neck", "Spine2", Vector3(0, 0.17, 0)],
	["Head", "Neck", Vector3(0, 0.09, 0.01)],
	["HeadTop_End", "Head", Vector3(0, 0.21, 0)],
	["LeftShoulder", "Spine2", Vector3(0.06, 0.13, 0)],
	["LeftArm", "LeftShoulder", Vector3(0.13, -0.02, 0)],
	["LeftForeArm", "LeftArm", Vector3(0, -0.28, 0)],
	["LeftHand", "LeftForeArm", Vector3(0, -0.25, 0)],
	["RightShoulder", "Spine2", Vector3(-0.06, 0.13, 0)],
	["RightArm", "RightShoulder", Vector3(-0.13, -0.02, 0)],
	["RightForeArm", "RightArm", Vector3(0, -0.28, 0)],
	["RightHand", "RightForeArm", Vector3(0, -0.25, 0)],
	["LeftUpLeg", "Hips", Vector3(0.1, -0.06, 0)],
	["LeftLeg", "LeftUpLeg", Vector3(0, -0.43, 0)],
	["LeftFoot", "LeftLeg", Vector3(0, -0.42, 0)],
	["LeftToeBase", "LeftFoot", Vector3(0, -0.06, 0.13)],
	["RightUpLeg", "Hips", Vector3(-0.1, -0.06, 0)],
	["RightLeg", "RightUpLeg", Vector3(0, -0.43, 0)],
	["RightFoot", "RightLeg", Vector3(0, -0.42, 0)],
	["RightToeBase", "RightFoot", Vector3(0, -0.06, 0.13)],
]


## Erzeugt Skelett + Körperteile. [param tint] färbt die Kleidung, [param seed_value] variiert Details.
static func build(tint: Color, gun_model: StringName, seed_value: int) -> Skeleton3D:
	var sk := Skeleton3D.new()
	sk.name = "Skeleton3D"
	for b in BONES:
		var idx := sk.add_bone(PREFIX + b[0])
		if b[1] != "":
			sk.set_bone_parent(idx, sk.find_bone(PREFIX + b[1]))
		sk.set_bone_rest(idx, Transform3D(Basis(), b[2]))
	sk.reset_bone_poses()

	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	var cloth := _mat(tint)
	var pants := _mat(tint.darkened(0.25))
	var gear := _mat(Color(0.16, 0.17, 0.15))
	var skin := _mat(Color(0.86, 0.68, 0.55).darkened(rng.randf_range(0.0, 0.45)))
	var metal := _mat(Color(0.08, 0.08, 0.09), 0.6, 0.35)

	# Rumpf, Kopf, Gliedmaßen: Kapseln zwischen Knochen
	_part(sk, "Hips", _capsule(0.15, 0.26), Vector3(0, 0.04, 0), pants, Vector3(1.15, 1, 0.8))
	_part(sk, "Spine1", _capsule(0.17, 0.42), Vector3(0, 0.08, 0), cloth, Vector3(1.1, 1, 0.75))
	_part(sk, "Spine1", _box(Vector3(0.36, 0.34, 0.24)), Vector3(0, 0.1, 0.0), gear)  # Weste
	_part(sk, "Neck", _capsule(0.055, 0.14), Vector3(0, 0.04, 0), skin)
	_part(sk, "Head", _sphere(0.11), Vector3(0, 0.1, 0.01), skin, Vector3(0.92, 1.05, 1))
	_part(sk, "Head", _sphere(0.125), Vector3(0, 0.15, -0.005), gear, Vector3(1, 0.62, 1.05))  # Helm
	for side in ["Left", "Right"]:
		_limb(sk, side + "Arm", side + "ForeArm", 0.055, cloth)
		_limb(sk, side + "ForeArm", side + "Hand", 0.048, cloth)
		_part(sk, side + "Hand", _sphere(0.045), Vector3(0, -0.05, 0), skin)
		_limb(sk, side + "UpLeg", side + "Leg", 0.085, pants)
		_limb(sk, side + "Leg", side + "Foot", 0.065, pants)
		_part(sk, side + "Foot", _box(Vector3(0.11, 0.09, 0.26)), Vector3(0, -0.03, 0.06), gear)

	# Gewehr in der rechten Hand
	var gun := Node3D.new()
	gun.name = "Gun"
	var long := gun_model == &"lmg"
	if _real_gun(gun):
		var att0 := BoneAttachment3D.new()
		att0.name = "GunSocket"
		att0.bone_name = PREFIX + "RightHand"
		sk.add_child(att0)
		gun.position = Vector3(0, -0.07, 0)
		att0.add_child(gun)
		return sk
	var body := MeshInstance3D.new()
	body.mesh = _box(Vector3(0.06, 0.1, 0.62 if not long else 0.8))
	body.material_override = metal
	body.position = Vector3(0, 0.0, 0.12)
	gun.add_child(body)
	var barrel := MeshInstance3D.new()
	barrel.mesh = _box(Vector3(0.025, 0.025, 0.3))
	barrel.material_override = metal
	barrel.position = Vector3(0, 0.02, 0.55 if not long else 0.66)
	gun.add_child(barrel)
	var mag := MeshInstance3D.new()
	mag.mesh = _box(Vector3(0.04, 0.16, 0.07) if not long else Vector3(0.12, 0.1, 0.12))
	mag.material_override = metal
	mag.position = Vector3(0, -0.1, 0.18)
	gun.add_child(mag)
	var muzzle := Marker3D.new()
	muzzle.name = "Muzzle"
	muzzle.position = Vector3(0, 0.02, 0.72 if not long else 0.82)
	gun.add_child(muzzle)
	var att := BoneAttachment3D.new()
	att.name = "GunSocket"
	att.bone_name = PREFIX + "RightHand"
	sk.add_child(att)
	# Waffe zeigt nach vorn (+Z der Figur), unabhängig von der Handdrehung: wird im Animator ausgerichtet
	gun.position = Vector3(0, -0.07, 0)
	att.add_child(gun)
	return sk


## Echtes Gewehr (Fach weapons/mg, z. B. AKM) statt Klötzen. Das Modell liegt mit dem Lauf
## nach -z; gedreht, damit er nach +z zeigt, Griff an der Hand (Ursprung). Gibt false zurück,
## wenn das Fach leer ist.
static func _real_gun(gun: Node3D) -> bool:
	var list := ModelSlots.files("weapons/mg")
	if list.is_empty():
		return false
	var ps := load(list[0]) as PackedScene
	if ps == null:
		return false
	var model := ps.instantiate() as Node3D
	var box := ModelSlots._bounds(model, Transform3D.IDENTITY)
	var turn := Node3D.new()
	turn.rotation.y = PI
	gun.add_child(turn)
	turn.add_child(model)
	# hinteres Ende (Schaft, +z im Modell) 0,33 m hinter der Hand, Oberkante 0,08 m über der Hand
	model.position = Vector3(-box.get_center().x, 0.08 - box.end.y, 0.33 - box.end.z)
	var muzzle := Marker3D.new()
	muzzle.name = "Muzzle"
	muzzle.position = Vector3(0, 0.03, box.size.z - 0.33)
	gun.add_child(muzzle)
	return true


static func _limb(sk: Skeleton3D, bone: String, child: String, radius: float, mat: Material) -> void:
	var off: Vector3 = sk.get_bone_rest(sk.find_bone(PREFIX + child)).origin
	var mi_len := off.length()
	var cap := _capsule(radius, mi_len + radius * 1.6)
	var att := _attachment(sk, bone)
	var mi := MeshInstance3D.new()
	mi.mesh = cap
	mi.material_override = mat
	mi.position = off * 0.5
	if not off.normalized().is_equal_approx(Vector3.UP) and not off.normalized().is_equal_approx(Vector3.DOWN):
		mi.basis = Basis(Quaternion(Vector3.UP, off.normalized()))
	att.add_child(mi)


static func _part(sk: Skeleton3D, bone: String, mesh: Mesh, offset: Vector3, mat: Material, scale: Vector3 = Vector3.ONE) -> void:
	var att := _attachment(sk, bone)
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = mat
	mi.position = offset
	mi.scale = scale
	att.add_child(mi)


static func _attachment(sk: Skeleton3D, bone: String) -> BoneAttachment3D:
	var n := "Att_" + bone
	var existing := sk.get_node_or_null(n)
	if existing:
		return existing
	var att := BoneAttachment3D.new()
	att.name = n
	att.bone_name = PREFIX + bone
	sk.add_child(att)
	return att


static func _mat(c: Color, metallic: float = 0.0, rough: float = 0.85) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.metallic = metallic
	m.roughness = rough
	return m


static func _capsule(r: float, h: float) -> CapsuleMesh:
	var c := CapsuleMesh.new()
	c.radius = r
	c.height = maxf(h, r * 2.0)
	c.radial_segments = 12
	c.rings = 4
	return c


static func _sphere(r: float) -> SphereMesh:
	var s := SphereMesh.new()
	s.radius = r
	s.height = r * 2.0
	s.radial_segments = 14
	s.rings = 8
	return s


static func _box(size: Vector3) -> BoxMesh:
	var b := BoxMesh.new()
	b.size = size
	return b
