class_name MilSoldaten
extends StadtPassanten
## Soldaten des Stützpunkts: die Personen der Stadt im Feldanzug, auf Wunsch mit Helm, Weste und Gewehr.

const TRUPPE := ["m_pulli", "m_shirt", "m_hemd", "m_sakko"]
const FERN := 130.0 ## ab hier steht das Skelett still

static var _uniform := {}
static var _tarn: Texture2D
static var _mass := {} ## Person -> [Kopfmitte, Brustmitte]

var stehende: Array[Node3D] = []
var _teile := {} ## Name -> Netz aus waffen.glb


func _init() -> void:
	var g := (load("res://assets/militaer/waffen.glb") as PackedScene).instantiate()
	for n: String in ["helm", "muetze", "weste", "gewehr"]:
		_teile[n] = (g.find_child(n, true, false) as MeshInstance3D).mesh
	g.free()


static func _tarnbild() -> Texture2D:
	if _tarn == null:
		var n := FastNoiseLite.new()
		n.seed = 8
		n.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		n.frequency = 0.022
		n.fractal_octaves = 3
		n.fractal_gain = 0.42
		var b := n.get_seamless_image(512, 512)
		b.generate_mipmaps()
		_tarn = ImageTexture.create_from_image(b)
	return _tarn


static func _soldatenstoff(n: String, helm: bool) -> Material:
	var key := n + str(helm)
	if _uniform.has(key):
		return _uniform[key]
	var m: Material
	if n.begins_with("kleid"):
		var k := ShaderMaterial.new()
		k.shader = load("res://src/shaders/uniform.gdshader")
		k.set_shader_parameter("t_farbe", _bild(n + ".jpg"))
		k.set_shader_parameter("t_form", _bild(n + "_n.jpg"))
		k.set_shader_parameter("t_gewebe", load("res://assets/textures/rough_linen/nor.jpg"))
		k.set_shader_parameter("t_tarn", _tarnbild())
		var b := _bild(n + ".jpg").get_image()
		b.decompress()
		b.resize(1, 1, Image.INTERPOLATE_TRILINEAR)
		var c := b.get_pixel(0, 0).srgb_to_linear()
		k.set_shader_parameter("mittel", maxf(0.02, (c.r + c.g + c.b) / 3.0))
		m = k
	elif helm and n.begins_with("haar"): # liegt unter dem Helm
		var s := ShaderMaterial.new()
		s.shader = Shader.new()
		s.shader.code = "shader_type spatial;\nvoid vertex() { VERTEX = vec3(0.0, 1.0, 0.0); }\n"
		m = s
	else:
		var o := stoff(n).duplicate() as StandardMaterial3D
		o.subsurf_scatter_enabled = false # braucht sonst je Figur viel Grafikspeicher
		if n.begins_with("schuh"):
			o.albedo_color = Color(0.16, 0.13, 0.10)
			o.roughness = 0.6
		m = o
	_uniform[key] = m
	return m


## Mitte von Kopf und Brust in der Ruhelage, aus dem Hautnetz gemessen.
static func _masse(art: String, s: Node3D) -> Array:
	if _mass.has(art):
		return _mass[art]
	var oben := 0.0
	var p := PackedVector3Array()
	for m: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			if m.mesh.surface_get_material(i) and m.mesh.surface_get_material(i).resource_name.begins_with("haut"):
				p = m.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]
	for q in p:
		oben = maxf(oben, q.y)
	var k := AABB()
	for q in p:
		if q.y > oben - 0.13:
			k = AABB(q, Vector3.ZERO) if k.size == Vector3.ZERO and k.position == Vector3.ZERO else k.expand(q)
	_mass[art] = [Vector3(0, oben, k.get_center().z), oben, k.size]
	return _mass[art]


func soldat(art: String, bewegung: String, teile: Array, ab := 0.0) -> Node3D:
	var s := person(art, bewegung, Color.WHITE, ab)
	var helm := "helm" in teile
	var bedeckt := helm or art != "m_sakko" # einer geht barhäuptig
	var masse := _masse(art, s)
	for m: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
		m.visibility_range_end = 170.0
		for i in m.mesh.get_surface_count():
			var alt := m.mesh.surface_get_material(i)
			if alt and alt.resource_name != "": # das Telefon bleibt, wie es ist
				m.set_surface_override_material(i, _soldatenstoff(alt.resource_name, bedeckt))
	var sk := s.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	var gr: float = masse[1] / 1.78
	var kopf: Vector3 = masse[0]
	if helm:
		_dran(sk, "head", "helm", Transform3D(Basis(Vector3.RIGHT, -0.06).scaled(Vector3.ONE * 1.02), kopf + Vector3(0, -0.105, -0.004)))
	elif bedeckt:
		_dran(sk, "head", "muetze", Transform3D(Basis(Vector3.RIGHT, -0.05), kopf + Vector3(0, -0.085, -0.002)))
	var brust := sk.get_bone_global_rest(sk.find_bone("spine02")).origin
	brust = Vector3(0, masse[1] * 0.735, sk.get_bone_global_rest(sk.find_bone("spine01")).origin.z + 0.02)
	if "weste" in teile:
		_dran(sk, "spine02", "weste", Transform3D(Basis.from_scale(Vector3(1.10, 1.0, 1.0) * gr), brust))
	if "gewehr" in teile: # quer vor der Brust am Riemen, Mündung nach unten
		var b := Basis(Vector3.BACK, deg_to_rad(-38.0)) * Basis(Vector3.UP, deg_to_rad(90.0))
		_dran(sk, "spine02", "gewehr", Transform3D(b, brust + Vector3(0.07, -0.02, 0.240 if "weste" in teile else 0.19)))
	return s


func _dran(sk: Skeleton3D, knochen: String, teil: String, t: Transform3D) -> void:
	var a := BoneAttachment3D.new()
	sk.add_child(a)
	a.bone_name = knochen
	var m := MeshInstance3D.new()
	m.mesh = _teile[teil]
	m.transform = sk.get_bone_global_rest(sk.find_bone(knochen)).affine_inverse() * t
	m.visibility_range_end = 120.0
	a.add_child(m)
	MilMaterial.anlegen(a)


func posten(art: String, bewegung: String, ort: Vector3, deg: float, teile: Array) -> Node3D:
	var s := soldat(art, bewegung, teile, fposmod(ort.x * 0.37 + ort.z * 0.61, 1.0))
	s.position = ort
	s.rotation.y = deg_to_rad(deg)
	_koerper(s, 0.26, 1.75)
	stehende.append(s)
	return s


## Streife auf einem Weg; dieselbe Lauflogik wie bei den Passanten der Stadt.
func streife(art: String, punkte: PackedVector3Array, anfang: float, teile: Array, kreis := false, eile := 1.0) -> void:
	var w := geht(art, punkte, anfang, kreis, 0.45)
	var alt := w.node as Node3D
	var neu := soldat(art, "gehen", teile, fposmod(anfang * 7.3, 1.0))
	neu.transform = alt.transform
	_koerper(neu, 0.25, 1.75)
	alt.free()
	w.node = neu
	w.spieler = neu.find_children("*", "AnimationPlayer", true, false)[0]
	w.eile = eile


func _process(dt: float) -> void:
	super(dt)
	var cam := get_viewport().get_camera_3d()
	if cam == null or stehende.is_empty():
		return
	for q in 8: # reihum, das reicht
		var s := stehende[(_takt * 8 + q) % stehende.size()]
		(s.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer).active = cam.global_position.distance_squared_to(s.global_position) < FERN * FERN
