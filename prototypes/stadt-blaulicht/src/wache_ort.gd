class_name StadtWacheOrt
extends StadtZentrum
## Ein Einsatzgebäude allein zum Begehen: Grundstück in der Mitte, ringsum Straßen und Häuserblöcke im Raster des Zentrums.

@export var bau := "polizei"
@export var felder := Vector2i(1, 1) ## Größe des Grundstücks in Baufeldern (80 x 60 m)
@export var start_bei := Vector3(0.0, -30.0, 0.0) ## Bauplan x, y und Drehung in Grad

@export var nur_haus := false ## ohne Nachbarschaft, für schnelle Prüfbilder der Innenräume

var wache: StadtWache


func _ready() -> void:
	baumart = "ahorn"
	base()
	room_probes = false
	if not nur_haus:
		_umgebung()
	wache = StadtWache.new()
	add_child(wache)
	wache.aufstellen(self, bau)
	_stimmung()
	start(start_bei.x, start_bei.y, 0.05, start_bei.z)
	player.eye.far = 3000.0


func _stimmung() -> void:
	var e: Environment = env.environment
	e.sdfgi_enabled = false
	e.fog_density = 0.0006
	e.ssao_radius = 1.4
	e.ssao_intensity = 2.8
	e.ssil_radius = 5.0
	e.ssil_intensity = 1.0
	e.glow_intensity = 0.25
	e.glow_bloom = 0.0
	e.glow_hdr_threshold = 1.4
	e.adjustment_contrast = 1.10
	sun.light_energy = 3.2
	sun.light_color = Color(1.0, 0.92, 0.80)
	sun.directional_shadow_max_distance = 130.0
	var hoch := deg_to_rad(36)
	sun.look_at_from_position(Vector3(-0.55 * cos(hoch), sin(hoch), 0.835 * cos(hoch)) * 50.0, Vector3.ZERO)


## Straßenraster wie in zentrum.gd: Baufelder 72 x 50 m im Abstand 80 x 60 m. Direkt gegenüber stehen die feinen Fassaden.
func _umgebung() -> void:
	box(-1560, -1560, -1.0, 1560, 1560, -0.15, "asphalt")
	box(-4000, -4000, -3.0, 4000, 4000, -0.5, "rasen")
	var src := (load("res://assets/haus/fern.glb") as PackedScene).instantiate() as Node3D
	_dress(src, false)
	var info := {}
	for d: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://assets/haus/strasse.json")):
		info[d.name] = d
	var names := info.keys()
	var fake := {}
	for i in range(-4 - felder.x, 5 + felder.x):
		for j in range(-4 - felder.y, 5 + felder.y):
			if i >= 0 and i < felder.x and j >= 0 and j < felder.y:
				continue
			var c := Vector2((i - (felder.x - 1) / 2.0) * 80.0, (j - (felder.y - 1) / 2.0) * 60.0)
			box(c.x - 36, c.y - 25, -0.4, c.x + 36, c.y + 25, -0.02, "gehweg", absi(i) < 4 and absi(j) < 4)
			box(c.x - 32, c.y - 9, -0.3, c.x + 32, c.y + 9, 0.0, "rasen", false)
			if i >= -1 and i <= felder.x and j >= -1 and j <= felder.y:
				_nahblock(c, src, info, names)
			else:
				_fernblock(c, fake)
	for key: String in fake:
		var k := key.split("|")
		if k[0] == "baum":
			add_child(StadtFernbaum.stapel(int(k[1]), fake[key], rng))
		else:
			add_child(StadtFernhaus.stapel(k[0], int(k[1]), k[2] == "1", fake[key], rng, k[2] == "1"))
	src.free()
	_strasse()


func _nahblock(c: Vector2, src: Node3D, info: Dictionary, names: Array) -> void:
	var real := {}
	for side: float in [1.0, -1.0]:
		var x := -34.0
		while x < 28.0:
			var n: String = names[rng.randi() % names.size()]
			var w: float = info[n].W
			if x + w > 35.0:
				break
			if not real.has(n):
				real[n] = []
			real[n].append(Transform3D(Basis.IDENTITY, v(c.x + x, c.y - 22, 0)) if side > 0 else Transform3D(Basis(Vector3.UP, PI), v(c.x + x + w, c.y + 22, 0)))
			x += w
	for n: String in real:
		add_child(StadtFernhaus.rueckwand(n, real[n], rng))
		for m: MeshInstance3D in src.find_child("fern_" + n, true, false).get_children():
			for f: Transform3D in real[n]:
				var g := MeshInstance3D.new()
				g.mesh = m.mesh
				g.transform = f * m.transform
				g.lod_bias = 0.35
				g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if m.name.ends_with("_zier") else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
				add_child(g)


## Mittellinien, parkende Autos, Laternen und Bäume rund um das Grundstück.
func _strasse() -> void:
	var bx := felder.x * 40.0
	var by := felder.y * 30.0
	var strich := BoxMesh.new()
	strich.size = Vector3(3.0, 0.004, 0.14)
	strich.material = WacheMaterial.get_mat("farbe_weiss")
	var lagen := []
	for s: float in [-1.0, 1.0]:
		var x := -300.0
		while x < 300.0:
			if absf(fposmod(x - (0.0 if felder.x % 2 else 40.0) + 40.0, 80.0) - 40.0) < 34.0:
				lagen.append(Transform3D(Basis.IDENTITY, v(x, s * by, -0.147)))
			x += 6.0
		var y := -240.0
		while y < 240.0:
			if absf(fposmod(y - (0.0 if felder.y % 2 else 30.0) + 30.0, 60.0) - 30.0) < 23.0:
				lagen.append(Transform3D(Basis(Vector3.UP, PI / 2.0), v(s * bx, y, -0.147)))
			y += 6.0
	add_child(BahnhofBau.stapel(strich, lagen))
	var arten := ["bmw_e30", "skoda_octavia", "skoda_octavia", "mercedes_sprinter"]
	for i in range(-2 * felder.x, 2 * felder.x + 1):
		for s: float in [-1.0, 1.0]:
			if rng.randf() < 0.75:
				var a := StadtStrassenAuto.new(arten[rng.randi() % 4], rng.randi() % 11)
				add_child(a)
				a.position = v(i * 15.0 + rng.randf_range(-3, 3), s * (by + 3.9), -0.15)
				a.rotation.y = s * PI / 2.0
	for i in range(-2 * felder.x, 2 * felder.x + 1):
		for s: float in [-1.0, 1.0]:
			pflanze(["ahorn_strasse_a", "linde_strasse_a", "ahorn_strasse_b"][absi(i) % 3], i * 18.0 + 7.0, s * (by + 6.1), -0.02, rng.randf() * 360.0, rng.randf_range(0.7, 0.9))
			put("street_lamp_01", i * 18.0 - 2.0, s * (by + 5.7), -0.02, 0.0, {"far": true})


func _process(dt: float) -> void:
	cull_lamps()
	super(dt)
