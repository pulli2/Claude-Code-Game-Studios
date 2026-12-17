class_name BurstFire
extends RefCounted
## Salven-Taktung eines Gegners (Original: updateEnemy, Teil "Schießen").
## Leichte Gegner schießen 1–2 Schuss, schwere [member EnemyData.burst_size] Schuss je Salve.

var _data: EnemyData
var _rate_factor: float
var _rng: RandomNumberGenerator
var _cooldown: float
var _burst_left: int = 0
var _burst_timer: float = 0.0
## Schüsse im Magazin.
var rounds: int
## Läuft gerade ein Nachladevorgang?
var reloading: bool = false
var _reload_timer: float = 0.0


## [param reaction] = Startverzögerung (Schwierigkeit), [param rate_factor] = Faktor auf Salvenpausen.
func _init(data: EnemyData, rng: RandomNumberGenerator, reaction: float = 0.0, rate_factor: float = 1.0) -> void:
	_data = data
	_rng = rng
	_rate_factor = rate_factor
	_cooldown = rng.randf_range(0.6, 1.6) + reaction
	rounds = data.magazine


## Rückt die Taktung um [param dt] vor. [param may_fire]: Sicht auf den Spieler und Zielerfassung.
## Gibt die Anzahl der Schüsse in diesem Takt zurück (0 oder 1).
func update(dt: float, may_fire: bool) -> int:
	if reloading:
		_reload_timer -= dt
		if _reload_timer <= 0.0:
			reloading = false
			rounds = _data.magazine
		return 0
	if not may_fire:
		_burst_left = 0
		_cooldown = maxf(_cooldown - dt, 0.0)
		return 0
	_cooldown -= dt
	if _burst_left > 0:
		_burst_timer -= dt
		if _burst_timer <= 0.0:
			_burst_timer = _data.burst_interval
			_burst_left -= 1
			rounds -= 1
			if rounds <= 0:
				_burst_left = 0
			return 1
		return 0
	if _cooldown <= 0.0:
		_cooldown = _rng.randf_range(_data.burst_pause.x, _data.burst_pause.y) * _rate_factor
		if _data.heavy:
			_burst_left = _data.burst_size
		else:
			_burst_left = 1 + (1 if _rng.randf() < 0.4 else 0)
		_burst_timer = 0.0
	return 0


## Magazin leer?
func needs_reload() -> bool:
	return rounds <= 0 and not reloading


## Beginnt das Nachladen.
func start_reload() -> void:
	if reloading:
		return
	reloading = true
	_burst_left = 0
	_reload_timer = _data.reload_time
