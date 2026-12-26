class_name MilLaufwerk
extends Node3D
## Räder und Ketten eines Militärfahrzeugs: legt die Bauteile aus dem Modell an und bewegt sie nach Federweg und Fahrstrecke.
## Seiten: 0 = rechts (+x), 1 = links (-x).

class Rad:
	var node: Node3D
	var seite := 0
	var ort := Vector3.ZERO ## Radmitte in Ruhe
	var r := 0.4
	var lenkt := 0.0 ## Anteil am Lenkeinschlag
	var tief := 0.0 ## Einfederung, positiv = Rad ist nach oben gedrückt
	var winkel := 0.0
	var tragend := true

var raeder: Array[Rad] = []
var weg := [0.0, 0.0] ## gefahrene Strecke je Seite
var lenkung := 0.0
var _w: Dictionary
var _ketten: Array[MultiMeshInstance3D] = []
var _zuletzt := []
var _spitzen: Array = [[], []] ## je Seite die Räder in Umlaufreihenfolge


func aufbauen(teile: Dictionary, w: Dictionary, ao: String) -> void:
	_w = w
	if w.has("teilung"):
		_kettenlaufwerk(teile, w, ao)
	else:
		for a: Dictionary in w.achsen:
			for s in 2:
				_rad(teile.rad, s, float(w.spur) / 2.0, float(a.y), float(w.r), float(w.r), true, ao).lenkt = float(a.get("lenkt", 0.0))
	setzen(true)


func _rad(vorlage: MeshInstance3D, s: int, x: float, y: float, z: float, r: float, traegt: bool, ao: String) -> Rad:
	var q := Rad.new()
	var halter := Node3D.new()
	add_child(halter)
	var m := MeshInstance3D.new()
	m.mesh = vorlage.mesh
	m.name = "Netz"
	halter.add_child(m)
	MilMaterial.anlegen(halter, ao)
	m.set_instance_shader_parameter("hoehe", 2.0)
	m.set_instance_shader_parameter("dreck", 1.0)
	q.node = halter
	q.seite = s
	q.ort = Vector3(x if s == 0 else -x, z, -y)
	q.r = r
	q.tragend = traegt
	raeder.append(q)
	return q


func _kettenlaufwerk(t: Dictionary, w: Dictionary, ao: String) -> void:
	for s in 2:
		var x: float = w.kette_x
		var reihe: Array = []
		for y: float in w.rollen_y: # unten von vorn nach hinten
			reihe.append([_rad(t.rolle, s, x, y, w.rolle_z, w.rolle_r, true, ao), 0.016])
		reihe.append([_rad(t.triebrad, s, x, w.trieb[0], w.trieb[1], w.trieb_r, false, ao), 0.030])
		var oben: Array = w.stuetz
		for i in range(oben.size() - 1, -1, -1):
			reihe.append([_rad(t.stuetzrolle, s, x, oben[i][0], oben[i][1], 0.09, false, ao), 0.016])
		reihe.append([_rad(t.leitrad, s, x, w.leit[0], w.leit[1], w.leit_r, false, ao), 0.016])
		if float(w.trieb[0]) > float(w.leit[0]): # Triebrad vorn
			var a: Array = reihe[w.rollen_y.size()]
			reihe[w.rollen_y.size()] = reihe[-1]
			reihe[-1] = a
		_spitzen[s] = reihe
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = (t.glied as MeshInstance3D).mesh.duplicate()
		for i in mm.mesh.get_surface_count():
			mm.mesh.surface_set_material(i, MilMaterial.hole(mm.mesh.surface_get_material(i).resource_name, ao))
		var g := MultiMeshInstance3D.new()
		g.multimesh = mm
		g.position.x = x if s == 0 else -x
		add_child(g)
		g.set_instance_shader_parameter("hoehe", 2.0)
		g.set_instance_shader_parameter("dreck", 1.0)
		_ketten.append(g)
		mm.instance_count = roundi(_bahn(s)[1] / float(w.teilung))
		g.custom_aabb = AABB(Vector3(-0.6, -0.4, -5.5), Vector3(1.2, 2.2, 11.0))


