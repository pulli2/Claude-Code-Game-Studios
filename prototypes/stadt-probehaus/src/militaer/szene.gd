extends StadtOrt
## Der Stützpunkt allein, mit Spieler und Tageszeit: godot res://src/militaer.tscn
var stuetzpunkt: MilStuetzpunkt
var zeit: StadtTageszeit


func _ready() -> void:
	base()
	start(178.0, 0.0, 0.05, 90.0)
	zeit = StadtTageszeit.new(self)
	add_child(zeit)
	var wiese := MeshInstance3D.new() # Umland der Einzelszene; in der Karte liegt hier das Gelände des Straßennetzes
	var p := PlaneMesh.new()
	p.size = Vector2(3000, 3000)
	var gras := StandardMaterial3D.new()
	gras.albedo_texture = StadtMaterials.tex("leafy_grass", "diff")
	gras.albedo_color = Color(0.72, 0.80, 0.62)
	gras.uv1_scale = Vector3(1000, 1000, 1)
	gras.roughness = 0.95
	p.material = gras
	wiese.mesh = p
	wiese.position.y = -0.2
	add_child(wiese)
	stuetzpunkt = MilStuetzpunkt.new()
	add_child(stuetzpunkt)
	stuetzpunkt.bauen(zeit)
	((env.environment.sky as Sky).sky_material as ShaderMaterial).set_shader_parameter("boden_licht", 0.9)
	env.environment.ambient_light_energy = 2.4
	zeit.stelle(zeit.stunde)
	env.environment.sdfgi_enabled = false
	env.environment.fog_density = 0.0006
	player.eye.far = 4500.0


## Die Figur kann hier alle Fahrzeuge benutzen.
func start(x: float, y: float, z := 0.05, deg := 0.0) -> void:
	player = BahnSpieler.new()
	add_child(player)
	player.position = v(x, y, z)
	player.rotation.y = deg_to_rad(deg)
	player.eye.attributes = _exposure()
