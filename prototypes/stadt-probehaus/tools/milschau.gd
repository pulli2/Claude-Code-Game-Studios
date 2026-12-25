extends SceneTree
## Prüfstand für Militärfahrzeuge: godot -s tools/milschau.gd -- <ausgabeordner> <modell> "x,y,z,zx,zy,zz,fov" …
## Rohmodell ohne Fahrwerkslogik; Räder und Ketten legt MilLaufwerk an.
var bild := 0
var out := ""
var cams: Array = []
var cam: Camera3D
var warte := 5


func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[0]
	var name_ := a[1]
	for s: String in a.slice(2):
		cams.append(s.split_floats(","))
	var w := Node3D.new()
	root.add_child(w)
	var e := Environment.new()
	var sky := Sky.new()
	var pm := PanoramaSkyMaterial.new()
	pm.panorama = load("res://assets/hdri/sky.hdr")
	sky.sky_material = pm
	e.background_mode = Environment.BG_SKY
	e.sky = sky
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.tonemap_exposure = 1.15
	e.ssao_enabled = true
	e.ssao_radius = 0.5
	e.adjustment_enabled = true
	e.adjustment_contrast = 1.06
	e.adjustment_saturation = 1.04
	var we := WorldEnvironment.new()
	we.environment = e
	w.add_child(we)
	var sun := DirectionalLight3D.new()
	sun.light_energy = 2.6
	sun.light_color = Color(1, 0.93, 0.82)
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 60
	w.add_child(sun)
	sun.look_at_from_position(Vector3(-20, 34, -26), Vector3.ZERO)
	var b := MeshInstance3D.new()
	var pl := PlaneMesh.new()
	pl.size = Vector2(200, 200)
	b.mesh = pl
	var bm := StandardMaterial3D.new()
	bm.uv1_scale = Vector3(60, 60, 1)
	bm.albedo_texture = load("res://assets/textures/clean_asphalt/diff.jpg")
	bm.normal_enabled = true
	bm.normal_texture = load("res://assets/textures/clean_asphalt/nor.jpg")
	bm.roughness_texture = load("res://assets/textures/clean_asphalt/arm.jpg")
	bm.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
	pl.material = bm
	w.add_child(b)
	cam = Camera3D.new()
	w.add_child(cam)
	var i := 0
	for n: String in name_.split(","): # mehrere Fahrzeuge stehen alle 12 m nebeneinander
		var f := MilFahrzeug.new()
		f.laden(n)
		f.position.x = i * 12.0
		w.add_child(f)
		for k: String in OS.get_environment("AUF").split(",", false):
			if f.info.get("luken", {}).has(k):
				f.luke_sofort(k, 1.0)
		i += 1


func _process(_d: float) -> bool:
	bild += 1
	if bild < 6:
		cam.look_at_from_position(Vector3(cams[0][0], cams[0][1], cams[0][2]), Vector3(cams[0][3], cams[0][4], cams[0][5]))
		return false
	var i := (bild - 6) / warte
	if i >= cams.size():
		return true
	var c: PackedFloat64Array = cams[i]
	cam.fov = c[6]
	cam.look_at_from_position(Vector3(c[0], c[1], c[2]), Vector3(c[3], c[4], c[5]))
	if (bild - 5) % warte == 0:
		root.get_texture().get_image().save_jpg("%s_%d.jpg" % [out, i], 0.9)
	return false
