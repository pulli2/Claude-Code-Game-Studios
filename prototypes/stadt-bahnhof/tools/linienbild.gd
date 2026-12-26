extends SceneTree
## Prüfbilder des Streckennetzes in Weltkoordinaten (x, Höhe, z):
## godot -s tools/linienbild.gd -- <ordner> <breite> [stationen=a,b] [welt] [zug=name@station[+m]] … <name:x:y:z:zx:zy:zz[:öffnung]> …
## stationen= stellt nur diese auf; zug= setzt einen Zug mit offenen Türen an seinen Halt (oder m Meter dahinter, dann zu).


func _init() -> void:
	_go.call_deferred()


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var w := int(a[1])
	root.size = Vector2i(w, w * 9 / 16)
	var o: Bahnlinie
	var nur := []
	for p in a:
		if p.begins_with("stationen="):
			nur = Array(p.trim_prefix("stationen=").split(","))
	if "welt" in a: # in der ganzen Stadt (braucht deren Projekt); Speicher sparen mit OHNE=… und BEREICH=x,y,Halbmesser
		(load("res://src/platz.gd") as GDScript).set("ohne", OS.get_environment("OHNE").split(","))
		if OS.get_environment("BEREICH"):
			var q := OS.get_environment("BEREICH").split_floats(",")
			(load("res://src/viertel.gd") as GDScript).set("bereich", Vector3(q[0], q[1], q[2]))
		Bahnlinie.nur = nur
		RenderingServer.directional_shadow_atlas_set_size(4096, true)
		root.positional_shadow_atlas_size = 2048
		var stadt := (load("res://src/bahn_welt.tscn") as PackedScene).instantiate()
		root.add_child(stadt)
		o = stadt.get("bahn")
		if OS.get_environment("KUESTE"): # Küste und Landboden zum Ausschnitt dazu
			(load("res://src/kueste.gd") as GDScript).new(stadt, stadt.get("platz"))
			stadt.call("boden_schneiden")
		var frei := float(OS.get_environment("WEIT")) if OS.has_environment("WEIT") else 9999.0 # Netze der Stadt weiter weg als WEIT Meter weglassen
		var c: Array = Array(a).filter(func(t: String) -> bool: return t.count(":") >= 6).map(func(t: String) -> Vector3: return Vector3(float(t.get_slice(":", 1)), float(t.get_slice(":", 2)), float(t.get_slice(":", 3))))
		for n: Node in stadt.find_children("*", "VisualInstance3D", true, false):
			var g := (n as VisualInstance3D).global_transform * (n as VisualInstance3D).get_aabb()
			if n is Light3D or o.is_ancestor_of(n) or g.size.length() > 600.0:
				continue
			var weit: bool = c.all(func(q: Vector3) -> bool: return q.distance_to(q.clamp(g.position, g.end)) > frei)
			if weit:
				if n is MeshInstance3D:
					(n as MeshInstance3D).mesh = null
				elif n is MultiMeshInstance3D:
					(n as MultiMeshInstance3D).multimesh = null
		(stadt.get("zeit") as Node).set("laeuft", false)
	else:
		o = Bahnlinie.new()
	Bahnlinie.nur = nur
	if not o.is_inside_tree():
		root.add_child(o)
	o.spieler.hud.visible = false
	o.spieler.set_physics_process(false)
	o.set_physics_process(false)
	for z: LinienZug in o.zuege:
		z.set_physics_process(false)
	for p in a:
		if not p.begins_with("zug="):
			continue
		var q := p.trim_prefix("zug=").split("@")
		var plus := float(q[1].get_slice("+", 1)) if q[1].contains("+") else 0.0
		for z: LinienZug in o.zuege:
			if z.name == q[0]:
				z.station = z.fahrweg.halte.filter(func(h: Dictionary) -> bool: return h.ort == q[1].get_slice("+", 0))[0]
				z.s = z.station.s + plus
				z.setzen()
				z.tueren(plus == 0.0)
				o._ziele(z)
	var cam := Camera3D.new()
	cam.far = 6000.0
	cam.attributes = o.spieler.eye.attributes if o.welt else o._exposure()
	(cam.attributes as CameraAttributesPractical).auto_exposure_speed = 25.0
	o.add_child(cam)
	cam.make_current()
	for p in a.slice(2):
		if p.contains("=") or p == "welt":
			continue
		var q: Array = [p.get_slice(":", 0)] + Array(p.split(":")).slice(1).map(func(t: String) -> float: return float(t))
		cam.position = Vector3(q[1], q[2], q[3])
		var ziel := Vector3(q[4], q[5], q[6])
		cam.look_at(ziel, Vector3.UP if absf((ziel - cam.position).normalized().y) < 0.99 else Vector3.FORWARD)
		cam.fov = q[7] if q.size() > 7 else 70.0
		o.spieler.global_position = cam.position - Vector3.UP * 1.65
		for h: BahnHalt in o.halte_alle():
			if h.global_position.distance_to(cam.position) < 100.0:
				h.tore_laufen(cam.position, 2.0)
		o.tafel._liste.map(o.tafel._auf)
		for i in 9:
			await process_frame
		root.get_viewport().get_texture().get_image().save_png("%s/%s.png" % [a[0], q[0]])
		print("%s: %d Zeichenaufrufe, %d Dreiecke" % [q[0], RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
	print("Bilder fertig")
	quit()

