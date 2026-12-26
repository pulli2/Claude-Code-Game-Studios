extends SceneTree
## Prüft Wege und Verkehr des Straßennetzes ohne Bild: godot --headless --fixed-fps 60 -s tools/strassentest.gd
## Die Figur läuft feste Strecken ab, danach fährt der Verkehr zwei Minuten; Auffahrunfälle und Stillstand werden gezählt.
const WEGE := {
	"Gehweg am Block": [[408.1, 200], [408.1, 230], [404, 232], [392.0, 232], [391.9, 205]],
	"durch die Unterführung": [[404.7, -85], [404.7, -40], [404.7, 0], [404.7, 40], [404.7, 90]],
	"über die Steinbrücke": [[640, 245.4], [672, 245.4], [700, 245.4], [740, 245.4]],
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
	# Verkehr: zwei Minuten in Schritten von 1/30 s
	s.player.position = Vector3(0, 300, 0)
	s.player.set_physics_process(false)
	var v := s.verkehr
	var treffer := {}
	var steht := 0
	var t0 := Time.get_ticks_usec()
	for i in 3600:
		v._physics_process(1.0 / 30.0)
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
	print("Verkehr: ", v.wagen.size(), " Wagen, Überschneidungen ", treffer.keys().slice(0, 12), ", stehen am Ende ", steht, ", %.2f ms je Schritt" % ((Time.get_ticks_usec() - t0) / 3600000.0))
	print("Fehler: ", fehler + treffer.size())
	OS.kill(OS.get_process_id())
