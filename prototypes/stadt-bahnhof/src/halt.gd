class_name BahnHalt
extends Node3D
## Ein kleiner Bahnhof als versetzbares Bauteil. Ursprung: Mitte des Bahnsteigs auf Bahnsteighöhe, -X/+X längs zum Gleis.
## `art` ist die Bauart (strand, stadt, flughafen, berg und das Haus dazu, berghaus). Die Station läuft nur mit einem Ort (Bahnlinie), der Figur und Züge kennt.

const STRASSE := -7.26 ## Oberkante der Insel unter den Hochbahnsteigen
const MODELLE := {"hbf": ["bahnhof_haus", "bahnhof_gleise"]}
const GLEIS := 5.65 ## Abstand der Gleise von der Mitte des Bahnsteigs

var art := "strand"
var titel := ""
var akzent := HaltBau.AKZENT
var ort: StadtOrt
var bau: HaltBau
var baue: Array[HaltBau] = [] ## alle Modelle der Station; am Hauptbahnhof mehrere
var vorplatz: BahnhofBau ## Platz vor dem Hauptbahnhof
var tore := {} ## Automatiktüren
var uhren: Array = []
var aufzuege: Array[BahnAufzug] = []
var feuer: OmniLight3D ## Kaminfeuer der Bergstation


## Baut die Station; der Knoten muss schon an seinem Platz im Baum stehen.
func aufbauen(o: StadtOrt) -> void:
	ort = o
	var vorher := o.into
	o.into = self
	for n: String in MODELLE.get(art, ["halt_" + art]):
		bau = HaltBau.new()
		bau.halt_name = titel
		bau.akzent = akzent
		add_child(bau)
		bau.load_from(o, n)
		baue.append(bau)
		_beleben()
	if art == "hbf" and ort is StadtBahnhof:
		o.house_frame = global_transform # Kollision in Weltkoordinaten
		vorplatz = BahnUmfeld.new(ort as StadtBahnhof).vorplatz(self)
		o.house_frame = Transform3D.IDENTITY
	o.into = vorher


## Pflanzen, Feuer, Spiegelsonden, Uhren, Türen und Aufzüge des zuletzt geladenen Modells.
func _beleben() -> void:
	for q: Dictionary in bau.data.get("pflanzen", []):
		_pflanze(q)
	for k: Dictionary in bau.data.get("feuer", []):
		_feuer(BahnhofBau.at(k.p), k.b)
	for r: Dictionary in bau.data.get("raeume", []):
		_sonde(BahnhofBau.at(r.p), BahnhofBau.at(r.q))
	for m: MeshInstance3D in bau.find_children("*schneehaus*", "MeshInstance3D", true, false):
		m.layers = 2 # Schnee auf dem Dach spiegelt den Himmel, nicht die Halle
	for n: String in bau.parts:
		if n.begins_with("uhr_") and n.get_slice("_", n.get_slice_count("_") - 1) in ["h", "m", "s"]:
			var u := bau.parts[n] as Node3D
			uhren.append([u, n.right(1), u.transform])
	for g: String in bau.gruppen:
		if g.contains("tuer"):
			var l: Array = bau.gruppen[g]
			tore[g] = {"teile": l, "mitte": BahnhofBau.at((l[0].get_meta("teil") as Dictionary).mitte), "a": 0.0}
	if ort is StadtBahnhof and (ort as StadtBahnhof).spieler:
		for e: Dictionary in bau.data.get("aufzuege", []):
			var a := BahnAufzug.new()
			add_child(a)
			a.aufstellen(ort as StadtBahnhof, bau, e)
			aufzuege.append(a)


func _pflanze(q: Dictionary) -> void:
	var s: String = q.sorte
	var wahl: Array = {"kuebel": [["hartriegel", 0.62], ["buchskugel", 1.0], ["hasel", 0.45]], "tanne": [["buchskugel", 1.0]]}.get(s, [["buchskugel", 1.0]])
	var w: Array = wahl[absi(hash(str(q.p))) % wahl.size()]
	ort.pflanze(w[0], q.p[0], q.p[1], q.p[2], absf(q.p[0]) * 37.0, w[1])


## Flammen und Glutlicht im offenen Kamin; p ist die Mitte des Feuers auf dem Rost.
func _feuer(p: Vector3, breite: float) -> void:
	var mat := ShaderMaterial.new()
	mat.shader = load("res://src/shaders/flamme.gdshader")
	var t := NoiseTexture2D.new()
	var n := FastNoiseLite.new()
	n.frequency = 0.018
	t.noise = n
	t.seamless = true
	mat.set_shader_parameter("noise", t)
	for i in 6:
		var f := MeshInstance3D.new()
		var m := QuadMesh.new()
		m.size = Vector2.ONE
		m.center_offset = Vector3(0, 0.5, 0)
		f.mesh = m
		f.material_override = mat
		f.extra_cull_margin = 1.0
		f.position = p + Vector3((i / 5.0 - 0.5) * breite * 0.75, 0.0, 0.05 * (i % 3 - 1))
		f.scale = Vector3(0.36, 0.42 + 0.16 * ((i * 2) % 3), 0.36)
		f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(f)
	feuer = OmniLight3D.new()
	feuer.position = p + Vector3(0, 0.35, 0.55)
	feuer.light_color = Color(1.0, 0.55, 0.24)
	feuer.light_energy = 2.2
	feuer.omni_range = 7.0
	feuer.light_specular = 0.2
	add_child(feuer)


func _process(_dt: float) -> void:
	if feuer: # ruhiges Flackern
		var z := Time.get_ticks_msec() * 0.001
		feuer.light_energy = 2.2 + 0.35 * sin(z * 9.0) * sin(z * 5.3) + 0.2 * sin(z * 17.0)


func _sonde(a: Vector3, b: Vector3) -> void:
	var p := ReflectionProbe.new()
	p.position = (a + b) / 2.0
	p.size = (b - a).abs() + Vector3(0.4, 0.1, 0.4)
	p.origin_offset = Vector3(0, minf(a.y, b.y) + 1.7 - p.position.y, 0)
	p.box_projection = true
	p.ambient_mode = ReflectionProbe.AMBIENT_COLOR
	p.ambient_color = Color(1.0, 0.95, 0.87)
	p.ambient_color_energy = 0.55
	p.max_distance = 60.0
	p.reflection_mask = 1
	p.enable_shadows = true
	p.blend_distance = 0.4
	add_child(p)


## Öffnet und schließt die Automatiktüren vor der Figur.
func tore_laufen(p: Vector3, dt: float) -> void:
	var q := global_transform.affine_inverse() * p
	for g: String in tore:
		var d: Dictionary = tore[g]
		var rel: Vector3 = q - d.mitte
		var a := move_toward(d.a, 1.0 if Vector2(rel.x, rel.z).length() < 3.2 and absf(rel.y) < 2.0 else 0.0, dt / 0.8)
		if a != d.a:
			d.a = a
			for t: BahnTeil in d.teile:
				t.set_amount(smoothstep(0.0, 1.0, a))


func uhren_stellen(s: float) -> void:
	for u: Array in uhren:
		var a := 0.0
		match u[1]:
			"h":
				a = fposmod(s / 43200.0, 1.0)
			"m":
				a = floorf(fposmod(s / 60.0, 60.0)) / 60.0
			"s":
				a = minf(fposmod(s, 60.0) / 58.5, 1.0)
		(u[0] as Node3D).transform = (u[2] as Transform3D) * Transform3D(Basis(Vector3.BACK, -a * TAU), Vector3.ZERO)
