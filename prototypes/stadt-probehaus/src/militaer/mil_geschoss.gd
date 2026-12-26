class_name MilGeschoss
extends Node3D
## Geschoss mit Flugzeit und Leuchtspur; löst beim Auftreffen den Einschlag aus.

var v := Vector3.ZERO
var von: MilFahrzeug
var kaliber := 120.0
var _alter := 0.0


func los(p: Vector3, d: Vector3, wer: MilFahrzeug, kal: float) -> void:
	von = wer
	kaliber = kal
	v = d * (720.0 if kal > 60.0 else 560.0)
	global_position = p
	var m := MeshInstance3D.new()
	var c := CapsuleMesh.new()
	c.radius = 0.035 if kal > 60.0 else 0.02
	c.height = 3.2
	m.mesh = c
	m.rotation.x = PI / 2.0
	var s := StandardMaterial3D.new()
	s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	s.albedo_color = Color(4.0, 2.0, 0.7)
	m.material_override = s
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)
	look_at(p + d, Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT)


func _physics_process(dt: float) -> void:
	_alter += dt
	v.y -= 9.81 * dt
	var a := global_position
	var b := a + v * dt
	var hit := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, 1 | 2 | 4 | 8, [von.get_rid()] if is_instance_valid(von) else []))
	if hit.is_empty():
		global_position = b
		if _alter > 5.0:
			queue_free()
		return
	MilEffekt.einschlag(get_parent(), hit.position, hit.normal, kaliber)
	var ziel: Object = hit.collider
	if ziel.has_method("getroffen"):
		ziel.call("getroffen", kaliber, hit.position, v.normalized())
	elif ziel is RigidBody3D and not (ziel as RigidBody3D).freeze:
		(ziel as RigidBody3D).apply_impulse(v.normalized() * kaliber * 6.0, hit.position - (ziel as RigidBody3D).global_position)
	queue_free()
