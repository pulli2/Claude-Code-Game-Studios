class_name PlayerArsenal
extends RefCounted
## Waffen und Munition des Spielers (ohne Szene, testbar):
## welche Waffen er besitzt, Magazin- und Vorratsmunition, Nachladen, Wechseln, Aufheben.
## Regeln wie im Original (Aufheben: MG +90, Schrotflinte +14 …) plus Magazine aus Ausbau v4.

## Obergrenzen der Vorräte (Original: MG 300, Schrot 60).
const AMMO_CAP := {&"mg": 300, &"shells": 60, &"rockets": 12}

var weapons: Array[WeaponData] = []
var owned: Dictionary = {}       # id -> bool
var magazine: Dictionary = {}    # id -> Schuss im Magazin
var reserve: Dictionary = {}     # Munitionsart -> Vorrat
var current: int = 0
var reload_left: float = 0.0
var cooldown: float = 0.0
var switch_left: float = 0.0


func _init(p_weapons: Array[WeaponData]) -> void:
	weapons = p_weapons
	weapons.sort_custom(func(a: WeaponData, b: WeaponData) -> bool: return a.slot < b.slot)
	for w in weapons:
		owned[w.id] = false
		magazine[w.id] = 0
		if w.ammo_type != &"":
			reserve[w.ammo_type] = 0


func weapon() -> WeaponData:
	return weapons[current]


func index_of(id: StringName) -> int:
	for i in weapons.size():
		if weapons[i].id == id:
			return i
	return -1


## Gibt eine Waffe (mit vollem Magazin) und [param ammo] Schuss Vorrat. Gibt true zurück, wenn sie neu war.
func give_weapon(id: StringName, ammo: int) -> bool:
	var i := index_of(id)
	if i < 0:
		return false
	var w := weapons[i]
	var was_new: bool = not owned[id]
	owned[id] = true
	if was_new:
		var fill := w.magazine_size if w.ammo_type == &"" else mini(w.magazine_size, ammo)
		magazine[id] = fill
		if w.ammo_type != &"":
			add_ammo(w.ammo_type, ammo - fill)
	elif w.ammo_type != &"":
		add_ammo(w.ammo_type, ammo)
	return was_new


## Fügt Vorratsmunition hinzu (bis zur Obergrenze). Gibt die tatsächlich aufgenommene Menge zurück.
func add_ammo(type: StringName, amount: int) -> int:
	if not reserve.has(type):
		return 0
	var cap: int = AMMO_CAP.get(type, 999)
	var before: int = reserve[type]
	reserve[type] = clampi(before + amount, 0, cap)
	return reserve[type] - before


## Vorrat der aktuellen Waffe (−1 = unbegrenzt).
func reserve_of(w: WeaponData) -> int:
	return -1 if w.ammo_type == &"" else reserve.get(w.ammo_type, 0)


func total_ammo(w: WeaponData) -> int:
	var r := reserve_of(w)
	return 999999 if r < 0 else magazine[w.id] + r


## Zeit vorrücken (Feuerpause, Nachladen, Wechsel).
func tick(dt: float) -> void:
	cooldown = maxf(cooldown - dt, 0.0)
	switch_left = maxf(switch_left - dt, 0.0)
	if reload_left > 0.0:
		reload_left -= dt
		if reload_left <= 0.0:
			_finish_reload()


func can_fire() -> bool:
	return cooldown <= 0.0 and switch_left <= 0.0 and reload_left <= 0.0 and magazine[weapon().id] > 0


## Verbraucht einen Schuss und startet die Feuerpause. Leeres Magazin → automatisch nachladen.
func consume() -> void:
	var w := weapon()
	magazine[w.id] -= 1
	cooldown = w.fire_interval
	if magazine[w.id] <= 0:
		start_reload()


func needs_reload() -> bool:
	var w := weapon()
	return magazine[w.id] < w.magazine_size and (reserve_of(w) != 0)


## Nachladen beginnen; false, wenn nichts zu laden ist.
func start_reload() -> bool:
	if reload_left > 0.0 or not needs_reload():
		return false
	reload_left = weapon().reload_time
	return true


func _finish_reload() -> void:
	var w := weapon()
	var need: int = w.magazine_size - magazine[w.id]
	var r := reserve_of(w)
	if r < 0:
		magazine[w.id] = w.magazine_size
		return
	var take := mini(need, r)
	magazine[w.id] += take
	reserve[w.ammo_type] = r - take


## Wechselt zu [param i], wenn vorhanden. Bricht Nachladen ab.
func switch_to(i: int) -> bool:
	if i < 0 or i >= weapons.size() or i == current or not owned[weapons[i].id]:
		return false
	current = i
	reload_left = 0.0
	switch_left = 0.35
	if magazine[weapons[i].id] <= 0:
		start_reload()
	return true


## Nächste Waffe mit Munition (Original: cycleWeapon).
func cycle(direction: int = 1) -> bool:
	var n := weapons.size()
	for k in range(1, n):
		var i := ((current + direction * k) % n + n) % n
		if owned[weapons[i].id] and total_ammo(weapons[i]) > 0:
			return switch_to(i)
	return false
