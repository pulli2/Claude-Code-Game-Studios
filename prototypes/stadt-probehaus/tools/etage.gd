extends SceneTree
## Bilddienst für einzelne Etagen, ohne die ganze Straße und ohne Import: liest die glb- und json-Dateien aus assets/haus/stock direkt.
## Läuft dauerhaft, weil nur das erste Bild (Übersetzen der Shader) langsam ist. Bedienung über tools/bild.sh.
## Auftrag: Zeile 1 "haus breite modi", danach je Zeile eine Ansicht "name k u,y,z u,y,z [fov] [ev]" oder "name k plan".
## Modi (kommagetrennt): grob = Stellprobe ohne Schatten, gi = mit SDFGI wie im Spiel, auf = Türen auf, an = alles Bedienbare betätigt, last = Zeichenlast ausgeben, - = keine

class Buehne extends StadtOrt:
	func _ready() -> void: base()
	func _process(_dt: float) -> void: pass

var dir: String
var hold := [] ## hält geladene Bilder und Modelle im Speicher

func _init() -> void: _go.call_deferred()

func _go() -> void:
	OS.set_environment("ROH", "1")
	dir = OS.get_cmdline_user_args()[0]
	hold = [load("res://assets/hdri/sky.hdr"), load("res://assets/haus/strasse.glb")]
	print("bereit")
	while true:
		var path := dir + "/auftrag"
		if not FileAccess.file_exists(path):
			OS.delay_msec(100)
			await process_frame
			continue
		var job := FileAccess.get_file_as_string(path).strip_edges().split("\n")
		DirAccess.remove_absolute(path)
		await _job(job)
		var f := FileAccess.open(dir + "/fertig", FileAccess.WRITE)
		f.store_string("ok")
		f.close()

func _job(job: PackedStringArray) -> void:
	var t0 := Time.get_ticks_msec()
	var head := job[0].split(" ", false)
	var house := head[0]
	var w := int(head[1])
	var mode := head[2].split(",")
	root.size = Vector2i(w, w * 9 / 16)
	var s := Buehne.new()
	root.add_child(s)
	var g: Environment = s.env.environment
	g.sdfgi_enabled = "gi" in mode
	root.msaa_3d = Viewport.MSAA_DISABLED if "grob" in mode else Viewport.MSAA_4X
	if not g.sdfgi_enabled:
		g.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		g.ambient_light_color = Color(0.80, 0.84, 0.90)
		g.ambient_light_energy = 0.8 if "grob" in mode else 0.30
		g.ssil_enabled = false
		g.ssr_enabled = false
	if "grob" in mode:
		g.ssao_enabled = false
		g.glow_enabled = false
		s.sun.visible = false
	var src := (load("res://assets/haus/strasse.glb") as PackedScene).instantiate() as Node3D
	var d: Dictionary
	for q: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://assets/haus/strasse.json")):
		if q.name == house: d = q
	var node := src.find_child(house, true, false) as Node3D
	node.get_parent().remove_child(node)
	for c in [node] + node.find_children("*", "", true, true): c.owner = null
	s.add_child(node)
	node.transform = Transform3D(Basis(Vector3.UP, d.rot), Vector3(d.x, 0, -d.y))
	s._dress(node, false)
	src.free()
	var st := StadtStockwerke.new(s, s.row, {house: {"frame": node.transform, "w": d.W}}, [house])
	st.build_all()
	for m: Movable in s.movables:
		var n := String(m.target.name)
		if "an" in mode and not n.contains("lichtschalter") or "auf" in mode and n.contains("innentuer"):
			m.set_amount(1.0)
			m.used.emit(true)
	var cam := Camera3D.new()
	s.add_child(cam)
	cam.make_current()
	var hall: Array = d.raeume.get("hall", [9, 0, 9, 0])
	var at := func(p: PackedStringArray, z: float) -> Vector3:
		var u := float(p[0])
		return node.transform * s.v(0.32 + u if hall[0] > 1.0 else d.W - 0.32 - u, float(p[1]), z + float(p[2]))
	for line in job.slice(1):
		var q := line.split(" ", false)
		var k := int(q[1])
		if q[2] == "plan":
			cam.projection = Camera3D.PROJECTION_ORTHOGONAL
			cam.size = 12.6
			cam.near = 0.01
			cam.position = node.transform * s.v(d.W / 2.0, 6.0, (d.F[k + 1] - 0.3 if k + 1 < d.F.size() else d.top - 0.25) - 0.35)
			cam.basis = node.transform.basis * Basis(Vector3.RIGHT, -PI / 2.0)
			g.tonemap_exposure = 1.0
		else:
			cam.projection = Camera3D.PROJECTION_PERSPECTIVE
			cam.near = 0.03
			cam.fov = float(q[4]) if q.size() > 4 else 78.0
			cam.look_at_from_position(at.call(q[2].split(","), d.F[k]), at.call(q[3].split(","), d.F[k]))
			g.tonemap_exposure = float(q[5]) if q.size() > 5 else 1.25
		st.tick(cam)
		if "grob" in mode:
			for f in st.floors:
				for l: Light3D in f.panes: l.visible = false
				for l: Light3D in f.lamps: l.shadow_enabled = false
		for n in (30 if g.sdfgi_enabled else (2 if "grob" in mode else 3)): await process_frame
		await RenderingServer.frame_post_draw
		if "last" in mode:
			await _load_report(s, st)
		root.get_texture().get_image().save_png("%s/%s.png" % [dir, q[0]])
		print("%s %d ms" % [q[0], Time.get_ticks_msec() - t0])
	s.free()


## Zeichenlast: Schatten über mehrere Bilder (ruhende Lampen dürfen nichts kosten), dann einzeln je Lampe.
func _load_report(s: Node3D, st: StadtStockwerke) -> void:
	Engine.max_physics_steps_per_frame = 90
	var kind := Viewport.RENDER_INFO_TYPE_SHADOW
	var row := []
	for i in 10:
		await process_frame
		await RenderingServer.frame_post_draw
		row.append(root.get_render_info(kind, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME) / 1000)
	s.sun.shadow_enabled = false
	await process_frame
	await RenderingServer.frame_post_draw
	print("   Bild %d k, Schatten je Bild %s, ohne Sonne %d k" % [root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME) / 1000, row, root.get_render_info(kind, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME) / 1000])
	var on: Array = st.active.lamps.filter(func(l: Light3D) -> bool: return l.visible and l.shadow_enabled) if not st.active.is_empty() else []
	print("   Lichter mit Schatten: ", s.find_children("*", "Light3D", true, false).filter(func(l: Light3D) -> bool: return l.is_visible_in_tree() and l.shadow_enabled).map(func(l: Light3D) -> String: return l.get_class().left(4)))
	for l: Light3D in on: l.shadow_enabled = false
	for l: Light3D in on:
		l.shadow_enabled = true
		var each := []
		for i in 3:
			await process_frame
			await RenderingServer.frame_post_draw
			each.append(root.get_render_info(kind, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME) / 1000)
		print("   Lampe ", l.get_meta("raum", "?"), " Reichweite ", l.omni_range, ": ", each)
		l.shadow_enabled = false
	for l: Light3D in on: l.shadow_enabled = true
	s.sun.shadow_enabled = true
