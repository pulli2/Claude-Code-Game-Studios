class_name WacheAuto
extends StadtStrassenAuto
## Einsatzfahrzeug auf Grundlage der Stadtautos: Beklebung (shaders/folie.gdshader), Blaulichtbalken aus blaufahrzeuge.glb.

## Art: Vorlage, Folie, Lack, Aufbau, Lage des Aufbaus (Höhe, Längsmitte; vorn ist -z)
const ARTEN := {
	"polizei": ["skoda_octavia", "folie_polizei", Color(0.86, 0.87, 0.88), "balken_pkw", Vector2(1.46, 0.18)],
	"polizei_bus": ["mercedes_sprinter", "folie_polizei_bus", Color(0.86, 0.87, 0.88), "balken_bus", Vector2(2.60, -1.62)],
	"rettung": ["mercedes_sprinter", "folie_rettung", Color(0.87, 0.87, 0.85), "balken_bus", Vector2(2.60, -1.62)],
	"notarzt": ["skoda_octavia", "folie_notarzt", Color(0.87, 0.87, 0.85), "balken_pkw", Vector2(1.46, 0.18)],
	"kommando": ["skoda_octavia", "folie_kommando", Color(0.52, 0.018, 0.014), "balken_pkw", Vector2(1.46, 0.18)],
}
const ZIVIL := {"zivil_weiss": 0, "zivil_silber": 2, "zivil_grau": 3, "zivil_schwarz": 4, "zivil_blau": 6, "zivil_rot": 8}
const KASTENWAGEN := {"transporter_weiss": 0, "transporter_silber": 2, "transporter_anthrazit": 3, "transporter_blau": 6}
const NAH := 130.0 ## so weit bleibt die Beklebung sichtbar

static var _teile: Dictionary = {}
static var _folien := {}

var blitze: Array[MeshInstance3D] = []


## Ein Fahrzeug nach Artnamen; unbekannte Namen sind Zivilwagen.
static func neu(art: String) -> Node3D:
	if WacheLkw.MASSE.has(art):
		return WacheLkw.new(art)
	if ARTEN.has(art):
		return WacheAuto.new(art)
	if KASTENWAGEN.has(art):
		return StadtStrassenAuto.new("mercedes_sprinter", KASTENWAGEN[art])
	return StadtStrassenAuto.new("bmw_e30" if art == "zivil_rot" else "skoda_octavia", ZIVIL.get(art, 0))


func _init(art: String) -> void:
	var a: Array = ARTEN[art]
	super(a[0], 0)
	for m: Node in get_children():
		var g := m as MeshInstance3D
		if g and g.visibility_range_begin > 0.0:
			g.visibility_range_begin = NAH
			g.set_instance_shader_parameter("lack", Vector3(a[2].r, a[2].g, a[2].b))
		elif g:
			g.visibility_range_end = NAH
	(get_child(0) as MeshInstance3D).set_surface_override_material(bauteile(a[0]).lack, _folie(a[1], a[2], laenge))
	var t := teile()
	for k: String in t:
		if k == a[3] or k == a[3] + "_blitz":
			var m := MeshInstance3D.new()
			m.mesh = t[k]
			m.position = Vector3(0, a[4].x, a[4].y)
			m.rotation.y = PI
			m.visibility_range_end = 220.0
			add_child(m)
			if k.ends_with("_blitz"):
				m.visible = false
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				blitze.append(m)


static func teile() -> Dictionary:
	if _teile.is_empty():
		var s := (load("res://assets/haus/blaufahrzeuge.glb") as PackedScene).instantiate()
		WacheMaterial.dress(s)
		for m: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
			_teile[String(m.name)] = m.mesh
		s.free()
	return _teile


static func _folie(name_: String, ton: Color, l: float) -> ShaderMaterial:
	if not _folien.has(name_):
		var m := ShaderMaterial.new()
		m.shader = load("res://src/shaders/folie.gdshader")
		m.set_shader_parameter("t_folie", load("res://assets/bilder/wache/%s.png" % name_))
		m.set_shader_parameter("lack", ton)
		m.set_shader_parameter("laenge", l)
		_folien[name_] = m
	return _folien[name_]


## Blaulicht: zwei kurze Blitze je Seite im Wechsel. t in Sekunden.
func blaulicht(t: float, an := true) -> void:
	for b in blitze:
		var k := fmod(t * 2.2, 1.0)
		b.visible = an and (k < 0.12 or (k > 0.22 and k < 0.34))
