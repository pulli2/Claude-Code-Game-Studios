class_name StadtFlughafen
extends StadtZentrum
## Flughafen der Stadt: Terminal vom Vorplatz bis zu den Gates, Vorfeld, Tower, Hangar, Feuerwache und eine 3,2 km lange Bahn.
## Fünf Flugzeuge stehen frei: einsteigen, hinsetzen, selbst fliegen. Alles Bedienbare läuft über E.

## true: Teil einer größeren Welt. Dann ohne eigene Sonne, eigenen Himmel, Umland und Spielfigur; die Welt ruft uebernimm() auf.
@export var eingebettet := false
var seite := -1.0 ## Platzrunde: -1 links, 1 rechts der Startbahn (in Startrichtung)
var aufsetz := 300.0 ## Zielpunkt der Landung hinter der Schwelle (m)
var gleit := 0.0524 ## Gleitwinkel als Steigung; über Hügel hinweg steiler

# Lageplan in Koordinaten des Flughafens: x entlang der Fassade, y zum Vorfeld. _plan() setzt ihn, danach bleibt er fest.
var bau_dateien := ["terminal", "vorfeld"]
var bahn_y := 370.0
var bahn_0 := -500.0
var bahn_l := 3200.0
var rollweg_y := 185.0
var quer: Array[float] = [-460.0, 1100.0, 2640.0]
var zubringer: Array[float] = [92.0, -96.0] ## Vorfeld zum Rollweg: ankommend, abgehend
var leitlinie_y := 128.0 ## Rollleitlinie des Vorfelds
var beton: Array[Rect2] = [Rect2(-168, 46, 308, 104), Rect2(66.2, 0, 73.8, 46)] ## Vorfeldflächen
var turm := Vector2(96.0, 24.0)
var turm_h := 32.0
## Flugzeug, x, y der Nase, Drehung (180 = Nase zum Terminal). Stand n gehört zu Gate n + 1.
var staende := [["gross", 40.0, 64.0, 180.0], ["mittel", -14.0, 60.0, 180.0], ["regio", -44.0, 60.0, 180.0], ["klein", -68.0, 62.0, 180.0], ["klein", -135.0, 88.0, 0.0]]
var hangar_stand := 4
var eigene := -1 ## so viele Stände haben beim Start ein Flugzeug, die übrigen sind für Gäste frei; -1 = alle
var bahn_name := "09"
var umriss := Rect2(-66, 0, 132, 46) ## Terminal auf dem Radarschirm
var raumlicht := Color(0.92, 0.96, 1.0) ## Grundlicht hoher Räume
var frisch := 0.0 ## 1 = sattes Gras rund um die Bahn
var horizont := Transform3D.IDENTITY ## Lage der Stadt in der Ferne, wenn der Flughafen allein läuft
var fahrzeuge := [["schlepper", 10.0, 72.0, 180.0], ["tankwagen", 82.0, 92.0, 0.0], ["foerderband", -4.0, 84.0, 90.0], ["gepaeckschlepper", 22.0, 58.5, 90.0], ["feuerwehr", 115.5, 79.0, 0.0]]
var koffer := [[-6.0, 10.4, 0], [-10.0, 9.0, 1], [6.8, 10.2, 2], [25.4, 11.4, 3], [-25.0, 9.4, 4], [-3.2, 3.4, 0], [14.0, 9.2, 5]] ## x, y, Art

var haus: FlughafenBau
var feld: FlughafenBau
var tafel: FlughafenTafel
var spieler: FlugSpieler
var flotte: Array[Flugzeug] = []
var wagen: Dictionary = {} ## Fahrzeuge nach Name
var bordkarte := 0 ## Gate der gezogenen Bordkarte, 0 = keine
var waage := {} ## Schalter -> kg
var _tree: ArrayMesh
var _fern: Array[ArrayMesh] = []
var _grove_n := 0
var _striche: Array[Rect2] = []
var tor_licht := {} ## Torsonde -> Restzeit
var band_an: Array[bool] = [true, true]
var treppe_an: Array[bool] = [true, true]
var hangar_offen := false
var fluege := [
	{"zeit": "14:05", "flug": "LM 600", "ziel": "Paris", "gate": 1, "schalter": "1-10", "linie": "Lumière", "typ": "L-600   62 m   4 Triebwerke"},
	{"zeit": "14:20", "flug": "CR 200", "ziel": "Nice", "gate": 2, "schalter": "11-15", "linie": "Corail", "typ": "C-200   38 m   2 Triebwerke"},
	{"zeit": "14:35", "flug": "AZ 50", "ziel": "Annecy", "gate": 3, "schalter": "16-20", "linie": "Alizé", "typ": "R-50   27 m   2 Propeller"},
	{"zeit": "14:50", "flug": "BG 9", "ziel": "Rundflug", "gate": 4, "schalter": "16-20", "linie": "Bourgogne", "typ": "B-9   14 m   1 Propeller"},
	{"zeit": "15:30", "flug": "LM 612", "ziel": "Montréal", "gate": 0, "schalter": "1-10", "linie": "Lumière", "typ": ""},
	{"zeit": "16:10", "flug": "CR 214", "ziel": "Bordeaux", "gate": 0, "schalter": "11-15", "linie": "Corail", "typ": ""},
]
var _clock := 0.0
var _doors := {} ## Gruppe -> {teile, mitte, a, sperre, braucht}
var _bridges := {} ## Gate -> {a (0..1), ziel, d, sperre}
var _steps: Array[MultiMesh] = []
var _belt_plates: Array[MultiMesh] = []
var _belt_items: Array[Dictionary] = [] ## {node, band, s}
var _belt_run: Array[float] = [0.0, 0.0]
var _step_run: Array[float] = [0.0, 0.0]
var _bags: Array[RigidBody3D] = []
var _travel: Array[Dictionary] = [] ## Koffer auf dem Weg vom Schalter
var _trays: Array[Dictionary] = []
var _lift := false
var _treppen := {} ## Flugzeug -> fahrbare Treppe
var _ramps := {} ## Flugzeug -> Kollision der eigenen Treppe
var _mast: Array[OmniLight3D] = []
var _feet: StaticBody3D


## Kontrast statt Einheitslicht: Kontaktschatten, gezügeltes Leuchten, wärmere Sonne.
func _mood() -> void:
	var e := env.environment
	e.ssao_radius = 1.6
	e.ssao_intensity = 3.2
	e.ssao_power = 1.7
	e.ssil_radius = 6.0
	e.ssil_intensity = 1.1
	e.ssr_max_steps = 96
	e.ssr_fade_in = 0.12
	e.ssr_depth_tolerance = 0.4
	e.glow_intensity = 0.16
	e.glow_bloom = 0.0
	e.glow_hdr_threshold = 1.6
	e.adjustment_contrast = 1.13
	e.adjustment_saturation = 1.10
	sun.light_color = Color(1.0, 0.90, 0.76) # später Nachmittag: die Sonne reicht unter dem Vordach bis in die Halle
	sun.light_energy = 3.6
	var up := deg_to_rad(27)
	sun.look_at_from_position(Vector3(-0.74 * cos(up), sin(up), 0.673 * cos(up)) * 50.0, Vector3.ZERO)
	for m: MeshInstance3D in find_children("*glas*", "MeshInstance3D", true, false):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## Spiegelsonden mit eigenem Raumlicht: innen kommt das Licht von Fenstern, Oberlicht und Lampen statt gleichmäßig vom Himmel.
func _probes() -> void:
	for i in 6: # Halle und Gateebene unter dem Dach
		var x := -66.0 + i * 22.0
		_room(x, 0.1, 0.02, x + 22.0, 21.9, 13.6, 0.70, 3.5)
		_room(x, 22.1, 5.0, x + 22.0, 45.9, 13.2, 0.66, 3.5)
	for q: Array in [[-65.9, -14.0], [-14.0, 12.0], [23.4, 65.9]]: # Erdgeschoss hinter der Kontrolle
		_room(q[0], 20.1, 0.02, q[1], 45.9, 4.5, 0.72, 1.5)


func _room(x0: float, y0: float, z0: float, x1: float, y1: float, z1: float, light: float, eye_z: float) -> void:
	var p := ReflectionProbe.new()
	p.position = (v(x0, y0, z0) + v(x1, y1, z1)) / 2.0
	p.size = (v(x1, y1, z1) - v(x0, y0, z0)).abs() + Vector3(1.0, 0.1, 0.1)
	p.origin_offset = Vector3(0, z0 + eye_z - p.position.y, 0)
	p.box_projection = true
	p.ambient_mode = ReflectionProbe.AMBIENT_COLOR
	p.ambient_color = raumlicht if z1 > 5.0 else Color(1.0, 0.94, 0.86) # unten warmes Deckenlicht
	p.ambient_color_energy = light
	p.max_distance = 140.0
	p.enable_shadows = true
	p.blend_distance = 0.8
	add_child(p)


func _ready() -> void:
	_plan()
	base()
	room_probes = false
	# Die Halle ist 130 m lang und fast ganz aus Glas: das Raster der dynamischen Lichtrechnung lässt sie dunkel und kostet
	# viel Bildrate. Hier tragen Himmelslicht und die eigenen Lampen den Raum.
	if eingebettet:
		for n: Node in [env, sun]:
			remove_child(n)
			n.queue_free()
	else:
		env.environment.sdfgi_enabled = false
		env.environment.fog_density = 0.00007
		env.environment.fog_aerial_perspective = 0.75
		sun.directional_shadow_max_distance = 170.0
	_grounds()
	_rasen()
	haus = FlughafenBau.new()
	add_child(haus)
	haus.load_from(self, bau_dateien[0])
	feld = FlughafenBau.new()
	add_child(feld)
	feld.load_from(self, bau_dateien[1])
	_ranges()
	_names()
	if not eingebettet:
		_mood()
	_probes()
	_doors_setup()
	_buttons()
	_moving_setup()
	_bridges_setup()
	_fleet()
	_vehicles()
	_luggage()
	if not eingebettet:
		_outside_city()
	row._flush()
	_shadow_diet()
	if not eingebettet:
		_player_setup()
	tafel = FlughafenTafel.new()
	add_child(tafel)
	var screens := haus.parts.duplicate()
	screens.merge(feld.parts)
	tafel.setup(self, screens)


## Andere Flughäfen setzen hier ihren Lageplan.
func _plan() -> void:
	pass


## Name auf Schildern, Automaten und in Ansagen.
func titel() -> String:
	return FlugOrt.flughafen()


# --- Schnittstelle für Welt und Flugverkehr ------------------------------------------------------------------
## Ort eines Knotens in Koordinaten des Flughafens.
func _hier(n: Node3D) -> Vector3:
	return to_local(n.global_position)


## Startbahn in Weltkoordinaten: pos Schwelle auf der Mittellinie, dir Startrichtung, len Länge, side Seite der Platzrunde.
func bahn_welt() -> Dictionary:
	return {"pos": to_global(v(bahn_0, bahn_y, 0)), "dir": (global_basis * Vector3.RIGHT).normalized(), "len": bahn_l, "side": seite, "ziel": aufsetz, "gleit": gleit}


func stand_welt(i: int) -> Transform3D:
	return global_transform * stand(i)


## Weg vom Stand zur Startbahn, ab der Rollleitlinie nach dem Zurückschieben. Die letzten Punkte zeigen in Startrichtung.
func rollweg_welt(i: int) -> PackedVector3Array:
	var x: float = staende[i][1]
	var aus: float = zubringer[1]
	return _weg_welt([Vector2(x, leitlinie_y), Vector2(aus, leitlinie_y), Vector2(aus, rollweg_y), Vector2(quer[0], rollweg_y), Vector2(quer[0], bahn_y), Vector2(quer[0] + 70.0, bahn_y)])


