class_name FlugOrt
extends RefCounted
## Name der Stadt. Er steht nur in src/stadt.json und wird hier beim Start gelesen, nichts muss neu gebaut werden.

const DATEI := "res://src/stadt.json"

static var _name := ""


static func stadt() -> String:
	if _name.is_empty():
		_name = lies(FileAccess.get_file_as_string(DATEI)) if FileAccess.file_exists(DATEI) else "City"
	return _name


## Liest das Feld "name"; ohne brauchbaren Inhalt bleibt es bei "City".
static func lies(json: String) -> String:
	var j := JSON.new()
	var d: Variant = j.data if j.parse(json) == OK else null
	var n := str((d as Dictionary).get("name", "")).strip_edges() if d is Dictionary else ""
	return n if not n.is_empty() else "City"


static func flughafen() -> String:
	return stadt() + " Airport"
