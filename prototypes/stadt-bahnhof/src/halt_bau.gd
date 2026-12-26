class_name HaltBau
extends BahnhofBau
## Modell eines kleinen Bahnhofs aus blender/haltepunkt.py: setzt den Namen der Station und ihre Kennfarbe ein.
## Alle Stationen einer Bauart teilen sich die Netze, nur Flächen in der Kennfarbe werden je Station ausgetauscht.

const AKZENT := "halt_akzent"

var halt_name := ""
var akzent := AKZENT


func load_from(place: StadtOrt, file: String) -> void:
	super(place, file)
	if akzent == AKZENT:
		return
	var neu := BahnMaterial.get_mat(akzent)
	for k: String in parts:
		var m := parts[k] as MeshInstance3D
		if m == null or m.mesh == null:
			continue
		for i in m.mesh.get_surface_count():
			if _ist_akzent(m.mesh, i):
				m.set_surface_override_material(i, neu)


static func _ist_akzent(m: Mesh, i: int) -> bool:
	var q := m.surface_get_material(i)
	return q != null and q.resource_name == AKZENT


func _stacks() -> void:
	if akzent != AKZENT: # ein Stapel kennt kein Material je Fläche: eigene Kopie des Netzes
		for n: String in meshes:
			var m: Mesh = meshes[n]
			var eigen: Mesh = null
			for i in m.get_surface_count():
				if _ist_akzent(m, i):
					if eigen == null:
						eigen = m.duplicate() as Mesh
					eigen.surface_set_material(i, BahnMaterial.get_mat(akzent))
			if eigen:
				meshes[n] = eigen
	super()


func _name(n: Dictionary) -> void:
	var q := n.duplicate()
	q.t = String(n.t).replace("{HALT}", halt_name.to_upper())
	super(q)
