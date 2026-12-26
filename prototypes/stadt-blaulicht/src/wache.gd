class_name StadtWache
extends BahnhofBau
## Ein Einsatzgebäude (assets/haus/polizei, feuerwehr, krankenhaus) samt Grundstück, Fahrzeugen und Pflanzen als ein versetzbarer Knoten.
## Ursprung = Mitte des Grundstücks auf Straßenhöhe, Front zur Seite +z (im Bauplan -y).
## Aufstellen: var w := StadtWache.new(); ort.add_child(w); w.position = …; w.aufstellen(ort, "polizei")

const LICHT_INNEN := Color(1.0, 0.955, 0.89)
const LICHT_AUSSEN := Color(1.0, 0.90, 0.76)

var autos: Array[Node3D] = []
var aussenlampen: Array[Light3D] = []
var leute: WacheLeute ## Personal und Besucher
var einsatz: Node3D ## Fahrzeug, dessen Blaulicht gerade läuft
var _tore: Array[Dictionary] = []
var _uhren: Array[Dictionary] = []
var _t := 0.0


func aufstellen(place: StadtOrt, file: String, sonden := true) -> void:
	var vorher := place.into
	place.into = self
	load_from(place, file)
	place.row._flush()
	_fahrzeuge()
	_pflanzen()
	place.into = vorher
	_automatik()
	_uhren_finden()
	if sonden:
		for r: Array in data.get("raeume", []):
			_sonde(r)
	if data.has("leute"):
		leute = WacheLeute.new()
		add_child(leute)
		leute.aufstellen(data.leute)
	raster()


## Fugenraster der Fassade am Gebäude ausrichten; nach dem Versetzen erneut aufrufen.
func raster() -> void:
	for g: GeometryInstance3D in find_children("*", "GeometryInstance3D", true, false):
		g.set_instance_shader_parameter("ursprung", global_position)


func load_from(place: StadtOrt, file: String) -> void:
	ort = place
	name = file
	data = JSON.parse_string(FileAccess.get_file_as_string("res://assets/haus/%s.json" % file))
	var root := (load("res://assets/haus/%s.glb" % file) as PackedScene).instantiate() as Node3D
	add_child(root)
	WacheMaterial.dress(root)
	for n: Node3D in root.find_children("*", "Node3D", true, false):
		var k := String(n.name)
		if k.begins_with("muster_"):
			meshes[k.substr(7)] = (n as MeshInstance3D).mesh
			n.queue_free()
			continue
		parts[k] = n
		if n is MeshInstance3D:
			_fest(n as MeshInstance3D, k)
			if not k.begins_with("fest_bau") and k.begins_with("fest_"):
				(n as MeshInstance3D).visibility_range_end = 140.0
	_solid()
	_stacks()
	for n: Dictionary in data.get("namen", []):
		_name(n)
	for t: Dictionary in data.teile:
		_part(t)
	for l: Array in data.lampen:
		_lamp(l)
	for q: Array in data.dinge:
		ort.row._item(q[0], q[1], q[2], q[3], q[4], q[5])


## Der Schriftzug darf auch Farben der Einsatzgebäude tragen.
func _name(n: Dictionary) -> void:
	var mat: String = n.mat
	super(n.merged({"mat": "schrift_weiss"}, true) if WacheMaterial.T.has(mat) else n)
	((get_child(-1) as MeshInstance3D).mesh as TextMesh).material = WacheMaterial.get_mat(mat)


func _part(t: Dictionary) -> void:
	super(t)
	if t.has("offen") and float(t.offen) > 0.0:
		teile[t.n].set_amount(float(t.offen))


func _lamp(l: Array) -> void:
	var aussen: bool = l[5].get("art", "") == "aussen"
	var s := SpotLight3D.new()
	s.rotation.x = -PI / 2.0
	s.position = at([l[0], l[1], l[2]])
	s.spot_range = float(l[4]) * 1.15
	s.spot_angle = 62.0 if aussen else 74.0
	s.spot_angle_attenuation = 0.8
	s.light_energy = float(l[3]) * (2.4 if aussen else 1.5)
	s.light_color = LICHT_AUSSEN if aussen else LICHT_INNEN
	s.light_specular = 0.3
	s.light_size = 0.12
	s.shadow_enabled = float(l[3]) >= 1.8
	s.shadow_bias = 0.05
	s.shadow_normal_bias = 2.0
	s.distance_fade_enabled = true
	s.distance_fade_begin = 70.0 if aussen else 26.0
	s.distance_fade_shadow = 14.0
	s.distance_fade_length = 8.0
	add_child(s)
	lampen.append(s)
	if aussen:
		aussenlampen.append(s)


