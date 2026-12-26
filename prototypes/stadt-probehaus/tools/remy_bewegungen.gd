extends SceneTree
## Überträgt freie Bewegungen (Mesh2Motion, CC0) auf Remys Skelett und speichert sie als assets/menschen/remy_frei.res.
## godot --headless -s tools/remy_bewegungen.gd -- <ordner mit entpackten glb>      (entpacken: tools/mesh2motion_entpacken.mjs)
## Gangarten werden auf die Länge 1 s und gleichen Takt gebracht (Sekunde 0 = Mitte des linken Standbeins), damit sich
## Gehen, Joggen, Sprint, Rückwärts und Seitwärts ohne Stolpern mischen lassen. Meta "weg": Meter je Doppelschritt.

const ZIEL := "res://assets/menschen/remy_frei.res"
const REMY := "res://assets/menschen/remy/"
const HOEHE := 1.82
const TAKT := 30.0
const BILDER := 40 ## je Doppelschritt
## Name -> [Datei, Ausschlag der Beine, Ausschlag des Oberkörpers, Auf und Ab]: unter 1 ruhiger, über 1 größere Schritte als aufgenommen
const GANG := {"joggen": ["jog", 0.70, 0.75, 0.55], "sprinten": ["sprint", 0.88, 0.9, 0.8], "rueckwaerts": ["walk-backwards", 1.3, 1.2, 1.0],
	"links": ["strafe-left", 1.3, 1.0, 1.0], "rechts": ["strafe-left", 1.3, 1.0, 1.0], "schleichen": ["crouch-walk", 1.0, 1.0, 1.0]}
## Name -> [Datei, von, bis (s, -1 = Ende), Schleife]
const REST := {
	"leiter": ["climb-ladder", 0.0, -1.0, true], "wand": ["climb-wall", 0.0, -1.0, true], "hinauf": ["climbup-1m-rm", 0.0, -1.0, false],
	"fahren": ["driving", 0.0, -1.0, true], "schieben": ["push", 0.0, -1.0, true], "ducken": ["crouch-idle", 0.0, -1.0, true],
	"werfen": ["overhandthrow", 0.1, 0.95, false],
}
const PAARE := {"Hips": "pelvis", "Spine": "spine_01", "Spine1": "spine_02", "Spine2": "spine_03", "Neck": "neck_01", "Head": "head"}
const SEITE := {"Shoulder": "clavicle", "Arm": "upperarm", "ForeArm": "lowerarm", "Hand": "hand", "UpLeg": "thigh", "Leg": "calf", "Foot": "foot", "ToeBase": "ball"}
const FINGER := {"Index": "index", "Middle": "middle", "Ring": "ring", "Pinky": "pinky", "Thumb": "thumb"}
const KIND := {"Arm": "ForeArm", "ForeArm": "Hand", "UpLeg": "Leg", "Leg": "Foot"} ## Richtung aus den Gelenken statt aus der Ruhelage

var ziel: Skeleton3D
var pfad := ""
var mass := 1.0 ## Skelettmaß -> Meter
var paare := {} ## Knochen von Remy -> Knochen der Bewegung


