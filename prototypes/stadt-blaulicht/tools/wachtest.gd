extends SceneTree
## Spieltest ohne Bild: godot --headless --fixed-fps 60 -s tools/wachtest.gd -- <bau>
## Die Figur stellt sich vor jede Drehtür, öffnet sie mit dem Blickstrahl (wie Taste E), geht hindurch und schließt sie wieder.
## Automatiktüren müssen beim Näherkommen auf- und beim Weggehen zugehen.

const ABSTAND := 1.25 ## Standpunkt vor der Tür in m
const HINDURCH := 0.6 ## so weit muss die Figur hinter der Tür ankommen
const FERN := Vector3(0, 60, 0)

var ort: StadtWacheOrt
var figur: StadtPlayer
var fehler: PackedStringArray = []


func _init() -> void:
	_go.call_deferred()


func _go() -> void:
	ort = (load("res://src/%s.tscn" % OS.get_cmdline_user_args()[0]) as PackedScene).instantiate()
	ort.nur_haus = true
	root.add_child(ort)
	figur = ort.player
	if ort.wache.leute: # gehende Figuren würden dem Prüfer den Weg versperren
		ort.wache.leute.free()
	await _warten(30)
	var dreh := 0
	for n: String in ort.wache.teile:
		var b: BahnTeil = ort.wache.teile[n]
		if b.get_meta("teil").art == "dreh":
			dreh += 1
			await _drehtuer(n, b)
	for g in ort.wache._tore:
		await _automatik(g)
	print("Drehtüren: ", dreh, ", Automatiktüren: ", ort.wache._tore.size(), ", Fehler: ", fehler.size())
	for f in fehler:
		print("  FEHLER ", f)
	quit(1 if fehler.size() else 0)


func _warten(bilder: int) -> void:
	for i in bilder:
		await physics_frame


## Mitte am Boden und Durchgangsrichtung der geschlossenen Tür.
func _lage(b: BahnTeil) -> Array:
	var a := (b.target as MeshInstance3D).mesh.get_aabb()
	var t := b.target.global_transform
	var quer := t.basis.z if a.size.z < a.size.x else t.basis.x
	var m := t * a.get_center()
	return [Vector3(m.x, (t * a.position).y, m.z), Vector3(quer.x, 0, quer.z).normalized()]


func _stellen(p: Vector3, blick: Vector3) -> void:
	figur.auto_dir = Vector3.ZERO
	figur.velocity = Vector3.ZERO
	figur.global_position = p
	var d := blick - p - Vector3.UP * StadtPlayer.EYE
	figur.rotation.y = atan2(-d.x, -d.z)
	figur.eye.rotation.x = atan2(d.y, Vector2(d.x, d.z).length())


func _drehtuer(n: String, b: BahnTeil) -> void:
	var stand := b.amount
	b.set_amount(0.0)
	var l := _lage(b)
	var bedient := 0
	var durch := 0
	for seite: float in [1.0, -1.0]:
		b.set_amount(0.0)
		_stellen(l[0] + l[1] * seite * ABSTAND + Vector3.UP * 0.05, l[0] + Vector3.UP * 1.1)
		await _warten(3)
		if figur.use() != b:
			continue
		bedient += 1
		await _warten(65)
		if b.amount < 0.99:
			fehler.append("%s öffnet nicht ganz (%.2f)" % [n, b.amount])
		figur.auto_dir = -l[1] * seite
		await _warten(75)
		figur.auto_dir = Vector3.ZERO
		if (figur.global_position - l[0]).dot(-l[1] * seite) > HINDURCH:
			durch += 1
		if figur.global_position.y < l[0].y - 0.5:
			fehler.append("%s: Figur fällt durch den Boden" % n)
	b.set_amount(stand)
	print("%-28s bedienbar von %d Seiten, begehbar in %d Richtungen" % [n, bedient, durch])
	if bedient == 0:
		fehler.append("%s nicht bedienbar" % n)
	elif durch == 0:
		fehler.append("%s nicht begehbar" % n)


func _automatik(g: Dictionary) -> void:
	var m: Vector3 = ort.wache.to_global(g.p)
	_stellen(m + FERN, m)
	await _warten(100)
	var zu: float = g.teile[0].amount
	_stellen(Vector3(m.x, 0.05, m.z), m + Vector3.FORWARD)
	await _warten(int(g.zeit * 60.0) + 20)
	var auf: float = g.teile[0].amount
	print("Automatik bei ", g.p, ": zu ", zu, ", auf ", auf)
	if zu > 0.01 or auf < 0.99:
		fehler.append("Automatik bei %s: zu %.2f, auf %.2f" % [g.p, zu, auf])
