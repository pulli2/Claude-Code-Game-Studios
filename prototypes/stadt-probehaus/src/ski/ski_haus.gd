class_name SkiHaus
extends Node3D
## Haus aus blender/ski/haeuser.py mit Einrichtung, Kollision und Licht. Ursprung: Mitte der Vorderfront auf Schneehöhe, Front nach +z.

const INNEN_WEIT := 60.0 ## Einrichtung ab dieser Entfernung vom Haus ausblenden
var art := ""
var daten := {}
var lampen: Array[OmniLight3D] = []
var _innen: Array[GeometryInstance3D] = []


static func punkt(x: float, y: float, z: float) -> Vector3:
	return Vector3(x, z, -y)


## Fotomodell aus assets/ski/modelle (Poly Haven, CC0).
static func ding(n: String, weit := 45.0) -> Node3D:
	var k := (load("res://assets/ski/modelle/%s/%s.gltf" % [n, n]) as PackedScene).instantiate() as Node3D
	for m: MeshInstance3D in k.find_children("*", "MeshInstance3D", true, false):
		m.visibility_range_end = weit
		m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	return k


static func neu(name_: String) -> SkiHaus:
	var h := SkiHaus.new()
	h.art = name_
	h.name = name_
	return h


func _ready() -> void:
	daten = (JSON.parse_string(FileAccess.get_file_as_string("res://assets/ski/haeuser.json")) as Dictionary)[art]
	for t: String in [art, art + "_innen"]:
		var m := MeshInstance3D.new()
		m.mesh = SkiStoff.netz("haeuser", t)
		m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		add_child(m)
		if t.ends_with("_innen"):
			m.visibility_range_end = INNEN_WEIT + 12.0
			m.lod_bias = 1.6
			_innen.append(m)
		else:
			m.lod_bias = 3.0
		var b := StaticBody3D.new()
		var c := CollisionShape3D.new()
		c.shape = m.mesh.create_trimesh_shape()
		b.add_child(c)
		add_child(b)
	for d: Array in daten.dinge:
		var k := ding(d[0], INNEN_WEIT * 0.5)
		k.position = punkt(d[1], d[2], d[3])
		k.rotation.y = deg_to_rad(d[4])
		k.scale = Vector3.ONE * float(d[5])
		add_child(k)
	for l: Array in daten.lampen:
		var o := OmniLight3D.new()
		o.position = punkt(l[0], l[1], l[2])
		o.omni_range = l[3]
		o.light_energy = l[4]
		o.light_color = Color(1.0, 0.76, 0.48) if art == "huette" else Color(1.0, 0.93, 0.84)
		o.omni_attenuation = 1.3
		o.distance_fade_enabled = true
		o.distance_fade_begin = 40.0
		o.distance_fade_length = 15.0
		o.shadow_enabled = false
		add_child(o)
		lampen.append(o)
	var s := ReflectionProbe.new() # Himmelslicht dringt sonst ungehindert in den Raum
	var m2: Array = daten.masse
	s.size = Vector3(float(m2[0]) * 2.0 - 0.5, float(m2[3]) + 3.4, float(m2[1]) - 0.5)
	s.position = Vector3(0, float(m2[2]) + s.size.y / 2.0, -float(m2[1]) / 2.0)
	s.interior = true
	s.box_projection = true
	s.ambient_mode = ReflectionProbe.AMBIENT_COLOR
	s.ambient_color = Color(1.0, 0.86, 0.70) if art == "huette" else Color(0.92, 0.95, 1.0)
	s.ambient_color_energy = 0.42
	s.max_distance = 40.0
	s.blend_distance = 0.3
	add_child(s)
