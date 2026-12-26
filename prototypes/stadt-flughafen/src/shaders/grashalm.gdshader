shader_type spatial;
render_mode cull_disabled, diffuse_burley;
// Echte Halme rund um die Spielfigur. Auf Beton und Asphalt werden sie eingeklappt, am Rand des Umkreises laufen sie aus.
#include "res://src/shaders/flugflaechen.gdshaderinc"

uniform sampler2D t_diff : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 mitte;
uniform float frisch = 0.0;
uniform float weite = 26.0;
varying vec3 tone;
varying float hoch;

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
	mat4 lokal = ort * MODEL_MATRIX;
	vec3 w = (lokal * vec4(VERTEX, 1.0)).xyz;
	vec2 fuss = w.xz - (lokal * vec4(vec3(CUSTOM0.x, 0.0, CUSTOM0.y), 0.0)).xz; // Fußpunkt des Halms
	hoch = UV.y;
	float d = flugflaeche(vec2(fuss.x, -fuss.y));
	float k = smoothstep(0.05, 1.6, d + noise(fuss * 1.7) * 0.9 - 0.45);
	k *= 1.0 - smoothstep(weite * 0.62, weite, length(fuss - mitte.xz));
	k *= 0.45 + 0.95 * noise(fuss * 0.6);
	float grund = fuss.y > 12.0 ? -0.21 : -0.05;
	float wind = sin(TIME * 1.7 + fuss.x * 0.7 + fuss.y * 0.45) * 0.5 + sin(TIME * 3.9 + fuss.x * 2.1) * 0.25;
	vec2 bow = (w.xz - fuss) * k + vec2(1.0, 0.4) * wind * 0.035 * hoch * hoch * k;
	vec3 z = vec3(fuss.x + bow.x, grund + (w.y - lokal[3].y) * k, fuss.y + bow.y);
	if (k < 0.04) {
		z = vec3(fuss.x, grund - 0.5, fuss.y);
	}
	VERTEX = (inverse(lokal) * vec4(z, 1.0)).xyz;
	NORMAL = normalize(mix(NORMAL, vec3(0.0, 1.0, 0.0), 0.72));
	float dry = smoothstep(0.55, 0.9, noise(fuss * 0.11) + 0.35 * hash(floor(fuss * 40.0)));
	tone = mix(vec3(0.085, 0.135, 0.030), vec3(0.24, 0.20, 0.085), dry * (1.0 - 0.75 * frisch)) * (0.75 + 0.5 * hash(floor(fuss * 57.0)));
}

void fragment() {
	ALBEDO = tone * mix(0.38, 1.25, hoch);
	ROUGHNESS = 0.7;
	SPECULAR = 0.25;
	BACKLIGHT = tone * 0.55 * hoch;
	AO = mix(0.45, 1.0, hoch);
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
}