## Weg von der Bahn zum Stand: große Flugzeuge verlassen die Bahn am Ende, die übrigen an der mittleren Ausfahrt.
func abrollweg_welt(i: int) -> PackedVector3Array:
	var x: float = staende[i][1]
	var lang: bool = staende[i][0] == "gross" or aufsetz > 800.0 or staende[i][0] == "mittel" and quer[1] - bahn_0 < 1200.0
	var ab: float = quer[2] if lang else quer[1]
	var rein: float = zubringer[0]
	return _weg_welt([Vector2(ab - 70.0, bahn_y), Vector2(ab, bahn_y), Vector2(ab, rollweg_y), Vector2(rein, rollweg_y), Vector2(rein, leitlinie_y), Vector2(x, leitlinie_y), Vector2(x, -stand(i).origin.z)])


## Rundet die Ecken eines Linienzugs und liefert Weltpunkte.
func _weg_welt(ecken: Array[Vector2]) -> PackedVector3Array:
	var out := PackedVector3Array()
	for i in ecken.size():
		var p := ecken[i]
		if i == 0 or i == ecken.size() - 1:
			out.append(to_global(v(p.x, p.y, 0)))
			continue
		var a := ecken[i - 1] - p
		var b := ecken[i + 1] - p
		var r := minf(40.0, minf(a.length(), b.length()) * 0.48)
		for k in 9:
			var t := k / 8.0
			var q := (p + a.normalized() * r).bezier_interpolate(p + a.normalized() * r * 0.45, p + b.normalized() * r * 0.45, p + b.normalized() * r, t)
			out.append(to_global(v(q.x, q.y, 0)))
	return out


func stand_anzahl() -> int:
	return staende.size()


func stand_art(i: int) -> String:
	return staende[i][0]


## Macht ein Flugzeug abflugbereit: Türen zu, Treppe und Brücke weg. startklar() meldet, wann das erledigt ist.
func abfertigen(p: Flugzeug) -> void:
	_ready_to_go(p)


func startklar(p: Flugzeug) -> bool:
	if _treppen.has(p) or p.doors.any(func(t: FlugTeil) -> bool: return t.amount > 0.02):
		return false
	var i := flotte.find(p)
	return not _bridges.has(i + 1) or _bridges[i + 1].a < 0.02


## Ein Flugzeug steht wieder: am eigenen Gate kommt die Brücke heran.
func angekommen(p: Flugzeug) -> void:
	var i := flotte.find(p)
	if i >= 0 and _bridges.has(i + 1) and at_stand(i):
		_bridges[i + 1].ziel = 1.0


## Gibt dem Flughafen die Spielfigur der Welt.
func uebernimm(p: FlugSpieler) -> void:
	spieler = p
	player = p
	spieler.bahn = bahn_welt()
	FlugAnzeige.runway = bahn_welt()
	if not spieler.took_off_controls.is_connected(_ready_to_go):
		spieler.took_off_controls.connect(_ready_to_go)
		spieler.skip_wanted.connect(_skip)


# --- Gelände ------------------------------------------------------------------------------------------------
var _belaege := {}


## Belag im Freien, je Flughafen einer: der Shader kennt damit Lage und Plan der Flächen.
func _belag(n: String) -> Material:
	if not FlugMaterial.T.get(n, {}).has("aussen"):
		return FlugMaterial.get_mat(n)
	if not _belaege.has(n):
		var m := FlugMaterial.get_mat(n).duplicate() as ShaderMaterial
		_plan_an(m)
		_belaege[n] = m
	return _belaege[n]


func _plan_an(m: ShaderMaterial) -> void:
	m.set_shader_parameter("ort", Projection(global_transform.affine_inverse()))
	m.set_shader_parameter("frisch", frisch)
	m.set_shader_parameter("fl_bahn", Vector4(bahn_0 - 60.0, bahn_y - 30.0, bahn_0 + bahn_l + 60.0, bahn_y + 30.0))
	m.set_shader_parameter("fl_weg", Vector4(quer[0] - 14.0, rollweg_y - 14.0, quer[2] + 14.0, rollweg_y + 14.0))
	m.set_shader_parameter("fl_quer", Vector3(quer[0], quer[1], quer[2]))
	m.set_shader_parameter("fl_zu", Vector3(zubringer[0], zubringer[1], beton[0].end.y))
	var list := PackedVector4Array()
	for r: Rect2 in beton + _wege():
		list.append(Vector4(r.position.x, r.position.y, r.end.x, r.end.y))
	m.set_shader_parameter("fl_zahl", list.size())
	list.resize(14)
	m.set_shader_parameter("fl_flaechen", list)
	var x := Vector4.ONE * 9999.0
	var y := Vector4.ZERO
	var w := Vector4.ONE
	for i in mini(4, staende.size()):
		if i != hangar_stand:
			x[i] = staende[i][1]
			y[i] = float(staende[i][2]) + {"gross": 7.0, "mittel": 4.0, "regio": 2.5, "klein": -2.0}[staende[i][0]]
			w[i] = {"gross": 5.2, "mittel": 3.6, "regio": 2.6, "klein": 1.3}[staende[i][0]]
	m.set_shader_parameter("st_linie", x)
	m.set_shader_parameter("st_bug", y)
	m.set_shader_parameter("st_spur", w)


## Befestigte Flächen neben Bahn, Rollweg und Vorfeld.
func _wege() -> Array[Rect2]:
	return [Rect2(-90, -12.2, 180, 12.2), Rect2(-66.4, -1, 132.8, 48), Rect2(66, -1, 22, 13), Rect2(-300, -22, 600, 10), Rect2(-70, -62, 140, 41), Rect2(-9, -640, 18, 579), Rect2(-1260, -2060, 2520, 1420)]


## Ebene Fläche ohne Dicke, Material nach Weltlage.
func _plate(x0: float, y0: float, x1: float, y1: float, z: float, mat: String) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	var p := PlaneMesh.new()
	p.size = Vector2(x1 - x0, y1 - y0)
	m.mesh = p
	m.position = v((x0 + x1) / 2.0, (y0 + y1) / 2.0, z)
	m.material_override = _belag(mat)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)
	return m


func _solid_box(x0: float, y0: float, x1: float, y1: float, top: float, deep := 4.0) -> void:
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = Vector3(x1 - x0, deep, y1 - y0)
	c.shape = s
	c.position = v((x0 + x1) / 2.0, (y0 + y1) / 2.0, top - deep / 2.0)
	_feet.add_child(c)


func _grounds() -> void:
	_feet = StaticBody3D.new()
	add_child(_feet)
	_wiese()
	_rollfeld()
	_vorplatz()
	_marks_done()


## Boden rund um den Flughafen; eingebettet nur das Flughafengelände.
func _wiese() -> void:
	var a := Rect2(-25000, -25000, 50000, 50000)
	if eingebettet:
		a = Rect2(bahn_0 - 150.0, -70.0, bahn_l + 300.0, bahn_y + 140.0)
	_solid_box(a.position.x, -12.0, a.end.x, a.end.y, 0.0, 20.0)
	_solid_box(a.position.x, a.position.y, a.end.x, -12.0, -0.15, 20.0)
	_plate(a.position.x, -12.0, a.end.x, a.end.y, -0.05, "feld")
	_plate(a.position.x, a.position.y, a.end.x, -12.0, -0.21, "feld")


## Bahn, Rollwege und Vorfeld.
func _rollfeld() -> void:
	_plate(bahn_0 - 60, bahn_y - 30, bahn_0 + bahn_l + 60, bahn_y + 30, -0.012, "bahn_asphalt")
	_plate(quer[0] - 14, rollweg_y - 14, quer[2] + 14, rollweg_y + 14, -0.014, "weg_asphalt")
	for x: float in quer:
		_plate(x - 14, rollweg_y + 14, x + 14, bahn_y - 30, -0.014, "weg_asphalt")
		for sx: float in [-1.0, 1.0]: # Ausrundungen
			for q: Array in [[rollweg_y + 14.0, 1.0], [bahn_y - 30.0, -1.0]]:
				if (x == quer[0] and sx < 0 and q[1] > 0) or (x == quer[2] and sx > 0 and q[1] > 0):
					continue
				_fillet(x + sx * 14.0, q[0], sx, q[1], 26.0)
	for x: float in zubringer:
		_plate(x - 14, beton[0].end.y - 0.1, x + 14, rollweg_y - 14, -0.014, "weg_asphalt")
		for sx: float in [-1.0, 1.0]:
			_fillet(x + sx * 14.0, rollweg_y - 14.0, sx, -1.0, 16.0)
	for r in beton:
		_plate(r.position.x, r.position.y, r.end.x, r.end.y, -0.010, "vorfeld_beton")


func _vorplatz() -> void:
	box(-90, -12, -0.4, 90, 0, -0.002, "gehweg", false)
	box(-90, -12.18, -0.5, 90, -12.0, 0.0, "granit", false)
	box(66.0, 0, -0.4, 88, 12, -0.002, "gehweg", false)
	_plate(-90, -12, 90, 0.0, 0.001, "gehweg_beton")
	_plate(66.0, 0, 88, 12, 0.001, "gehweg_beton")
	_plate(-300, -22, 300, -12.18, -0.156, "weg_asphalt")
	for i in 60:
		_mark(-178.0 + i * 6.0, -17.1, 3.0, 0.14)
	for x: float in [-33.0, 0.0, 33.0]:
		for i in 9:
			_mark(x - 1.8, -21.4 + i * 1.02, 3.6, 0.5, true)
	_parking()
	_vorgarten()


func _mark(x: float, y: float, w: float, d: float, _zebra := false) -> void:
	_striche.append(Rect2(x, y, w, d))


## Alle Fahrbahnmarkierungen in einem Netz.
func _marks_done() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_normal(Vector3.UP)
	for r: Rect2 in _striche:
		var q := [v(r.position.x, r.position.y, -0.150), v(r.end.x, r.position.y, -0.150), v(r.end.x, r.end.y, -0.150), v(r.position.x, r.end.y, -0.150)]
		for k: int in [0, 2, 1, 0, 3, 2]:
			st.add_vertex(q[k])
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	m.material_override = FlugMaterial.get_mat("markierung")
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)


## Viertelkreisförmige Ausrundung einer Ecke bei (x, y) nach (sx, sy).
func _fillet(x: float, y: float, sx: float, sy: float, r: float) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var c := v(x + sx * r, y + sy * r, -0.014)
	var p := v(x, y, -0.014)
	var last := Vector3.ZERO
	for i in 13:
		var a := i / 12.0 * PI / 2.0
		var q := c + v(-sx * cos(a) * r, -sy * sin(a) * r, 0)
		if i > 0:
			var t := [p, last, q]
			if (t[1] - t[0]).cross(t[2] - t[0]).y > 0.0:
				t = [p, q, last]
			for k: Vector3 in t:
				st.set_normal(Vector3.UP)
				st.add_vertex(k)
		last = q
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	m.material_override = _belag("weg_asphalt")
	add_child(m)


