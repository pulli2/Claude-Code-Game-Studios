class_name WacheLeute
extends StadtPassanten
## Personal und Besucher der Einsatzgebäude: Figuren aus tools/uniformen.py und die Passanten der Stadt.
## Ergänzt die Stoffe für Weste, Gürtel, Kittel und Namensschild; Aufstellung kommt aus `leute` im Bauplan (assets/haus/<bau>.json).

const AUSR := {
	"ausr_leder": [Color(0.018, 0.019, 0.021), 0.42, "fabric_leather_01", 0.35],
	"ausr_stoff": [Color(0.022, 0.028, 0.040), 0.85, "rough_linen", 0.8],
	"ausr_metall": [Color(0.62, 0.63, 0.64), 0.30, "", 0.0],
	"ausr_kittel": [Color(0.80, 0.82, 0.82), 0.82, "rough_linen", 0.5],
	"ausr_schild": [Color(0.86, 0.88, 0.88), 0.35, "", 0.0],
}


static func ausruestung(n: String) -> Material:
	if _stoffe.has(n):
		return _stoffe[n]
	var m := StandardMaterial3D.new()
	m.resource_name = n
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if n.begins_with("ausr_weste"):
		m.albedo_texture = _bild(n + ".jpg")
		m.roughness = 0.88
	elif n.begins_with("ausr_schwarz") or n.begins_with("ausr_weiss"): # Schuhe: Zeichnung des Leders, Farbe des Dienstes
		var t := _bild("schuh_" + n.get_slice("_", 2) + ".jpg").get_image()
		if t.is_compressed():
			t.decompress()
		t.convert(Image.FORMAT_L8)
		t.generate_mipmaps()
		m.albedo_texture = ImageTexture.create_from_image(t)
		m.albedo_color = Color(0.10, 0.10, 0.105) if n.begins_with("ausr_schwarz") else Color(1.9, 1.9, 1.86)
		m.roughness = 0.40
	else:
		var a: Array = AUSR[n]
		m.albedo_color = a[0]
		m.roughness = a[1]
		m.metallic = 0.9 if n == "ausr_metall" else 0.0
		if a[2] != "":
			m.normal_enabled = true
			m.normal_texture = StadtMaterials.tex(a[2], "nor")
			m.normal_scale = a[3]
			m.uv1_scale = Vector3.ONE * 2.0
	_stoffe[n] = m
	return m


func person(art: String, bewegung: String, ton := Color.WHITE, ab := 0.0) -> Node3D:
	var s := super(art, bewegung, ton, ab)
	for m: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
		if m.mesh is ArrayMesh:
			for i in m.mesh.get_surface_count():
				var n := m.mesh.surface_get_material(i).resource_name
				if n.begins_with("ausr"):
					m.set_surface_override_material(i, ausruestung(n))
	return s


## Stellt alle Einträge [art, bewegung, x, y, z, grad(, ton)] des Bauplans auf; „gehen“ hat statt des Orts eine Punktliste: [art, "gehen", [[x, y], …], ton].
func aufstellen(liste: Array) -> void:
	for e: Array in liste:
		if e[2] is Array:
			var p := PackedVector3Array()
			for q: Array in e[2]:
				p.append(Vector3(q[0], q[2] if q.size() > 2 else 0.0, -q[1]))
			geht(e[0], p, fposmod(float(p[0].x) * 0.37, 1.0), false, 0.0, int(e[3]) if e.size() > 3 else 0)
		else:
			steht(e[0], e[1], Vector3(e[2], e[4], -e[3]), e[5], int(e[6]) if e.size() > 6 else 0)


## „liegen:0.3“ legt die Figur auf den Rücken, Oberkörper um 0,3 rad aufgerichtet. Ort = Fersen auf der Liegefläche, Grad wie beim Bett (0: Kopf nach hinten).
func steht(art: String, bewegung: String, ort: Vector3, deg: float, ton := 0) -> Node3D:
	if not bewegung.begins_with("liegen"):
		return super(art, bewegung, ort, deg, ton)
	var s := person(art, "stehen", TOENE[ton % TOENE.size()], 0.0)
	var k := s.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	(s.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer).active = false
	var beuge := bewegung.get_slice(":", 1).to_float()
	for n: String in ["spine05", "spine04"]: # Becken bleibt liegen, die Lendenwirbel richten den Oberkörper auf
		var b := k.find_bone(n)
		if b >= 0:
			var t := k.get_bone_global_pose(b)
			t.basis = Basis(Vector3.RIGHT, beuge * 0.5) * t.basis
			k.set_bone_global_pose(b, t)
	s.position = ort + Vector3(0, 0.115, 0)
	s.basis = Basis(Vector3.UP, deg_to_rad(deg)) * Basis(Vector3.RIGHT, -PI / 2)
	return s
