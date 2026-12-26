extends SceneTree
## Prüfbilder einer kleinen Station in schlichter Umgebung:
## godot -s tools/haltbild.gd -- <ordner> <breite> <bauart> <name:x:y:z:zielx:ziely:zielz[:öffnung]> …

const NAMEN := {"strand": ["Strand West", "halt_akzent"], "stadt": ["Stadtmitte", "halt_akzent_rot"], "flughafen": ["Flughafen Strand", "halt_akzent_blau"], "berg": ["Bergstation", "halt_akzent_rot"]}

const HAUS := Transform3D(Vector3(0, 0, -1), Vector3(0, 1, 0), Vector3(1, 0, 0), Vector3(43.0, 0, 22.3))


class Umgebung:
	extends StadtBahnhof

	func _ready() -> void:
		base()
		room_probes = false
		_mood()

	func _process(_dt: float) -> void:
		pass

	func _physics_process(_dt: float) -> void:
		pass


func _init() -> void:
	_go.call_deferred()


func _go() -> void:
	var a := OS.get_cmdline_user_args()
	var w := int(a[1])
	root.size = Vector2i(w, w * 9 / 16)
	var o := Umgebung.new()
	root.add_child(o)
	var h := BahnHalt.new()
	h.art = a[2]
	h.titel = NAMEN[a[2]][0]
	h.akzent = NAMEN[a[2]][1]
	o.add_child(h)
	h.aufbauen(o)
	var berg: bool = a[2] == "berg"
	var haus: BahnHalt = null
	if berg: # das Haus steht gedreht neben Gleis 1, seine Tür in der Mitte des Übergangs
		haus = BahnHalt.new()
		haus.art = "berghaus"
		haus.titel = h.titel
		haus.akzent = h.akzent
		haus.transform = HAUS
		o.add_child(haus)
		haus.aufbauen(o)
	var g := -0.86 if berg else -7.38
	if berg:
		var schnee := MeshInstance3D.new()
		schnee.mesh = PlaneMesh.new()
		(schnee.mesh as PlaneMesh).size = Vector2(600, 600)
		schnee.position.y = g
		schnee.material_override = BahnMaterial.get_mat("halt_schnee")
		o.add_child(schnee)
	else:
		o.box(-300, -11, g - 1.0, 300, 11, g, "asphalt", false)
		for q: Array in [[-300, -300, 300, -11], [-300, 11, 300, 300]]:
			o.box(q[0], q[1], g - 1.0, q[2], q[3], g + 0.14, "gehweg", false)
	o.row._flush()
	var cam := Camera3D.new()
	cam.far = 4000.0
	cam.attributes = o._exposure()
	cam.attributes.auto_exposure_speed = 25.0
	o.add_child(cam)
	cam.make_current()
	for i in 4:
		await process_frame
	for p in a.slice(3):
		var q: Array = [p.get_slice(":", 0)] + Array(p.split(":")).slice(1).map(func(t: String) -> float: return float(t))
		cam.position = o.v(q[1], q[2], q[3])
		var ziel := o.v(q[4], q[5], q[6])
		cam.look_at(ziel, Vector3.UP if absf((ziel - cam.position).normalized().y) < 0.99 else Vector3.FORWARD)
		cam.fov = q[7] if q.size() > 7 else 70.0
		h.tore_laufen(cam.position, 2.0)
		if haus:
			haus.tore_laufen(cam.position, 2.0)
		for i in 6:
			await process_frame
		root.get_viewport().get_texture().get_image().save_png("%s/%s.png" % [a[0], q[0]])
	print("Bilder fertig")
	quit()
