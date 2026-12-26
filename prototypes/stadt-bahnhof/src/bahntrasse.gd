class_name BahnTrasse
extends RefCounted
## Wo oberirdische Gleise liegen, damit Stadt und Wald die Trasse freihalten. Rechnet in Weltkoordinaten (x, z).

const DATEN := "res://src/bahnlinie.json"
const ZELLE := 16.0
const STRASSE := 385.0 ## Bahnstraße der Innenstadt: hier fährt die Hochbahn über dem Mittelstreifen, die Häuser stehen weit genug weg

static var _zellen := {}
static var _da := false


static func _lesen() -> void:
	_da = true
	if not FileAccess.file_exists(DATEN):
		return
	var netz: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DATEN))
	for b: Dictionary in netz.bloecke:
		for i in (b.p as Array).size():
			if (b.m as String)[i] != "t":
				_merke(Vector2(b.p[i][0], b.p[i][2]))
	for n: String in netz.stationen:
		if n == "hbf":
			continue
		var s: Dictionary = netz.stationen[n]
		var a := deg_to_rad(s.dreh)
		for k in 15: # Bahnsteig und Insel
			_merke(Vector2(s.p[0], s.p[-1]) + Vector2(cos(a), -sin(a)) * (k - 7) * 3.0)


static func _merke(p: Vector2) -> void:
	(_zellen.get_or_add(Vector2i((p / ZELLE).floor()), []) as Array).append(p)


## Abstand zur nächsten Gleisachse, höchstens `weit`.
static func abstand(x: float, z: float, weit := 16.0) -> float:
	if not _da:
		_lesen()
	var p := Vector2(x, z)
	var d := weit
	var r := ceili(weit / ZELLE)
	var c := Vector2i((p / ZELLE).floor())
	for i in range(-r, r + 1):
		for j in range(-r, r + 1):
			for q: Vector2 in _zellen.get(c + Vector2i(i, j), []):
				d = minf(d, q.distance_to(p))
	return d


## Liegt die Trasse auf dem Baufeld mit der Mitte c (Stadtmeter, y = -z)? Die Bahnstraße zählt nicht.
static func feld(c: Vector2, halb := Vector2(39.0, 28.0)) -> bool:
	if not _da:
		_lesen()
	var r := Rect2(c.x - halb.x, -c.y - halb.y, halb.x * 2.0, halb.y * 2.0)
	for i in range(floori(r.position.x / ZELLE), floori(r.end.x / ZELLE) + 1):
		for j in range(floori(r.position.y / ZELLE), floori(r.end.y / ZELLE) + 1):
			for q: Vector2 in _zellen.get(Vector2i(i, j), []):
				if r.has_point(q) and absf(q.x - STRASSE) > 9.0:
					return true
	return false