func _parking() -> void:
	_plate(-70, -62, 70, -24, -0.156, "weg_asphalt")
	for x: float in [-8.0, 8.0]: # Zufahrten
		_plate(x - 3.5, -24, x + 3.5, -22, -0.156, "weg_asphalt")
	for q: Array in [[-70.0, -24.0, -11.5, -22.0], [-4.5, -24.0, 4.5, -22.0], [11.5, -24.0, 70.0, -22.0]]:
		box(q[0], q[1], -0.5, q[2], q[3], -0.03, "gehweg")
		_plate(q[0], q[1], q[2], q[3], -0.027, "gehweg_beton")
		into = self
	var cars := ["skoda_octavia", "bmw_e30", "mercedes_sprinter"]
	var parked := {}
	for r in 4:
		var y: float = [-27.0, -38.6, -43.8, -55.4][r]
		for i in 45:
			_mark(-65.1 + i * 2.9, y - 2.5, 0.1, 5.0)
		for i in 44:
			var k := rng.randf()
			if k < 0.62 and absf(-63.6 + i * 2.9) > 11.5:
				var n: String = cars[0 if k < 0.28 else (1 if k < 0.55 else 2)]
				var key := "%s|%d|%d" % [n, r, i / 11]
				if not parked.has(key):
					parked[key] = []
				parked[key].append(Transform3D(Basis(Vector3.UP, deg_to_rad((0.0 if r % 2 else 180.0) + rng.randf_range(-1.2, 1.2))), v(-63.6 + i * 2.9 + rng.randf_range(-0.12, 0.12), y + rng.randf_range(-0.15, 0.15), -0.15)))
	_abstellen(parked, cars)
	for i in 7:
		var x := -60.0 + i * 20.0
		box(x - 7, -41.9, -0.4, x + 7, -40.5, -0.02, "granit", false)
		_baum(x - 3, -41.2, x * 7.0, -0.05, 0.42, 0.62, i)
		put("street_lamp_02", x + 4, -41.2, -0.02, 0, {"scale": 1.5, "far": true, "solid": false})
	for i in 12: # Allee an der Zufahrt
		_baum(-176.0 + i * 32.0, -66.0, i * 41.0, -0.21, 0.6, 1.05, i)
	_plate(-9, -640, 9, -62, -0.158, "weg_asphalt")
	for i in 90:
		_mark(-0.07, -640.0 + i * 6.4, 0.14, 3.0)
	for i in 13:
		if i < 5 and _neue_pflanzen():
			for k in 2:
				for sx: float in [-14.0, 14.0]:
					_baum(sx, -84.0 - (i * 2 + k) * 21.0, (i * 2 + k) * 51.0 + sx, -0.21, 0.88, 1.15, i + k)
			continue
		var group := []
		for k in 2:
			for sx: float in [-14.0, 14.0]:
				group.append(Transform3D(Basis(Vector3.UP, (i * 2 + k) * 0.9 + sx).scaled(Vector3.ONE * 0.88), v(sx, -84.0 - (i * 2 + k) * 21.0, -0.21)))
		_grove(group)
	for q: Array in [["skoda_octavia", -24.0, -14.0, 90], ["bmw_e30", 14.0, -14.0, 90], ["mercedes_sprinter", 40.0, -14.2, 90], ["skoda_octavia", 78.0, -14.0, 90]]:
		put(q[0], q[1], q[2], -0.15, q[3], {"far": true})
	for x: float in [-48.0, -18.0, 18.0]:
		put("modular_street_seating", x, -4.0, 0.0, 180)
	for x: float in [-60.0, -42.0, -24.0, 24.0, 42.0, 62.0]:
		put("metal_trash_can", x, -2.2, 0.0, 0, {"only": ["trash_can", "handle_left", "handle_right", "_lid"]})


## Stellt geparkte Wagen auf, je Schlüssel "modell|abschnitt" ein Stapel.
func _abstellen(parked: Dictionary, cars: Array) -> void:
	for n: String in cars:
		var mesh := FlughafenBau.merged(row._parts(n, {}), true)
		var size := mesh.get_aabb()
		for i in mesh.get_surface_count(): # Lack nimmt die Farbe des einzelnen Wagens an
			var m := mesh.surface_get_material(i) as StandardMaterial3D
			if m and m.resource_name in ["primary", "BMW_E30_M3_PAINT"]:
				m = m.duplicate() as StandardMaterial3D
				m.albedo_color = Color.WHITE
				m.vertex_color_use_as_albedo = true
				m.clearcoat_enabled = true
				m.clearcoat = 0.6
				mesh.surface_set_material(i, m)
		for key: String in parked:
			if key.begins_with(n + "|"):
				_painted(mesh, parked[key])
				for t: Transform3D in parked[key]:
					_car_box(size, t)


## Hecken und Bäume auf den Inseln zum Parkplatz, Pflanzkübel unter dem Vordach.
func _vorgarten() -> void:
	if not _neue_pflanzen():
		return
	for q: Array in [[-66.0, -14.5], [14.5, 66.0]]:
		box(q[0], -23.7, -0.4, q[1], -23.55, 0.10, "granit", false)
		box(q[0], -22.45, -0.4, q[1], -22.3, 0.10, "granit", false)
		box(q[0], -23.55, -0.4, q[1], -22.45, 0.05, "erde", false)
		_solid_box(q[0], -23.6, q[1], -22.4, 1.1, 1.5)
		var x: float = q[0] + 0.7
		var i := 0
		while x < q[1] - 0.4:
			if i % 9 == 4:
				_baum(x, -23.0, x * 31.0, 0.05, 0.42, 0.78, i / 9)
			else:
				var h := _pflanze("hecke")
				h.position = v(x, -23.0, 0.03)
				h.rotation.y = PI if i % 2 else 0.0
				h.scale = Vector3(1.0, 0.85 + 0.06 * sin(x), 1.0)
				add_child(h)
			x += 1.25
			i += 1
	for x: float in [-54.0, -27.0, -6.5, 6.5, 27.0, 54.0]:
		box(x - 1.1, -3.6, 0.0, x + 1.1, -2.6, 0.52, "granit")
		box(x - 1.02, -3.52, 0.5, x + 1.02, -2.68, 0.525, "erde", false)
		for k in 3:
			var b := _pflanze("lorbeer" if k == 1 else "buchskugel")
			b.position = v(x - 0.68 + k * 0.68, -3.1, 0.50)
			b.rotation.y = x + k
			b.scale = Vector3.ONE * (0.75 if k == 1 else 0.85)
			add_child(b)


func _neue_pflanzen() -> bool:
	return ResourceLoader.exists("res://src/pflanzen.gd") and ResourceLoader.exists("res://assets/pflanzen/linde_strasse_a.glb")


## Pflanze aus dem Paket; den Schatten wirft immer die einfachste Stufe.
func _pflanze(art: String) -> Node3D:
	var n := (load("res://src/pflanzen.gd") as GDScript).call("neu", art) as Node3D
	for c: MeshInstance3D in n.get_children():
		c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var s := MeshInstance3D.new()
	s.name = "LODschatten"
	s.mesh = (n.get_node("LOD2") as MeshInstance3D).mesh
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	n.add_child(s)
	return n


## Einzelbaum: neue Laubbäume, sobald das Pflanzenpaket im Projekt liegt, sonst die alte Linde.
func _baum(x: float, y: float, deg: float, z: float, alt: float, neu: float, k: int) -> void:
	if not _neue_pflanzen():
		tree(x, y, deg, z, alt)
		return
	var n := _pflanze(["linde_strasse_a", "ahorn_strasse_a", "linde_strasse_b"][k % 3])
	n.position = v(x, y, z - 0.03)
	n.rotation.y = deg_to_rad(deg)
	n.scale = Vector3.ONE * neu
	add_child(n)
	var s := CylinderShape3D.new()
	s.height = 3.0
	s.radius = 0.24 * neu
	_static(s, v(x, y, z + 1.4))


## Fernfassung einer Laubart: jedes fünfte Laubbild, dafür größer, und ein schlichter Stamm.
func _laubfern(art: String) -> ArrayMesh:
	var src: ArrayMesh = (load("res://src/pflanzen.gd") as GDScript).call("netze", art)[2]
	var out := ArrayMesh.new()
	for i in src.get_surface_count():
		if src.surface_get_material(i).resource_name.begins_with("rinde") or src.surface_get_primitive_type(i) != Mesh.PRIMITIVE_TRIANGLES:
			continue
		var a := src.surface_get_arrays(i)
		var vs: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		if vs.size() < 4000:
			continue
		var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		var keep := PackedInt32Array()
		for q in range(0, idx.size() / 6, 5):
			var c := Vector3.ZERO
			var own := {}
			for k in 6:
				own[idx[q * 6 + k]] = true
			for k: int in own: c += vs[k] / own.size()
			for k: int in own: vs[k] = c + (vs[k] - c) * 2.1
			keep.append_array(idx.slice(q * 6, q * 6 + 6))
		a[Mesh.ARRAY_VERTEX] = vs
		a[Mesh.ARRAY_INDEX] = keep
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, src.surface_get_format(i) & (Mesh.ARRAY_FLAG_USE_2D_VERTICES | (0xFFF << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)))
		out.surface_set_material(out.get_surface_count() - 1, src.surface_get_material(i))
	var t := CylinderMesh.new()
	t.top_radius = 0.07
	t.bottom_radius = 0.17
	t.height = 5.0
	t.radial_segments = 6
	t.rings = 1
	var st := SurfaceTool.new()
	st.append_from(t, 0, Transform3D(Basis.IDENTITY, Vector3(0, 2.5, 0)))
	st.commit(out)
	var bark := StandardMaterial3D.new()
	bark.albedo_color = Color(0.17, 0.14, 0.11)
	bark.roughness = 0.95
	out.surface_set_material(out.get_surface_count() - 1, bark)
	return out


var _gras: Node3D
var _gras_mat: ShaderMaterial


