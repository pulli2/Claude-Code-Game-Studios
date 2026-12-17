class_name GameSettings
extends RefCounted
## Spieler-Einstellungen, die zwischen Spielstarts erhalten bleiben (z. B. Blut an/aus).
## Gespeichert als ConfigFile; der Pfad ist injizierbar, damit Tests eine eigene Datei nutzen.

const DEFAULT_PATH := "user://settings.cfg"

## Blutspritzer und Blutflecken anzeigen.
var blood_enabled: bool = true
## Gegner im Level; aus = Ansichtsmodus, um das Level in Ruhe anzuschauen.
var enemies_enabled: bool = true

var _path: String


func _init(path: String = DEFAULT_PATH) -> void:
	_path = path


## Liest die Datei; fehlende Datei oder fehlende Werte behalten die Standardwerte.
func load_settings() -> void:
	var cfg := ConfigFile.new()
	if cfg.load(_path) != OK:
		return
	blood_enabled = bool(cfg.get_value("darstellung", "blut", blood_enabled))
	enemies_enabled = bool(cfg.get_value("spiel", "gegner", enemies_enabled))


## Schreibt alle Werte. Gibt den Godot-Fehlercode zurück.
func save_settings() -> Error:
	var cfg := ConfigFile.new()
	cfg.set_value("darstellung", "blut", blood_enabled)
	cfg.set_value("spiel", "gegner", enemies_enabled)
	return cfg.save(_path)
