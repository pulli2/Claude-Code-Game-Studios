class_name EnemyBrain
extends RefCounted
## Gehirn eines Gegners als Zustandsmaschine. Übersetzt die Regeln aus Einsatz Falke 3D
## (q_game enemyIdle, ai2/ai3: Verdacht, Deckung, Flankieren, Suchen) in klare Zustände.
## Rein logisch: bekommt [EnemySenses], entscheidet Zustand und Ziel; bewegt nichts selbst.

enum State {
	IDLE,        ## ahnungslos: schaut, redet, raucht oder läuft Streife
	SUSPICIOUS,  ## hat etwas bemerkt, dreht sich hin und prüft
	COMBAT,      ## kämpft: Abstand halten, seitlich ausweichen, schießen
	TAKE_COVER,  ## sucht Deckung (getroffen oder Nachladen)
	FLANK,       ## läuft auf eine Seitenposition zum Spieler
	SEARCH,      ## Spieler verloren: sucht um die letzte bekannte Position
	DEAD,
}

## Ruhe-Verhalten aus dem Level ("look", "talk", "smoke", "patrol").
var idle_kind: StringName = &"look"
## Gegner bleibt an seinem Platz (Balkonschützen).
var stationary: bool = false
## Halber Öffnungswinkel des Blickkegels (Original 1,05 rad).
var view_cone: float = 1.05
## Hörweite für Schüsse in Metern (Original 22 m) und erlaubter Höhenunterschied.
var hearing_range: float = 22.0
var hearing_height: float = 1.6
## Sekunden nach Levelstart, in denen Gegner noch nicht reagieren (außer der Spieler schießt).
var calm_time: float = 4.0
## Zusätzliche Reaktionszeit (Schwierigkeitsgrad) in Sekunden.
var reaction: float = 0.0

var state: State = State.IDLE
## Verdacht 0..1; bei 1 wird der Gegner alarmiert.
var suspicion: float = 0.0
## Letzte bekannte Spielerposition.
var last_known_position: Vector3 = Vector3.ZERO
var has_last_known: bool = false
## Ziel, das der Körper ansteuern soll (Prüfen, Suchen, Flanke, Deckung).
var move_target: Vector3 = Vector3.ZERO
var has_move_target: bool = false
## Zeit seit der Spieler zuletzt gesehen wurde.
var time_since_seen: float = 999.0
## In diesem Takt neu alarmiert: Kameraden in der Nähe sollen geweckt werden.
var just_alerted: bool = false
## Deckung wird gewünscht; der Körper sucht einen Punkt und meldet ihn mit [method set_cover_point].
var wants_cover: bool = false

## Sekunden ohne Sicht, bis aus Kampf Suche wird.
const LOSE_TARGET_TIME := 6.0
## Dauer der Suche, danach zurück auf Wache.
const SEARCH_TIME := 14.0
## Verweildauer in Deckung (min, max).
const COVER_TIME := Vector2(1.4, 3.0)
## Längste Dauer eines Flankenmanövers.
const FLANK_TIME := 6.0
## Entfernung, unter der ein Gegner den Spieler auch ohne Blickkegel bemerkt.
const NEAR_SENSE := 7.0
const NEAR_SENSE_BUSY := 5.0
## Körperkontakt.
const CONTACT := 2.5

var _rng: RandomNumberGenerator
var _state_time: float = 0.0
var _cover_timer: float = 0.0
var _wake_delay: float = -1.0
var _wake_position: Vector3 = Vector3.ZERO
var _search_point_timer: float = 0.0
var _hurt_cover_cooldown: float = 0.0


func _init(rng: RandomNumberGenerator) -> void:
	_rng = rng


## Ist der Gegner alarmiert (kämpft, sucht Deckung, flankiert oder sucht)?
func is_alert() -> bool:
	return state in [State.COMBAT, State.TAKE_COVER, State.FLANK, State.SEARCH]


## Abgelenkt (redet oder raucht): sieht schlechter.
func is_busy() -> bool:
	return idle_kind == &"talk" or idle_kind == &"smoke"


## Hauptschritt. [param reloading]: Waffe wird gerade nachgeladen.
func update(dt: float, s: EnemySenses, reloading: bool = false) -> void:
	just_alerted = false
	if state == State.DEAD:
		return
	_state_time += dt
	_hurt_cover_cooldown = maxf(_hurt_cover_cooldown - dt, 0.0)
	if s.sees_player:
		time_since_seen = 0.0
		last_known_position = s.player_position
		has_last_known = true
	else:
		time_since_seen += dt

	match state:
		State.IDLE, State.SUSPICIOUS:
			_update_unaware(dt, s)
		State.COMBAT:
			_update_combat(dt, s, reloading)
		State.TAKE_COVER:
			_update_cover(dt, s, reloading)
		State.FLANK:
			_update_flank(dt, s)
		State.SEARCH:
			_update_search(dt, s)


## Der Körper meldet einen gefundenen Deckungspunkt (oder keinen).
func set_cover_point(found: bool, point: Vector3 = Vector3.ZERO) -> void:
	wants_cover = false
	if found and state == State.COMBAT and not stationary:
		move_target = point
		has_move_target = true
		_cover_timer = _rng.randf_range(COVER_TIME.x, COVER_TIME.y)
		_enter(State.TAKE_COVER)


