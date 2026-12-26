class_name StadtNah
extends Node3D
## Tauscht Fernmodelle rund um die Kamera gegen echte Modelle: Bäume mit Ästen und Stammkollision, Häuser mit allen Fenstern.
## Fernmodelle liegen in MultiMeshes und haben dort nur eine gemeinsame Sichtweite, deshalb wird je Instanz umgeschaltet.

const ZELLE := 40.0
static var je_bild := 3 ## höchstens so viele neue Modelle je Bild, damit nichts ruckelt; für Standbilder hochsetzen

static var _offen: Array = [] ## Einträge, die vor dem Knoten angemeldet wurden

var _raster := {} # Vector2i -> Array[Dictionary]
var _nah: Array[Dictionary] = []
var _zuletzt := Vector3.INF
var _weitest := 0.0
var _reserve := {} # Schlüssel -> freie Modelle zum Wiederverwenden


## Meldet Instanz nr aus mm an. baue(lage) liefert das echte Modell; schluessel fasst austauschbare Modelle zusammen.
static func melde(mm: MultiMesh, nr: int, lage: Transform3D, weite: float, schluessel: String, baue: Callable) -> void:
	_offen.append({"mm": mm, "nr": nr, "lage": lage, "weite": weite, "art": schluessel, "baue": baue, "knoten": null})


func _enter_tree() -> void:
	_uebernimm()


func _exit_tree() -> void:
	_offen.clear()


func _uebernimm() -> void:
	for e: Dictionary in _offen:
		var k := Vector2i(floori(e.lage.origin.x / ZELLE), floori(e.lage.origin.z / ZELLE))
		if not _raster.has(k):
			_raster[k] = []
		_raster[k].append(e)
		_weitest = maxf(_weitest, e.weite)
	_offen.clear()


func _process(_dt: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	var ort := cam.global_position
	if ort.distance_squared_to(_zuletzt) < 4.0 and _offen.is_empty():
		return
	if not _offen.is_empty():
		_uebernimm()
	for i in range(_nah.size() - 1, -1, -1):
		if _nah[i].lage.origin.distance_to(ort) > _nah[i].weite * 1.12 + 4.0:
			_fern(_nah[i])
			_nah.remove_at(i)
	var neu: Array[Dictionary] = []
	var r := ceili(_weitest / ZELLE)
	var mitte := Vector2i(floori(ort.x / ZELLE), floori(ort.z / ZELLE))
	for i in range(-r, r + 1):
		for j in range(-r, r + 1):
			for e: Dictionary in _raster.get(mitte + Vector2i(i, j), []):
				if e.knoten == null and e.lage.origin.distance_to(ort) < e.weite:
					neu.append(e)
	if neu.size() > je_bild:
		neu.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.lage.origin.distance_squared_to(ort) < b.lage.origin.distance_squared_to(ort))
	for e in neu.slice(0, je_bild):
		_hole(e)
	if neu.size() <= je_bild:
		_zuletzt = ort


func _hole(e: Dictionary) -> void:
	var frei: Array = _reserve.get(e.art, [])
	var n: Node3D = frei.pop_back() if not frei.is_empty() else e.baue.call()
	if n.get_parent() == null:
		add_child(n)
	n.transform = e.lage
	n.visible = true
	n.process_mode = Node.PROCESS_MODE_INHERIT
	e.knoten = n
	e.mm.set_instance_transform(e.nr, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), e.lage.origin))
	_nah.append(e)


func _fern(e: Dictionary) -> void:
	e.mm.set_instance_transform(e.nr, e.lage)
	if not _reserve.has(e.art):
		_reserve[e.art] = []
	var n: Node3D = e.knoten
	n.visible = false
	n.position.y -= 500.0 # auch die Kollision verschwindet
	_reserve[e.art].append(n)
	e.knoten = null
