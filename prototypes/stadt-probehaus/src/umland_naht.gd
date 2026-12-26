class_name UmlandNaht
extends RefCounted
## Fügt Straßennetz und Bergland zusammen. Beide bringen eigenes Gelände mit: Neben der Straße gilt das des Straßennetzes,
## weiter weg das der Berge. tools/umland_backen.gd rechnet vor, wo das Berggelände unter die Straße gesenkt wird.

const DATEN := "res://src/umland_naht.res"
const AB := 2200.0 ## Welt x, ab hier trägt das Bergland den Boden
const FELD := 30.0 ## Raster für den Wald neben der Straße in m
const SAUM := 0.97 ## Abstand zur Straße (Farbe Rot, 1 = 8 m), bis zu dem das Straßennetz seinen Boden behält


## Behält ein Dreieck des Straßengeländes? a, b, c in Weltkoordinaten, rot = kleinster Abstand zur Straße.
static func behalten(a: Vector3, b: Vector3, c: Vector3, rot: float) -> bool:
	return rot < SAUM or minf(a.x, minf(b.x, c.x)) < AB


## Entfernt den Boden des Straßennetzes dort, wo die Berge stehen.
static func strassenboden(netz: Node3D) -> void:
	for m: MeshInstance3D in netz.find_children("gelaende*", "MeshInstance3D", true, false):
		var g := m.global_transform
		if (g * m.get_aabb()).end.x < AB:
			continue
		var neu := ArrayMesh.new()
		for s in m.mesh.get_surface_count():
			var f := m.mesh.surface_get_arrays(s)
			var stoff := m.mesh.surface_get_material(s)
			if f[Mesh.ARRAY_COLOR] != null and stoff.resource_name != "flusswasser":
				var bleibt := _auswahl(f, g)
				if bleibt.is_empty():
					continue
				f[Mesh.ARRAY_INDEX] = bleibt
			neu.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, f)
			neu.surface_set_material(neu.get_surface_count() - 1, stoff)
		m.mesh = neu
		m.visible = neu.get_surface_count() > 0


static func _auswahl(f: Array, g: Transform3D) -> PackedInt32Array:
	var v: PackedVector3Array = g * (f[Mesh.ARRAY_VERTEX] as PackedVector3Array)
	var farbe: PackedColorArray = f[Mesh.ARRAY_COLOR]
	var ix: PackedInt32Array = f[Mesh.ARRAY_INDEX]
	var aus := PackedInt32Array()
	for i in range(0, ix.size(), 3):
		var a := ix[i]
		var b := ix[i + 1]
		var c := ix[i + 2]
		if behalten(v[a], v[b], v[c], minf(farbe[a].r, minf(farbe[b].r, farbe[c].r))):
			aus.append_array([a, b, c])
	return aus


## Senkt das Berggelände unter die Straße. Liefert die Zahl der Punkte.
static func senken(gelaende: Node3D) -> int:
	if not ResourceLoader.exists(DATEN):
		return 0
	var punkte: PackedVector3Array = load(DATEN).get_meta("punkte")
	var d: Object = gelaende.get("data")
	for p in punkte:
		d.set_height(p, p.y)
	d.update_maps(0, true, false) # 0 = Höhenkarten
	_roden(gelaende)
	return punkte.size()


## Nimmt die Bäume des Berglands von neuen Straßen und Plätzen. Muss laufen, bevor Baumkoerper die Stämme liest.
static func _roden(gelaende: Node3D) -> void:
	var frei := {} ## Rasterzelle -> true
	var s: float = gelaende.get("vertex_spacing")
	for p: Vector2 in load(DATEN).get_meta("baumfrei", PackedVector2Array()):
		frei[Vector2i(roundi(p.x / s), roundi(p.y / s))] = true
	if frei.is_empty():
		return
	var weite: float = float(gelaende.get("region_size")) * s
	for r: Object in gelaende.get("data").get_regions_active():
		var ecke := Vector2(r.location) * weite
		var arten: Dictionary = r.instances
		for art: Variant in arten:
			for zelle: Variant in arten[art]:
				var satz: Array = arten[art][zelle]
				var orte: Array[Transform3D] = []
				var toene := PackedColorArray()
				for i in (satz[0] as Array).size():
					var o: Vector3 = satz[0][i].origin
					if not frei.has(Vector2i(roundi((o.x + ecke.x) / s), roundi((o.z + ecke.y) / s))):
						orte.append(satz[0][i])
						toene.append(satz[1][i])
				if orte.size() < (satz[0] as Array).size():
					arten[art][zelle] = [orte, toene, true]
	gelaende.get("instancer").update_mmis(-1, Vector2i(2147483647, 2147483647), true)


## Die Berge haben eigenen Wald. Vom Wald des Straßennetzes bleiben dort nur die Bäume nahe der Straße.
static func wald(plan: Dictionary) -> void:
	if not ResourceLoader.exists(DATEN):
		return
	var feld := {}
	for p: Vector3 in load(DATEN).get_meta("punkte"):
		feld[Vector2i(floori(p.x / FELD), floori(p.z / FELD))] = true
	var nah := {}
	for k: Vector2i in feld:
		for i in range(-1, 2):
			for j in range(-1, 2):
				nah[k + Vector2i(i, j)] = true
	for art: String in ["wald", "baeume", "straeucher"]:
		plan[art] = (plan[art] as Array).filter(func(b: Array) -> bool:
			var x: float = b[1] + StadtStrassen.WELT.x
			var z: float = StadtStrassen.WELT.y - b[2]
			return x < AB or nah.has(Vector2i(floori(x / FELD), floori(z / FELD))))
