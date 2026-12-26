class_name WacheLkw
extends Node3D
## Löschfahrzeug oder Drehleiter aus blaufahrzeuge.glb (blender/loeschfahrzeuge.py). Vorn ist -z wie bei den Stadtautos.

## Breite, Höhe, Länge
const MASSE := {"hlf": Vector3(2.55, 3.35, 8.7), "hlf_offen": Vector3(2.55, 3.35, 8.7), "dlk": Vector3(2.55, 3.35, 10.0)}

var breite := 2.55
var hoehe := 3.35
var laenge := 8.7
var _blitz: MeshInstance3D


func _init(art: String) -> void:
	var g: Vector3 = MASSE[art]
	breite = g.x
	hoehe = g.y
	laenge = g.z
	var t := WacheAuto.teile()
	for k: String in [art, art + "_blitz"]:
		var m := MeshInstance3D.new()
		m.mesh = t[k]
		m.rotation.y = PI
		m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		add_child(m)
		if k != art:
			_blitz = m
			m.visible = false
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## Blaulicht: zwei kurze Blitze im Wechsel. t in Sekunden.
func blaulicht(t: float, an := true) -> void:
	var k := fmod(t * 2.2, 1.0)
	_blitz.visible = an and (k < 0.12 or (k > 0.22 and k < 0.34))
