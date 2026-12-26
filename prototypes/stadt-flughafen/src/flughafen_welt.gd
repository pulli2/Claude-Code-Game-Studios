class_name StadtFlughafenWelt
extends RefCounted
## Setzt den Flughafen am Strand an seinen Platz in der Karte: Gelände ebnen, Bäume und Halme freihalten, Zufahrt an den
## Kreisverkehr der Straße anschließen. Alle Angaben in Weltmetern (x zu den Bergen, z zum Strandflughafen).

const LAGE := Vector2(60, 2030) ## Ursprung des Flughafens (Eingang) in der Karte, sein x zeigt nach -z, sein y nach -x
const FELD := Rect2(-1000, -12, 1800, 452) ## eingezäuntes Flugfeld in Flughafenkoordinaten
const VORN := Rect2(-104, -62, 208, 50) ## Vorfahrt, Parkplätze und Palmengarten
const WEG := Rect2(88, -68, 64, 62) ## Promenade zur Bahnstation
const BAHN := 370.0 ## Mittellinie der Startbahn
const GRUND := -0.30 ## so tief liegt das Gelände der Stadt unter dem Flugfeld
const HANG := 0.06 ## Steigung, die der Hügel hinter der Bahn höchstens erreicht
const ZUFAHRT := [92.36, 84.0, -0.156] ## Welt x: ab hier fällt die Straße, Ende der Straße, Höhe der Vorfahrt


const KUESTE := [1290.0, 2960.0] ## z, zwischen denen neben der Bahn ein Sandstrand liegt (src/flughafen_kueste.gd)

static var _kueste: GDScript = load("res://src/kueste.gd") if ResourceLoader.exists("res://src/kueste.gd") else null


## Weltpunkt in Flughafenkoordinaten.
static func ort(x: float, z: float) -> Vector2:
	return Vector2(LAGE.y - z, LAGE.x - x)


## Höhe des Geländes unter und um den Flughafen; h ist die Höhe ohne ihn.
static func hoehe(x: float, z: float, h: float) -> float:
	var p := ort(x, z)
	if FELD.has_point(p):
		return minf(h, GRUND)
	# flacher Saum: die Dreiecke des Geländes sind bis 100 m lang und dürfen nicht durch das Flugfeld ragen
	var saum := maxf(maxf(FELD.position.x - p.x, p.x - FELD.end.x), maxf(FELD.position.y - p.y, p.y - FELD.end.y))
	if p.y > FELD.position.y and saum < 110.0 and h < 0.6:
		h = minf(h, -0.14)
	if _kueste and x < -480.0 and z > float(KUESTE[0]) and z < float(KUESTE[1]): # unter dem Sandstrand
		h -= 1.3 * (1.0 - smoothstep(58.0, 76.0, x - float(_kueste.call("bucht", -z)))) * smoothstep(0.0, 40.0, minf(z - float(KUESTE[0]), float(KUESTE[1]) - z))
	# Einflugschneise: hinter dem Bahnende steigt der Hügel sanft
	var weg := FELD.position.x - p.x
	if weg > -60.0:
		var quer := 1.0 - smoothstep(90.0, 270.0, absf(p.y - BAHN))
		h = lerpf(h, minf(h, maxf(0.0, weg) * HANG), quer)
	# Landzunge vor dem anderen Bahnende: flach genug für startende Flugzeuge
	var ab := p.x - FELD.end.x
	if ab > 0.0 and ab < 1100.0:
		h = lerpf(h, minf(h, 6.0 + ab * 0.07), 1.0 - smoothstep(130.0, 340.0, absf(p.y - BAHN)))
	return h


## Keine Bäume und Wiesenhalme auf dem Gelände, keine hohen Bäume in der Einflugschneise.
static func frei(x: float, z: float) -> bool:
	var p := ort(x, z)
	if p.distance_to(Vector2(0, -70)) < 15.0: # Insel im Kreisverkehr
		return true
	return FELD.grow(6.0).has_point(p) or VORN.grow(3.0).has_point(p) or WEG.has_point(p) or (p.x < FELD.position.x and absf(p.y - BAHN) < 80.0)


## Vor dem Aufbau der Straßenszene: plan ist assets/haus/strassen.json, ursprung ihre Lage in der Karte (x, z).
static func freihalten(plan: Dictionary, ursprung: Vector2) -> void:
	for k: String in ["wald", "baeume", "straeucher"]:
		var bleibt := []
		for b: Array in plan[k]:
			var x: float = ursprung.x + b[1]
			var z: float = ursprung.y - b[2]
			if frei(x, z):
				continue
			b[3] = hoehe(x, z, b[3])
			bleibt.append(b)
		plan[k] = bleibt


## Löscht auf der Halmkarte des Straßennetzes den Bewuchs auf dem Gelände (Blau = Dichte).
static func halme_frei(bild: Image, h: Dictionary, ursprung: Vector2) -> void:
	var m := float(h.mass)
	for r: Rect2 in [FELD.grow(4.0), VORN]:
		for j in range(maxi(0, int((float(h.y1) - ursprung.y + LAGE.y - r.end.x) / m)), mini(bild.get_height(), int((float(h.y1) - ursprung.y + LAGE.y - r.position.x) / m) + 1)):
			for i in range(maxi(0, int((LAGE.x - r.end.y - ursprung.x - float(h.x0)) / m)), mini(bild.get_width(), int((LAGE.x - r.position.y - ursprung.x - float(h.x0)) / m) + 1)):
				var c := bild.get_pixel(i, j)
				bild.set_pixel(i, j, Color(c.r, c.g, 0.0))


