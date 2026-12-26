extends SceneTree
## Rechnet src/umland_naht.res: Punkte des Berggeländes, die unter Straße und Straßenrand gesenkt werden.
## Übernimmt vorher tools/orte_bergland.raw und orte_baumfrei.raw aus tools/strassennetz.py: Geländeform und baumfreie Plätze der Orte in den Bergen.
## godot --headless --path . -s tools/umland_backen.gd     Nach Änderungen an Straßennetz oder Bergland neu starten.

const TIEFE := 0.35 ## so weit liegt das Berggelände unter dem Boden des Straßennetzes
const HOCH := 9.0   ## liegt der Berg höher über der Fahrbahn, ist es ein Tunnel und bleibt
var _unten := {}    ## Rasterpunkt -> tiefster Boden des Straßennetzes


func _init() -> void:
	_los.call_deferred()


func _los() -> void:
	var t := Bergland.neu()
	root.add_child(t)
	var s: float = t.get("vertex_spacing")
	var geformt := {} ## Rasterpunkt -> neue Höhe
	var roh := _zahlen("res://tools/orte_bergland.raw")
	for i in range(0, roh.size(), 3):
		geformt[Vector2i(roundi(roh[i] / s), roundi(roh[i + 2] / s))] = roh[i + 1]
	for k: Vector2i in geformt:
		t.data.set_height(Vector3(k.x * s, 0, k.y * s), geformt[k])
	var netz := (load("res://assets/haus/strassen.glb") as PackedScene).instantiate() as Node3D
	root.add_child(netz)
	netz.position = Vector3(StadtStrassen.WELT.x, 0, StadtStrassen.WELT.y)
	for m: MeshInstance3D in netz.find_children("*", "MeshInstance3D", true, false):
		var art := String(m.name).get_slice("_", 0)
		if not art in ["fahrbahn", "gelaende"] or (m.global_transform * m.get_aabb()).end.x < 2140.0:
			continue
		for i in m.mesh.get_surface_count():
			if m.mesh.surface_get_material(i).resource_name != "flusswasser":
				_flaeche(m.mesh.surface_get_arrays(i), m.global_transform, art == "gelaende", s)
	var aus := PackedVector3Array()
	var hub := 0.0
	for k: Vector2i in _unten:
		var innen := true # nur wo auch alle Nachbarn bedeckt sind, sonst entsteht am Rand ein Spalt
		for n: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(-1, -1), Vector2i(1, -1), Vector2i(-1, 1)]:
			innen = innen and _unten.has(k + n)
		var h := Bergland.hoehe(t, k.x * s, k.y * s)
		var soll: float = _unten[k] - TIEFE
		if innen and not is_nan(h) and h > soll and h < soll + HOCH:
			aus.append(Vector3(k.x * s, soll, k.y * s))
			hub = maxf(hub, h - soll)
			geformt.erase(k)
	for k: Vector2i in geformt:
		aus.append(Vector3(k.x * s, geformt[k], k.y * s))
	var frei := PackedVector2Array()
	roh = _zahlen("res://tools/orte_baumfrei.raw")
	for i in range(0, roh.size(), 2):
		frei.append(Vector2(roh[i], roh[i + 1]))
	var r := Resource.new()
	r.set_meta("punkte", aus)
	r.set_meta("baumfrei", frei)
	ResourceSaver.save(r, UmlandNaht.DATEN, ResourceSaver.FLAG_COMPRESS)
	print("Raster %.1f m, bedeckt %d, gesenkt %d, davon neu geformt %d, höchstens %.2f m, baumfrei %d" % [s, _unten.size(), aus.size(), geformt.size(), hub, frei.size()])
	quit()


func _zahlen(datei: String) -> PackedFloat32Array:
	return FileAccess.get_file_as_bytes(datei).to_float32_array()


func _flaeche(f: Array, g: Transform3D, boden: bool, s: float) -> void:
	var v: PackedVector3Array = g * (f[Mesh.ARRAY_VERTEX] as PackedVector3Array)
	var farbe: PackedColorArray = f[Mesh.ARRAY_COLOR] if boden else PackedColorArray()
	var ix: PackedInt32Array = f[Mesh.ARRAY_INDEX]
	for i in range(0, ix.size(), 3):
		var a := v[ix[i]]
		var b := v[ix[i + 1]]
		var c := v[ix[i + 2]]
		if maxf(a.x, maxf(b.x, c.x)) < 2140.0:
			continue
		if boden and not UmlandNaht.behalten(a, b, c, minf(farbe[ix[i]].r, minf(farbe[ix[i + 1]].r, farbe[ix[i + 2]].r))):
			continue
		var pa := Vector2(a.x, a.z)
		var pb := Vector2(b.x, b.z) - pa
		var pc := Vector2(c.x, c.z) - pa
		var det := pb.cross(pc)
		if absf(det) < 0.0001:
			continue
		for x in range(ceili(maxf(2140.0, minf(a.x, minf(b.x, c.x))) / s), floori(maxf(a.x, maxf(b.x, c.x)) / s) + 1):
			for z in range(ceili(minf(a.z, minf(b.z, c.z)) / s), floori(maxf(a.z, maxf(b.z, c.z)) / s) + 1):
				var q := Vector2(x * s, z * s) - pa
				var u := q.cross(pc) / det
				var w := pb.cross(q) / det
				if u < -0.001 or w < -0.001 or u + w > 1.001:
					continue
				var y := a.y + (b.y - a.y) * u + (c.y - a.y) * w
				var k := Vector2i(x, z)
				_unten[k] = minf(_unten.get(k, INF), y)
