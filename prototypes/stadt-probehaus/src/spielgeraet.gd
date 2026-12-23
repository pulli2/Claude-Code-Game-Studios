class_name Spielgeraet
extends Movable
## Spielgerät zum Aufsitzen: Schaukel (pendel), Federtier (feder), Wippe (wippe), Karussell (kreisel).
## Ohne Reiter gibt Bedienen Schwung; mit Reiter gibt W Schwung.

var kind := "pendel"
var state := 0.0 ## Auslenkung (rad)
var speed := 0.0
var turned := 0.0 ## Drehung im letzten Schritt um die Hochachse (Karussell)
var seats: Array[Vector3] = []
var rider := -1 ## besetzter Platz
var length := 1.8
var _pushed := 0.0


func prepare(sort: String, a: AABB) -> void:
	kind = sort
	length = maxf(-a.position.y, 0.3)
	match kind:
		"pendel":
			if String(target.name).contains("_sitz"):
				seats = [Vector3(0, a.position.y + (0.14 if a.size.z > 0.8 else 0.05), 0)]
		"feder":
			seats = [Vector3(0, 0.62, 0)]
		"wippe":
			seats = [Vector3(0, 0.14, 1.5), Vector3(0, 0.14, -1.5)]
			state = deg_to_rad(angle)
			_place()
		"kreisel":
			for i in 4:
				seats.append(Vector3(0.78, 0.49, 0).rotated(Vector3.UP, i * PI / 2.0))


func rideable() -> bool:
	return not seats.is_empty()


func board(from: Vector3) -> void:
	var best := INF
	for i in seats.size():
		var d := (target.global_transform * seats[i]).distance_to(from)
		if d < best:
			best = d
			rider = i


## Standpunkt der sitzenden Figur. Der Oberkörper neigt sich mit dem Gerät, der Kopf bleibt also zwischen den Ketten.
func seat() -> Vector3:
	return target.global_transform * seats[maxi(rider, 0)] + (target.global_basis.y.normalized() - Vector3.UP) * SIT


const SIT := 0.78 ## Augenhöhe über dem Sitz


func facing() -> Vector3:
	var out := target.global_basis.z
	if kind == "wippe":
		out = -target.global_basis.z * signf(seats[rider].z)
	elif kind == "kreisel":
		out = -(target.global_basis * seats[rider])
	return (out * Vector3(1, 0, 1)).normalized()


## Schwung vom Reiter: go = 1 beim Drücken von W.
func push(go: float, dt: float) -> void:
	_pushed = maxf(0.0, _pushed - dt)
	if go <= 0.0:
		return
	match kind:
		"pendel": # im Takt mitschwingen, höchstens 48 Grad
			if state * state + speed * speed * length / 9.81 < pow(deg_to_rad(48.0), 2):
				speed += (0.55 if speed >= 0.0 else -0.55) * dt
		"feder":
			if state * state + speed * speed / 46.0 < pow(deg_to_rad(angle), 2):
				speed += (2.6 if speed >= 0.0 else -2.6) * dt
		"kreisel":
			speed = minf(speed + 0.9 * dt, 3.2)
		"wippe":
			var s := signf(seats[rider].z)
			if _pushed == 0.0 and state * s > deg_to_rad(angle) * 0.9: # unten: mit den Füßen abstoßen
				speed = -s * 1.5
				_pushed = 0.4


func toggle(_seconds := 0.9) -> void:
	match kind:
		"wippe":
			speed = -signf(state) * 1.3
		"kreisel":
			speed += 1.6
		"feder":
			speed += 2.6
		_:
			speed += 1.2 if speed >= 0.0 else -1.2
	used.emit(true)


func _physics_process(dt: float) -> void:
	turned = 0.0
	var top := deg_to_rad(angle)
	match kind:
		"pendel":
			speed += (-9.81 / length * sin(state) - 0.16 * speed) * dt
		"feder":
			speed += (-46.0 * state - 1.5 * speed) * dt
		"wippe":
			var weight := signf(seats[rider].z) if rider >= 0 else signf(state) * 0.6
			speed += (weight * 1.7 - 0.5 * speed) * dt
		"kreisel":
			speed -= 0.22 * speed * dt
	if absf(speed) < 0.003 and (kind == "kreisel" or absf(state) < 0.002):
		speed = 0.0
		return
	state += speed * dt
	if kind == "wippe" and absf(state) > top:
		state = signf(state) * top
		speed = -speed * 0.18 if absf(speed) > 0.3 else 0.0
	elif kind == "kreisel":
		turned = speed * dt
	_place()


func _place() -> void:
	target.transform = closed * Transform3D(Basis(axis, state))


## Prüfläufe stellen das Gerät direkt.
func set_amount(a: float) -> void:
	super(a)
	state = deg_to_rad(angle * a)
