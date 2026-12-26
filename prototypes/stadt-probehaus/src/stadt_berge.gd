class_name StadtBerge
extends RefCounted
## Hängt Bergland und Skigebiet an einen Ort der Stadt. Beides liegt fest in den Weltkoordinaten der Karte (Szene zentrum).
## Ohne die Erweiterung Terrain3D oder ohne Geländedaten bleibt die Stadt wie bisher.

const WEIT := 5200.0 ## Sichtweite der Kamera, damit der Bergkamm nicht abgeschnitten wird


static func da() -> bool:
	return ClassDB.class_exists("Terrain3D") and DirAccess.dir_exists_absolute("res://assets/berge/terrain3d/gebiete") and FileAccess.file_exists("res://assets/ski/lift.glb.import")


## ziel darf verschoben sein; Bergland und Skigebiet lösen sich davon. Liefert das Skigebiet oder null.
static func an(ziel: Node3D, spieler: StadtPlayer) -> Skigebiet:
	if not da():
		return null
	var t := Bergland.neu()
	t.top_level = true
	ziel.add_child(t)
	t.set_camera(spieler.eye)
	t.collision_target = spieler
	var s := Skigebiet.neu(t)
	t.material.set_shader_param("stadt_ab", UmlandNaht.AB)
	s.top_level = true
	ziel.add_child(s)
	ziel.add_child(Baumkoerper.neu(t, spieler))
	spieler.eye.far = maxf(spieler.eye.far, WEIT)
	return s