func _init() -> void: _go.call_deferred()
func _go() -> void:
	var ordner := OS.get_cmdline_user_args()[0].trim_suffix("/") + "/"
	var szene := (load(REMY + "Remy.fbx") as PackedScene).instantiate()
	root.add_child(szene)
	ziel = szene.find_children("*", "Skeleton3D", true, false)[0]
	pfad = str(szene.get_path_to(ziel)) + ":"
	var scheitel := 0.0
	for i in ziel.get_bone_count():
		scheitel = maxf(scheitel, ziel.get_bone_global_rest(i).origin.y)
	mass = HOEHE / scheitel
	paare = PAARE.duplicate()
	for s: Array in [["Left", "_l"], ["Right", "_r"]]:
		for k: String in SEITE:
			paare[s[0] + k] = SEITE[k] + s[1]
		for k: String in FINGER:
			for n in [1, 2, 3]:
				paare["%sHand%s%d" % [s[0], k, n]] = "%s_0%d%s" % [FINGER[k], n, s[1]]
	var lib := AnimationLibrary.new()
	var wege := {}
	for k: String in GANG:
		var q: Array = GANG[k]
		var b := _ausschlag(_lies(ordner + q[0] + ".glb"), q[1], q[2], q[3])
		wege[k] = _gang(lib, k, _spiegel(b) if k == "links" else b)
	for k: String in REST:
		var q: Array = REST[k]
		lib.add_animation(k, _clip(_lies(ordner + q[0] + ".glb"), q[1], q[2], q[3]))
	# Luft und Landung mit der ruhigen Haltung gemischt: Die Aufnahmen rudern mit den Armen und gehen tief in die Hocke
	var alt := (load(REMY + "bewegungen.res") as AnimationLibrary)
	var steht := _aus_clip(alt.get_animation("stehen"))
	var luft := _lies(ordner + "jump-air.glb")
	lib.add_animation("fallen", _clip(_misch(luft, steht, 0.45), 0.0, -1.0, true))
	lib.add_animation("sprung", _clip(_misch(_lies(ordner + "jump-running.glb"), steht, 0.35), 0.0, 1.2, false))
	lib.add_animation("landen", _clip(_misch(_lies(ordner + "jump-land.glb"), steht, 0.5), 0.05, 1.15, false))
	# der vorhandene Gang im selben Takt
	wege["gehen"] = _gang(lib, "gehen", _aus_clip(alt.get_animation("gehen")))
	_eigene(lib, _aus_clip(alt.get_animation("sitzen")))
	lib.set_meta("weg", wege)
	print("Fehler beim Speichern: ", ResourceSaver.save(lib, ZIEL, ResourceSaver.FLAG_COMPRESS), " ", lib.get_animation_list())
	quit()


## Welche Bilder hat die Bewegung? {lang, welt: [Bild][Knochen] -> Basis, ort: [Bild] -> Hüfte}
func _lies(datei: String) -> Dictionary:
	var szene := (load(datei) as PackedScene).instantiate()
	root.add_child(szene)
	var q: Skeleton3D = szene.find_children("*", "Skeleton3D", true, false)[0]
	var p: AnimationPlayer = szene.find_children("*", "AnimationPlayer", true, false)[0]
	var n := Array(p.get_animation_list()).filter(func(x: String) -> bool: return x != "RESET")[0] as String
	var fest := {}
	for k: String in paare:
		var i := ziel.find_bone("mixamorig_" + k)
		var j := q.find_bone(paare[k])
		assert(i >= 0 and j >= 0, "Knochen fehlt: " + k)
		var dreh := Basis()
		var kurz := k.trim_prefix("Left").trim_prefix("Right")
		if KIND.has(kurz):
			var kind: String = k.trim_suffix(kurz) + KIND[kurz]
			var dz := (ziel.get_bone_global_rest(ziel.find_bone("mixamorig_" + kind)).origin - ziel.get_bone_global_rest(i).origin).normalized()
			var dq := (q.get_bone_global_rest(q.find_bone(paare[kind])).origin - q.get_bone_global_rest(j).origin).normalized()
			dreh = Basis(Quaternion(dz, dq))
		fest[i] = [j, q.get_bone_global_rest(j).basis.orthonormalized().inverse() * dreh * ziel.get_bone_global_rest(i).basis.orthonormalized()]
	var becken := q.find_bone("pelvis")
	var gross := _bein(ziel, "mixamorig_LeftUpLeg", "mixamorig_LeftLeg", "mixamorig_LeftFoot") / _bein(q, "thigh_l", "calf_l", "foot_l")
	var lang := p.get_animation(n).length
	var out := {"lang": lang, "welt": [], "ort": []}
	p.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	p.play(n)
	for b in roundi(lang * TAKT) + 1:
		p.seek(minf(b / TAKT, lang), true)
		var welt: Array[Basis] = []
		for i in ziel.get_bone_count():
			var e := ziel.get_bone_parent(i)
			if fest.has(i):
				welt.append(q.get_bone_global_pose(fest[i][0]).basis.orthonormalized() * (fest[i][1] as Basis))
			else:
				welt.append((welt[e] if e >= 0 else Basis()) * ziel.get_bone_rest(i).basis.orthonormalized())
		out.welt.append(welt)
		out.ort.append(ziel.get_bone_global_rest(0).origin + (q.get_bone_global_pose(becken).origin - q.get_bone_global_rest(becken).origin) * gross)
	szene.queue_free()
	return out