## Befehl vom Trupp: flankiere über [param point].
func order_flank(point: Vector3) -> bool:
	if state != State.COMBAT or stationary:
		return false
	move_target = point
	has_move_target = true
	_enter(State.FLANK)
	return true


## Alarm sofort auslösen (z. B. durch Treffer oder Kontakt).
func alert(target: Vector3) -> void:
	if state == State.DEAD:
		return
	last_known_position = target
	has_last_known = true
	# Neue Information: erst zur gemeldeten Stelle gehen, nicht sofort "suchen"
	time_since_seen = minf(time_since_seen, 0.0)
	if not is_alert():
		just_alerted = true
	suspicion = 1.0
	_enter(State.COMBAT)


func die() -> void:
	_enter(State.DEAD)


# --- Zustände ------------------------------------------------------------------

func _update_unaware(dt: float, s: EnemySenses) -> void:
	if s.was_hit:
		alert(s.damage_from)
		return
	var may_react := s.level_time > calm_time or s.player_has_fired
	# Kameraden-Alarm mit kurzer, zufälliger Verzögerung (Original: wakeT 0,5–1,3 s)
	if s.ally_alerted and _wake_delay < 0.0:
		_wake_delay = _rng.randf_range(0.5, 1.3) + maxf(reaction, 0.0)
		_wake_position = s.ally_alert_position
	if _wake_delay >= 0.0:
		_wake_delay -= dt
		if _wake_delay < 0.0:
			alert(_wake_position)
			return
	if not may_react:
		return
	var busy := is_busy()
	var near := NEAR_SENSE_BUSY if busy else NEAR_SENSE
	var sight := 30.0 if busy else 40.0
	if s.player_distance < CONTACT and absf(s.player_height_delta) < 2.0:
		alert(s.player_position)
		return
	if s.sees_player and s.player_distance < near:
		alert(s.player_position)
		return
	if s.heard_noise:
		alert(s.noise_position)
		return
	if s.sees_player and s.player_angle < view_cone and s.player_distance < sight:
		suspicion += dt * suspicion_rate(s.player_distance, busy)
		move_target = s.player_position
		has_move_target = true
		if state == State.IDLE:
			_enter(State.SUSPICIOUS)
		if suspicion >= 1.0:
			alert(s.player_position)
		return
	if s.sees_body and state == State.IDLE:
		move_target = s.body_position
		has_move_target = true
		suspicion = maxf(suspicion, 0.5)
		_enter(State.SUSPICIOUS)
		return
	# Nichts zu sehen: Verdacht klingt ab
	suspicion = maxf(suspicion - dt * 0.15, 0.0)
	if state == State.SUSPICIOUS and suspicion <= 0.0 and _state_time > 3.0:
		has_move_target = false
		_enter(State.IDLE)


## Wie schnell der Verdacht steigt (pro Sekunde): nah = fast sofort, fern = 2–3 s.
static func suspicion_rate(distance: float, busy: bool) -> float:
	var r := clampf((45.0 - distance) / 8.0, 0.4, 5.0)
	return r * (0.6 if busy else 1.0)


func _update_combat(dt: float, s: EnemySenses, reloading: bool) -> void:
	if stationary:
		return
	if s.was_hit and _hurt_cover_cooldown <= 0.0:
		wants_cover = true
		_hurt_cover_cooldown = 5.0
	if reloading and _hurt_cover_cooldown <= 0.0:
		wants_cover = true
		_hurt_cover_cooldown = 5.0
	if s.sees_player:
		has_move_target = false
		return
	# Spieler verloren: zur letzten bekannten Position, später Suche
	move_target = last_known_position
	has_move_target = has_last_known
	if time_since_seen > LOSE_TARGET_TIME:
		_search_point_timer = 0.0
		_enter(State.SEARCH)


func _update_cover(dt: float, s: EnemySenses, reloading: bool) -> void:
	_cover_timer -= dt
	if not reloading and _cover_timer <= 0.0:
		has_move_target = false
		_enter(State.COMBAT)


func _update_flank(dt: float, s: EnemySenses) -> void:
	if _state_time > FLANK_TIME or (s.sees_player and _state_time > 1.5 and s.player_distance < 14.0):
		has_move_target = false
		_enter(State.COMBAT)


func _update_search(dt: float, s: EnemySenses) -> void:
	if s.sees_player or s.was_hit:
		alert(s.player_position if s.sees_player else s.damage_from)
		return
	if s.heard_noise:
		last_known_position = s.noise_position
		_search_point_timer = 0.0
	_search_point_timer -= dt
	if _search_point_timer <= 0.0:
		_search_point_timer = _rng.randf_range(3.0, 5.0)
		var a := _rng.randf() * TAU
		var r := _rng.randf_range(2.0, 7.0)
		move_target = last_known_position + Vector3(cos(a) * r, 0.0, sin(a) * r)
		has_move_target = true
	if _state_time > SEARCH_TIME:
		has_move_target = false
		suspicion = 0.5
		idle_kind = &"look"
		_enter(State.SUSPICIOUS)


func _enter(next: State) -> void:
	if state == next:
		return
	state = next
	_state_time = 0.0
