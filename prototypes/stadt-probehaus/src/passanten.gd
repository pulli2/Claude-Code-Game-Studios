class_name StadtPassanten
extends Node3D
## Menschen auf Gehwegen, Platz und Bänken. Die Personen kommen aus tools/menschen.py (Körper, Kleidung, Bewegungen);
## hier bekommen sie ihre Stoffe, laufen ihre Wege, weichen einander aus und warten an der Fahrbahn.

const ORDNER := "res://assets/menschen/"
const ARTEN := ["m_anzug", "f_jeans", "m_shirt", "f_kostuem", "m_pulli", "f_kleid", "m_sakko", "f_rock", "m_blau", "f_sport", "m_hemd", "f_alt"]
const SICHTWEITE := 190.0
const ABSTAND := 0.62 ## seitlicher Abstand zweier Personen in m, wenn sie aneinander vorbeigehen
## Farbvarianten der Kleidung (multipliziert auf den Stoff)
const TOENE := [Color(1, 1, 1), Color(0.72, 0.78, 0.90), Color(0.95, 0.80, 0.70), Color(0.70, 0.82, 0.72), Color(0.62, 0.62, 0.66), Color(1.0, 0.93, 0.78)]
const TELEFON := Vector3(0.075, 0.150, 0.009)

static var _stoffe := {}
static var _tempo := {}

var verkehr: StadtStrassenVerkehr ## Autos, vor denen Fußgänger auf der Fahrbahn warten
var leute := [] ## {node, spieler, weg, laenge, s, tempo, ist, seite, rueck}
var _takt := 0


static func _bild(n: String) -> Texture2D:
	return load(ORDNER + n) if ResourceLoader.exists(ORDNER + n) else null


## Stoff zu einem Materialnamen aus der glb-Datei: haut_, auge_, braue_, wimper, haar_, kleid_, schuh_.
static func stoff(n: String, ton := Color.WHITE) -> Material:
	var key := n + ton.to_html()
	if _stoffe.has(key):
		return _stoffe[key]
	if n.begins_with("kleid"):
		var k := ShaderMaterial.new()
		k.shader = load("res://src/shaders/kleid.gdshader")
		k.set_shader_parameter("t_farbe", _bild(n + ".jpg"))
		k.set_shader_parameter("ton", ton)
		k.set_shader_parameter("t_gewebe", load("res://assets/textures/rough_linen/nor.jpg"))
		if ResourceLoader.exists(ORDNER + n + "_n.jpg"):
			k.set_shader_parameter("t_form", _bild(n + "_n.jpg"))
		_stoffe[key] = k
		return k
	var m := StandardMaterial3D.new()
	m.resource_name = n
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	m.albedo_texture = _bild(n + ".jpg") if ResourceLoader.exists(ORDNER + n + ".jpg") else _bild(n + ".png")
	var nor := _bild(n + "_n.jpg")
	if nor:
		m.normal_enabled = true
		m.normal_texture = nor
	if n.begins_with("haut"):
		m.albedo_color = Color(0.93, 0.87, 0.84)
		m.roughness = 0.52
		m.metallic_specular = 0.40
		# Ohne Hautstreuung (subsurf_scatter): Schon ein einziges solches Material lässt Godot alle Materialien der Stadt neu übersetzen.
		# Das kostet beim ersten Bild Gigabytes und blieb mit wenigen Threads ganz stehen (qa-log 140).
		m.rim_enabled = true
		m.rim = 0.10
		m.rim_tint = 0.7
	elif n.begins_with("auge"):
		m.roughness = 0.06
		m.metallic_specular = 0.6
	elif n.begins_with("haar") or n.begins_with("braue") or n == "wimper":
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
		m.alpha_scissor_threshold = 0.38 if n.begins_with("haar") else 0.22
		m.albedo_color = Color.WHITE if n.begins_with("haar") else Color(0.9, 0.75, 0.65)
		m.alpha_antialiasing_mode = BaseMaterial3D.ALPHA_ANTIALIASING_ALPHA_TO_COVERAGE
		m.alpha_antialiasing_edge = 0.25
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.roughness = 0.60
		m.anisotropy_enabled = true
		m.anisotropy = 0.5
		m.metallic_specular = 0.30
	elif n.begins_with("schuh"):
		m.roughness = 0.42
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
	_stoffe[key] = m
	return m


## Stellt eine Person auf und startet ihre Bewegung an zufälliger Stelle.
func person(art: String, bewegung: String, ton := Color.WHITE, ab := 0.0) -> Node3D:
	var s := (load(ORDNER + art + ".glb") as PackedScene).instantiate() as Node3D
	add_child(s)
	for m: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
		m.visibility_range_end = SICHTWEITE
		m.lod_bias = 0.8
		m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		m.extra_cull_margin = 0.6
		for i in m.mesh.get_surface_count():
			var n := m.mesh.surface_get_material(i).resource_name
			m.set_surface_override_material(i, stoff(n, ton if n.begins_with("kleid") else Color.WHITE))
	var a := s.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	a.play(bewegung)
	a.seek(ab * a.current_animation_length, true)
	if bewegung.contains("handy"):
		_telefon(s)
	return s


