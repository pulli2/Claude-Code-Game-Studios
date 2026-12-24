// Klare Spiegelung für Fensterglas, unabhängig vom Bildausschnitt (raum.gdshader, scheibe.gdshader).
uniform sampler2D t_himmel : filter_linear_mipmap, repeat_enable; // derselbe Himmel wie in der Szene, für klare Spiegelungen
uniform float himmel_kraft = 1.0;
uniform vec3 himmel_ton = vec3(1.0); // Tageszeit
uniform float stadt = 1.0; // 1 = gegenüber stehen Häuser
uniform float abend = 0.0;

float hash(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }

// Was die Scheibe spiegelt: Himmel, davor die Häuserzeile gegenüber mit wechselnder Höhe und Fenstern.
vec3 spiegelung(vec3 pos, vec3 r, vec3 n, vec3 t) {
	float az = atan(r.x, -r.z);
	vec3 c = textureLod(t_himmel, vec2(az / TAU + 1.0, acos(clamp(max(r.y, 0.015), -1.0, 1.0)) / PI), 0.5).rgb * himmel_kraft * himmel_ton;
	float weg = min(46.0 / max(dot(r, n), 0.04), 420.0), y = pos.y + r.y * weg, x = dot(pos, t) + dot(r, t) * weg;
	float px = weg * 0.004;
	float z = floor(x / 11.5), g = hash(vec3(z, 4.0, 9.0)), hoch = 13.0 + 9.0 * g + (g > 0.86 ? 26.0 : 0.0);
	float zeile = (1.0 - smoothstep(hoch - px, hoch + px, y)) * stadt;
	vec3 wand = mix(vec3(0.30, 0.25, 0.20), vec3(0.20, 0.13, 0.10), hash(vec3(z, 7.0, 2.0))) * mix(1.0, 0.05, abend);
	vec2 f = abs(fract(vec2(x / 2.3, y / 3.3)) - 0.5);
	float fein = 1.0 - smoothstep(0.3, 1.2, px);
	float fe = step(f.x, 0.24) * step(f.y, 0.30) * step(3.5, y);
	wand = mix(wand, mix(vec3(0.05, 0.06, 0.07) * (1.0 - abend), vec3(0.9, 0.55, 0.25), abend * step(0.6, hash(vec3(floor(x / 2.3), floor(y / 3.3), 5.0)))), mix(0.28, fe, fein));
	wand = mix(vec3(0.16, 0.15, 0.14) * mix(1.0, 0.06, abend), wand, smoothstep(-px, px, y));
	return mix(c, wand, zeile);
}
