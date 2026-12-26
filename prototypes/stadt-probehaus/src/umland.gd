class_name StadtUmland
extends StadtStrassen
## Straßennetz und Berge in einer gemeinsamen Szene (src/umland.tscn, mit F6 starten), an ihren Plätzen in der Karte.
## F1 springt der Reihe nach zu den Übergängen und zum Bergdorf.

const PUNKTE := [[Vector2(2120, -700), 90.0], [Vector2(2790, -700), 90.0], [Vector2(2230, 900), 60.0], [Vector2(1226, 2244), 0.0], [Vector2(69, 2026.8), 90.0]] ## Weltort, Blick in Grad (0 = Norden der Karte, +z)
var _punkt := 0
var flughafen: StadtFlughafen ## Flughafen am Strand
var flughafen_berg: StadtFlughafen
var flugverkehr: Flugverkehr ## Linienflüge zwischen beiden


func _ready() -> void:
	position = Vector3(WELT.x, 0, WELT.y)
	super()
	ski = StadtBerge.an(self, player)
	if ski:
		UmlandNaht.senken(ski.gelaende)
		UmlandNaht.strassenboden(netz)
		(StadtStrassenMaterial.get_mat("gelaende") as ShaderMaterial).set_shader_parameter("berg_ab", UmlandNaht.AB)
	flughafen = StadtFlughafenWelt.strand(self)
	flughafen_berg = StadtFlughafenBerg.berg(self)
	flugverkehr = Flugverkehr.new([flughafen_berg, flughafen] as Array[Node], player as FlugSpieler)
	add_child(flugverkehr)


## Spielfigur, die auch Flugzeuge und Vorfeldfahrzeuge steuern kann.
func start(x: float, y: float, z := 0.05, deg := 0.0) -> void:
	super(x, y, z, deg)
	var alt := player
	player = BahnSpieler.new()
	add_child(player)
	player.transform = alt.transform
	player.eye.attributes = alt.eye.attributes
	remove_child(alt)
	alt.free()


func _gruen() -> void:
	if StadtBerge.da():
		UmlandNaht.wald(plan)
	super()


## Bodenhöhe an einem Weltort: Gelände der Berge, sonst feste Körper darunter.
func boden(x: float, z: float) -> float:
	var h := Bergland.hoehe(ski.gelaende, x, z) if ski else NAN
	return h if not is_nan(h) else 0.0


func _unhandled_key_input(e: InputEvent) -> void:
	if e.is_pressed() and (e as InputEventKey).keycode == KEY_F1:
		var p: Array = PUNKTE[_punkt]
		_punkt = (_punkt + 1) % PUNKTE.size()
		player.velocity = Vector3.ZERO
		player.global_position = Vector3(p[0].x, boden(p[0].x, p[0].y) + 1.0, p[0].y)
		player.rotation.y = -deg_to_rad(p[1])