## Halme in Kacheln von 6,5 m, die mit der Spielfigur mitwandern.
func _rasen() -> void:
	var r := RandomNumberGenerator.new()
	r.seed = 5
	var vs := PackedVector3Array()
	var ns := PackedVector3Array()
	var uv := PackedVector2Array()
	var cu := PackedFloat32Array()
	var ix := PackedInt32Array()
	for i in 6200:
		var f := Vector2(r.randf_range(-3.25, 3.25), r.randf_range(-3.25, 3.25))
		var a := r.randf() * TAU
		var side := Vector3(cos(a), 0, sin(a)) * r.randf_range(0.0035, 0.007)
		var lean := Vector3(-sin(a), 0, cos(a)) * r.randf_range(-0.09, 0.09)
		var h := r.randf_range(0.07, 0.19)
		var n0 := vs.size()
		for q: Array in [[-1.0, 0.0], [1.0, 0.0], [-0.7, 0.55], [0.7, 0.55], [0.0, 1.0]]:
			var p: Vector3 = side * q[0] + lean * q[1] * q[1] + Vector3(0, h * q[1], 0)
			vs.append(p + Vector3(f.x, 0, f.y))
			ns.append(Vector3(-sin(a), 0.3, cos(a)).normalized())
			uv.append(Vector2(q[0] * 0.5 + 0.5, q[1]))
			cu.append_array([p.x, p.z])
		ix.append_array([n0, n0 + 2, n0 + 1, n0 + 1, n0 + 2, n0 + 3, n0 + 2, n0 + 4, n0 + 3])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = vs
	arr[Mesh.ARRAY_NORMAL] = ns
	arr[Mesh.ARRAY_TEX_UV] = uv
	arr[Mesh.ARRAY_CUSTOM0] = cu
	arr[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr, [], {}, Mesh.ARRAY_CUSTOM_RG_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	m.custom_aabb = AABB(Vector3(-3.4, -0.4, -3.4), Vector3(6.8, 0.7, 6.8))
	_gras_mat = ShaderMaterial.new()
	_gras_mat.shader = load("res://src/shaders/grashalm.gdshader")
	_plan_an(_gras_mat)
	_gras = Node3D.new()
	add_child(_gras)
	for i in range(-4, 5):
		for k in range(-4, 5):
			if Vector2(i, k).length() > 4.4:
				continue
			var g := MeshInstance3D.new()
			g.mesh = m
			g.material_override = _gras_mat
			g.position = Vector3(i * 6.5, 0, k * 6.5)
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			_gras.add_child(g)


func _rasen_nach() -> void:
	var c := get_viewport().get_camera_3d()
	if c == null or _gras == null:
		return
	var p := _hier(c)
	_gras.visible = p.y < 14.0
	_gras.position = Vector3(snappedf(p.x, 6.5), 0, snappedf(p.z, 6.5))
	_gras_mat.set_shader_parameter("mitte", p)


## Baumgruppe als ein Stapel.
func _grove(at: Array) -> void:
	if _neue_pflanzen():
		if _fern.is_empty():
			for art: String in ["linde_strasse_a", "ahorn_strasse_a", "buche_park_a"]:
				_fern.append(_laubfern(art))
		_grove_n += 1
		_instances(_fern[_grove_n % 3], at, Transform3D.IDENTITY.scaled(Vector3.ONE * 1.25), 1.0, true)
		return
	if _tree == null:
		_tree = FlughafenBau.merged(row._parts("linden_green", {}), true)
	_instances(_tree, at, Transform3D.IDENTITY, 0.25, true)


const LACKE := [Color(0.80, 0.81, 0.82), Color(0.80, 0.81, 0.82), Color(0.42, 0.44, 0.46), Color(0.42, 0.44, 0.46), Color(0.05, 0.05, 0.06), Color(0.05, 0.05, 0.06), Color(0.05, 0.12, 0.28), Color(0.12, 0.27, 0.44),
	Color(0.45, 0.05, 0.05), Color(0.08, 0.20, 0.13), Color(0.52, 0.46, 0.36)]


func _painted(mesh: Mesh, at: Array) -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = mesh
	mm.instance_count = at.size()
	for i in at.size():
		mm.set_instance_transform(i, at[i])
		mm.set_instance_color(i, (LACKE[rng.randi() % LACKE.size()] as Color).srgb_to_linear())
	var g := MultiMeshInstance3D.new()
	g.multimesh = mm
	g.lod_bias = 0.5
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(g)
	var sm := MultiMesh.new() # Schatten aus einem einzigen, groben Netz
	sm.transform_format = MultiMesh.TRANSFORM_3D
	sm.mesh = _shade_mesh(mesh)
	sm.instance_count = at.size()
	for i in at.size():
		sm.set_instance_transform(i, at[i])
	var h := MultiMeshInstance3D.new()
	h.multimesh = sm
	h.lod_bias = 0.12
	h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	add_child(h)


var _shades := {}


## Ein grobes Netz aus einer einzigen Fläche, nur für den Schattenwurf. Durchsichtiges bleibt weg.
func _shade_mesh(mesh: Mesh) -> Mesh:
	if not _shades.has(mesh):
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in mesh.get_surface_count():
			var m0 := mesh.surface_get_material(i)
			if m0 is BaseMaterial3D and (m0 as BaseMaterial3D).transparency == BaseMaterial3D.TRANSPARENCY_ALPHA:
				continue
			var raw := mesh.surface_get_arrays(i)
			var arr := []
			arr.resize(Mesh.ARRAY_MAX)
			arr[Mesh.ARRAY_VERTEX] = raw[Mesh.ARRAY_VERTEX]
			arr[Mesh.ARRAY_NORMAL] = raw[Mesh.ARRAY_NORMAL]
			arr[Mesh.ARRAY_INDEX] = raw[Mesh.ARRAY_INDEX]
			var one := ArrayMesh.new()
			one.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
			st.append_from(one, 0, Transform3D.IDENTITY)
		var out := st.commit_to_arrays()
		if (out[Mesh.ARRAY_VERTEX] as PackedVector3Array).is_empty():
			_shades[mesh] = null
			return null
		var im := ImporterMesh.new()
		im.add_surface(Mesh.PRIMITIVE_TRIANGLES, out)
		im.generate_lods(60, 25, [])
		var m := im.get_mesh()
		var mat := StandardMaterial3D.new()
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.surface_set_material(0, mat)
		_shades[mesh] = m
	return _shades[mesh]


func _car_box(size: AABB, t: Transform3D) -> void:
	var b := StaticBody3D.new()
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = size.size * Vector3(0.94, 1, 0.98)
	c.shape = s
	c.position = size.get_center()
	b.add_child(c)
	b.transform = t
	add_child(b)


## Einfacher Baukörper: gemalte Fassade vorn und hinten, Brandwände, Satteldach.
func _fernkoerper(n: String, w: float, top: float) -> ArrayMesh:
	var d := 12.0
	var r := top + 3.0
	var out := ArrayMesh.new()
	var face := StandardMaterial3D.new()
	face.albedo_texture = load("res://assets/bilder/fern_%s.jpg" % n)
	face.roughness = 0.8
	var parts := [
		[face, [[Vector3(0, 0, 0), Vector3(w, 0, 0), Vector3(w, top, 0), Vector3(0, top, 0)], [Vector3(w, 0, -d), Vector3(0, 0, -d), Vector3(0, top, -d), Vector3(w, top, -d)]]],
		[StadtMaterials.get_mat("ziegel"), [[Vector3(w, 0, 0), Vector3(w, 0, -d), Vector3(w, top, -d), Vector3(w, top, 0)], [Vector3(0, 0, -d), Vector3(0, 0, 0), Vector3(0, top, 0), Vector3(0, top, -d)],
			[Vector3(w, top, 0), Vector3(w, top, -d), Vector3(w, r, -d / 2)], [Vector3(0, top, -d), Vector3(0, top, 0), Vector3(0, r, -d / 2)]]],
		[StadtMaterials.get_mat("dachziegel" if n.length() % 2 else "schiefer_grau"), [[Vector3(0, top, 0.3), Vector3(w, top, 0.3), Vector3(w, r, -d / 2), Vector3(0, r, -d / 2)], [Vector3(w, top, -d - 0.3), Vector3(0, top, -d - 0.3), Vector3(0, r, -d / 2), Vector3(w, r, -d / 2)]]]]
	for p: Array in parts:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for q: Array in p[1]:
			var nn: Vector3 = (q[1] - q[0]).cross(q[2] - q[0]).normalized()
			var uv := [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]
			for i: int in [0, 2, 1, 0, 3, 2].slice(0, 6 if q.size() == 4 else 3):
				st.set_normal(nn)
				st.set_uv(uv[i] if p[0] == face else Vector2(q[i].x + q[i].z, -q[i].y))
				st.add_vertex(q[i])
		st.generate_tangents()
		st.set_material(p[0])
		st.commit(out)
	return out


## Hochhäuser und Häusermeer am Horizont.
func _skyline() -> void:
	var src := load_houses("hochhaus")
	add_child(src)
	_dress(src, false)
	var towers := {}
	for t: Array in [["glas", -60, -980], ["deco", 210, -1100], ["kontor", 420, -900], ["wohnturm", -330, -1050], ["glas", 640, -1300], ["deco", -620, -1280], ["wohnturm", 60, -1500], ["kontor", -180, -1420], ["wohnturm", 880, -1050], ["kontor", -900, -1100]]:
		if not towers.has(t[0]): # je Turm ein Netz pro Material: aus der Ferne wenige Zeichenaufrufe
			var h := src.find_child(t[0], true, false) as Node3D
			var list := []
			for m: MeshInstance3D in h.find_children("*", "MeshInstance3D", true, false):
				for k: String in ["_schale", "_sockel", "_halle", "_portal"]:
					if m.mesh and String(m.name).contains(k):
						list.append([m.mesh, h.global_transform.affine_inverse() * m.global_transform])
						break
			towers[t[0]] = [FlughafenBau.merged(list, true), []]
		towers[t[0]][1].append(horizont * Transform3D(Basis(Vector3.UP, PI), v(t[1], t[2], -0.2)))
	for k: String in towers:
		for at: Transform3D in towers[k][1]:
			_instances(towers[k][0], [at], Transform3D.IDENTITY, 0.5, false)
	remove_child(src)
	src.queue_free()
	var info := {}
	for d: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://assets/haus/strasse.json")):
		info[d.name] = d
	var names := info.keys()
	var fake := {}
	for n: String in names:
		fake[n] = []
	for i in 30:
		for j in 22:
			var c := Vector2(-1200.0 + i * 82.0, -680.0 - j * 62.0)
			if rng.randf() < 0.10 + 0.5 * maxf(0.0, c.distance_to(Vector2(0, -1200)) / 1300.0 - 0.6):
				continue
			for side: float in [1.0, -1.0]:
				var x := -34.0
				while x < 28.0:
					var n: String = names[rng.randi() % names.size()]
					var w: float = info[n].W
					if x + w > 35.0:
						break
					fake[n].append(horizont * (Transform3D(Basis.IDENTITY, v(c.x + x, c.y - 22, -0.2)) if side > 0 else Transform3D(Basis(Vector3.UP, PI), v(c.x + x + w, c.y + 22, -0.2))))
					x += w
	for n: String in names:
		_instances(_fernkoerper(n, info[n].W, info[n].top), fake[n], Transform3D.IDENTITY, 1.0, false)


## Stadt am Horizont und Baumgruppen zwischen den Feldern.
func _outside_city() -> void:
	_skyline()
	_plate(-1260, -2060, 1260, -640, -0.17, "weg_asphalt")
	for i in 60: # Baumgruppen
		var x := rng.randf_range(-1600.0, 3600.0)
		var y := rng.randf_range(480.0, 1900.0) if i % 3 else rng.randf_range(-560.0, -130.0)
		if absf(x) < 40.0:
			continue
		var group := []
		for k in 9:
			group.append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * rng.randf_range(0.8, 1.3)), v(x + rng.randf_range(-22, 22), y + rng.randf_range(-14, 14), -0.1)))
		_grove(group)


## Schatten nur von Dingen, deren Schatten man sieht: Kleinteile und Luftauslässe lassen ihn weg.
func _shadow_diet() -> void:
	var dark := StandardMaterial3D.new()
	dark.cull_mode = BaseMaterial3D.CULL_DISABLED
	for b: FlughafenBau in [haus, feld]: # feste Teile: fertige Schattennetze in Abschnitten von 20 m
		for n: String in b.parts:
			var m := b.parts[n] as MeshInstance3D
			if m == null:
				continue
			if n.begins_with("fest_"):
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			elif n.begins_with("schatten"):
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
				m.material_override = dark
				m.visibility_range_end = 0.0
				m.lod_bias = 0.35
				m.layers = 2 if n.begins_with("schattenA") and b == haus else 1
	for n: Node in find_children("*", "GeometryInstance3D", true, false):
		var g := n as GeometryInstance3D
		if g.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF or g is GPUParticles3D:
			continue
		var item: Vector3 = (global_transform.affine_inverse() * g.global_transform * g.get_aabb()).size
		if g is MultiMeshInstance3D and (g as MultiMeshInstance3D).multimesh.mesh:
			item = (g as MultiMeshInstance3D).multimesh.mesh.get_aabb().size
		var small := maxf(item.x, maxf(item.y, item.z)) < 0.45
		if small or g.name.begins_with("auslass"):
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			continue
		if g.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_ON:
			continue
		var mesh: Mesh = null
		if g is MultiMeshInstance3D and (g as MultiMeshInstance3D).multimesh:
			mesh = (g as MultiMeshInstance3D).multimesh.mesh
		elif g is MeshInstance3D and (g as MeshInstance3D).skeleton.is_empty() or g is MeshInstance3D and not g.get_node_or_null((g as MeshInstance3D).skeleton) is Skeleton3D:
			mesh = (g as MeshInstance3D).mesh
		if not mesh is ArrayMesh or mesh.get_surface_count() < 3 or g.name.begins_with("LOD"):
			continue
		var shade := _shade_mesh(mesh)
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if shade == null:
			continue
		var h: GeometryInstance3D
		if g is MultiMeshInstance3D:
			var src := (g as MultiMeshInstance3D).multimesh
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = shade
			mm.instance_count = src.instance_count
			for i in src.instance_count:
				mm.set_instance_transform(i, src.get_instance_transform(i))
			h = MultiMeshInstance3D.new()
			(h as MultiMeshInstance3D).multimesh = mm
		else:
			h = MeshInstance3D.new()
			(h as MeshInstance3D).mesh = shade
		h.name = "schatten"
		h.lod_bias = 0.35
		h.layers = g.layers
		h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		h.visibility_range_end = g.visibility_range_end
		g.add_child(h)