func _bein(s: Skeleton3D, a: String, b: String, c: String) -> float:
	var p := [a, b, c].map(func(n: String) -> Vector3: return s.get_bone_global_rest(s.find_bone(n)).origin)
	return p[0].distance_to(p[1]) + p[1].distance_to(p[2])


## Liest einen Clip, der schon zu Remy gehört.
func _aus_clip(an: Animation) -> Dictionary:
	var out := {"lang": an.length, "welt": [], "ort": []}
	for b in roundi(an.length * TAKT) + 1:
		var t := minf(b / TAKT, an.length)
		var welt: Array[Basis] = []
		for i in ziel.get_bone_count():
			var e := ziel.get_bone_parent(i)
			var spur := an.find_track(NodePath(pfad + ziel.get_bone_name(i)), Animation.TYPE_ROTATION_3D)
			var l := Basis(an.rotation_track_interpolate(spur, t)) if spur >= 0 else ziel.get_bone_rest(i).basis.orthonormalized()
			welt.append((welt[e] if e >= 0 else Basis()) * l)
		out.welt.append(welt)
		out.ort.append(an.position_track_interpolate(an.find_track(NodePath(pfad + ziel.get_bone_name(0)), Animation.TYPE_POSITION_3D), t))
	return out


## Mischt jede Haltung mit dem ersten Bild von ruhe (Anteil a).
func _misch(b: Dictionary, ruhe: Dictionary, a: float) -> Dictionary:
	for i in b.welt.size():
		for k in ziel.get_bone_count():
			b.welt[i][k] = (b.welt[i][k] as Basis).orthonormalized().slerp((ruhe.welt[0][k] as Basis).orthonormalized(), a)
		b.ort[i] = (b.ort[i] as Vector3).lerp(ruhe.ort[0], a)
	return b


# --- Eigene Bewegungen ------------------------------------------------------------------------------------------------
## Richtungen der Glieder für die linke Seite (x nach außen, y hoch, z nach vorn); rechts wird gespiegelt.
const RUTSCHE := {"neigen": -20.0, "UpLeg": Vector3(0.10, 0.10, 1), "Leg": Vector3(0.02, -0.16, 1), "Foot": Vector3(0.12, 0.75, 0.65),
	"Arm": Vector3(0.62, -0.75, -0.25), "ForeArm": Vector3(0.18, -0.85, 0.35)}
const SCHAUKEL_VOR := {"neigen": -24.0, "UpLeg": Vector3(0.10, 0.12, 1), "Leg": Vector3(0.02, -0.12, 1), "Foot": Vector3(0.10, 0.35, 0.9),
	"Arm": Vector3(0.22, -0.55, 0.80), "ForeArm": Vector3(0.02, 0.88, 0.42)}
const SCHAUKEL_RUECK := {"neigen": 12.0, "UpLeg": Vector3(0.10, -0.06, 1), "Leg": Vector3(0.0, -0.80, -0.60), "Foot": Vector3(0.10, -0.75, 0.65),
	"Arm": Vector3(0.40, -0.85, 0.05), "ForeArm": Vector3(0.0, 0.80, 0.55)}


