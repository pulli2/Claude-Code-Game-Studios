class_name WeaponData
extends Resource
## Werte einer Spielerwaffe. Übernommen aus Einsatz Falke 3D (HTML, Tabelle WEAP).
## Die Werte liegen als .tres unter res://assets/data/weapons/ und werden nie im Code festgelegt.

## Interne Kennung, z. B. "pistol".
@export var id: StringName = &""
## Anzeigename im HUD.
@export var display_name: String = ""
## Taste 1–4 (Reihenfolge im Waffenrad).
@export var slot: int = 0
## Schaden je Projektil/Schrotkugel bei voller Wirkung.
@export var damage: float = 10.0
## Sekunden zwischen zwei Schüssen.
@export var fire_interval: float = 0.3
## Streuung in Radiant (je Achse, gleichverteilt ±).
@export var spread: float = 0.01
## Anzahl Projektile je Schuss (Schrotflinte: 9).
@export var pellets: int = 1
## Dauerfeuer bei gehaltener Taste.
@export var automatic: bool = false
## Munitionsart; leer = unbegrenzt (Pistole im Original).
@export var ammo_type: StringName = &""
## Magazingröße; 0 = kein Nachladen (wie im Original).
@export var magazine_size: int = 0
## Nachladezeit in Sekunden.
@export var reload_time: float = 1.6
## Sichtbarer Waffenrückschlag (Viewmodel).
@export var kick: float = 0.5
## Kamera-Rückstoß nach oben in Radiant je Schuss.
@export var recoil: float = 0.02
## Reichweite des Schusses in Metern.
@export var range_m: float = 120.0
## Schadensabfall: "rifle" (1,1 − d·0,008, min 0,55) oder "shotgun" (1,45 − d·0,06, 0,25–1,3) oder "none".
@export var falloff: StringName = &"rifle"
## Projektilwaffe (Rakete) statt Sofort-Treffer.
@export var projectile: bool = false
## Projektilgeschwindigkeit in m/s.
@export var projectile_speed: float = 38.0
## Explosionsradius in Metern (Original: 3,8).
@export var blast_radius: float = 3.8
## Schaden bei Volltreffer der Rakete.
@export var blast_direct_damage: float = 100.0
## Grundschaden am Rand des Explosionsradius (Original: 20 + 80·k).
@export var blast_min_damage: float = 20.0
## Leuchtradius des Mündungsfeuers.
@export var flash_range: float = 10.0
## Lautstärke-Radius für Gegner (Schüsse hören); 0 = schallgedämpft.
@export var noise_radius: float = 22.0
