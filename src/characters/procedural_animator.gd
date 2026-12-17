class_name ProceduralAnimator
extends RefCounted
## Bewegt die Platzhalter-Figur aus Code (wie die Figuren im HTML-Original):
## Gehzyklus der Beine, Gewehr im Anschlag, Ducken, Zielen nach oben/unten,
## Rückstoß, Zusammenzucken bei Treffern, Nachladebewegung.
## Funktioniert nur mit dem Skelett aus [HumanoidRig] (Ruhelage: Glieder hängen gerade nach unten).

var _sk: Skeleton3D
var _b: Dictionary = {}
var _phase: float = 0.0
var _crouch: float = 0.0
var _aim: float = 0.0
var _kick: float = 0.0
var _flinch: Vector3 = Vector3.ZERO
var _reload: float = 0.0
var _breath: float = 0.0
var _hips_rest: Vector3


func _init(sk: Skeleton3D, prefix: String, seed_value: int) -> void:
	_sk = sk
	for n in ["Hips", "Spine", "Spine1", "Spine2", "Neck", "Head", "LeftArm", "LeftForeArm", "LeftHand", "RightArm",
			"RightForeArm", "RightHand", "LeftUpLeg", "LeftLeg", "LeftFoot", "RightUpLeg", "RightLeg", "RightFoot"]:
		_b[n] = sk.find_bone(prefix + n)
	_hips_rest = sk.get_bone_rest(_b["Hips"]).origin
	_phase = float(seed_value % 100) * 0.37
	_breath = _phase


func kick() -> void:
	_kick = 1.0


func flinch(from_dir: Vector3) -> void:
	_flinch = Vector3(0.45, 0.0, 0.25 * signf(from_dir.x if from_dir.x != 0.0 else 1.0))


func reload() -> void:
	_reload = 1.0


## Ein Bild weiter. [param v]: x = seitwärts, y = vorwärts (m/s).
func update(dt: float, v: Vector2, aiming: bool, crouching: bool, aim_pitch: float) -> void:
	var speed := v.length()
	_phase += dt * speed * 2.6
	_breath += dt
	_crouch = move_toward(_crouch, 1.0 if crouching else 0.0, dt * 4.0)
	_aim = lerpf(_aim, aim_pitch, clampf(dt * 8.0, 0.0, 1.0))
	_kick = maxf(_kick - dt * 9.0, 0.0)
	_flinch = _flinch.move_toward(Vector3.ZERO, dt * 2.2)
	_reload = maxf(_reload - dt * 0.55, 0.0)
	apply_pose(_phase, v, aiming, crouching, _aim)


## Setzt die Pose direkt (auch für die Ausrichtung der Waffe beim Aufbau).
func apply_pose(phase: float, v: Vector2, aiming: bool, crouching: bool, aim_pitch: float) -> void:
	var speed := v.length()
	var amp := clampf(speed / 2.6, 0.0, 1.0)
	var swing := sin(phase) * 0.62 * amp
	var lift := maxf(0.0, cos(phase)) * 0.75 * amp
	var lift2 := maxf(0.0, -cos(phase)) * 0.75 * amp
	var c := _crouch
	var side := clampf(-v.x / maxf(speed, 0.01), -1.0, 1.0) * amp
	var bob := absf(sin(phase)) * 0.04 * amp + sin(_breath * 1.6) * 0.006

	# Hüfte: Ducken senkt, Gehen wippt
	_pos("Hips", _hips_rest + Vector3(0, -0.36 * c + bob, 0))
	_rot("Hips", Quaternion(Vector3.UP, sin(phase) * 0.12 * amp))
	# Beine (negativer X-Winkel = nach vorn)
	_rot("LeftUpLeg", _q(-swing - 1.25 * c, side * 0.25))
	_rot("RightUpLeg", _q(swing - 1.25 * c, side * 0.25))
	_rot("LeftLeg", _q(lift + 2.0 * c, 0.0))
	_rot("RightLeg", _q(lift2 + 2.0 * c, 0.0))
	_rot("LeftFoot", _q(-0.75 * c - lift * 0.3, 0.0))
	_rot("RightFoot", _q(-0.75 * c - lift2 * 0.3, 0.0))
	# Oberkörper: Zielen, Rückstoß, Zusammenzucken, leichtes Vorbeugen beim Laufen/Ducken
	var lean := 0.12 * amp + 0.25 * c
	_rot("Spine", Quaternion(Vector3.RIGHT, lean * 0.5 + _flinch.x * 0.5) * Quaternion(Vector3.FORWARD, _flinch.z))
	_rot("Spine1", Quaternion(Vector3.RIGHT, lean * 0.5 - aim_pitch * 0.35 + _kick * 0.05))
	_rot("Spine2", Quaternion(Vector3.RIGHT, -aim_pitch * 0.35 + _kick * 0.04 + _flinch.x * 0.4))
	_rot("Head", Quaternion(Vector3.RIGHT, -aim_pitch * 0.3 - lean * 0.6))
	# Arme: Gewehr im Anschlag (aiming) oder in Tiefhalte
	var up := 0.0 if aiming else 0.35
	var r := _reload
	_rot("RightArm", _q(-0.95 + up + _kick * 0.08 + r * 0.3, -0.42))
	_rot("RightForeArm", _q(-1.35 + up * 0.4, 0.15))
	_rot("RightHand", _q(0.2, 0.0) * Quaternion(Vector3.UP, 0.15))
	_rot("LeftArm", _q(-1.25 + up + r * 0.6, 0.55 - r * 0.3))
	_rot("LeftForeArm", _q(-0.7 + up * 0.3 - r * 0.6, -0.35))
	_rot("LeftHand", _q(0.0, 0.0))


func _q(pitch: float, roll: float) -> Quaternion:
	return Quaternion(Vector3.FORWARD, roll) * Quaternion(Vector3.RIGHT, pitch)


func _rot(bone: String, q: Quaternion) -> void:
	_sk.set_bone_pose_rotation(_b[bone], q)


func _pos(bone: String, p: Vector3) -> void:
	_sk.set_bone_pose_position(_b[bone], p)