## Passt die Netze der Straßenszene an: Gelände unter das Flugfeld, Ende der Zufahrt auf die Höhe der Vorfahrt.
static func anpassen(netz: Node3D) -> void:
	for m: MeshInstance3D in netz.find_children("*", "MeshInstance3D", true, false):
		var art := String(m.name).get_slice("_", 0)
		if not art in ["gelaende", "fahrbahn", "stadt"]:
			continue
		var g := m.global_transform
		var a := g * m.get_aabb()
		if a.position.x > 160.0 or  a.end.z < 200.0:
			continue
		if art != "gelaende" and (a.position.x > ZUFAHRT[0] or a.end.z < 2000.0 or a.position.z > 2060.0):
			continue
		_verbiege(m, g, art == "gelaende")


static func _verbiege(m: MeshInstance3D, g: Transform3D, land: bool) -> void:
	var zurueck := g.affine_inverse()
	var neu := ArrayMesh.new()
	var anders := false
	for s in m.mesh.get_surface_count():
		var f := m.mesh.surface_get_arrays(s)
		var stoff := m.mesh.surface_get_material(s)
		if land and stoff.resource_name == "flusswasser" and (g * m.get_aabb()).position.x < -340.0:
			var tief: PackedVector3Array = f[Mesh.ARRAY_VERTEX]
			for i in tief.size():
				tief[i].y -= 0.5 # darüber liegt das Meer mit Brandung
			f[Mesh.ARRAY_VERTEX] = tief
			anders = true
		if stoff.resource_name != "flusswasser":
			var ecken: PackedVector3Array = f[Mesh.ARRAY_VERTEX]
			var bewegt := {}
			for i in ecken.size():
				var p := g * ecken[i]
				var y := hoehe(p.x, p.z, p.y) if land else p.y + float(ZUFAHRT[2]) * clampf((float(ZUFAHRT[0]) - p.x) / (float(ZUFAHRT[0]) - float(ZUFAHRT[1])), 0.0, 1.0)
				if absf(y - p.y) > 0.001:
					bewegt[i] = absf(y - p.y)
					ecken[i] = zurueck * Vector3(p.x, y, p.z)
			if not bewegt.is_empty():
				anders = true
				f[Mesh.ARRAY_VERTEX] = ecken
				_normalen(f, bewegt)
		neu.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, f)
		neu.surface_set_material(neu.get_surface_count() - 1, stoff)
	if anders:
		m.mesh = neu


## Neue Normalen für verschobene Ecken aus den Dreiecken ringsum.
static func _normalen(f: Array, bewegt: Dictionary) -> void:
	var v: PackedVector3Array = f[Mesh.ARRAY_VERTEX]
	var n: PackedVector3Array = f[Mesh.ARRAY_NORMAL]
	var ix: PackedInt32Array = f[Mesh.ARRAY_INDEX]
	var summe := {}
	for i in range(0, ix.size(), 3):
		if not (bewegt.has(ix[i]) or bewegt.has(ix[i + 1]) or bewegt.has(ix[i + 2])):
			continue
		var q := (v[ix[i + 2]] - v[ix[i]]).cross(v[ix[i + 1]] - v[ix[i]]) # Länge = Gewicht nach Fläche
		for k in 3:
			summe[ix[i + k]] = summe.get(ix[i + k], Vector3.ZERO) + q
	for i: int in bewegt:
		if bewegt[i] > 0.3 and summe.has(i) and (summe[i] as Vector3).length() > 0.0:
			var q := (summe[i] as Vector3).normalized()
			n[i] = q if q.y > 0.0 else -q
	f[Mesh.ARRAY_NORMAL] = n


## Stellt den Flughafen auf. Ist die Spielfigur ein FlugSpieler, kann sie dort alles bedienen und fliegen.
static func strand(ziel: StadtOrt) -> StadtFlughafen:
	var f := (load("res://src/flughafen_strand.tscn") as PackedScene).instantiate() as StadtFlughafen
	f.eingebettet = true
	f.top_level = true
	f.transform = Transform3D(Basis(Vector3.UP, PI / 2.0), Vector3(LAGE.x, 0.0, LAGE.y))
	ziel.add_child(f)
	if ResourceLoader.exists("res://src/flughafen_kueste.gd") and ziel.has_method("boden"): # das Zentrum hat seine Küste schon
		var k := (load("res://src/flughafen_kueste.gd") as GDScript).new() as Node3D
		k.top_level = true
		k.set("spieler", ziel.player)
		ziel.add_child(k)
		ziel.player.eye.far = maxf(ziel.player.eye.far, 26000.0)
	if ziel.player is FlugSpieler:
		f.uebernimm(ziel.player as FlugSpieler)
	return f
