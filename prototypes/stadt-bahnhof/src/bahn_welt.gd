class_name BahnWelt
extends RefCounted
## Setzt die Bahn in die Karte: hängt Stadt und Berge an, schneidet Tröge in den Stadtboden und legt das Berggelände an die Trasse.


static func aufbauen(o: Bahnlinie) -> void:
	o._ebene()
	o._mood()