## Schriftzüge mit dem Stadtnamen: über dem Eingang und als Begrüßung in der Gepäckausgabe.
func _names() -> void:
	var white := StandardMaterial3D.new()
	white.albedo_color = Color(0.74, 0.74, 0.72)
	white.roughness = 0.45
	white.emission_enabled = true
	white.emission = Color(1.0, 0.95, 0.86)
	white.emission_energy_multiplier = 0.12
	var d: Array = haus.data.dachname
	var wide := _letters(titel().to_upper(), Vector3(d[0], d[1], d[2]), 0.0, 1.5, 26.0, 0.12, white)
	var rail := MeshInstance3D.new() # Schiene, auf der die Buchstaben stehen
	var beam := BoxMesh.new()
	beam.size = Vector3(wide + 0.8, 0.06, 0.06)
	rail.mesh = beam
	rail.material_override = FlugMaterial.get_bau("flug_grau")
	rail.position = v(d[0], d[1] + 0.05, d[2] - 0.04)
	add_child(rail)
	_willkommen()


func _willkommen() -> void:
	_letters("Willkommen in " + FlugOrt.stadt(), Vector3(56.0, 20.19, 3.42), PI, 0.62, 9.0, 0.03, FlugMaterial.get_mat("flug_navy"))


## Erhabene Buchstaben, Grundlinie bei `at` (Hauskoordinaten), Schauseite nach -y. Lange Namen werden schmaler. Gibt die Breite zurück.
func _letters(txt: String, at: Vector3, turn: float, high: float, widest: float, deep: float, mat: Material) -> float:
	var t := TextMesh.new()
	t.font = load("res://assets/schrift/BebasNeue.ttf")
	t.text = txt
	t.font_size = 96
	t.pixel_size = 0.01
	t.depth = 0.1
	t.curve_step = 1.0
	t.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	t.material = mat
	var b := t.get_aabb()
	var k := high / b.size.y
	var squeeze := minf(1.0, widest / (b.size.x * k))
	var m := MeshInstance3D.new()
	m.mesh = t
	m.name = "schriftzug"
	m.basis = Basis(Vector3.UP, turn) * Basis.from_scale(Vector3(k * squeeze, k, deep / 0.1))
	m.position = v(at.x, at.y, at.z) - m.basis * Vector3(b.get_center().x, b.position.y, 0)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)
	return b.size.x * k * squeeze


## Innenausbau verschwindet aus der Luft; Kleinteile werfen keine Schatten.
func _ranges() -> void:
	for b: FlughafenBau in [haus, feld]:
		for n: String in b.parts:
			var m := b.parts[n] as MeshInstance3D
			if m == null:
				continue
			var shell := false
			for k: String in ["boden", "dach", "lamellen", "stuetzen", "front", "vorfeldseite", "paneele", "name", "hangar", "tower", "wache", "markierung", "vorplatz", "hof", "platz", "tor_", "wachtor", "br", "balg", "radar", "windsack", "papi", "zaun"]:
				shell = shell or n.trim_prefix("fest_").begins_with(k)
			if not shell:
				m.visibility_range_end = 240.0 if n.begins_with("fest_") else 70.0
				m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED if not n in ["fest_trennwand", "fest_checkin"] else GeometryInstance3D.GI_MODE_STATIC
			for k: String in ["glas", "schirm", "leuchten", "schilder", "markierung", "name", "absperrung", "tower_glas"]:
				if n.contains(k):
					m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if n.contains("lamellen") or n.contains("leuchten"):
				m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED


# --- Spieler -------------------------------------------------------------------------------------------------
func _player_setup() -> void:
	spieler = BahnSpieler.new() # wie überall in der Stadt, damit man auch in Autos und Züge kommt
	player = spieler
	add_child(spieler)
	spieler.position = v(-4.0, -9.0, 0.05)
	spieler.rotation.y = 0.0
	var expo := _exposure()
	expo.auto_exposure_scale = 0.112 # helle, weiße Flächen und viel Himmel: sonst überstrahlt die Halle
	spieler.eye.attributes = expo
	spieler.eye.far = 9000.0
	uebernimm(spieler)
	spieler.hud.say("Willkommen am %s. Hinein durch die Glastüren, H zeigt die Tasten." % titel(), 8)


func say(t: String, s := 5.0) -> void:
	if spieler:
		spieler.hud.say(t, s)


# --- Türen und Schleusen ----------------------------------------------------------------------------------------
func _doors_setup() -> void:
	for g: String in haus.gruppen:
		var list: Array = haus.gruppen[g]
		var t: Dictionary = list[0].get_meta("teil")
		_doors[g] = {"teile": list, "mitte": v(t.mitte[0], t.mitte[1], t.mitte[2]), "a": 0.0, "sperre": t.get("sperre", ""), "braucht": t.get("braucht", ""), "gate": int(g.trim_prefix("schleuse").get_slice("_", 0)) - 10 if g.begins_with("schleuse") else -1, "gesagt": 0.0}


func _run_doors(dt: float) -> void:
	var p := _hier(spieler)
	var walking := spieler.mode == FlugSpieler.Mode.GEHEN
	for g: String in _doors:
		var d: Dictionary = _doors[g]
		var rel: Vector3 = p - (d.mitte as Vector3)
		var near := walking and absf(rel.y) < 1.5 and Vector2(rel.x, rel.z).length() < (3.4 if d.gate < 0 and not g.begins_with("schleuse") else 1.7)
		if g.begins_with("schleuse"):
			near = near and absf(rel.x) < 0.55
			if near and rel.z > 0.0 and d.a < 0.05: # von der Eingangsseite: Bordkarte nötig
				d.gesagt = maxf(0.0, d.gesagt - dt)
				if bordkarte == 0:
					if d.gesagt == 0.0:
						say("Hier brauchst du eine Bordkarte. Die Automaten stehen in der Halle.", 4)
						d.gesagt = 4.0
					near = false
				else:
					FlugKlang.play(d.teile[0], "piep", -6.0, 15.0)
					say("Bordkarte gelesen, gute Reise" if d.gate == bordkarte else ("Bordkarte gelesen" if d.gate < 1 else "Bordkarte gelesen, dein Platz ist an Gate %d. Du darfst trotzdem einsteigen." % bordkarte), 3)
		elif d.sperre == "ausgang" and rel.z > 0.0 and d.a < 0.05: # aus der Halle nur für Ankommende
			near = false
		var a := move_toward(float(d.a), 1.0 if near else 0.0, dt / 0.8)
		if a != d.a:
			d.a = a
			for t: FlugTeil in d.teile:
				t.set_amount(smoothstep(0.0, 1.0, a))


# --- Knöpfe ---------------------------------------------------------------------------------------------------------
func _buttons() -> void:
	for b: FlughafenBau in [haus, feld]:
		for n: String in b.teile:
			var f: FlugTeil = b.teile[n]
			var t: Dictionary = f.get_meta("teil")
			match t.art:
				"knopf":
					f.action = _pressed.bind(b, f, String(t.aktion))
				"fernrohr":
					f.action = func() -> void:
						spieler.zoom = true
						say("Fernrohr: E beendet", 3)
				"wanne":
					var i := _trays.size()
					_trays.append({"teil": f, "spur": int(t.spur), "weg": -1.0, "von": f.closed.origin})
					f.action = func() -> void:
						if _trays[i].weg < 0.0:
							_trays[i].weg = 0.0
							FlugKlang.play(f, "klack", 0.0, 12.0)
				"hahn":
					f.used.connect(_tap.bind(f, t))
				"dreh":
					if t.has("aktion"):
						f.used.connect(_switch.bind(String(t.aktion)))


func _pressed(b: FlughafenBau, f: FlugTeil, what: String) -> void:
	b.press(f)
	FlugKlang.play(f, "klack", -2.0, 12.0)
	var arg := what.get_slice(":", 1)
	match what.get_slice(":", 0):
		"bordkarte":
			bordkarte = bordkarte % _gate_fluege() + 1
			var fl: Dictionary = fluege[bordkarte - 1]
			FlugKlang.play(f, "drucker", -4.0, 14.0)
			say("Bordkarte: %s nach %s, Gate %d. Noch einmal drücken wählt den nächsten Flug." % [fl.flug, fl.ziel, bordkarte], 6)
			tafel.refresh("automat")
		"getraenk":
			var out: Array = (f.get_meta("teil") as Dictionary).ausgabe
			_loose(haus.mesh("dose"), v(out[0], out[1], out[2]), 0.35)
			FlugKlang.play(f, "klack", 4.0)
			say("Dose im Ausgabefach, linke Maustaste nimmt sie", 4)
		"durchsage":
			FlugKlang.play(f, "gong", 6.0, 200.0)
			var fl: Dictionary = fluege[randi() % _gate_fluege()]
			say("Letzter Aufruf für Flug %s nach %s, bitte zu Gate %d" % [fl.flug, fl.ziel, fl.gate], 7)
		"spuelen":
			FlugKlang.play(f, "spuelung", -2.0, 14.0)
		"rolltreppe":
			treppe_an[int(arg)] = not treppe_an[int(arg)]
			say("Rolltreppe läuft" if treppe_an[int(arg)] else "Rolltreppe steht", 2)
		"band":
			band_an[int(arg)] = not band_an[int(arg)]
			FlugKlang.play(f, "warnung", -6.0, 40.0)
		"gepaeck":
			_check_in(int(arg))
		"bruecke":
			toggle_bridge(int(arg))
		"lift":
			_ride(arg == "u")
		"ruf":
			_lift_doors(arg == "u", true)
		"hangar":
			hangar_offen = not hangar_offen
			_slide_group(feld, "hangar", hangar_offen, 7.0)
		_:
			if what.begins_with("wache"):
				var g: Array = feld.gruppen[what]
				_slide_group(feld, what, g[0].amount < 0.5, 3.5)


## Beschriftung eines Schalters: [Linie, Hinweis, Grundfarbe, Farbe der Nummer]
func schalter_text(i: int) -> Array:
	var gold := i < 10
	return ["LUMIÈRE" if gold else ("CORAIL" if i < 15 else "ALIZÉ"), ["L-600  Gate 1", "C-200  Gate 2", "R-50  Gate 3"][0 if gold else (1 if i < 15 else 2)], Color(0.01, 0.03, 0.10) if gold else Color(0.62, 0.10, 0.06), Color(1.0, 0.72, 0.10) if gold else Color(0.94, 0.96, 1.0)]


