extends StadtUmland
## Prüfszene ohne Häuserzeilen, Stützpunkt und Flughäfen: nur Straßennetz, Verkehr, Berge und die Orte an der Ringstraße.

var zeit: StadtTageszeit


func _gruen() -> void:
	if RingOrte.nur in ["skidorf", "aussicht"]:
		super()


func _ready() -> void:
	position = Vector3(WELT.x, 0, WELT.y)
	base()
	_stimmung()
	if OS.has_environment("ZEIT"):
		zeit = StadtTageszeit.new(self)
		zeit.stunde = float(OS.get_environment("ZEIT"))
		zeit.laeuft = false
		add_child(zeit)
	plan = JSON.parse_string(FileAccess.get_file_as_string("res://assets/haus/strassen.json"))
	_bauteile()
	_muster()
	_gruen()
	row._flush()
	start(406.4, 214.0, 0.2, 200.0)
	player.eye.far = 6000.0
	if zeit:
		zeit.stelle(zeit.stunde)
	var belichtung := player.eye.attributes as CameraAttributesPractical
	belichtung.auto_exposure_scale = 0.41
	belichtung.auto_exposure_min_sensitivity = 130.0
	_gras()
	verkehr = StadtStrassenVerkehr.new(plan.wege, player)
	add_child(verkehr)
	if RingOrte.nur in ["skidorf", "aussicht"]: # sonst spart die Prüfung den Speicher der Berge
		ski = StadtBerge.an(self, player)
		UmlandNaht.senken(ski.gelaende)
		UmlandNaht.strassenboden(netz)
		(StadtStrassenMaterial.get_mat("gelaende") as ShaderMaterial).set_shader_parameter("berg_ab", UmlandNaht.AB)
	env.environment.ssil_enabled = false
	get_viewport().msaa_3d = Viewport.MSAA_DISABLED
	ringorte = RingOrte.new()
	ringorte.position = -position
	add_child(ringorte)
	ringorte.bauen(self, boden)
	_umkreis(player.position)