func _sonde(r: Array) -> void:
	var p := ReflectionProbe.new()
	var a := at([r[0], r[1], r[2]])
	var b := at([r[3], r[4], r[5]])
	p.position = (a + b) / 2.0
	p.size = (b - a).abs() + Vector3(0.16, 0.20, 0.16) # reicht knapp hinter Wände und Boden, sonst spiegeln diese am Rand den Himmel
	p.origin_offset = Vector3(0, minf(1.7, (b.y - a.y) * 0.5) + a.y - p.position.y, 0)
	if r.size() > 7:
		p.origin_offset = at(r[7]) - p.position
	p.box_projection = true
	p.interior = true
	p.ambient_mode = ReflectionProbe.AMBIENT_COLOR
	p.ambient_color = Color(1.0, 0.97, 0.92)
	p.ambient_color_energy = float(r[6]) * 1.7
	p.max_distance = 40.0
	p.blend_distance = 0.06
	add_child(p)


# --- Fahrzeuge und Pflanzen --------------------------------------------------------------------------------------------
func _fahrzeuge() -> void:
	for f: Array in data.get("fahrzeuge", []):
		var o: Dictionary = f[5]
		var a := WacheAuto.neu(f[0])
		add_child(a)
		a.position = at([f[1], f[2], f[3]])
		a.rotation.y = PI + deg_to_rad(f[4]) # im Bauplan zeigt die Front bei 0 Grad nach -y, die Stadtautos schauen nach -z
		autos.append(a)
		var h := Vector3(a.breite, a.hoehe, a.laenge)
		var c := CollisionShape3D.new()
		var s := BoxShape3D.new()
		s.size = h
		c.shape = s
		c.transform = a.transform * Transform3D(Basis.IDENTITY, Vector3(0, h.y / 2.0, 0))
		body.add_child(c)
		if o.get("blaulicht", false) and a.has_method("blaulicht"):
			einsatz = a


func _pflanzen() -> void:
	for p: Array in data.get("pflanzen", []):
		ort.pflanze(p[0], p[1], p[2], p[3], p[4], p[5])


# --- Automatiktüren, Uhren, Blaulicht -------------------------------------------------------------------------------------
func _automatik() -> void:
	for g: String in gruppen:
		var t: Dictionary = gruppen[g][0].get_meta("teil")
		if t.art == "auto":
			_tore.append({"p": at(t.mitte), "teile": gruppen[g], "weit": float(t.get("weit", 3.2)), "zeit": float(t.get("zeit", 0.9))})
			for b: BahnTeil in gruppen[g]:
				b.hint = ""


func _uhren_finden() -> void:
	for k: String in parts:
		if k.begins_with("uhr_") and parts[k] is Node3D:
			_uhren.append({"n": parts[k], "b": (parts[k] as Node3D).transform.basis, "art": k.right(1)})


func _process(dt: float) -> void:
	_t += dt
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	var p := global_transform.affine_inverse() * cam.global_position
	for g in _tore:
		var d := Vector2(p.x - g.p.x, p.z - g.p.z).length()
		var auf := d < float(g.weit) and p.y < 4.0
		if auf != g.get("auf", false):
			g.auf = auf
			for b: BahnTeil in g.teile:
				b.go(1.0 if auf else 0.0, g.zeit)
	if einsatz:
		einsatz.blaulicht(_t, p.distance_to(einsatz.position) < 220.0)
	if absf(p.x) < 90.0 and absf(p.z) < 70.0:
		var t := Time.get_time_dict_from_system()
		var s: float = t.hour * 3600.0 + t.minute * 60.0 + t.second
		for u in _uhren:
			var w: float = {"h": s / 43200.0, "m": s / 3600.0, "s": s / 60.0}.get(u.art, 0.0)
			(u.n as Node3D).transform.basis = (u.b as Basis) * Basis(Vector3.BACK, -w * TAU)