func band_text(b: int) -> String:
	return ["Lumière LM 600   Paris", "Corail CR 200   Nice"][b]


## Karte hinter der Theke: [Überschrift, fünf Zeilen [Ware, Preis]]
func karte(i: int) -> Array:
	return [["Café", [["Espresso", "2,20"], ["Café crème", "3,80"], ["Cappuccino", "4,20"], ["Chocolat chaud", "4,50"], ["Thé vert", "3,60"]]],
		["Boulangerie", [["Croissant", "1,90"], ["Pain au chocolat", "2,30"], ["Gâteau aux carottes", "4,90"], ["Tarte aux fraises", "5,20"], ["Sandwich jambon", "6,50"]]],
		["Boissons", [["Eau minérale", "2,50"], ["Jus d'orange", "4,20"], ["Limonade", "3,80"], ["Cidre", "4,60"], ["Vin rouge", "5,90"]]]][i]


func _gate_fluege() -> int:
	return fluege.filter(func(q: Dictionary) -> bool: return int(q.gate) > 0).size()


func _slide_group(b: FlughafenBau, g: String, open: bool, sec: float) -> void:
	for t: FlugTeil in b.gruppen[g]:
		var w := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
		w.tween_method(t.set_amount, t.amount, 1.0 if open else 0.0, sec)
	FlugKlang.play(b.gruppen[g][0], "warnung", -2.0, 80.0)


func _switch(on: bool, what: String) -> void:
	match what:
		"licht:bahn":
			for m: String in ["bahnlicht_weiss", "bahnlicht_gruen", "bahnlicht_rot"]:
				(FlugMaterial.get_mat(m) as StandardMaterial3D).emission_energy_multiplier = 0.05 if on else 5.0
			say("Startbahnlicht " + ("aus" if on else "an"), 2)
		"licht:rollweg":
			(FlugMaterial.get_mat("bahnlicht_blau") as StandardMaterial3D).emission_energy_multiplier = 0.05 if on else 5.0
			say("Rollweglicht " + ("aus" if on else "an"), 2)
		"licht:vorfeld":
			var m := FlugMaterial.get_mat("mastlicht") as StandardMaterial3D
			m.emission_enabled = on
			m.emission = Color(1.0, 0.95, 0.85)
			m.emission_energy_multiplier = 8.0
			for l in _mast:
				l.visible = on
			say("Vorfeldmasten " + ("an" if on else "aus"), 2)


func _tap(on: bool, f: FlugTeil, t: Dictionary) -> void:
	var s := f.get_node_or_null("Strahl") as MeshInstance3D
	if s == null:
		s = MeshInstance3D.new()
		s.name = "Strahl"
		var c := CylinderMesh.new()
		c.top_radius = 0.007
		c.bottom_radius = 0.009
		c.height = t.strahl[3]
		s.mesh = c
		s.material_override = StadtMaterials.water(1.0)
		s.top_level = true
		f.add_child(s)
		s.global_position = to_global(v(t.strahl[0], t.strahl[1], t.strahl[2] - t.strahl[3] / 2.0))
		var a := FlugKlang.loop_at(s, "wasser", 9.0, 1.2)
		a.name = "Ton"
	s.visible = on
	var a := s.get_node("Ton") as AudioStreamPlayer3D
	a.volume_db = -14.0
	if on:
		a.play()
	else:
		a.stop()


# --- Bänder, Rolltreppen, Kontrolle -------------------------------------------------------------------------------------
func _multi(m: Mesh, n: int, reach: float) -> MultiMesh:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = m
	mm.instance_count = n
	var g := MultiMeshInstance3D.new()
	g.multimesh = mm
	g.visibility_range_end = reach
	g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	g.custom_aabb = AABB(Vector3(-80, -1, -60), Vector3(160, 12, 80))
	add_child(g)
	return mm


func _moving_setup() -> void:
	for r: Dictionary in haus.data.get("rolltreppen", []):
		var len_: float = float(r.run) + 2.0 * float(r.flat) - 0.72
		_steps.append(_multi(haus.mesh("stufe"), int(len_ / 0.4) + 1, 60.0))
		var x: float = r.x
		haus.ramp(v(x, r.y0 - 0.05, r.z0), v(x, r.y0 + r.flat, r.z0), 1.0)
		haus.ramp(v(x, r.y0 + r.flat, r.z0), v(x, r.y0 + r.flat + r.run, r.z1), 1.0)
		haus.ramp(v(x, r.y0 + r.flat + r.run, r.z1), v(x, r.y0 + r.flat * 2.0 + r.run, r.z1), 1.0)
	for b: Dictionary in haus.data.baender:
		_belt_plates.append(_multi(haus.mesh("platte"), int((2.0 * float(b.L) + TAU * float(b.R)) / 0.34), 60.0))
	_place_steps()
	_place_plates()


func _place_steps() -> void:
	for i in _steps.size():
		var r: Dictionary = haus.data.rolltreppen[i]
		var len_ := _steps[i].instance_count * 0.4
		for k in _steps[i].instance_count:
			var y := fposmod(k * 0.4 + _step_run[i], len_)
			var z := clampf((y + 0.36 - float(r.flat)) * tan(deg_to_rad(30.0)), 0.0, float(r.z1) - float(r.z0))
			_steps[i].set_instance_transform(k, Transform3D(Basis.IDENTITY, v(r.x, float(r.y0) + 0.36 + y, float(r.z0) + z - 0.006)))


## Lage auf dem Rundkurs: Weg s -> Ort und Richtung.
func _track(b: Dictionary, s: float) -> Transform3D:
	var l: float = b.L
	var r: float = b.R
	var arc := PI * r
	s = fposmod(s, 2.0 * l + 2.0 * arc)
	var x: float
	var y: float
	var a: float
	if s < l:
		x = -l / 2.0 + s
		y = -r
		a = 0.0
	elif s < l + arc:
		a = (s - l) / r
		x = l / 2.0 + r * sin(a)
		y = -r * cos(a)
	elif s < 2.0 * l + arc:
		a = PI
		x = l / 2.0 - (s - l - arc)
		y = r
	else:
		a = PI + (s - 2.0 * l - arc) / r
		x = -l / 2.0 + r * sin(a)
		y = -r * cos(a)
	return Transform3D(Basis(Vector3.UP, a - PI / 2.0), v(float(b.x) + x, float(b.y) + y, b.z))


func _place_plates() -> void:
	for i in _belt_plates.size():
		var b: Dictionary = haus.data.baender[i]
		var total := 2.0 * float(b.L) + TAU * float(b.R)
		var n := _belt_plates[i].instance_count
		for k in n:
			_belt_plates[i].set_instance_transform(k, _track(b, _belt_run[i] + k * total / n))
	for q in _belt_items:
		var t := _track(haus.data.baender[q.band], _belt_run[q.band] + float(q.s))
		(q.node as Node3D).transform = t * Transform3D(Basis(Vector3.UP, q.dreh), Vector3(0, 0.016, 0))


func _run_belts(dt: float) -> void:
	var cam := get_viewport().get_camera_3d()
	var at := _hier(cam) if cam else Vector3.ZERO
	for i in _steps.size():
		if treppe_an[i]:
			var r: Dictionary = haus.data.rolltreppen[i]
			_step_run[i] += (0.55 if r.up else -0.55) * dt
			_carry(r, dt)
	if not _steps.is_empty() and at.distance_to(v(16, 35, 2)) < 50.0:
		_place_steps()
	for i in _belt_plates.size():
		if band_an[i]:
			_belt_run[i] += 0.32 * dt
	var b0: Dictionary = haus.data.baender[0]
	if at.distance_to(v(b0.x, b0.y, 1)) < 50.0:
		_place_plates()
	for i in tor_licht:
		tor_licht[i] = maxf(0.0, tor_licht[i] - dt)
	for k: int in haus.data.spuren.size(): # Torsonde: meldet jeden Durchgang
		var s: Dictionary = haus.data.spuren[k]
		var rel := _hier(spieler) - v(s.tor[0], s.tor[1], 0)
		if absf(rel.x) < 0.45 and absf(rel.z) < 0.25 and rel.y < 1.0 and tor_licht.get(k, 0.0) <= 0.0:
			tor_licht[k] = 2.5
			FlugKlang.play(haus.parts["anz_tor_%d" % k], "piep", -4.0, 18.0)
	for w in _trays:
		if w.weg < 0.0:
			continue
		w.weg += dt * 0.85
		var far: float = 7.75 - (w.von as Vector3).distance_to(v(haus.data.spuren[w.spur].x, haus.data.spuren[w.spur].y0, haus.data.spuren[w.spur].z))
		if w.weg >= far + 6.0: # nach einer Pause wieder vorn
			w.weg = -1.0
		(w.teil as FlugTeil).target.position = (w.von as Vector3) + v(0, minf(maxf(w.weg, 0.0), far), 0)


## Rolltreppe nimmt den Spieler mit.
func _carry(r: Dictionary, dt: float) -> void:
	if spieler.mode != FlugSpieler.Mode.GEHEN or not spieler.is_on_floor():
		return
	var p := _hier(spieler)
	var y := -p.z - float(r.y0)
	if absf(p.x - float(r.x)) > 0.56 or y < 0.1 or y > float(r.run) + 2.0 * float(r.flat) - 0.1 or p.y > float(r.z1) + 0.6:
		return
	var up := y > float(r.flat) and y < float(r.flat) + float(r.run)
	if not up and p.y > 1.0 and p.y < 4.0:
		return
	var way := global_basis * v(0, 1, tan(deg_to_rad(30.0)) if up else 0.0) * (0.55 if r.up else -0.55) * dt
	if not spieler.test_move(spieler.global_transform.translated(Vector3.UP * 0.02), way):
		spieler.global_position += way


## Wie weit die Wanne auf Spur i ist (m ab Röntgengerät-Beginn), -1 = keine unterwegs.
func wanne_weg(i: int) -> float:
	for w in _trays:
		if w.spur == i and w.weg >= 0.0 and w.weg < 9.0:
			return w.weg
	return -1.0


# --- Gepäck ----------------------------------------------------------------------------------------------------------------
func _loose(m: Mesh, at: Vector3, kg: float, turn := 0.0) -> RigidBody3D:
	var b := RigidBody3D.new()
	b.mass = kg
	b.collision_layer = 4
	b.collision_mask = 1 | 2 | 4
	var c := CollisionShape3D.new()
	c.shape = m.create_convex_shape(true, true)
	b.add_child(c)
	var q := MeshInstance3D.new()
	q.mesh = m
	b.add_child(q)
	b.position = at
	b.rotation.y = turn
	add_child(b)
	loose.append(b)
	return b


func _luggage() -> void:
	var kinds := ["koffer_blau", "koffer_rot", "koffer_silber", "koffer_gelb", "tasche", "tasche_blau"]
	for i in _belt_plates.size(): # auf den Bändern
		for k in 7:
			_onto_belt(haus.mesh(kinds[(k * 2 + i) % 6]), i, k * 4.0 + rng.randf_range(0, 1.2), k % 6 > 3)
	for q: Array in koffer:
		_bags.append(_loose(haus.mesh(kinds[q[2]]), v(q[0], q[1], 0.03), 8.0 + 3.7 * int(q[2]) + rng.randf() * 3.0, rng.randf() * TAU))
	var n := 0
	for q: Array in haus.data.wagen: # freie Gepäckwagen zum Schieben
		var h := Node3D.new()
		h.position = v(q[0], q[1], q[2])
		h.rotation.y = deg_to_rad(q[3])
		add_child(h)
		var m := MeshInstance3D.new()
		m.mesh = haus.mesh("wagen")
		m.rotation.y = PI * 0.0
		h.add_child(m)
		if n % 2 == 0:
			var k := MeshInstance3D.new()
			k.mesh = haus.mesh(kinds[n % 4])
			k.position = Vector3(0, 0.185, -0.05)
			h.add_child(k)
		n += 1
		var f := _handle(h, Vector3(0.6, 1.1, 1.05), Vector3(0, 0.55, 0), "Gepäckwagen schieben")
		f.collision_layer = FlughafenBau.GRIFF
		f.action = func() -> void: spieler.wagen = h


