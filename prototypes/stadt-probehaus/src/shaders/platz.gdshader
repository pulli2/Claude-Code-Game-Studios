shader_type spatial;
// Granitpflaster des Platzes nach Weltlage: Platten im Läuferverband, dunkle Bänder im Raster, Fugen, Schmutz und Pfützen.
uniform sampler2D t_korn : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_korn_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec2 platte = vec2(0.60, 0.30);
uniform vec2 raster = vec2(7.2, 7.2); // Abstand der dunklen Bänder, 0 = keine
uniform vec2 ursprung = vec2(0.0);
uniform vec3 hell = vec3(0.33, 0.335, 0.34);
uniform vec3 dunkel = vec3(0.105, 0.108, 0.115);
uniform float naesse = 0.0;
varying vec3 world;
varying vec3 oben;
#include "res://src/shaders/naesse.gdshaderinc"

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	oben = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;
	TANGENT = vec3(1.0, 0.0, 0.0);
	BINORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	vec2 p = world.xz - ursprung;
	if (abs(oben.y) < 0.5) p = vec2(world.x + world.z, world.y * 1.0 + 0.2);
	float fern = length(VERTEX), px = max(fwidth(p.x), fwidth(p.y));
	vec2 g = platte;
	float band = 0.0;
	if (raster.x > 0.0) {
		vec2 b = abs(fract(p / raster + 0.5) - 0.5) * raster;
		band = step(min(b.x, b.y), 0.225);
		if (band > 0.5) g = vec2(0.45);
	}
	float reihe = floor(p.y / g.y);
	vec2 q = vec2(p.x / g.x + (band > 0.5 ? 0.0 : 0.5 * mod(reihe, 2.0)), p.y / g.y);
	vec2 z = floor(q), f = (fract(q) - 0.5) * g;
	vec2 kante = g * 0.5 - abs(f);
	float rand = min(kante.x, kante.y);
	float fuge = 1.0 - smoothstep(0.0025, 0.0025 + max(px, 0.003), rand);
	fuge *= 1.0 - smoothstep(0.02, 0.14, px) * 0.75;
	float h = n_hash(z + 7.0), h2 = n_hash(z + 31.0);
	float nah = 1.0 - smoothstep(0.02, 0.12, px);
	float gross = n_rauschen(world.xz * 0.11), mittel = n_rauschen(world.xz * 0.55 + 4.0);
	vec3 korn = texture(t_korn, p / 1.3 + h * 7.0).rgb;
	float k = dot(korn, vec3(0.333));
	float grob = dot(textureLod(t_korn, vec2(0.5), 9.0).rgb, vec3(0.333));
	float splitt = n_hash(floor(p * 260.0)); // Glimmer und dunkle Körner
	float sp = 1.0 - smoothstep(0.001, 0.005, px);
	vec3 c = mix(hell * mix(vec3(0.96, 0.98, 1.03), vec3(1.05, 1.01, 0.95), h2), dunkel, band);
	c *= mix(0.80, 1.16, mix(0.5, h, 0.35 + 0.65 * nah)) * clamp(k / grob, 0.6, 1.4);
	c *= 1.0 + (splitt - 0.5) * 0.45 * sp;
	c *= mix(0.80, 1.08, gross * 0.6 + mittel * 0.4);
	float schmutz = smoothstep(0.045, 0.0, rand) * 0.22 * nah;
	c *= 1.0 - schmutz;
	c = mix(c, vec3(0.055, 0.050, 0.044), fuge * 0.62);
	vec3 nm = texture(t_korn_n, p / 1.3 + h * 7.0).rgb;
	nm.xy += (vec2(h, h2) - 0.5) * 0.045 * nah; // Platten liegen nie genau eben
	float rauh = mix(0.62, 0.40, band) + 0.10 * (h - 0.5);
	vec3 pf = n_pfuetze(world.xz, naesse * step(0.5, oben.y), fuge, 0.0);
	c *= mix(1.0, 0.56, pf.x);
	rauh = mix(rauh, 0.30, pf.x * 0.8);
	rauh = mix(rauh, 0.035, pf.y);
	nm = mix(nm, vec3(0.5, 0.5, 1.0), pf.y);
	ALBEDO = c;
	NORMAL_MAP = nm;
	NORMAL_MAP_DEPTH = mix(0.10, 0.75, 1.0 - smoothstep(4.0, 30.0, fern));
	ROUGHNESS = clamp(rauh, 0.03, 1.0);
	SPECULAR = mix(0.45, 0.55, pf.y);
	AO = 1.0 - 0.4 * fuge;
}
