class_name CombatMath
extends RefCounted
## Reine Rechenregeln für Treffer und Schaden, übernommen aus Einsatz Falke 3D.
## Keine Abhängigkeit zu Szenen oder Zufall von außen: Zufallswerte werden übergeben,
## damit alles deterministisch testbar ist.

## Höchste Trefferwahrscheinlichkeit eines Gegners (Original: clamp(…, 0.06, 0.85)).
const ENEMY_HIT_MAX := 0.85
## Niedrigste Trefferwahrscheinlichkeit eines Gegners.
const ENEMY_HIT_MIN := 0.06
## Entfernung, bei der die Treffsicherheit eines Gegners auf 0 fällt (vor Begrenzung).
const ENEMY_ACCURACY_RANGE := 50.0
## Abzug, wenn der Spieler läuft.
const ENEMY_MOVING_PENALTY := 0.12
## Abzug, wenn der Spieler in der Luft ist.
const ENEMY_AIRBORNE_PENALTY := 0.1


## Schadensfaktor nach Entfernung [param distance] für den Abfalltyp [param falloff].
## "rifle": 1,1 − d·0,008 (0,55…1); "shotgun": 1,45 − d·0,06 (0,25…1,3); sonst 1.
static func damage_falloff(falloff: StringName, distance: float) -> float:
	match falloff:
		&"shotgun":
			return clampf(1.45 - distance * 0.06, 0.25, 1.3)
		&"rifle":
			return clampf(1.1 - distance * 0.008, 0.55, 1.0)
		_:
			return 1.0


## Schaden eines Spielertreffers.
static func player_hit_damage(base: float, falloff: StringName, distance: float, headshot: bool, head_multiplier: float) -> float:
	var dmg := base * damage_falloff(falloff, distance)
	if headshot:
		dmg *= head_multiplier
	return dmg


## Faktor auf die Streuung des Spielers: Laufen ×1,6, in der Luft ×2, Ducken ×0,7, Zielen ×0,5.
static func spread_factor(moving: bool, on_ground: bool, crouching: bool, aiming: bool) -> float:
	var k := 1.0
	if moving:
		k *= 1.6
	if not on_ground:
		k *= 2.0
	if crouching:
		k *= 0.7
	if aiming:
		k *= 0.5
	return k


## Trefferwahrscheinlichkeit eines Gegnerschusses (Original: enemyShot).
static func enemy_hit_chance(accuracy: float, difficulty_accuracy: float, distance: float, player_moving: bool, player_airborne: bool, player_crouching: bool = false) -> float:
	var p := accuracy * difficulty_accuracy * (1.0 - distance / ENEMY_ACCURACY_RANGE)
	if player_moving:
		p -= ENEMY_MOVING_PENALTY
	if player_airborne:
		p -= ENEMY_AIRBORNE_PENALTY
	if player_crouching:
		p -= 0.05
	return clampf(p, ENEMY_HIT_MIN, ENEMY_HIT_MAX)


## Schaden eines Gegnertreffers; [param roll] ist ein Zufallswert 0..1.
static func enemy_damage(damage_range: Vector2, difficulty_damage: float, roll: float) -> int:
	return maxi(1, int(lerpf(damage_range.x, damage_range.y, roll) * difficulty_damage))


## Explosionsschaden einer Rakete (Original: explode): Volltreffer = direct,
## sonst min + (direct − min)·k mit k = 1 − d/R; außerhalb des Radius 0.
static func blast_damage(distance: float, radius: float, direct_damage: float, min_damage: float, direct_hit: bool) -> float:
	if direct_hit:
		return direct_damage
	if distance > radius:
		return 0.0
	var k := clampf(1.0 - distance / radius, 0.0, 1.0)
	return min_damage + (direct_damage - min_damage) * k


## Rüstung fängt 60 % des Schadens ab, solange sie reicht. Gibt [Restschaden, neue Rüstung] zurück.
static func absorb_armor(damage: float, armor: float) -> Vector2:
	if armor <= 0.0:
		return Vector2(damage, 0.0)
	var absorbed := minf(armor, damage * 0.6)
	return Vector2(damage - absorbed, armor - absorbed)
