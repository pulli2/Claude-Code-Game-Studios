class_name StadtRemy
extends RefCounted
## Hauptfigur „Remy“ von Mixamo mit den Bewegungen gehen, stehen, umschauen, reden und sitzen (tools/remy.py, tools/remy_bauen.gd).

const ORDNER := "res://assets/menschen/remy/"
const HOEHE := 1.82 ## vom Boden bis zum Scheitel in m


## Stellt Remy auf; Meta "tempo": Gehgeschwindigkeit in m/s, bei der die Füße nicht rutschen.
static func figur() -> Node3D:
	var aussen := Node3D.new()
	aussen.name = "Remy"
	var s := (load(ORDNER + "Remy.fbx") as PackedScene).instantiate() as Node3D
	aussen.add_child(s)
	var sk := s.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	var scheitel := 0.0
	for i in sk.get_bone_count():
		scheitel = maxf(scheitel, sk.get_bone_global_rest(i).origin.y)
	s.scale = Vector3.ONE * HOEHE / scheitel
	for m: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
		m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		m.extra_cull_margin = 1.0
	for alt in s.find_children("*", "AnimationPlayer", true, false):
		alt.free()
	var a := AnimationPlayer.new()
	s.add_child(a)
	var lib := load(ORDNER + "bewegungen.res") as AnimationLibrary
	a.add_animation_library("", lib)
	aussen.set_meta("tempo", float(lib.get_meta("weg")) * sk.get_bone_global_rest(0).origin.y * s.scale.y / lib.get_animation("gehen").length)
	return aussen