## Umlauf der Kette als Punktzug (z, y) mit Längen: Tangenten zwischen den Rädern, Bögen um die Räder.
func _bahn(s: int) -> Array:
	var c: Array[Vector2] = []
	var r: Array[float] = []
	for e: Array in _spitzen[s]:
		var q: Rad = e[0]
		c.append(Vector2(-q.ort.z, q.ort.y + q.tief)) # vorn = +u
		r.append(q.r + float(e[1]))
	var n := c.size()
	var ab: Array[Vector2] = [] # Normale beim Verlassen von Rad i (gilt auch für die Ankunft an i+1)
	for i in n:
		var j := (i + 1) % n
		var d := c[j] - c[i]
		var l := d.length()
		d /= l
		var k := (r[i] - r[j]) / l
		ab.append(d * k + Vector2(-d.y, d.x) * sqrt(maxf(0.0, 1.0 - k * k)))
	var pts := PackedVector2Array()
	var rolle := int(_w.rollen_y.size())
	for i in n:
		var a := ab[(i - 1 + n) % n]
		var b := ab[i]
		var dreh := -a.angle_to(b) # im Uhrzeigersinn
		if dreh < -2.6:
			dreh += TAU
		if dreh > 0.02:
			var st := maxi(1, ceili(dreh / 0.22))
			for q in st + 1:
				pts.append(c[i] + a.rotated(-dreh * q / st) * r[i])
		else:
			pts.append(c[i] + (a + b).normalized() * r[i])
		var j := (i + 1) % n
		if i >= rolle: # obere Trums hängen leicht durch
			var p0 := c[i] + b * r[i]
			var p1 := c[j] + b * r[j]
			var l := p0.distance_to(p1)
			if l > 0.45 and absf(p1.y - p0.y) < l * 0.6:
				for q in range(1, 5):
					var t := q / 5.0
					pts.append(p0.lerp(p1, t) - Vector2(0, 4.0 * t * (1.0 - t) * l * l * 0.022))
	var lang := PackedFloat32Array([0.0])
	var sum := 0.0
	for i in pts.size():
		sum += pts[i].distance_to(pts[(i + 1) % pts.size()])
		lang.append(sum)
	return [pts, sum, lang]


## Stellt Räder und Ketten; ohne Änderung kostet das nichts.
func setzen(alles := false) -> void:
	var stand := [weg[0], weg[1], lenkung]
	for q in raeder:
		stand.append(q.tief)
	if not alles and _zuletzt.size() == stand.size():
		var gleich := true
		for i in stand.size():
			if absf(stand[i] - _zuletzt[i]) > 0.0008:
				gleich = false
				break
		if gleich:
			return
	_zuletzt = stand
	for q in raeder:
		q.winkel = -weg[q.seite] / q.r
		var b := Basis(Vector3.UP, -lenkung * q.lenkt) * Basis(Vector3.RIGHT, q.winkel)
		if q.seite == 1:
			b = b * Basis(Vector3.UP, PI)
		q.node.transform = Transform3D(b, q.ort + Vector3.UP * q.tief)
	for s in _ketten.size():
		_kette(s)


func _kette(s: int) -> void:
	var b := _bahn(s)
	var pts: PackedVector2Array = b[0]
	var sum: float = b[1]
	var lang: PackedFloat32Array = b[2]
	var mm := _ketten[s].multimesh
	var n := mm.instance_count
	var tei := sum / n
	var u := fposmod(weg[s], tei)
	var buf := PackedFloat32Array()
	buf.resize(n * 12)
	var k := 0
	var np := pts.size()
	for i in n:
		var ort := u + i * tei
		if ort >= sum:
			ort -= sum
		while k < np - 1 and lang[k + 1] < ort:
			k += 1
		var a := pts[k]
		var c := pts[(k + 1) % np]
		var l := lang[k + 1] - lang[k]
		var p := a.lerp(c, (ort - lang[k]) / maxf(l, 0.0001))
		# Richtung über ein halbes Glied gemittelt, damit die Glieder um die Räder knicken statt springen
		var d := (_punkt(pts, lang, sum, ort + tei * 0.5, k) - _punkt(pts, lang, sum, ort - tei * 0.5, k)).normalized()
		# Laufrichtung d in der Ebene (vorn, oben): Glied -Z = d, Y zeigt nach innen (rechts von d)
		var innen := Vector2(d.y, -d.x)
		var z := Vector3(0, -d.y, d.x)
		var y := Vector3(0, innen.y, -innen.x)
		var x := y.cross(z)
		var o := i * 12
		buf[o] = x.x
		buf[o + 1] = 0.0
		buf[o + 2] = 0.0
		buf[o + 3] = 0.0
		buf[o + 4] = 0.0
		buf[o + 5] = y.y
		buf[o + 6] = z.y
		buf[o + 7] = p.y
		buf[o + 8] = 0.0
		buf[o + 9] = y.z
		buf[o + 10] = z.z
		buf[o + 11] = -p.x
	mm.buffer = buf


func _punkt(pts: PackedVector2Array, lang: PackedFloat32Array, sum: float, ort: float, k: int) -> Vector2:
	var np := pts.size()
	if ort < 0.0:
		ort += sum
		k = np - 1
	elif ort >= sum:
		ort -= sum
		k = 0
	while lang[k + 1] < ort:
		k += 1
	while lang[k] > ort:
		k -= 1
	return pts[k].lerp(pts[(k + 1) % np], (ort - lang[k]) / maxf(lang[k + 1] - lang[k], 0.0001))
