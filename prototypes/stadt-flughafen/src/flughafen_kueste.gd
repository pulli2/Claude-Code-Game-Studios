class_name StadtFlughafenKueste
extends Node3D
## Sandstrand mit Brandung neben der Startbahn des Strandflughafens, für die Szene mit dem Straßennetz. Form und Höhe der
## Küste kommen aus src/kueste.gd, damit beide Szenen dieselbe Wasserlinie haben. Weltkoordinaten; hier x wie die Karte, y = -z.

const BREIT := 84.0 ## vom Wasser bis unter die Wiese
const HELL := 0.22 ## Belichtung am Flughafen: heller Sand und Beton überstrahlen sonst
const MITTE := -2100.0 ## y, um die das Meer am feinsten ist


var spieler: StadtPlayer
var _normal := 0.0


func _ready() -> void:
	var sand := StadtGelaende.sandstoff()
	var y0 := -float(StadtFlughafenWelt.KUESTE[1])
	var y1 := -float(StadtFlughafenWelt.KUESTE[0])
	var n := 6
	for i in n: # Abschnitte, damit nur Sichtbares gezeichnet wird
		_sand(lerpf(y0, y1, i / float(n)), lerpf(y0, y1, (i + 1) / float(n)), sand)
	_meer()
	_duenen(y0, y1)


func _process(_dt: float) -> void:
	if not is_instance_valid(spieler):
		return
	var a := spieler.eye.attributes as CameraAttributesPractical
	if _normal == 0.0:
		_normal = a.auto_exposure_scale
	var p := StadtFlughafenWelt.ort(spieler.global_position.x, spieler.global_position.z)
	var weg := p.distance_to(p.clamp(Vector2(-900, 0), Vector2(700, 700)))
	var innen := smoothstep(0.0, 5.0, minf(minf(p.y, 34.0 - p.y), 42.0 - absf(p.x))) # in der Halle etwas heller
	a.auto_exposure_scale = lerpf(lerpf(HELL, 0.31, innen), _normal, smoothstep(100.0, 700.0, weg))


## Höhe des Sandes: Strand der Stadt, landeinwärts taucht er unregelmäßig unter die Wiese.
static func hoehe(x: float, y: float) -> float:
	var d := x - StadtKueste.bucht(y)
	var rand := smoothstep(50.0, 84.0, d + 16.0 * StadtKueste.rausch(x, y, 0.35))
	var enden := smoothstep(0.0, 60.0, minf(y + float(StadtFlughafenWelt.KUESTE[1]), -float(StadtFlughafenWelt.KUESTE[0]) - y))
	var h := StadtKueste.land(x, y) + maxf(0.0, StadtKueste.rausch(x, y, 1.0) + 0.1) * 0.7 * smoothstep(24.0, 40.0, d) + 0.10
	return h - 0.9 * rand - 0.5 * (1.0 - enden)


func _sand(a: float, b: float, stoff: Material) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var nu := ceili((b - a) / 2.5)
	var nv := 56
	for i in nu + 1:
		var y := lerpf(a, b, i / float(nu))
		var x0 := StadtKueste.bucht(y) - 34.0
		for j in nv + 1:
			var x := x0 + (BREIT + 34.0) * j / float(nv)
			st.set_uv(Vector2(x, -y))
			st.set_color(Color(clampf((x - StadtKueste.ufer(y) + 8.0) / 32.0, 0.0, 1.0), 0, 0))
			st.add_vertex(StadtKueste.v(x, y, hoehe(x, y)))
	for i in nu:
		for j in nv:
			var k := i * (nv + 1) + j
			for q: int in [k, k + nv + 1, k + 1, k + 1, k + nv + 1, k + nv + 2]:
				st.add_index(q)
	st.generate_normals()
	st.generate_tangents()
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	m.material_override = stoff
	m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	add_child(m)
	var form := m.mesh.create_trimesh_shape()
	form.backface_collision = true
	var c := CollisionShape3D.new()
	c.shape = form
	var s := StaticBody3D.new()
	s.add_child(c)
	add_child(s)


func _meer() -> void:
	var tiefe := func(l: float, z: float) -> float: return StadtKueste.land(z, l + MITTE) - StadtKueste.WASSER + StadtGelaende.PEGEL
	var ufer := func(l: float) -> float: return StadtKueste.ufer(l + MITTE)
	var bucht := func(l: float) -> float: return StadtKueste.bucht(l + MITTE)
	var xs := PackedFloat32Array([0.0])
	while xs[-1] < 3000.0:
		var a := xs[-1]
		xs.append(a + (1.0 if a < 200.0 else 2.0 if a < 500.0 else 5.0 if a < 900.0 else 60.0))
	var meer := StadtGelaende.meer(Rect2(-1900, -1400, 3800, 1400), tiefe, ufer, xs, 4300.0, bucht)
	meer.transform = Transform3D(Basis(Vector3.UP, PI / 2.0), Vector3(0, StadtKueste.WASSER, -MITTE))
	add_child(meer)
	var fern := MeshInstance3D.new() # Wasser bis zum Horizont, vom Flugzeug aus zu sehen
	var flaeche := PlaneMesh.new()
	flaeche.size = Vector2(42000, 70000)
	fern.mesh = flaeche
	var stoff := StandardMaterial3D.new()
	stoff.albedo_color = Color(0.030, 0.085, 0.120)
	stoff.roughness = 0.35
	fern.material_override = stoff
	fern.position = Vector3(-25400, StadtKueste.WASSER - 0.7, 0)
	fern.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	fern.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	add_child(fern)


## Dünengras am Rand der Wiese und einzelne Palmen, je Abschnitt ein Stapel.
func _duenen(y0: float, y1: float) -> void:
	if not ResourceLoader.exists("res://src/pflanzen.gd"):
		return
	var r := RandomNumberGenerator.new()
	r.seed = 17
	var lagen := {}
	for i in 2600:
		var palme := i % 20 == 0
		var y := r.randf_range(y0 + 40.0, y1 - 40.0)
		var x := StadtKueste.bucht(y) + (r.randf_range(38.0, 80.0) if not palme else r.randf_range(46.0, 74.0))
		if not palme and StadtKueste.rausch(x, y, 1.4) < -0.05:
			continue
		var art: String = ["kokospalme_a", "kokospalme_b", "kokospalme_c"][r.randi() % 3] if palme else ["strandhafer_a", "strandhafer_b", "strandhafer_c"][r.randi() % 3]
		var k := "%s|%d" % [art, floori(y / 150.0)]
		var h := maxf(hoehe(x, y), -0.02)
		lagen.get_or_add(k, []).append(Transform3D(Basis(Vector3.UP, r.randf() * TAU).scaled(Vector3.ONE * r.randf_range(0.8, 1.3)), StadtKueste.v(x, y, h - 0.06)))
	for k: String in lagen:
		var palme := k.begins_with("kokos")
		var netze: Array = StadtPflanzen.netze(k.get_slice("|", 0))
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = netze[1]
		mm.instance_count = lagen[k].size()
		for i in mm.instance_count:
			mm.set_instance_transform(i, lagen[k][i])
		var g := MultiMeshInstance3D.new()
		g.multimesh = mm
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if palme else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		g.visibility_range_end = 1600.0 if palme else 330.0
		add_child(g)