func _handle(h: Node3D, size: Vector3, mid: Vector3, text_: String) -> FlugTeil:
	var f := FlugTeil.new()
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = size
	c.shape = s
	c.position = mid
	f.add_child(c)
	h.add_child(f)
	f.setup(h, 0.0, Vector3.ZERO)
	f.hint = text_
	movables.append(f)
	return f


func _onto_belt(m: Mesh, i: int, s: float, lying := true) -> void:
	var h := Node3D.new()
	add_child(h)
	var q := MeshInstance3D.new()
	q.mesh = m
	q.visibility_range_end = 60.0
	h.add_child(q)
	var a := m.get_aabb()
	if not lying: # Koffer liegen auf der breiten Seite
		q.transform = Transform3D(Basis(Vector3.RIGHT, PI / 2.0), Vector3(0, -a.position.z, -a.get_center().y))
		if q.transform.basis.y.z < 0.0:
			q.position.z = a.get_center().y
	var item := {"node": h, "band": i, "s": s, "dreh": rng.randf_range(-0.5, 0.5)}
	_belt_items.append(item)
	var f := _handle(h, Vector3(0.6, 0.45, 0.7), Vector3(0, 0.22, 0), "Koffer nehmen")
	f.collision_layer = FlughafenBau.GRIFF
	f.action = func() -> void:
		_belt_items.erase(item)
		var b := _loose(m, h.position + Vector3.UP * 0.25, 14.0, h.rotation.y)
		_bags.append(b)
		h.queue_free()
		b.gravity_scale = 0.0
		spieler.held = b


## Koffer auf dem Schalterband? Liefert den Koffer oder null.
func _on_scale(i: int) -> RigidBody3D:
	var s: Array = haus.data.schalter[i]
	for b in _bags:
		if is_instance_valid(b) and not b.freeze and absf(b.position.x - float(s[0])) < 0.45 and -b.position.z > float(s[1]) - 0.3 and -b.position.z < float(s[1]) + 0.75 and b.position.y < 1.2:
			return b
	return null


func _check_in(i: int) -> void:
	var b := _on_scale(i)
	if b == null:
		say("Leg zuerst ein Gepäckstück auf die Waage. Linke Maustaste nimmt und wirft es.", 5)
		return
	if spieler.held == b:
		spieler.held = null
	b.freeze = true
	_bags.erase(b)
	_travel.append({"b": b, "y": -b.position.z, "x": b.position.x, "z": b.position.y, "end": 0.0, "i": i})
	FlugKlang.play(b, "bruecke", -10.0, 12.0)
	say("Gepäck aufgegeben: %.1f kg" % b.mass, 4)


func _run_bags(dt: float) -> void:
	for t in _travel.duplicate():
		var b: RigidBody3D = t.b
		if t.end > 0.0: # verschwunden; kommt später an der Ausgabe an
			t.end -= dt
			if t.end <= 0.0:
				_onto_belt((b.get_child(1) as MeshInstance3D).mesh, 0, rng.randf() * 20.0, false)
				b.queue_free()
				_travel.erase(t)
				say("Ein Koffer ist an der Gepäckausgabe angekommen", 4)
			continue
		var band_y: float = haus.data.sammelband.y
		if t.y < band_y:
			t.y += dt * 0.7
			if t.y > band_y - 0.65: # Übergabe auf das Sammelband
				t.z = move_toward(t.z, maxf(0.36, t.z - 0.0), dt)
		else:
			var side := -1.0 if t.x < float(haus.data.sammelband.get("mitte", 0.0)) else 1.0
			t.x += side * dt * 0.9
			var edges: Array = haus.data.sammelband.raender[0 if side < 0.0 else 1]
			if (side < 0.0 and t.x < float(edges[0])) or (side > 0.0 and t.x > float(edges[1])):
				b.visible = false
				t.end = 20.0
		b.position = v(t.x, t.y, t.z)


# --- Fluggastbrücken --------------------------------------------------------------------------------------------------------------
func _bridges_setup() -> void:
	for k: String in feld.data.get("bruecken", {}):
		var d: Dictionary = feld.data.bruecken[k]
		var s := {"a": 1.0, "ziel": 1.0, "d": d}
		for n: String in ["brueckea_", "brueckeb_", "brueckek_"]:
			var m := feld.parts[n + k] as MeshInstance3D
			var b := AnimatableBody3D.new()
			b.sync_to_physics = false
			var c := CollisionShape3D.new()
			c.shape = m.mesh.create_trimesh_shape()
			b.add_child(c)
			m.add_child(b)
		var fest := feld.parts["brfest_" + k] as MeshInstance3D
		fest.create_trimesh_collision()
		var gate_ := MeshInstance3D.new() # Rolltor, wenn die Brücke nicht am Flugzeug steht
		var q := BoxMesh.new()
		q.size = Vector3(0.05, 2.4, 2.95)
		q.material = FlugMaterial.get_mat("flug_metall")
		gate_.mesh = q
		(feld.parts["brueckek_" + k] as Node3D).add_child(gate_)
		gate_.position = v(-1.36, -0.6, 1.27)
		gate_.create_convex_collision()
		s.tor = gate_
		var lip := StaticBody3D.new() # Trittfläche im Faltenbalg bis zur Türschwelle
		var lc := CollisionShape3D.new()
		var ls := BoxShape3D.new()
		ls.size = Vector3(1.36, 0.1, 2.9)
		lc.shape = ls
		lip.add_child(lc)
		(feld.parts["brueckek_" + k] as Node3D).add_child(lip)
		lip.position = v(-2.05, -0.6, 0.022)
		s.lippe = lip
		_bridges[int(k)] = s
		_pose_bridge(int(k))


func _pose_bridge(n: int) -> void:
	var s: Dictionary = _bridges[n]
	var d: Dictionary = s.d
	var rot := v(d.rot[0], d.rot[1], d.rot[2])
	var dock := v(d.cab[0], d.cab[1], d.cab[2])
	var away := dock.lerp(rot, 0.27) + Vector3(4.2, 0, 0)
	away.y = dock.y
	var a := smoothstep(0.12, 1.0, float(s.a))
	var cab := away.lerp(dock, a)
	var flat := cab - rot
	flat.y = 0.0
	var yaw := atan2(-flat.x, -flat.z)
	var base_yaw: float = d.yaw
	var k := feld.parts["brueckek_%d" % n] as Node3D
	var turned := Transform3D(Basis(Vector3.UP, yaw - base_yaw), cab)
	k.transform = turned
	var from := rot + flat.normalized() * 1.62
	var joint := cab + Vector3.UP * 0.073 - flat.normalized() * 1.9
	var way := joint - Vector3.UP * 0.07 - from
	var b := Basis.looking_at(way.normalized(), Vector3.UP)
	(feld.parts["brueckea_%d" % n] as Node3D).transform = Transform3D(b, from)
	(feld.parts["brueckeb_%d" % n] as Node3D).transform = Transform3D(b, joint)
	(feld.parts["brueckenbein_%d" % n] as Node3D).transform = Transform3D(Basis(Vector3.UP, yaw), Vector3(cab.x, 0, cab.z) - flat.normalized() * 4.2)
	var lever := feld.teile["brueckenhebel_%d" % n] as FlugTeil
	if not s.has("hebel"):
		s.hebel = Transform3D(Basis.IDENTITY, dock).affine_inverse() * lever.closed
	lever.closed = turned * (s.hebel as Transform3D)
	lever.target.transform = lever.closed
	var bellows := feld.parts["balg_%d" % n] as Node3D
	var ext := lerpf(0.35, 1.24, smoothstep(0.86, 1.0, float(s.a)))
	bellows.transform = turned * Transform3D(Basis.from_scale(Vector3(ext, 1, 1)), v(-1.40, 0, 0))
	(s.tor as Node3D).visible = s.a < 0.999
	((s.tor as Node3D).get_child(0) as StaticBody3D).collision_layer = 1 if s.a < 0.999 else 0
	(s.lippe as StaticBody3D).collision_layer = 0 if s.a < 0.999 else 1


func toggle_bridge(n: int) -> void:
	var s: Dictionary = _bridges[n]
	if s.ziel < 0.5 and not at_stand(n - 1):
		say("Am Gate steht gerade kein Flugzeug", 3)
		return
	if s.ziel > 0.5 and flotte[n - 1].doors[0].amount > 0.02:
		say("Erst die Flugzeugtür schließen", 3)
		return
	s.ziel = 0.0 if s.ziel > 0.5 else 1.0
	FlugKlang.play(feld.parts["brueckek_%d" % n], "warnung", -4.0, 60.0)


func _run_bridges(dt: float) -> void:
	for n: int in _bridges:
		var s: Dictionary = _bridges[n]
		if s.a == s.ziel:
			continue
		var k := feld.parts["brueckek_%d" % n] as Node3D
		var before := k.global_transform
		var rel := before.affine_inverse() * spieler.global_position
		s.a = move_toward(float(s.a), float(s.ziel), dt / 9.0)
		_pose_bridge(n)
		if spieler.mode == FlugSpieler.Mode.GEHEN and rel.y > -0.2 and rel.y < 2.4 and rel.x > -1.6 and rel.x < 2.6 and rel.z < 2.5 and rel.z > -1.3:
			spieler.global_position = k.global_transform * rel


# --- Flugzeuge -----------------------------------------------------------------------------------------------------------------------
func stand(i: int) -> Transform3D:
	var q: Array = staende[i]
	var sc: float = Flugzeug.data(q[0]).sc
	var turn: float = q[3]
	return Transform3D(Basis(Vector3.UP, deg_to_rad(turn)), v(q[1], q[2] + (sc if turn > 90.0 else -sc), 0))


func at_stand(i: int) -> bool:
	return _hier(flotte[i]).distance_to(stand(i).origin) < 0.6


func status(f: Dictionary) -> String:
	if int(f.gate) == 0:
		return "Pünktlich"
	return "Einsteigen" if at_stand(int(f.gate) - 1) else "Gestartet"


func _fleet() -> void:
	for i in (staende.size() if eigene < 0 else eigene):
		var p := Flugzeug.new()
		p.setup(staende[i][0])
		add_child(p)
		p.global_transform = stand_welt(i)
		flotte.append(p)
		p.crashed.connect(_crash.bind(p))
		for m in p.movables:
			movables.append(m)
		var door := p.doors[0]
		if p.kind == "klein": # Kabine zu niedrig zum Gehen: an der Tür direkt auf den Pilotensitz
			door.action = func() -> void:
				if door.amount < 0.5:
					_swing(door, 1.0)
					door.hint = "Einsteigen"
					(door.get_meta("griff") as FlugTeil).hint = "Einsteigen"
				else:
					spieler.sit(p, spieler.pilot_seat(p))
		elif p.kind == "regio":
			_ramps[p] = _airstair(p)
		else:
			door.used.connect(func(on: bool) -> void: _stairs_to(p, on))
		if p.kind in ["klein", "regio"]:
			var grip := Node3D.new() # vom Boden aus greifbar, mit Abstand zur herunterklappenden Treppe
			p.add_child(grip)
			var t: Dictionary = p.d.tueren[0]
			var f := _handle(grip, Vector3(2.4, 1.6, 0.9), Vector3(float(t.x) - 1.2, 1.2, -(float(t.y0) + float(t.y1)) / 2.0), "Tür mit Treppe")
			f.collision_layer = FlughafenBau.GRIFF
			f.locked = door.locked
			f.action = func() -> void: door.toggle()
			door.set_meta("griff", f)
		if _bridges.has(i + 1):
			door.locked = func() -> String:
				if p.airspeed() > 0.5 and not p.freeze:
					return "Türen bleiben während der Fahrt geschlossen"
				return "Die Brücke steht noch nicht am Flugzeug" if at_stand(i) and _bridges[i + 1].a < 0.999 else ""