func _eigene(lib: AnimationLibrary, sitz: Dictionary) -> void:
	for q: Array in [["rutschen", RUTSCHE, 1.4, 2.5], ["schaukel_vor", SCHAUKEL_VOR, 2.0, 0.8], ["schaukel_rueck", SCHAUKEL_RUECK, 2.0, 0.8]]:
		var bilder := []
		for i in 25: # leichtes Wackeln, sonst wirkt die Haltung eingefroren
			bilder.append(_pose(sitz, q[1], sin(TAU * i / 24.0) * float(q[3])))
		lib.add_animation(q[0], _schreibe(bilder, q[2], true))


## Haltung aus Gliederrichtungen, aufgesetzt auf das erste Bild einer vorhandenen Bewegung.
func _pose(basis_bild: Dictionary, h: Dictionary, wackeln: float) -> Array:
	var welt: Array[Basis] = []
	var rumpf := Basis(Vector3.RIGHT, deg_to_rad(float(h.neigen))) * Basis(Vector3.BACK, deg_to_rad(wackeln))
	for i in ziel.get_bone_count():
		var ruhe := ziel.get_bone_global_rest(i).basis.orthonormalized()
		var n := String(ziel.get_bone_name(i)).trim_prefix("mixamorig_")
		var links := n.begins_with("Left")
		var kurz := n.trim_prefix("Left").trim_prefix("Right")
		var e := ziel.get_bone_parent(i)
		if n == "Hips":
			welt.append(Basis(Vector3.RIGHT, deg_to_rad(float(h.neigen) * 0.6)) * ruhe)
		elif n.begins_with("Spine") or kurz == "Shoulder":
			welt.append(rumpf * ruhe)
		elif n == "Neck" or n == "Head": # Blick bleibt nach vorn
			welt.append(Basis.IDENTITY.slerp(rumpf, 0.35 if n == "Neck" else 0.1) * ruhe)
		elif h.has(kurz):
			var d: Vector3 = h[kurz]
			d = Vector3(d.x if links else -d.x, d.y, d.z).normalized()
			var kind := {"UpLeg": "Leg", "Leg": "Foot", "Foot": "ToeBase", "Arm": "ForeArm", "ForeArm": "Hand"}[kurz] as String
			var k := ziel.find_bone("mixamorig_" + ("Left" if links else "Right") + kind)
			var von := (ziel.get_bone_global_rest(k).origin - ziel.get_bone_global_rest(i).origin).normalized()
			if kurz == "ForeArm": # folgt erst dem Oberarm, damit sich der Ellbogen nicht verdreht
				var ober: Basis = welt[e] * ziel.get_bone_global_rest(e).basis.orthonormalized().inverse()
				welt.append(Basis(Quaternion((ober * von).normalized(), d)) * ober * ruhe)
			else:
				welt.append(Basis(Quaternion(von, d)) * ruhe)
		elif kurz.begins_with("Hand") and kurz != "Hand": # Finger halb geschlossen wie beim Sitzen, zur Hand hin gebeugt
			var s := -1.0 if links else 1.0
			var ober: Basis = welt[e] * ziel.get_bone_global_rest(e).basis.orthonormalized().inverse()
			var beuge := 0.0 if kurz.contains("Thumb") else 48.0
			welt.append(ober * Basis(Vector3.BACK, deg_to_rad(beuge * s)) * ruhe)
		else:
			welt.append((welt[e] if e >= 0 else Basis()) * ziel.get_bone_rest(i).basis.orthonormalized())
	return [welt, basis_bild.ort[0]]


## Vertauscht links und rechts. „strafe-left“ geht in der Aufnahme nach rechts, „strafe-right“ setzt die Füße nach vorn statt zur Seite.
func _spiegel(b: Dictionary) -> Dictionary:
	var s := Basis.from_scale(Vector3(-1, 1, 1))
	for i in b.welt.size():
		var neu: Array[Basis] = []
		for k in ziel.get_bone_count():
			var n := String(ziel.get_bone_name(k))
			var g := ziel.find_bone(n.replace("Left", "Right") if n.contains("Left") else n.replace("Right", "Left"))
			var d: Basis = (b.welt[i][g] as Basis).orthonormalized() * ziel.get_bone_global_rest(g).basis.orthonormalized().inverse()
			neu.append(s * d * s * ziel.get_bone_global_rest(k).basis.orthonormalized())
		b.welt[i] = neu
		b.ort[i].x *= -1.0
	return b


