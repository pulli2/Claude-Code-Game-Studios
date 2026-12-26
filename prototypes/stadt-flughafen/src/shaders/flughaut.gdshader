shader_type spatial;
// Lackiertes Blech an Flugzeugen und Fahrzeugen: Stöße, Niete, Klappen aus der Textur; dazu Schmutz nach Lage am Teil:
// Bauch und Unterseiten dunkler, senkrechte Laufspuren, Fahrtwindstreifen in Längsrichtung.

uniform sampler2D t_diff : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_arm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 lack = vec3(0.8);
uniform float metall = 0.0;
uniform float rau = 0.40;
varying vec3 ort;
varying vec3 nrm;

void vertex() {
	ort = VERTEX;
	nrm = NORMAL;
}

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

void fragment() {
	vec2 uv = UV * 0.25;
	vec3 t = texture(t_diff, uv).rgb;
	vec3 arm = texture(t_arm, uv).rgb;
	vec3 n = normalize(nrm);
	float under = smoothstep(0.05, -0.85, n.y);
	float side = 1.0 - abs(n.y);
	float cloud = noise(ort.zy * 0.8 + ort.x) * 0.6 + noise(ort.zy * 3.7) * 0.4;
	float run = smoothstep(0.52, 0.95, noise(vec2(ort.z * 7.0, ort.y * 0.55 + ort.x * 0.1))) * side; // Regenspuren
	float wind = smoothstep(0.50, 0.92, noise(vec2(ort.z * 0.45, (ort.y + ort.x) * 9.0))) * (0.25 + under);
	float grime = clamp(0.10 * cloud + 0.16 * run * cloud + under * (0.20 + 0.30 * cloud) + 0.22 * wind, 0.0, 0.62);
	vec3 c = lack * t;
	c = mix(c, vec3(0.13, 0.115, 0.095), grime * (1.0 - 0.5 * metall));
	ALBEDO = c;
	METALLIC = metall;
	ROUGHNESS = clamp(arm.g * rau + 0.35 * grime + 0.05 * cloud, 0.06, 0.95);
	AO = arm.r;
	NORMAL_MAP = texture(t_nor, uv).rgb;
	NORMAL_MAP_DEPTH = 0.9;
	CLEARCOAT = 0.55 * (1.0 - grime);
	CLEARCOAT_ROUGHNESS = 0.06 + 0.25 * grime;
}