func _telefon(s: Node3D) -> void:
	var k := s.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	var b := BoneAttachment3D.new()
	b.bone_name = "wrist_R"
	k.add_child(b)
	var ruhe := k.get_bone_global_rest(k.find_bone("wrist_R"))
	var ell := k.get_bone_global_rest(k.find_bone("lowerarm01_R"))
	var hand := (ruhe.origin - ell.origin).normalized() # Richtung der Finger in Ruhehaltung
	var nach := Vector3.BACK - hand * hand.dot(Vector3.BACK) # Daumenseite
	nach = nach.normalized()
	var flach := hand.cross(nach).normalized() # aus der Handfläche heraus: nach unten in Ruhehaltung
	if flach.y > 0.0:
		flach = -flach
	var g := MeshInstance3D.new()
	var netz := BoxMesh.new()
	netz.size = TELEFON
	g.mesh = netz
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.02, 0.02, 0.024)
	m.roughness = 0.2
	m.metallic = 0.3
	g.material_override = m
	g.transform = Transform3D(Basis(nach, hand, nach.cross(hand)), hand * 0.105 + flach * 0.034 + nach * 0.01)
	b.add_child(g)
	var bild := MeshInstance3D.new() # leuchtende Anzeige
	var q := QuadMesh.new()
	q.size = Vector2(0.066, 0.138)
	bild.mesh = q
	var l := StandardMaterial3D.new()
	l.albedo_color = Color(0.05, 0.06, 0.07)
	l.emission_enabled = true
	l.emission = Color(0.62, 0.78, 1.0)
	l.emission_energy_multiplier = 1.2
	bild.material_override = l
	bild.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var hin := signf(nach.cross(hand).dot(flach))
	bild.position = Vector3(0, 0, hin * 0.0052)
	if hin < 0:
		bild.rotation.y = PI
	g.add_child(bild)


## Steht oder sitzt an einem Ort. deg: Blickrichtung, 0 = nach Süden (+z).
func steht(art: String, bewegung: String, ort: Vector3, deg: float, ton := 0) -> Node3D:
	var s := person(art, bewegung, TOENE[ton % TOENE.size()], fposmod(ort.x * 0.37 + ort.z * 0.61, 1.0))
	s.position = ort
	s.rotation.y = deg_to_rad(deg)
	_koerper(s, 0.26, 1.7 if not bewegung.begins_with("sitzen") else 1.2)
	return s


func _koerper(s: Node3D, r: float, h: float) -> void:
	var b := AnimatableBody3D.new()
	b.sync_to_physics = false
	var c := CollisionShape3D.new()
	var k := CapsuleShape3D.new()
	k.radius = r
	k.height = h
	c.shape = k
	c.position.y = h / 2.0
	b.add_child(c)
	s.add_child(b)


## Läuft einen Weg aus Weltpunkten hin und her oder im Kreis (geschlossen). seite: Versatz nach rechts, damit Gegenverkehr aneinander vorbeikommt.
func geht(art: String, punkte: PackedVector3Array, anfang: float, geschlossen := false, seite := 0.35, ton := 0, handy := false) -> Dictionary:
	if _tempo.is_empty():
		_tempo = JSON.parse_string(FileAccess.get_file_as_string(ORDNER + "menschen.json"))
	var c := Curve3D.new()
	c.bake_interval = 0.25
	var n := punkte.size()
	for i in n + int(geschlossen): # Ecken weich ausrunden
		var p := punkte[i % n]
		var vor := punkte[(i - 1 + n) % n] if geschlossen or i > 0 else p
		var nach := punkte[(i + 1) % n] if geschlossen or i < n - 1 else p
		var t := (nach - vor).normalized() * minf(1.1, minf(p.distance_to(vor), p.distance_to(nach)) * 0.4)
		c.add_point(p, -t, t)
	var s := person(art, "gehen_handy" if handy else "gehen", TOENE[ton % TOENE.size()], fposmod(anfang * 7.3, 1.0))
	_koerper(s, 0.25, 1.7)
	var w := {"node": s, "spieler": s.find_children("*", "AnimationPlayer", true, false)[0], "weg": c, "laenge": c.get_baked_length(), "s": anfang * c.get_baked_length(),
		"tempo": float(_tempo[art]["gehen_handy" if handy else "gehen"]), "ist": 1.0, "seite": seite, "kreis": geschlossen, "rueck": false, "clip": "gehen_handy" if handy else "gehen", "dreh": 0.0}
	leute.append(w)
	_stelle(w, 1.0)
	return w