## Streckt oder staucht die Bewegung um ihre mittlere Haltung.
func _ausschlag(b: Dictionary, beine: float, oben: float, hub: float) -> Dictionary:
	var n: int = b.welt.size() - 1
	var hoch := 0.0
	for i in n:
		hoch += b.ort[i].y / n
	for i in n + 1:
		b.ort[i].y = hoch + (b.ort[i].y - hoch) * hub
	for k in ziel.get_bone_count():
		var erste := (b.welt[0][k] as Basis).orthonormalized().get_rotation_quaternion()
		var summe := Vector4.ZERO
		for i in n:
			var q := (b.welt[i][k] as Basis).orthonormalized().get_rotation_quaternion()
			summe += Vector4(q.x, q.y, q.z, q.w) * (1.0 if q.dot(erste) >= 0.0 else -1.0)
		summe = summe.normalized()
		var mitte := Quaternion(summe.x, summe.y, summe.z, summe.w)
		var kurz := String(ziel.get_bone_name(k))
		var f := beine if kurz.contains("Leg") or kurz.contains("Foot") or kurz.contains("Toe") else oben
		for i in n + 1:
			var d := (b.welt[i][k] as Basis).orthonormalized().get_rotation_quaternion() * mitte.inverse()
			if d.w < 0.0:
				d = -d
			var w := d.get_angle()
			b.welt[i][k] = Basis(Quaternion(d.get_axis(), w * f) * mitte) if w > 0.0001 else Basis(mitte)
	return b


## Bild zu beliebiger Zeit; bei Schleifen läuft die Zeit über das Ende hinaus weiter.
func _bild(b: Dictionary, t: float, rund: bool) -> Array:
	var n: int = b.welt.size() - 1
	var x := t / float(b.lang) * n
	x = fposmod(x, n) if rund else clampf(x, 0.0, n)
	var i := mini(int(x), n - 1)
	var welt: Array[Basis] = []
	for k in ziel.get_bone_count():
		welt.append((b.welt[i][k] as Basis).orthonormalized().slerp((b.welt[i + 1][k] as Basis).orthonormalized(), x - i))
	return [welt, (b.ort[i] as Vector3).lerp(b.ort[i + 1], x - i)]


## Sohlenpunkte eines Fußes (Ferse, Ballen, Zehenspitze) im Skelettmaß.
func _sohle(welt: Array[Basis], ort: Vector3, seite: String) -> Array[Vector3]:
	var p := ort
	var vor := 0
	for k: String in ["UpLeg", "Leg", "Foot"]:
		var i := ziel.find_bone("mixamorig_" + seite + k)
		p += welt[vor] * ziel.get_bone_rest(i).origin
		vor = i
	var f := ziel.get_bone_global_rest(vor)
	var z := ziel.find_bone("mixamorig_" + seite + "ToeBase")
	var ruhe := welt[vor] * f.basis.orthonormalized().inverse()
	var ballen := ziel.get_bone_global_rest(z).origin
	var spitze := ziel.get_bone_global_rest(ziel.find_bone("mixamorig_" + seite + "Toe_End")).origin
	var am_ballen := p + ruhe * (ballen - f.origin)
	var zeh := welt[z] * ziel.get_bone_global_rest(z).basis.orthonormalized().inverse()
	return [p + ruhe * Vector3(0, -f.origin.y, -0.10), p + ruhe * (ballen * Vector3(1, 0, 1) - f.origin), am_ballen + zeh * (spitze * Vector3(1, 0, 1) - ballen)]


