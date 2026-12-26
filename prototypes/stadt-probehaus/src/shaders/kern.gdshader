shader_type spatial;
// Freigelegter Wandkern hinter abgeplatztem Putz: Unterputz oder Ziegel mit Mörtelresten. UV in Metern.
uniform sampler2D t_diff : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D t_arm : filter_linear_mipmap_anisotropic;
uniform vec3 tint : source_color = vec3(1.0);
uniform vec3 rest_farbe : source_color = vec3(0.70, 0.66, 0.58); // anhaftender Mörtel
uniform float tile = 1.05;
uniform float satt = 1.0; // Farbsättigung der Textur
uniform float reste = 0.0; // Anteil anhaftender Mörtel
uniform float grob = 0.0; // Sandkorn

float hash(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

void fragment() {
	vec2 p = vec2(UV.x, 1.0 - UV.y);
	vec2 uv = vec2(p.x, -p.y) / tile;
	float nah = 1.0 - smoothstep(0.0012, 0.006, length(fwidth(p)) * 0.7);
	vec3 d = texture(t_diff, uv).rgb;
	vec2 n = texture(t_nor, uv).rg * 2.0 - 1.0;
	vec3 arm = texture(t_arm, uv).rgb;
	float g = dot(d, vec3(0.30, 0.55, 0.15));
	vec3 col = mix(vec3(g) * vec3(1.05, 1.0, 0.93), d, satt) * tint;
	mat2 dreh = mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8)); // Korn ohne Gitterrichtung
	vec2 k1 = dreh * p * 170.0, k2 = p * 330.0 + 3.0;
	float n1 = noise(p * 9.0), n2 = noise(p * 38.0), n3 = noise(k1) * 0.6 + noise(k2) * 0.4 - 0.5;
	float kiesel = smoothstep(0.80, 0.90, noise(dreh * p * 85.0 + 60.0)) * grob * nah; // einzelne grobe Körner
	col *= mix(0.80, 1.14, noise(p * 3.1 + 9.0) * 0.6 + n1 * 0.4) * (1.0 + (0.12 + 0.06 * grob) * n3 * nah) * (1.0 + 0.16 * kiesel);
	float r = smoothstep(0.0, 0.10, reste - (n1 * 0.62 + n2 * 0.30 + g * 0.35 + n3 * 0.06)); // haftet zuerst in den Vertiefungen
	col = mix(col, rest_farbe * (0.50 + 0.14 * n2 + 0.20 * n3 * nah), r * 0.88);
	n = n * mix(1.25, 0.55, r) + (vec2(noise(k1 + 20.0), noise(k1 + 40.0)) + vec2(noise(k2 + 20.0), noise(k2 + 40.0)) - 1.0) * (0.35 * r + 0.26 * grob) * nah;
	ALBEDO = col;
	NORMAL_MAP = vec3(clamp(n, vec2(-0.95), vec2(0.95)) * 0.5 + 0.5, 1.0);
	ROUGHNESS = clamp(arm.g + 0.08, 0.7, 1.0);
	AO = arm.r;
	AO_LIGHT_AFFECT = 0.4;
	SPECULAR = 0.25;
}
