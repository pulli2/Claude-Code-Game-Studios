class_name FlugModell
extends RefCounted
## Flugmechanik ohne Szenenbezug: aus Fluglage, Geschwindigkeit und Ruderstellung werden Kraft und Moment (Körperachsen).
## Körperachsen wie in Godot: x rechts, y oben, -z nach vorn. Einheiten SI, Winkel in Radiant.

const G := 9.81
const RHO0 := 1.225

var m: float ## Masse
var S: float ## Flügelfläche
var b: float ## Spannweite
var c: float ## mittlere Flügeltiefe
var thrust0: float ## Standschub aller Triebwerke
var power: float ## Wellenleistung (nur Propeller)
var prop: bool
var cd0: float
var k: float ## Beiwert des induzierten Widerstands
var cl0 := 0.28
var cla: float ## Auftriebsanstieg
var clmax: float
var clmax_flap: float
var inertia: Vector3 ## um x (Nicken), y (Gieren), z (Rollen)

## Letzte Zwischenwerte für Anzeige und Warnungen.
var alpha := 0.0
var beta := 0.0
var speed := 0.0
var lift := 0.0
var stall := 0.0 ## 0 = anliegend, 1 = Strömung voll abgerissen


func _init(d: Dictionary) -> void:
	var f: Dictionary = d.flug
	m = f.masse
	S = f.S
	b = f.b
	c = f.c
	thrust0 = f.schub
	power = f.get("leistung", 0.0)
	prop = f.prop
	cd0 = f.cd0
	var ar := b * b / S
	k = 1.0 / (PI * ar * float(f.e))
	cla = TAU * ar / (ar + 2.4)
	clmax = f.clmax
	clmax_flap = f.clmax_kl
	var L: float = d.L
	inertia = Vector3(m * pow(L * 0.19, 2), m * pow((b + L) * 0.115, 2), m * pow(b * 0.125, 2))


static func density(alt: float) -> float:
	return RHO0 * pow(maxf(0.2, 1.0 - 2.2558e-5 * alt), 4.2559)


## Auftriebsbeiwert mit Strömungsabriss; flap 0..1.
func lift_coefficient(a: float, flap: float) -> float:
	var dcl := (clmax_flap - clmax) * flap * 0.92
	var top := lerpf(clmax, clmax_flap, flap)
	var a_stall := (top - cl0 - dcl) / cla
	var linear := cl0 + dcl + cla * a
	var attached := 1.0 / (1.0 + exp((a - a_stall - 0.035) * 60.0)) / (1.0 + exp((-a - 0.24) * 60.0))
	stall = 1.0 - attached
	var plate := 1.05 * sin(2.0 * a)
	return linear * attached + plate * stall


func stall_speed(flap: float, alt := 0.0) -> float:
	return sqrt(2.0 * m * G / (density(alt) * S * lerpf(clmax, clmax_flap, flap)))


## Schub bei Triebwerksleistung n (-1 Umkehrschub, 0 Leerlauf, 1 voll).
func thrust(n: float, v: float, alt: float) -> float:
	var r := density(alt) / RHO0
	var full := thrust0 * pow(r, 0.7) * maxf(0.25, 1.0 - 0.0016 * v)
	if prop:
		full = minf(thrust0 * r, 0.82 * power * r / maxf(v, 8.0))
	return full * (0.045 + 0.955 * n if n >= 0.0 else 0.045 + 0.42 * n)


## v: Geschwindigkeit gegen die Luft, w: Drehrate, beides in Körperachsen. ctl: Querruder, Höhenruder, Seitenruder (-1..1),
## Klappen, Fahrwerk, Störklappen (0..1), Schub (-1..1). height: Höhe des Flügels über Grund.
func loads(v: Vector3, w: Vector3, ctl: Dictionary, alt: float, height: float) -> Array[Vector3]:
	speed = v.length()
	var rho := density(alt)
	var force := Vector3(0, 0, -thrust(ctl.schub, maxf(0.0, -v.z), alt))
	var moment := Vector3.ZERO
	if speed < 0.5:
		alpha = 0.0
		beta = 0.0
		lift = 0.0
		stall = 0.0
		return [force, moment]
	alpha = atan2(-v.y, -v.z) if absf(v.z) > 0.3 or absf(v.y) > 0.3 else 0.0
	beta = asin(clampf(v.x / speed, -1.0, 1.0))
	var q := 0.5 * rho * speed * speed
	var fade := smoothstep(0.5, 6.0, speed)
	var cl := lift_coefficient(alpha, ctl.klappen) * (1.0 - 0.45 * float(ctl.stoer))
	var g := 16.0 * maxf(height, 1.0) / b
	var ground := g * g / (1.0 + g * g) # Bodeneffekt
	var cd: float = cd0 + 0.017 * float(ctl.fahrwerk) + 0.055 * float(ctl.klappen) * float(ctl.klappen) + 0.06 * float(ctl.stoer) + k * cl * cl * ground + stall * 1.1 * pow(sin(alpha), 2.0)
	var back := -v / speed
	var up := Vector3.RIGHT.cross(-back).normalized() if absf(back.x) < 0.98 else Vector3.UP
	if up.y < 0.0 and absf(alpha) < PI / 2.0:
		up = -up
	lift = q * S * cl * fade
	force += up * lift + back * q * S * cd
	force.x += -q * S * 0.85 * beta * fade
	# Momente: Nicken um x (positiv = Nase hoch), Gieren um y (positiv = Nase links), Rollen um z (positiv = links)
	var half := 0.5 / maxf(speed, 12.0)
	var a_trim := (0.55 - cl0) / cla
	moment.x = q * S * c * (-0.9 * (alpha - a_trim) * (1.0 - 0.3 * stall) - 0.5 * stall * signf(alpha) - 22.0 * w.x * c * half + 1.05 * float(ctl.hoehe))
	moment.y = q * S * b * (-0.11 * beta - 0.24 * w.y * b * half - 0.075 * float(ctl.seite))
	moment.z = q * S * b * (0.045 * beta * (1.0 - stall) - 0.50 * (1.0 - 0.75 * stall) * w.z * b * half - 0.055 * (1.0 - 0.7 * stall) * float(ctl.quer))
	return [force, moment * fade]
