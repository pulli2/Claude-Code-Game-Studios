class_name RingOrte
extends Node3D
## Alle Orte an der Ringstraße: Aussichtspunkt, Dorf, Steinbruch, Raststätte, Bauernhof und der Parkplatz am Skidorf.
## Aufstellen: var o := RingOrte.new(welt); add_child(o); o.bauen(strassen)

## Einfahrt jedes Orts für Karte und Navigation, Weltmeter (x, z)
const ZIELE := {"raststaette": Vector2(1100, 2684), "dorf": Vector2(2080, 1650), "bauernhof": Vector2(930, 2470), "steinbruch": Vector2(1850, 2700), "aussichtspunkt": Vector2(2520, 712), "skidorf": Vector2(2790, -870)}

static var nur := "" ## zum Prüfen: nur diesen Ort aufstellen

var orte := {}


static func da() -> bool:
	return RingBoden.da() and FileAccess.file_exists("res://src/orte/plan.json")


## boden(x, z) liefert die Höhe dort, wo kein Raster eines Orts liegt.
func bauen(szene: StadtStrassen, boden: Callable) -> void:
	name = "Ringorte"
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://src/orte/plan.json"))
	for n: String in plan:
		if nur != "" and n != nur:
			continue
		var o := RingOrt.new(n, plan[n], boden)
		o.zeit = szene.get("zeit") as StadtTageszeit
		o.leute = StadtPassanten.new()
		o.add_child(o.leute)
		add_child(o)
		o.beleben(szene.verkehr)
		orte[n] = o
	var wald := StadtStrassenWald.new() # Bäume mit Fernbild, in Weltmetern
	add_child(wald)
	for n: String in orte:
		wald.dazu(orte[n].baeume(Vector2.ZERO))
	wald.fertig()
	if orte.has("raststaette") and ResourceLoader.exists("res://src/wachen_stadt.gd"):
		var s: Array = plan.raststaette.station # Tankstelle KORALL aus prototypes/stadt-blaulicht
		var w: Node3D = load("res://src/wache.gd").new()
		add_child(w)
		w.position = Vector3(s[0], RingBoden.hoehe("raststaette", s[0], s[1]) + float(s[3]), s[1])
		w.rotation.y = deg_to_rad(s[2])
		w.call("aufstellen", szene, "tankstelle")

