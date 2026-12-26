class_name StadtWachen
extends Node3D
## Polizei, Feuerwehr und Krankenhaus auf ihren Baufeldern in Sunrock City (Karte 4, lage.md im Projektordner stadt/karte).
## Versetzen: Mitte des Grundstücks und Drehung hier ändern, dazu das freie Feld in StadtRand.PLAETZE.

## Name -> [x zu den Bergen, z nach Osten, Drehung in Grad, belegte Baufelder]; bei 0 Grad zeigt die Front nach Osten (+z)
const ORTE := {
	"polizei": [505.0, 353.0, 0.0, Vector2(1, 1)],
	"feuerwehr": [265.0, -309.0, 0.0, Vector2(1, 1)],
	"krankenhaus": [705.0, -219.0, 0.0, Vector2(2, 2)],
}

static var nur := "" ## zum Messen und für Prüfbilder: nur dieses Gebäude aufstellen

var wachen := {} ## Name -> StadtWache


## Gehört das Baufeld mit der Mitte c (Stadtmeter, y = -z) zu einem Einsatzgebäude?
static func belegt(c: Vector2) -> bool:
	for n: String in ORTE:
		var o: Array = ORTE[n]
		if absf(c.x - o[0]) < 40.0 * o[3].x and absf(-c.y - o[1]) < 30.0 * o[3].y:
			return true
	return false


func _init(ort: StadtZentrum) -> void:
	name = "wachen"
	ort.add_child(self)
	for n: String in ORTE:
		if nur != "" and n != nur:
			continue
		var o: Array = ORTE[n]
		var w := StadtWache.new()
		add_child(w)
		w.position = Vector3(o[0], 0.0, o[1])
		w.rotation.y = deg_to_rad(o[2])
		w.aufstellen(ort, n)
		wachen[n] = w
