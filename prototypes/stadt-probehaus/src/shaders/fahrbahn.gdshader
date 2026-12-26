shader_type spatial;
// Asphalt nach Weltlage. COLOR.r Rollspur, COLOR.g Alter (0 neu, 1 alt), COLOR.b Schmutz am Rand.
uniform sampler2D t_neu : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_neu_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_alt : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_alt_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_riss : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_riss_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float naesse = 0.0; // 0 trocken, 1 nach starkem Regen
uniform vec3 trocken = vec3(0.0, 0.0, 1.0e6); // Mitte (x, z) und Halbmesser in m, ab dem die Straßen abgetrocknet sind
varying vec3 world;
#include "res://src/shaders/naesse.gdshaderinc"

float hash(vec2 p) {
	p = fract(p * vec2(0.1031, 0.1030));
	p += dot(p, p.yx + 33.33);
	return fract((p.x + p.y) * p.x);
}
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	TANGENT = vec3(1.0, 0.0, 0.0);
	BINORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	vec2 p = world.xz;
	float far = smoothstep(14.0, 90.0, length(VERTEX));
	float age = COLOR.g;
	float n1 = noise(p * 0.07), n2 = noise(p * 0.45 + 5.0), n3 = noise(p * 2.7 + 9.0);
	// neuer Splittmastixasphalt und alter, ausgemagerter Belag
	vec3 a = texture(t_neu, p / 2.6).rgb;
	a = mix(a, texture(t_neu, p / 11.0 + 0.37).rgb, 0.35 + 0.4 * far);
	float la = dot(a, vec3(0.33));
	vec3 neu = mix(vec3(la), a, 0.10) * vec3(1.36, 1.44, 1.56);
	vec3 b = texture(t_alt, p / 3.1).rgb;
	b = mix(b, texture(t_alt, p.yx / 13.0 + 0.21).rgb, 0.40 + 0.35 * far);
	float lb = dot(b, vec3(0.33));
	vec3 alt = vec3(0.150, 0.149, 0.146) * (0.38 + lb * 2.0);
	float w = smoothstep(0.05, 0.95, age);
	vec3 c = mix(neu, alt, w);
	vec3 nm = mix(texture(t_neu_n, p / 2.6).rgb, texture(t_alt_n, p / 3.1).rgb, w);
	float rough = mix(0.86, 0.90, w);
	// Risse nur im alten Belag, stellenweise
	float rk = smoothstep(0.52, 0.68, noise(p * 0.11 + 31.0)) * smoothstep(0.3, 0.8, age);
	vec3 r = texture(t_riss, p / 3.4).rgb;
	float spalt = 1.0 - smoothstep(0.025, 0.075, dot(r, vec3(0.33)));
	c *= 1.0 - 0.80 * spalt * rk;
	nm = mix(nm, texture(t_riss_n, p / 3.4).rgb, rk * 0.7);
	// Ausbesserungen: rechteckig gefräst, dunkler, mit vergossener Naht
	vec2 z = vec2(27.0, 11.0);
	vec2 cell = floor(p / z);
	float h = hash(cell + 3.0);
	if (h > 0.80 && age > 0.3) {
		vec2 g = vec2(2.0 + 5.0 * hash(cell + 11.0), 0.8 + 0.9 * hash(cell + 17.0));
		vec2 q = abs(p - (cell + 0.5) * z - (vec2(hash(cell + 5.0), hash(cell + 7.0)) - 0.5) * (z - g * 2.2)) - g;
		float d = max(q.x, q.y) + (n3 - 0.5) * 0.02;
		float aa = fwidth(d) + 0.004;
		float s = smoothstep(0.3, 0.6, age);
		c = mix(c, neu * 1.05, (1.0 - smoothstep(-aa, aa, d)) * s * 0.75);
		float naht = 1.0 - smoothstep(0.018, 0.026 + aa, abs(d));
		c = mix(c, vec3(0.022), naht * s * 0.85);
		rough = mix(rough, 0.45, naht * s);
	}
	c *= mix(0.86, 1.12, n1 * 0.6 + n2 * 0.4);
	// Rollspuren: polierter, dunkler; in der Spurmitte Tropföl
	float spur = COLOR.r * (0.72 + 0.28 * n2);
	c *= 1.0 - mix(0.16, 0.24, w) * spur;
	rough -= 0.17 * spur;
	float oel = smoothstep(0.66, 0.90, noise(p * 0.9 + 40.0) * 0.6 + noise(p * 3.1) * 0.5) * (1.0 - COLOR.b);
	c *= 1.0 - 0.20 * oel * (0.4 + 0.6 * w);
	rough -= 0.16 * oel;
	// Rand: Staub, Splitt, Erde
	float rand = smoothstep(0.25, 1.0, COLOR.b * (0.55 + 0.9 * n3));
	c = mix(c, vec3(0.155, 0.135, 0.105) * (0.7 + 0.6 * n3), rand * 0.62);
	rough = mix(rough, 0.97, rand);
	// Nässe: dunkler feuchter Belag, in Senken und Spurrinnen stehendes Wasser
	float nass = naesse * (1.0 - smoothstep(trocken.z, trocken.z + 250.0, distance(p, trocken.xy)));
	vec3 pf = n_pfuetze(p, nass, COLOR.r * 0.9 + 0.5 * COLOR.b, 0.0);
	c *= mix(1.0, 0.50, pf.x);
	rough = mix(rough + 0.08 * far, 0.34, pf.x * 0.85);
	rough = mix(max(rough, mix(0.35, 0.22, pf.x)), 0.03, pf.y);
	nm = mix(nm, vec3(0.5, 0.5, 1.0), pf.y * 0.97);
	ALBEDO = c;
	NORMAL_MAP = nm;
	NORMAL_MAP_DEPTH = mix(0.95, 0.15, far);
	ROUGHNESS = clamp(rough, 0.03, 1.0);
	SPECULAR = mix(0.42, 0.55, pf.y);
}
