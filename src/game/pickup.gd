class_name Pickup
extends Area3D
## Gegenstand zum Aufheben (Waffe, Munition, Medipack). Kennbuchstaben wie im Original:
## M = MG, G = Schrotflinte, R = Raketenwerfer, a = MG-Munition, z = Schrotpatronen,
## r = Raketen, m = Medipack, A = Schutzweste.

signal taken(kind: String)

var kind: String = "a"
var _t: float = 0.0
var _model: Node3D
var _try: Callable


func setup(p_kind: String, pos: Vector3, try_take: Callable) -> void:
	kind = p_kind
	_try = try_take
	position = pos
	collision_layer = 1 << 5
	collision_mask = 1 << 1
	var cs := CollisionShape3D.new()
	var s := SphereShape3D.new()
	s.radius = 0.9
	cs.shape = s
	cs.position.y = 0.5
	add_child(cs)
	_model = Node3D.new()
	add_child(_model)
	_build()
	body_entered.connect(_on_body)
	_t = pos.x * 0.37


## Modell-Fächer für echte Modelle je Kennbuchstabe und ihre Länge (längste waagerechte Seite, Meter).
const MODEL_SLOTS := {
	"M": ["weapons/mg", 0.9], "G": ["weapons/shotgun", 0.95], "R": ["weapons/rocket", 1.0],
	"a": ["pickups/ammo", 0.55], "z": ["pickups/shells", 0.55], "r": ["pickups/rockets", 0.85],
	"m": ["pickups/medkit", 0.55], "A": ["pickups/armor", 0.6],
}


func _build() -> void:
	if _build_model():
		return
	var col := Color(0.25, 0.3, 0.2)
	var size := Vector3(0.36, 0.22, 0.26)
	match kind:
		"m":
			col = Color(0.92, 0.92, 0.9)
			size = Vector3(0.4, 0.26, 0.28)
		"M", "G", "R":
			col = Color(0.12, 0.12, 0.13)
			size = Vector3(0.95, 0.14, 0.16) if kind != "R" else Vector3(1.0, 0.13, 0.13)
		"a":
			col = Color(0.3, 0.35, 0.22)
		"z":
			col = Color(0.6, 0.15, 0.12)
		"r":
			col = Color(0.35, 0.4, 0.25)
		"A":
			col = Color(0.2, 0.25, 0.35)
	var mi := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = size
	mi.mesh = b
	var m := StandardMaterial3D.new()
	m.albedo_color = col
	m.roughness = 0.6
	m.emission_enabled = true
	m.emission = Color(0.3, 1.0, 0.45) if kind in ["M", "G", "R"] else col
	m.emission_energy_multiplier = 0.25
	mi.material_override = m
	_model.add_child(mi)
	if kind == "m":
		for r in [Vector3(0.22, 0.06, 0.02), Vector3(0.06, 0.22, 0.02)]:
			var cross := MeshInstance3D.new()
			var cb := BoxMesh.new()
			cb.size = r
			cross.mesh = cb
			var cm := StandardMaterial3D.new()
			cm.albedo_color = Color(0.85, 0.1, 0.1)
			cross.material_override = cm
			cross.position = Vector3(0, 0, 0.145)
			_model.add_child(cross)


## Echtes Modell aus dem Fach laden (siehe [constant MODEL_SLOTS]); false, wenn das Fach leer ist.
## Schrotpatronen nehmen notfalls die Munitionskiste.
func _build_model() -> bool:
	if not MODEL_SLOTS.has(kind):
		return false
	var slot: String = MODEL_SLOTS[kind][0]
	var length: float = MODEL_SLOTS[kind][1]
	var m := ModelSlots.instance_fitted(slot, length)
	if m == null and kind == "z":
		m = ModelSlots.instance_fitted("pickups/ammo", length)
	if m == null:
		return false
	# Modell mittig über den Drehpunkt setzen (instance_fitted stellt es auf den Boden)
	m.position.y -= 0.12
	_model.add_child(m)
	# leichter Schimmer, damit man Gegenstände auf der Straße erkennt
	var glow := OmniLight3D.new()
	glow.light_color = Color(1.0, 0.95, 0.8) if kind in ["M", "G", "R"] else Color(0.9, 1.0, 0.9)
	glow.light_energy = 0.35
	glow.omni_range = 1.4
	glow.position.y = 0.4
	_model.add_child(glow)
	return true


func _process(delta: float) -> void:
	_t += delta
	_model.position.y = 0.45 + sin(_t * 2.5) * 0.06
	_model.rotation.y = _t * 1.2


func _on_body(body: Node) -> void:
	if body is Player and _try.call(kind):
		taken.emit(kind)
		queue_free()


## Mit dem Spieler darin stehen bleiben (z. B. volles Leben beim Betreten): erneut versuchen.
func _physics_process(_dt: float) -> void:
	if Engine.get_physics_frames() % 15 != 0:
		return
	for b in get_overlapping_bodies():
		_on_body(b)
