class_name StadtPflanzen
extends RefCounted
## Bäume und Sträucher aus tools/pflanzen.py: lädt die Netze, setzt Laub- und Rindenmaterial und schaltet drei Detailstufen.
## StadtPflanzen.neu("linde_strasse_a") liefert einen fertigen Knoten, Fußpunkt im Ursprung, Maße in Metern.

const ORDNER := "res://assets/pflanzen/"
## Sichtweite der nahen und mittleren Stufe in m; Hecken früher, weil viele Stücke dicht nebeneinander stehen
const WEITE := {"baum": [24.0, 85.0], "strauch": [11.0, 38.0], "hecke": [6.0, 38.0]}
const RINDE := {
	"bark_brown_01": [Color(0.80, 0.80, 0.80), 0.40],
	"bark_brown_02": [Color(0.88, 0.86, 0.82), 0.55],
	"sakura_bark": [Color(0.80, 0.84, 0.80), 0.25],
}

static var _stoffe := {}
static var _netze := {}


static func neu(art: String) -> Node3D:
	var n := Node3D.new()
	n.name = art
	var stufen := netze(art)
	var weite: Array = WEITE["hecke" if art.begins_with("hecke") else ("baum" if stufen[0].get_aabb().size.y > 5.0 else "strauch")]
	for i in 3:
		var m := _stufe("LOD%d" % i, stufen[i], 0.0 if i == 0 else weite[i - 1], weite[i] if i < 2 else 0.0)
		# nah wirft das mittlere Netz den Schatten, fern liegt jenseits der Schattenweite
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if i == 1 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.add_child(m)
	var s := _stufe("Schatten", stufen[1], 0.0, weite[0])
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	n.add_child(s)
	for m: MeshInstance3D in n.get_children(): # gleicher Mittelpunkt, sonst fehlt am Umschaltpunkt kurz jede Stufe
		m.custom_aabb = stufen[0].get_aabb()
	return n


static func _stufe(titel: String, netz: Mesh, von: float, bis: float) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.name = titel
	m.mesh = netz
	m.visibility_range_begin = von
	m.visibility_range_end = bis
	m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED # SDFGI würde Kronen als massive Blöcke rechnen und die Straße verdunkeln
	return m


## Die drei Netze einer Art mit fertigen Materialien, zum Beispiel für MultiMesh-Stapel.
static func netze(art: String) -> Array:
	if not _netze.has(art):
		var s := (load(ORDNER + art + ".glb") as PackedScene).instantiate()
		var out := []
		for i in 3:
			var mesh := (s.find_child("LOD%d" % i, true, false) as MeshInstance3D).mesh as ArrayMesh
			for k in mesh.get_surface_count():
				mesh.surface_set_material(k, stoff(mesh.surface_get_material(k).resource_name))
			out.append(mesh)
		s.free()
		if art == "buchskugel": # nah und mittel sind gleich fein, ab der mittleren Weite genügt das ferne Netz
			out[1] = out[2]
		_netze[art] = out
	return _netze[art]


static func stoff(n: String) -> Material:
	if _stoffe.has(n):
		return _stoffe[n]
	var m := ShaderMaterial.new()
	if n.begins_with("rinde_"):
		var art := n.trim_prefix("rinde_")
		m.shader = load("res://src/shaders/rinde.gdshader")
		for q in [["bild", "diff"], ["normalen", "nor_gl"], ["arm", "arm"]]:
			m.set_shader_parameter(q[0], load(ORDNER + "%s_%s_2k.jpg" % [art, q[1]]))
		m.set_shader_parameter("ton", RINDE[art][0])
		m.set_shader_parameter("farbe", RINDE[art][1])
	elif n == "kern":
		var k := StandardMaterial3D.new()
		k.albedo_color = Color(0.030, 0.055, 0.018)
		k.roughness = 1.0
		k.metallic_specular = 0.0
		_stoffe[n] = k
		return k
	else:
		m.shader = load("res://src/shaders/laub.gdshader")
		m.set_shader_parameter("bild", load(ORDNER + n + ".png"))
		if n.begins_with("laub_"):
			m.set_shader_parameter("normalen", load(ORDNER + n + "_n.png"))
			m.set_shader_parameter("relief", 0.7)
		if n.ends_with("lorbeer") or n.ends_with("buchs"): # ledrige, glänzende Blätter
			m.set_shader_parameter("rau", 0.36 if n.ends_with("lorbeer") else 0.55)
			m.set_shader_parameter("glanz", 0.5 if n.ends_with("lorbeer") else 0.25)
			m.set_shader_parameter("durchlass", 0.45)
	_stoffe[n] = m
	return m
