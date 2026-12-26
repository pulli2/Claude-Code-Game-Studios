extends SceneTree
## Prüft Wege und Verkehr des Straßennetzes ohne Bild: godot --headless --fixed-fps 60 -s tools/strassentest.gd
## Die Figur läuft feste Strecken ab, danach fährt der Verkehr vier Minuten; Auffahrunfälle und Stillstand werden gezählt.
const WEGE := {
	"Gehweg am Block": [[408.1, 200], [408.1, 230], [404, 232], [392.0, 232], [391.9, 205]],
	"durch die Unterführung": [[404.7, -85], [404.7, -40], [404.7, 0], [404.7, 40], [404.7, 90]],
	"über die Steinbrücke": [[369.4, 726], [369.4, 766], [369.4, 806]],
	"in den Tunnel": [[785, 1342.4], [800, 1342.4], [850, 1342.4]],
	"Einbahnstraße": [[230, 356.5], [300, 356.5], [360, 356.5]],
	"Landstraßenbrücke": [[-176.6, -60], [-176.6, 0], [-176.6, 60]],
	"Böschung und Feld": [[430, -70], [450, -50], [470, -30]],
}
const TEMPO := 4.6

var s: StadtStrassen


func _init() -> void:
	_go.call_deferred()


func _boden(x: float, y: float) -> float:
	var q := PhysicsRayQueryParameters3D.create(s.v(x, y, 60), s.v(x, y, -20), 1)
	var hit := s.get_world_3d().direct_space_state.intersect_ray(q)
	return hit.position.y if hit else -99.0


func _go() -> void:
	s = (load("res://src/strassen.tscn") as PackedScene).instantiate() as StadtStrassen
	root.add_child(s)
	Engine.time_scale = 1.0
	Engine.max_fps = 0
	var fehler := 0
	s.verkehr.set_physics_process(false)
	s.set_process(false) # sonst räumt die Szene die festen Körper rund um die Prüfstelle wieder ab
	for n: String in WEGE:
		var w: Array = WEGE[n]
		s._umkreis(s.v(w[0][0], w[0][1], 0))
		await physics_frame
		await physics_frame
		# Unterführung: von oben träfe der Strahl die Autobahn, dort beginnt der Weg im Freien
		s.player.global_position = s.v(w[0][0], w[0][1], _boden(w[0][0], w[0][1]) + 0.1)
		s.player.velocity = Vector3.ZERO
		var ok := true
		var tief := 1e9
		var hoch := -1e9
		for i in range(1, w.size()):
			var ziel := s.v(w[i][0], w[i][1], 0)
			var d := Vector2(ziel.x - s.player.position.x, ziel.z - s.player.position.z).length()
			var bilder := int(d / 2.6 * 60.0 * 1.25) + 60
			s._umkreis(s.player.position)
			while bilder > 0:
				var q := Vector3(ziel.x - s.player.position.x, 0, ziel.z - s.player.position.z)
				if q.length() < 0.4:
					break
				s.player.auto_dir = q.normalized()
				await physics_frame
				bilder -= 1
				tief = minf(tief, s.player.position.y)
				hoch = maxf(hoch, s.player.position.y)
			if bilder <= 0:
				ok = false
				print("  bleibt hängen bei x %.1f y %.1f z %.2f, Ziel %s" % [s.player.position.x, -s.player.position.z, s.player.position.y, w[i]])
				break
		s.player.auto_dir = Vector3.ZERO
		fehler += int(not ok)
		print(n, ": ", "ok" if ok else "FEHLER", ", Höhe %.2f bis %.2f" % [tief, hoch])
	fehler += await _fahrbar()
	# Verkehr: vier Minuten in Schritten von 1/30 s
	s.player.position = Vector3(0, 300, 0)
	s.player.set_physics_process(false)
	var v := s.verkehr
	v.genau = true
	var treffer := {}
	var steht := 0
	var t0 := Time.get_ticks_usec()
	var laengste := 0.0
	for i in 7200:
		v._physics_process(1.0 / 30.0)
		for a: Dictionary in v.wagen:
			laengste = maxf(laengste, a.wartet)
		if i % 60 == 59:
			for a: Dictionary in v.wagen:
				for b: Dictionary in v._knoten.get(Vector2i(floori(a.node.position.x / 40.0), floori(a.node.position.z / 40.0)), []):
					if a == b:
						continue
					var d: Vector3 = b.node.position - a.node.position
					if absf(d.dot(-a.node.basis.z)) < (a.node.laenge + b.node.laenge) * 0.5 - 0.3 and absf(d.dot(a.node.basis.x)) < 1.5 and absf(d.y) < 2.0:
						treffer["%s/%s bei x %d y %d" % [a.weg.name, b.weg.name, roundi(a.node.position.x), roundi(-a.node.position.z)]] = 1
	for a: Dictionary in v.wagen:
		steht += int(a.v < 0.5)
		if a.v < 0.5:
			print("  steht: ", a.weg.name, " bei %d/%d" % [a.node.position.x, -a.node.position.z], " Station %.0f" % a.s, " seit %d s" % a.wartet)
	print("Verkehr: ", v.wagen.size(), " Wagen, Überschneidungen ", treffer.keys().slice(0, 12), ", stehen am Ende ", steht, ", längste Wartezeit %d s" % laengste, ", %.2f ms je Schritt" % ((Time.get_ticks_usec() - t0) / 7200000.0))
	print("Fehler: ", fehler + treffer.size())
	OS.kill(OS.get_process_id())


## Fährt alle Rundkurse mit Strahlen ab: überall Fahrbahn unter dem Rad, keine Stufe und nichts im Weg.
func _fahrbar() -> int:
	var schlecht := 0
	var strahlen := 0
	var welt := s.get_world_3d().direct_space_state
	for w: Dictionary in s.verkehr.wege:
		var p: PackedVector3Array = w.punkte
		var meldung := []
		var zuletzt := Vector3.INF
		for i in p.size() - 1:
			if p[i].distance_to(zuletzt) > 70.0:
				zuletzt = p[i]
				s._umkreis(zuletzt)
				await physics_frame
				await physics_frame
			var h := welt.intersect_ray(PhysicsRayQueryParameters3D.create(p[i] + Vector3.UP * 1.5, p[i] - Vector3.UP * 1.5, 1))
			var quer := welt.intersect_ray(PhysicsRayQueryParameters3D.create(p[i] + Vector3.UP * 0.9, p[i + 1] + Vector3.UP * 0.9, 1))
			strahlen += 2
			if not h: # genau auf einer Dreieckskante
				var da := Vector3(0.05, 1.5, 0.03)
				h = welt.intersect_ray(PhysicsRayQueryParameters3D.create(p[i] + da, p[i] + da - Vector3.UP * 3.0, 1))
			if not h:
				meldung.append("Loch %d/%d" % [p[i].x, -p[i].z])
			elif absf(h.position.y - p[i].y) > 0.12:
				meldung.append("Stufe %.2f %d/%d" % [h.position.y - p[i].y, p[i].x, -p[i].z])
			if quer:
				meldung.append("im Weg %d/%d %s" % [p[i].x, -p[i].z, quer.collider.get_parent().name])
		print("Rundkurs ", w.name, ": ", "ok" if meldung.is_empty() else "%d Fehler %s" % [meldung.size(), meldung.slice(0, 6)], ", %.1f km" % (w.laenge[-1] / 1000.0))
		schlecht += meldung.size()
	print("Strahlen: ", strahlen)
	return schlecht