func _tiefe(s: Array[Vector3]) -> float: return minf(s[0].y, minf(s[1].y, s[2].y))


## Gangart: ein Doppelschritt, Takt ab der Mitte des linken Standbeins. Liefert Meter je Doppelschritt.
func _gang(lib: AnimationLibrary, name: String, b: Dictionary) -> float:
	var n := 240
	var fuss := {"Left": [], "Right": []}
	for i in n:
		var q := _bild(b, float(b.lang) * i / n, true)
		for s: String in fuss:
			fuss[s].append(_sohle(q[0], q[1], s))
	var boden := INF
	for s: String in fuss:
		for q: Array[Vector3] in fuss[s]:
			boden = minf(boden, _tiefe(q))
	# Standbein: Fuß nah am Boden. Takt = Schwerpunkt der Standzeit auf dem Kreis
	var phase := {}
	var tempo: Array[Vector3] = []
	for s: String in fuss:
		var z := Vector2.ZERO
		for i in n:
			if _tiefe(fuss[s][i]) - boden < 0.03 / mass:
				z += Vector2.from_angle(TAU * i / n)
				var p: int = 1
				var v: Vector3 = (fuss[s][i][p] - fuss[s][(i + 1) % n][p]) * n # je Doppelschritt
				if fuss[s][i][p].y - boden < 0.04 / mass and fuss[s][(i + 1) % n][p].y - boden < 0.04 / mass:
					tempo.append(v * Vector3(1, 0, 1) * mass)
		phase[s] = fposmod(z.angle() / TAU, 1.0)
	tempo.sort_custom(func(u: Vector3, w: Vector3) -> bool: return u.length() < w.length())
	var weg := tempo[tempo.size() / 2]
	var start: float = phase.Left * float(b.lang)
	print("%-12s Dauer %.2f s  Weg %.2f m (%s)  Tempo %.2f m/s  rechts bei %.2f  Boden %.3f m  Standbilder %d" % [name, b.lang, weg.length(), weg.snapped(Vector3.ONE * 0.01),
		weg.length() / b.lang, fposmod(phase.Right - phase.Left, 1.0), boden * mass, tempo.size()])
	var bilder := []
	for i in BILDER + 1:
		var q := _bild(b, start + float(b.lang) * i / BILDER, true)
		q[1] = Vector3(q[1].x, q[1].y - boden, q[1].z)
		bilder.append(q)
	lib.add_animation(name, _schreibe(bilder, 1.0, true))
	return weg.length()


func _clip(b: Dictionary, von: float, bis: float, rund: bool) -> Animation:
	if bis < 0.0:
		bis = b.lang
	var n := roundi((bis - von) * TAKT)
	var bilder := []
	for i in n + 1:
		bilder.append(_bild(b, lerpf(von, bis, float(i) / n), false))
	return _schreibe(bilder, bis - von, rund)


func _schreibe(bilder: Array, lang: float, rund: bool) -> Animation:
	var an := Animation.new()
	an.length = lang
	an.loop_mode = Animation.LOOP_LINEAR if rund else Animation.LOOP_NONE
	var spur := []
	for i in ziel.get_bone_count():
		spur.append(an.add_track(Animation.TYPE_ROTATION_3D))
		an.track_set_path(spur[i], pfad + ziel.get_bone_name(i))
	var huefte := an.add_track(Animation.TYPE_POSITION_3D)
	an.track_set_path(huefte, pfad + ziel.get_bone_name(0))
	for k in bilder.size():
		var t := lang * k / (bilder.size() - 1)
		var welt: Array[Basis] = bilder[k][0]
		for i in ziel.get_bone_count():
			var e := ziel.get_bone_parent(i)
			an.rotation_track_insert_key(spur[i], t, ((welt[e].inverse() if e >= 0 else Basis()) * welt[i]).orthonormalized().get_rotation_quaternion())
		an.position_track_insert_key(huefte, t, bilder[k][1])
	return an
