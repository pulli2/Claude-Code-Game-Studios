class_name Baumkoerper
extends StaticBody3D
## Feste Baumstämme rund um die Spielfigur: Terrain3D zeichnet die Bäume als Instanzen ohne Kollision.
## Ein kleiner Vorrat an Zylindern wandert mit der Figur mit.

const UMKREIS := 22.0
const ZAHL := 48

var gelaende: Terrain3D
var figur: Node3D
var radius := 0.24
var _formen: Array[CollisionShape3D] = []
var _zuletzt := Vector3.INF
var _baeume := {} ## Rasterzelle (16 m) -> PackedVector3Array
var _gebiete := {}


static func neu(t: Terrain3D, wer: Node3D) -> Baumkoerper:
	var b := Baumkoerper.new()
	b.name = "Baumkoerper"
	b.gelaende = t
	b.figur = wer
	b.top_level = true
	return b


func _ready() -> void:
	var z := CylinderShape3D.new()
	z.radius = radius
	z.height = 5.0
	for i in ZAHL:
		var c := CollisionShape3D.new()
		c.shape = z
		c.disabled = true
		add_child(c)
		_formen.append(c)


## Baumplätze eines Gebiets einmalig in Zellen einsortieren.
func _lies(ort: Vector2i) -> void:
	_gebiete[ort] = true
	var r := gelaende.data.get_region(ort)
	if not r:
		return
	var weite := float(gelaende.region_size) * gelaende.vertex_spacing
	var ecke := Vector3(ort.x * weite, 0, ort.y * weite)
	for art: Variant in r.instances:
		for zelle: Variant in r.instances[art]:
			for x: Transform3D in r.instances[art][zelle][0]:
				var p := x.origin + ecke
				_baeume.get_or_add(Vector2i(floori(p.x / 16.0), floori(p.z / 16.0)), []).append(p)


func _physics_process(_dt: float) -> void:
	var p := figur.global_position
	if p.distance_squared_to(_zuletzt) < 16.0:
		return
	_zuletzt = p
	var weite := float(gelaende.region_size) * gelaende.vertex_spacing
	for dx in [-UMKREIS, UMKREIS]:
		for dz in [-UMKREIS, UMKREIS]:
			var ort := Vector2i(floori((p.x + dx) / weite), floori((p.z + dz) / weite))
			if not _gebiete.has(ort):
				_lies(ort)
	var nah := []
	for i in range(floori((p.x - UMKREIS) / 16.0), floori((p.x + UMKREIS) / 16.0) + 1):
		for j in range(floori((p.z - UMKREIS) / 16.0), floori((p.z + UMKREIS) / 16.0) + 1):
			for b: Vector3 in _baeume.get(Vector2i(i, j), []):
				nah.append([Vector2(b.x - p.x, b.z - p.z).length_squared(), b])
	nah.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	for i in ZAHL:
		var da := i < nah.size() and float(nah[i][0]) < UMKREIS * UMKREIS
		_formen[i].disabled = not da
		if da:
			_formen[i].position = (nah[i][1] as Vector3) + Vector3.UP * 2.0
