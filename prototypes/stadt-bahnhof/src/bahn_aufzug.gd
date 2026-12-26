class_name BahnAufzug
extends Node3D
## Glasaufzug: Ruftasten außen, Tastenfeld in der Kabine. Kabine und Türen fahren, wer drin steht, fährt mit.

var ort: StadtBahnhof
var bau: BahnhofBau
var d: Dictionary
var kabine: Node3D
var hoehe := 0.0 ## Lage der Kabine über der unteren Haltestelle
var ziel := 0 ## 0 unten, 1 oben
var fahrt := false
var tuer := 0.0
var warte := 0.0
var _boden: StaticBody3D
var _t := 0.0


func aufstellen(o: StadtBahnhof, b: BahnhofBau, e: Dictionary) -> void:
	ort = o
	bau = b
	d = e
	transform = Transform3D(Basis(Vector3.UP, deg_to_rad(e.dreh)), BahnhofBau.at(e.p))
	kabine = b.parts["liftkabine_" + e.name]
	(b.teile["liftkabine_" + e.name] as BahnTeil).collision_layer = 0
	_boden = StaticBody3D.new()
	add_child(_boden)
	for q: Array in [[Vector3(e.w, 0.10, e.d), Vector3(0, -0.041, 0)], [Vector3(e.w, 0.08, e.d), Vector3(0, 2.34, 0)]]:
		var c := CollisionShape3D.new()
		var s := BoxShape3D.new()
		s.size = q[0]
		c.shape = s
		c.position = q[1]
		_boden.add_child(c)
	for lv in 2:
		(b.teile["liftruf_%s_%d" % [e.name, lv]] as BahnTeil).action = func() -> void:
			b.press(b.teile["liftruf_%s_%d" % [e.name, lv]])
			BahnKlang.play(kabine, "piep", -10.0, 14.0)
			rufen(lv)
	ort.punkte.append({"w": _boden, "p": Vector3(float(e.w) / 2.0 - 0.12, 1.12, float(e.d) / 2.0 - 0.34), "r": 0.30, "text": "Fahren", "tun": func() -> void: rufen(1 - _stock())})
	warte = 0.0


func _stock() -> int:
	return 1 if hoehe > float(d.h) / 2.0 else 0


func rufen(lv: int) -> void:
	if fahrt:
		return
	ziel = lv
	warte = 6.0
	if _stock() != lv:
		fahrt = true
		_t = 0.0


func drin(p: Vector3) -> bool:
	var q := to_local(p)
	return absf(q.x) < float(d.w) / 2.0 and absf(q.z) < float(d.d) / 2.0 and q.y > hoehe - 0.4 and q.y < hoehe + 1.2


func _tueren(a: float) -> void:
	tuer = a
	for lv in 2:
		for e: String in ["l", "r"]:
			var f: BahnTeil = bau.teile["lift_%s_%d_%s" % [d.name, lv, e]]
			f.set_amount(smoothstep(0.0, 1.0, a) if lv == _stock() else 0.0)


func _physics_process(dt: float) -> void:
	var auf := not fahrt and warte > 0.0
	warte = maxf(0.0, warte - dt)
	var an := drin(ort.spieler.global_position)
	if an and not fahrt:
		auf = true
	if tuer != float(auf):
		_tueren(move_toward(tuer, float(auf), dt / 1.1))
	if not fahrt or tuer > 0.0:
		return
	var alt := hoehe
	_t = minf(1.0, _t + dt / 5.5)
	var u := smoothstep(0.0, 1.0, _t)
	hoehe = float(d.h) * (u if ziel == 1 else 1.0 - u)
	kabine.transform = kabine.transform.translated(Vector3.UP * (hoehe - alt))
	_boden.position.y = hoehe
	_boden.force_update_transform()
	if an:
		ort.spieler.global_position.y += hoehe - alt
	if _t >= 1.0:
		fahrt = false
		warte = 5.0
		BahnKlang.play(kabine, "gong", -12.0, 16.0)