func _swing(t: FlugTeil, a: float) -> void:
	create_tween().set_trans(Tween.TRANS_SINE).tween_method(t.set_amount, t.amount, a, 1.6)


## Begehbare Schräge über den Stufen der eigenen Flugzeugtreppe.
func _airstair(p: Flugzeug) -> CollisionShape3D:
	var t: Dictionary = p.d.tueren[0]
	var mid := -(float(t.y0) + float(t.y1)) / 2.0
	var a := Vector3(float(t.x) + 0.10, float(p.d.boden_z) + 0.005, mid)
	var drop := float(p.d.boden_z)
	var b := a + Vector3(-drop / tan(float(t.rampe[1])) - 0.05, -drop, 0)
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = Vector3(0.8, 0.1, a.distance_to(b))
	c.shape = s
	var basis_ := Basis.looking_at((b - a).normalized(), Vector3.UP)
	c.transform = Transform3D(basis_, (a + b) / 2.0 - basis_.y * 0.05)
	c.disabled = true
	p.walk.add_child(c)
	return c


## Steht ein großes Flugzeug nicht am Gate, fährt beim Öffnen der Tür eine Treppe heran.
func _stairs_to(p: Flugzeug, open: bool) -> void:
	if _treppen.has(p):
		(_treppen[p] as Node3D).queue_free()
		_treppen.erase(p)
	if not open or _bridges.has(flotte.find(p) + 1) and at_stand(flotte.find(p)):
		return
	var h := Node3D.new()
	var m := MeshInstance3D.new()
	m.mesh = (wagen["treppe_" + p.kind] as MeshInstance3D).mesh
	h.add_child(m)
	m.create_trimesh_collision()
	var t: Dictionary = p.d.tueren[0]
	var body_ := StaticBody3D.new()
	h.add_child(body_)
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	var high: float = p.d.boden_z
	var a := Vector3(0, high + 0.01, 0.0)
	var b := Vector3(0, 0.0, roundf(high / 0.19) * 0.27)
	s.size = Vector3(1.5, 0.1, a.distance_to(b))
	c.shape = s
	var basis_ := Basis.looking_at((b - a).normalized(), Vector3.UP)
	c.transform = Transform3D(basis_, (a + b) / 2.0 - basis_.y * 0.05)
	body_.add_child(c)
	add_child(h)
	h.global_transform = p.global_transform * Transform3D(Basis(Vector3.UP, -PI / 2.0), Vector3(float(t.x) - 1.42, 0, -(float(t.y0) + float(t.y1)) / 2.0))
	_treppen[p] = h
	FlugKlang.play(h, "warnung", -6.0, 50.0)


## Der Pilot sitzt: Türen zu, Brücke weg.
func _ready_to_go(p: Flugzeug) -> void:
	for t in p.doors:
		if t.amount > 0.01:
			_swing(t, 0.0)
	if p.kind == "klein":
		p.doors[0].hint = "Tür mit Treppe"
		(p.doors[0].get_meta("griff") as FlugTeil).hint = "Tür mit Treppe"
	_stairs_to(p, false)
	var i := flotte.find(p)
	if _bridges.has(i + 1):
		_bridges[i + 1].ziel = 0.0
	if i == hangar_stand and not hangar_offen:
		hangar_offen = true
		_slide_group(feld, "hangar", true, 7.0)


## N: vom Boden zur Startbahn, nach der Landung zurück zum Stand.
func _skip(p: Flugzeug) -> void:
	var on_runway := absf(-_hier(p).z - bahn_y) < 40.0
	if not p.on_ground and not p.freeze:
		say("Erst landen", 3)
		return
	if on_runway and _hier(p).x > bahn_0 + 200.0:
		spieler.hud.blink(func() -> void:
			var i := flotte.find(p)
			p.autopilot = null
			p.reset_to(stand_welt(i))
			if _bridges.has(i + 1):
				_bridges[i + 1].ziel = 1.0
			say("Zurück am Stand. E: aufstehen", 5))
		return
	spieler.hud.blink(func() -> void:
		if not p.occupied:
			p.set_live(true)
			_ready_to_go(p)
		for t in p.doors:
			t.set_amount(0.0)
		to_runway(p)
		if spieler.mode == FlugSpieler.Mode.SITZEN:
			spieler.auto_flight()
		else:
			say("Startbahn %s. Umschalt gibt Schub, S zieht hoch. T: Autopilot." % bahn_name, 8))


func to_runway(p: Flugzeug) -> void:
	p.reset_to(global_transform * Transform3D(Basis(Vector3.UP, -PI / 2.0), v(bahn_0 + 45.0, bahn_y, 0.0)))
	p.flap_goal = 0.35
	p.ctl.klappen = 0.35
	for i in p.running.size():
		p.start_engine(i, true)


func _crash(p: Flugzeug) -> void:
	FlugKlang.play(p, "aufprall", 6.0, 300.0)
	if spieler.plane != p:
		return
	say("Bruchlandung. Du startest noch einmal auf der Bahn.", 6)
	spieler.hud.blink(func() -> void:
		p.autopilot = null
		p.set_live(true)
		to_runway(p))


func _run_fleet() -> void:
	for p: Flugzeug in _ramps:
		(_ramps[p] as CollisionShape3D).disabled = p.doors[0].amount < 0.95
		p.doors[0].collision_layer = FlughafenBau.GRIFF if p.doors[0].amount > 0.9 else 2 # Stufen selbst nicht im Weg, die Schräge trägt
	var tug: Fahrzeug = wagen.get("schlepper")
	for p in flotte:
		if p.pushing != 0.0 and p.kind != "klein" and tug and not tug.driven:
			var nose: Dictionary = p.d.fahrwerk.filter(func(g: Dictionary) -> bool: return g.bug)[0]
			tug.global_transform = Transform3D(p.global_basis.orthonormalized(), p.to_global(Vector3(0, 0, -float(nose.y) - 2.75)))
			tug.speed = 0.0


# --- Fahrzeuge ------------------------------------------------------------------------------------------------------------------------------
func _vehicles() -> void:
	var src := (load("res://assets/haus/fahrzeuge.glb") as PackedScene).instantiate() as Node3D
	add_child(src)
	FlugMaterial.dress(src)
	_dress(src, false)
	var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/haus/fahrzeuge.json")).wagen
	for m: MeshInstance3D in src.find_children("treppe_*", "MeshInstance3D", true, false):
		wagen[String(m.name)] = m
		m.visible = false
	for q: Array in fahrzeuge:
		var f := Fahrzeug.new()
		var node := src.find_child(q[0], true, false) as Node3D
		f.setup(q[0], node, info[q[0]])
		add_child(f)
		if q[0] == "gepaeckschlepper":
			var t := src.find_child("anhaenger", true, false) as Node3D
			for i in 3:
				var c := t.duplicate() as Node3D
				f.add_child(c)
				f.hook(c)
		f.place(to_global(v(q[1], q[2], 0.02)), global_rotation.y + deg_to_rad(q[3]))
		f.door.action = func() -> void: spieler.drive(f)
		wagen[q[0]] = f
		movables.append(f.door)
	(src.find_child("anhaenger", true, false) as Node3D).visible = false
	for q: Array in feld.data.masten:
		var l := OmniLight3D.new()
		l.position = v(q[0], float(q[1]) - 4.0, 22.0)
		l.omni_range = 80.0
		l.light_energy = 18.0
		l.light_color = Color(1.0, 0.95, 0.86)
		l.visible = false
		add_child(l)
		_mast.append(l)


# --- Tower -------------------------------------------------------------------------------------------------------------------------------------
func _lift_doors(low: bool, open: bool) -> void:
	for sx: String in ["l", "r"]:
		var m := feld.parts["lifttuer_%s_%s" % ["u" if low else "o", sx]] as Node3D
		var x := turm.x + (-0.265 if sx == "l" else 0.265) + ((-0.5 if sx == "l" else 0.5) if open else 0.0)
		create_tween().set_trans(Tween.TRANS_SINE).tween_property(m, "position:x", x, 0.9)
		if m.get_child_count() == 0:
			var b := AnimatableBody3D.new()
			b.sync_to_physics = false
			var c := CollisionShape3D.new()
			var s := BoxShape3D.new()
			s.size = Vector3(0.53, 2.12, 0.04)
			c.shape = s
			c.position.y = 1.07
			b.add_child(c)
			m.add_child(b)
	if open and not _lift:
		get_tree().create_timer(6.0).timeout.connect(func() -> void:
			if not _lift and not _in_lift():
				_lift_doors(low, false))


func _in_lift() -> bool:
	var p := _hier(spieler)
	return absf(p.x - turm.x) < 1.1 and absf(-p.z - turm.y) < 1.4


func _ride(up: bool) -> void:
	if _lift:
		return
	_lift = true
	_lift_doors(up, false)
	await get_tree().create_timer(1.2).timeout
	FlugKlang.play(spieler, "bruecke", -12.0)
	await get_tree().create_timer(3.0).timeout
	if _in_lift():
		spieler.global_position.y += turm_h if up else -turm_h
	_lift = false
	_lift_doors(not up, true)
	FlugKlang.play(spieler, "gong", -10.0)


# --- Ablauf --------------------------------------------------------------------------------------------------------------------------------------
func _process(dt: float) -> void:
	_rasen_nach()
	super(dt)
	_clock += dt
	var r := feld.parts["radar"] as Node3D
	r.rotation.y -= dt * 1.6
	var w := feld.parts["windsack"] as Node3D
	w.rotation = Vector3(0.04 * sin(_clock * 2.1), deg_to_rad(70) + 0.22 * sin(_clock * 0.7) + 0.05 * sin(_clock * 3.3), 0.03 * sin(_clock * 5.0))
	var cam := get_viewport().get_camera_3d()
	if cam: # PAPI: weiß = zu hoch, rot = zu tief, 2 + 2 = richtig (3 Grad)
		for k in 2:
			for i in 4:
				var m := feld.parts["papi_%d_%d" % [k, i]] as MeshInstance3D
				var d := cam.global_position - m.global_position
				var deg := rad_to_deg(atan2(d.y, Vector2(d.x, d.z).length()))
				m.material_override = FlugMaterial.get_mat("papi" if deg > [3.5, 3.17, 2.83, 2.5][i] else "bahnlicht_rot")


func _physics_process(dt: float) -> void:
	if spieler == null:
		return
	_run_doors(dt)
	_run_belts(dt)
	_run_bags(dt)
	_run_bridges(dt)
	_run_fleet()
	for i: int in haus.data.schalter.size():
		if (Engine.get_physics_frames() + i) % 20 == 0:
			var b := _on_scale(i)
			waage[i] = b.mass if b else 0.0


func evening() -> void:
	pass
