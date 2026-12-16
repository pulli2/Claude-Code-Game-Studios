class_name AIDirector
extends Node
## Koordiniert die Gegner (Original: enemyWake, ai3_kampf "Trupps"):
## - Lärm (Schüsse) und Alarmrufe an Gegner in Hörweite weitergeben,
## - Deckungspunkte suchen (Punkt auf dem Navigationsnetz, von dem aus der Spieler nicht sichtbar ist),
## - Flankieren verteilen: Sehen mehrere Gegner den Spieler, läuft einer auf eine Seitenposition.

## Lärmereignis: Position, Radius, erlaubter Höhenunterschied, Restzeit.
class NoiseEvent:
	var pos: Vector3
	var radius: float
	var height: float
	var ttl: float


## Alarmruf eines Gegners.
class Alert:
	var from: Vector3
	var target: Vector3
	var radius: float
	var ttl: float


var enemies: Array = []
var noises: Array[NoiseEvent] = []
var alerts: Array[Alert] = []
var player_has_fired: bool = false
var _flank_timer: float = 2.0
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	_rng.seed = 4711


func register(enemy: Node) -> void:
	enemies.append(enemy)


## Ein Geräusch (z. B. Spielerschuss) an [param pos] mit Hörweite [param radius].
func noise(pos: Vector3, radius: float, height: float = 1.6, from_player: bool = true) -> void:
	if radius <= 0.0:
		return
	var n := NoiseEvent.new()
	n.pos = pos
	n.radius = radius
	n.height = height
	n.ttl = 0.6
	noises.append(n)
	if from_player:
		player_has_fired = true


## Ein Gegner schlägt Alarm: Kameraden im Umkreis [param radius] werden (verzögert) geweckt.
func raise_alert(from: Vector3, target: Vector3, radius: float = 14.0) -> void:
	var a := Alert.new()
	a.from = from
	a.target = target
	a.radius = radius
	a.ttl = 0.3
	alerts.append(a)


## Hört ein Gegner an [param pos] mit eigener Hörweite [param hearing] gerade Lärm? Gibt die Quelle oder null zurück.
func heard_noise(pos: Vector3, hearing: float, hearing_height: float) -> Variant:
	for n in noises:
		var d := Vector2(n.pos.x - pos.x, n.pos.z - pos.z).length()
		if d < minf(n.radius, hearing) and absf(n.pos.y - pos.y) < maxf(n.height, hearing_height):
			return n.pos
	return null


## Alarmruf in Reichweite? Wie im Original (enemyWake): im halben Radius immer,
## sonst nur mit Sichtlinie zum Rufer. Gibt das Ziel des Rufs zurück oder null.
func heard_alert(pos: Vector3, hearing_height: float, space: PhysicsDirectSpaceState3D = null) -> Variant:
	for a in alerts:
		var d := Vector2(a.from.x - pos.x, a.from.z - pos.z).length()
		if d < a.radius and d > 0.01 and absf(a.from.y - pos.y) < maxf(3.0, hearing_height):
			if d < a.radius * 0.5 or space == null:
				return a.target
			var q := PhysicsRayQueryParameters3D.create(pos + Vector3(0, 1.6, 0), a.from + Vector3(0, 1.6, 0), 1)
			if space.intersect_ray(q).is_empty():
				return a.target
	return null


func _physics_process(dt: float) -> void:
	for i in range(noises.size() - 1, -1, -1):
		noises[i].ttl -= dt
		if noises[i].ttl <= 0.0:
			noises.remove_at(i)
	for i in range(alerts.size() - 1, -1, -1):
		alerts[i].ttl -= dt
		if alerts[i].ttl <= 0.0:
			alerts.remove_at(i)
	_flank_timer -= dt
	if _flank_timer <= 0.0:
		_flank_timer = 2.5
		_assign_flank()


## Sucht einen Deckungspunkt für [param enemy] gegen eine Bedrohung an [param threat_eye].
## Bevorzugt nahe Punkte, die nicht auf die Bedrohung zu liegen.
func find_cover(enemy: Node3D, threat_eye: Vector3) -> Variant:
	var space := enemy.get_world_3d().direct_space_state
	var map := enemy.get_world_3d().navigation_map
	var origin := enemy.global_position
	var best: Variant = null
	var best_score := INF
	var to_threat := (threat_eye - origin)
	to_threat.y = 0.0
	to_threat = to_threat.normalized()
	for ring: float in [2.5, 4.0, 6.0, 8.5]:
		for k in 12:
			var a: float = TAU * float(k) / 12.0 + ring
			var cand: Vector3 = origin + Vector3(cos(a), 0, sin(a)) * ring
			var on_nav := NavigationServer3D.map_get_closest_point(map, cand)
			if on_nav.distance_to(cand) > 0.6:
				continue
			# Hinter etwas? Sichtlinie in Hockhöhe (1,0 m) muss blockiert sein
			var q := PhysicsRayQueryParameters3D.create(on_nav + Vector3(0, 1.0, 0), threat_eye, 1)
			if space.intersect_ray(q).is_empty():
				continue
			var dir := (on_nav - origin)
			dir.y = 0.0
			var toward := dir.normalized().dot(to_threat)
			var score: float = ring + maxf(toward, 0.0) * 6.0
			if score < best_score:
				best_score = score
				best = on_nav
		if best != null:
			return best
	return best


func _assign_flank() -> void:
	var fighters: Array = []
	for e in enemies:
		if is_instance_valid(e) and e.is_alive() and e.can_flank() and e.brain.state == EnemyBrain.State.COMBAT and e.brain.time_since_seen < 1.0:
			fighters.append(e)
	if fighters.size() < 2:
		return
	var pick: Node3D = fighters[_rng.randi_range(0, fighters.size() - 1)]
	var player_pos: Vector3 = pick.brain.last_known_position
	var to_enemy := pick.global_position - player_pos
	to_enemy.y = 0.0
	var dist := to_enemy.length()
	if dist < 4.0:
		return
	var side := Vector3(-to_enemy.z, 0, to_enemy.x).normalized()
	if _rng.randf() < 0.5:
		side = -side
	var map := pick.get_world_3d().navigation_map
	for s: Vector3 in [side, -side]:
		var target: Vector3 = player_pos + to_enemy.normalized() * minf(dist, 10.0) * 0.6 + s * 9.0
		var on_nav := NavigationServer3D.map_get_closest_point(map, target)
		if on_nav.distance_to(target) < 2.5:
			pick.brain.order_flank(on_nav)
			return