func _ort(w: Dictionary, s: float) -> Transform3D:
	var c := w.weg as Curve3D
	var l: float = w.laenge
	s = fposmod(s, l) if w.kreis else clampf(s, 0.0, l)
	var a := c.sample_baked(s, true)
	var d := c.sample_baked(minf(s + 0.3, l), true) - c.sample_baked(maxf(s - 0.3, 0.0), true)
	d.y = 0.0
	d = d.normalized() * (-1.0 if w.rueck else 1.0)
	return Transform3D(Basis(Vector3.UP, atan2(d.x, d.z)), a + Vector3(-d.z, 0, d.x) * (float(w.seite) + float(w.get("aus", 0.0))))


func _stelle(w: Dictionary, weich: float) -> void:
	var t := _ort(w, w.s)
	var n := w.node as Node3D
	n.position = n.position.lerp(t.origin, weich) if weich < 1.0 else t.origin
	n.rotation.y = lerp_angle(n.rotation.y, t.basis.get_euler().y, weich)


func _process(dt: float) -> void:
	_takt += 1
	var cam := get_viewport().get_camera_3d()
	for i in leute.size():
		var w: Dictionary = leute[i]
		var n := w.node as Node3D
		if not n.visible: # wartet in src/stadtleben.gd auf einen neuen Ort
			continue
		if (i + _takt) % 5 == 0:
			w.soll = _frei(w, n)
		var soll: float = w.get("soll", 1.0)
		w.aus = move_toward(w.get("aus", 0.0), w.get("aus_soll", 0.0), dt * 0.55)
		w.ist = move_toward(w.ist, soll, dt * 2.2)
		var a := w.spieler as AnimationPlayer
		if w.ist < 0.06 and a.current_animation != "stehen":
			a.play("stehen", 0.35)
		elif w.ist >= 0.06:
			if a.current_animation != w.clip:
				a.play(w.clip, 0.3)
			a.speed_scale = (0.35 + 0.65 * w.ist) * float(w.get("eile", 1.0))
		if a.current_animation == "stehen":
			a.speed_scale = 1.0
		w.s += w.tempo * float(w.get("eile", 1.0)) * w.ist * dt * (-1.0 if w.rueck else 1.0)
		if w.kreis:
			w.s = fposmod(w.s, w.laenge)
		elif w.s > w.laenge or w.s < 0.0:
			w.rueck = not w.rueck
			w.s = clampf(w.s, 0.0, w.laenge)
		_stelle(w, minf(1.0, dt * 6.0))
		if cam: # Ferne Figuren bewegen ihr Skelett nicht mehr mit
			a.active = cam.global_position.distance_squared_to(n.global_position) < 120.0 * 120.0


## Wie frei der Weg voraus ist: 1 geht, 0 bleibt stehen (Vordermann, Auto auf der Fahrbahn). Entgegenkommenden weicht die Person seitlich aus.
func _frei(w: Dictionary, n: Node3D) -> float:
	var f := n.basis.z
	var frei := 1.0
	w.aus_soll = 0.0
	for o: Dictionary in leute:
		if o == w:
			continue
		var d := (o.node as Node3D).position - n.position
		var vor := d.dot(f)
		if vor > 0.0 and vor < 1.5 and absf(d.dot(n.basis.x)) < 0.42 and (o.node as Node3D).basis.z.dot(f) > 0.3:
			frei = minf(frei, clampf((vor - 0.7) / 0.8, 0.0, 1.0))
		elif vor > -0.3 and vor < 3.2:
			var quer := d.dot(n.basis.x)
			if absf(quer) < ABSTAND:
				w.aus_soll = (1.0 if quer > 0.0 else -1.0) * minf(ABSTAND - absf(quer) + absf(w.get("aus", 0.0)), 0.45)
	if w.has("warte") and (w.warte as Callable).call(w, f):
		return 0.0
	if verkehr and (n.position + f * 1.2).y < 0.1 and _ort(w, w.s + (-1.0 if w.rueck else 1.0)).origin.y < -0.03 and _auto_naht(n.position, f):
		return 0.0
	return frei


## Steht die Person vor einer Fahrspur, in der gleich ein Auto kommt oder gerade eines vorbeifährt? Bremsende Autos lassen sie gehen.
func _auto_naht(p: Vector3, f: Vector3) -> bool:
	for w: Dictionary in verkehr.wagen:
		var a := w.node as StadtStrassenAuto
		var d := p - a.position
		if absf(d.x) > 45.0 or absf(d.z) > 12.0:
			continue
		var quer := d.dot(a.basis.x)
		var rand := absf(quer) - a.breite * 0.5
		if rand < 0.3 or rand > 1.6 or signf(quer) == signf(f.dot(a.basis.x)):
			continue
		var weit := d.dot(-a.basis.z) - a.laenge * 0.5
		if weit > -a.laenge - 0.4 and (weit < 0.3 or (float(w.v) > 1.5 and weit < float(w.v) * 2.6 + 2.0)):
			return true
	return false
