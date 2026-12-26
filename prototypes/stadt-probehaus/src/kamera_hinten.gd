class_name KameraHinten
extends Node
## Führt StadtPlayer.eye: hinter der Schulter von Remy oder in Augenhöhe (Ich-Sicht). Die Drehung kommt weiter von der Figur
## (rotation.y und eye.rotation.x), hier entsteht nur der Abstand. Wände schieben die Kamera heran.

const DICK := 0.2 ## freier Raum um die Kamera (m)
const NAH := 1.6
const WEIT := 5.5
const SCHULTER := 0.34
const HOCH := 1.56

var p: StadtPlayer
var wunsch := 2.9 ## Abstand, mit dem Mausrad verstellbar
var abstand := 2.9 ## jetziger Abstand
var seite := SCHULTER
var _frei := 2.9
var _frei_seite := SCHULTER
var _grenze := 9.0 ## bis zur ersten Fläche hinter Remy: Darüber hinaus darf die Kamera auch beim Gleiten nie
var _kugel := SphereShape3D.new()


func _init(spieler: StadtPlayer) -> void:
	p = spieler
	name = "KameraHinten"
	process_priority = 101 # nach der Figur
	_kugel.radius = DICK


func _physics_process(_dt: float) -> void:
	if p.ich or p.eye.top_level:
		return
	var a := p.global_position + Vector3.UP * _hoehe()
	var b := _blick()
	var s := SCHULTER + (0.12 if p.zielt() else 0.0)
	_frei_seite = s * _weg(a, b.x * s)
	var weit := 1.5 if p.zielt() else wunsch
	_frei = weit * _weg(a + b.x * _frei_seite, b.z * weit)
	if _frei < weit * 0.8: # in Türen und engen Fluren über die Mitte schauen, wenn dort mehr Platz ist
		var mitte := weit * _weg(a + b.x * 0.06, b.z * weit)
		if mitte > _frei + 0.4:
			_frei = mitte
			_frei_seite = 0.06
	var von := a + b.x * seite # für die harte Grenze zählt, wo die Kamera jetzt ist
	var q := PhysicsRayQueryParameters3D.create(von, von + b.z * (abstand + 0.3), 1 | 2, _ohne())
	var hit := p.get_world_3d().direct_space_state.intersect_ray(q)
	_grenze = maxf(0.0, von.distance_to(hit.position) - 0.09) if hit else 9.0


func _hoehe() -> float:
	return p.augenhoehe - (StadtPlayer.EYE - HOCH)


func _blick() -> Basis:
	return Basis(Vector3.UP, p.global_rotation.y) * Basis(Vector3.RIGHT, p.eye.rotation.x)


## Anteil des Wegs, der frei ist.
func _weg(von: Vector3, d: Vector3) -> float:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = _kugel
	q.transform = Transform3D(Basis.IDENTITY, von)
	q.motion = d
	q.collision_mask = 1 | 2
	q.exclude = _ohne()
	return p.get_world_3d().direct_space_state.cast_motion(q)[0]


func _ohne() -> Array[RID]:
	return [p.get_rid()] if p.held == null else [p.get_rid(), p.held.get_rid()]


## Blätter direkt vor der Kamera verdecken Remy sonst; in der Ich-Sicht bleiben sie stehen.
func blaetter(an: bool) -> void:
	RenderingServer.global_shader_parameter_set("blatt_frei", 1.7 if an else 0.0)


## Sofort an den richtigen Ort, ohne Gleiten.
func springen() -> void:
	_physics_process(0.0)
	abstand = _frei
	seite = _frei_seite


func _process(dt: float) -> void:
	if p.eye.top_level: # im Fahrzeug führt FahrSpieler die Kamera
		return
	if p.ich:
		p.eye.position = Vector3(0, p.augenhoehe, 0)
		return
	abstand = minf(_nach(abstand, _frei, dt), _grenze)
	seite = _nach(seite, _frei_seite, dt)
	var o := p.figur.lage + Vector3.UP * _hoehe()
	var b := _blick()
	p.eye.global_position = o + b.x * seite + b.z * abstand
	p.eye.fov = lerpf(p.eye.fov, 44.0 if p.zielt() else 58.0, 1.0 - exp(-dt * 9.0))
	p.figur.dichte(smoothstep(0.35, 0.8, abstand))


## Schnell heran, langsam zurück.
func _nach(ist: float, soll: float, dt: float) -> float:
	return lerpf(ist, soll, 1.0 - exp(-dt * (28.0 if soll < ist else 4.5)))
