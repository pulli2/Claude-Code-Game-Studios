class_name SkiLiftSitz
extends Spielgeraet
## Körper eines Sessels zum Einsteigen mit E. Der Lift verteilt wenige davon auf die Sessel neben der Figur.

var lift: SkiLift
var nr := -1
var _platz := 1


func _init(l: SkiLift) -> void:
	super()
	lift = l
	collision_layer = 2
	collision_mask = 0
	var c := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = Vector3(2.2, 1.0, 0.75)
	c.shape = b
	c.position = Vector3(0, -3.35, 0.0)
	add_child(c)
	seats = [Vector3.ZERO]
	target = self


func folge(i: int) -> void:
	if rider >= 0: # wer fährt, behält seinen Sessel
		i = nr
	nr = i
	visible = i >= 0
	collision_layer = 2 if i >= 0 and rider < 0 else 0 # die eigene Figur nicht schieben
	if i >= 0:
		transform = lift.sessel[i].transform


func rideable() -> bool:
	return nr >= 0 and absf(lift.weg(nr)) < 14.0 and lift.besetzt[nr].count(0) > 0


func board(from: Vector3) -> void:
	var l := global_transform.affine_inverse() * from
	var best := INF
	for p in 4:
		if lift.besetzt[nr][p] == 0 and absf(l.x - SkiLift.PLATZ[p]) < best:
			best = absf(l.x - SkiLift.PLATZ[p])
			_platz = p
	lift.besetzt[nr][_platz] = 2
	rider = _platz


func seat() -> Vector3:
	return lift.global_transform * lift.platz(nr, _platz).origin + Vector3.UP * 0.02


func facing() -> Vector3:
	return -global_basis.z


## Absteigen nur, wo der Boden nah ist: an den Stationen. Liefert den Standplatz oder INF.
func ausstieg() -> Vector3:
	var s := absf(lift.weg(nr))
	if s > 13.0 and s < float(lift.plan.laenge) - 13.0:
		return Vector3.INF
	return lift.to_global(sessel_vorn())


func sessel_vorn() -> Vector3:
	var p := lift.platz(nr, _platz)
	var v := p.origin - p.basis.z * 1.0
	v.y = lift.plan.boden_tal if absf(lift.weg(nr)) < 20.0 else lift.plan.boden_berg
	return v + Vector3.UP * 0.05


func verlassen() -> void:
	lift.besetzt[nr][_platz] = 0


func push(_go: float, _dt: float) -> void:
	pass


func toggle(_seconds := 0.9) -> void:
	pass


## Oben hebt der Lift die Figur von selbst ab.
func fertig() -> bool:
	return lift.weg(nr) > float(lift.plan.laenge) - SkiLift.AUSSTIEG


func _physics_process(_dt: float) -> void:
	pass
