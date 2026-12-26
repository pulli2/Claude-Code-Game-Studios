class_name StadtFlughafenBerg
extends RefCounted
## Setzt den Flughafen Berg an seinen Platz in der Karte (Szene mit Straßennetz): Eingang bei Welt (1720, -1500), Startbahn bei x 2090.
## Westlich der Schwelle liegen 140 m hohe Hügel. Darum setzt der Anflug erst 1200 m hinter der Schwelle auf und ist mit 4,6 Grad steiler.

const LAGE := Vector2(1720, -1500)
const FELD := Rect2(1700, -2060, 470, 3300) ## eingezäuntes Flugfeld in Weltmetern (x, z)
const VORN := Rect2(1612, -1640, 92, 280) ## Vorfahrt und Parkplätze
const GRUND := -0.30


static func frei(x: float, z: float) -> bool:
	return FELD.grow(4.0).has_point(Vector2(x, z)) or VORN.has_point(Vector2(x, z))


static func freihalten(plan: Dictionary, ursprung: Vector2) -> void:
	for k: String in ["wald", "baeume", "straeucher"]:
		plan[k] = (plan[k] as Array).filter(func(b: Array) -> bool: return not frei(ursprung.x + b[1], ursprung.y - b[2]))


## Löscht auf der Halmkarte des Straßennetzes den Bewuchs auf dem Gelände (Blau = Dichte).
static func halme_frei(bild: Image, h: Dictionary, ursprung: Vector2) -> void:
	var m := float(h.mass)
	for r: Rect2 in [FELD.grow(4.0), VORN]:
		for j in range(maxi(0, int((float(h.y1) - ursprung.y + r.position.y) / m)), mini(bild.get_height(), int((float(h.y1) - ursprung.y + r.end.y) / m) + 1)):
			for i in range(maxi(0, int((r.position.x - ursprung.x - float(h.x0)) / m)), mini(bild.get_width(), int((r.end.x - ursprung.x - float(h.x0)) / m) + 1)):
				var c := bild.get_pixel(i, j)
				bild.set_pixel(i, j, Color(c.r, c.g, 0.0))


## Senkt das Gelände der Straßenszene unter das Flugfeld.
static func anpassen(netz: Node3D) -> void:
	for m: MeshInstance3D in netz.find_children("gelaende*", "MeshInstance3D", true, false):
		var g := m.global_transform
		var a := g * m.get_aabb()
		if not Rect2(a.position.x, a.position.z, a.size.x, a.size.z).intersects(FELD.merge(VORN)):
			continue
		var zurueck := g.affine_inverse()
		var neu := ArrayMesh.new()
		for s in m.mesh.get_surface_count():
			var f := m.mesh.surface_get_arrays(s)
			var ecken: PackedVector3Array = f[Mesh.ARRAY_VERTEX]
			for i in ecken.size():
				var p := g * ecken[i]
				if p.y > GRUND and (FELD.has_point(Vector2(p.x, p.z)) or VORN.has_point(Vector2(p.x, p.z))):
					ecken[i] = zurueck * Vector3(p.x, GRUND, p.z)
			f[Mesh.ARRAY_VERTEX] = ecken
			neu.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, f)
			neu.surface_set_material(s, m.mesh.surface_get_material(s))
		m.mesh = neu


static func berg(ziel: StadtOrt) -> StadtFlughafen:
	var f := (load("res://src/flughafen.tscn") as PackedScene).instantiate() as StadtFlughafen
	f.eingebettet = true
	f.seite = 1.0 # Platzrunde über der Stadt, nicht über den Bergen
	f.aufsetz = 1200.0
	f.gleit = 0.08
	f.top_level = true
	f.transform = lage()
	ziel.add_child(f)
	if ziel.player is FlugSpieler:
		f.uebernimm(ziel.player as FlugSpieler)
	return f


static func lage() -> Transform3D:
	return Transform3D(Basis(Vector3.UP, -PI / 2.0), Vector3(LAGE.x, 0.0, LAGE.y))
