shader_type spatial;
// Fassade: PBR-Textur plus Alterung (Spritzwasser am Sockel, Schlieren, großflächige Farbschwankung).
uniform sampler2D t_diff : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D t_arm : filter_linear_mipmap_anisotropic;
uniform vec3 tint : source_color = vec3(1.0);
uniform float tile = 2.0;
uniform float flatten = 0.0; // 1 = nur Helligkeitsstruktur der Textur, Farbe kommt aus tint
uniform float age = 1.0; // Alterung, innen fast 0
varying vec3 wp;
varying vec3 wn;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float fbm(vec2 p) { return noise(p) * 0.5 + noise(p * 2.1 + 7.0) * 0.27 + noise(p * 4.3 + 3.0) * 0.15 + noise(p * 9.1) * 0.08; }

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec2 uv = UV / tile;
	vec3 d = texture(t_diff, uv).rgb;
	vec3 mean = textureLod(t_diff, uv, 10.0).rgb;
	vec3 rel = vec3(dot(d, vec3(0.33)) / max(dot(mean, vec3(0.33)), 0.02));
	vec3 col = mix(d * tint, rel * tint * 0.62, flatten);
	vec2 h = vec2(wp.x + wp.z * 1.3, wp.y);
	float big = fbm(h * 0.35);
	vec3 clean = col;
	col *= mix(0.86, 1.10, big);
	float streak = fbm(vec2(h.x * 3.2, h.y * 0.22)) * fbm(h * 0.8 + 11.0);
	col *= 1.0 - 0.42 * smoothstep(0.24, 0.50, streak) * step(abs(wn.y), 0.6);
	float splash = smoothstep(1.25, 0.0, wp.y + fbm(h * 2.2) * 0.9 - 0.25);
	col = mix(col, col * vec3(0.50, 0.46, 0.40), splash * 0.7);
	float ledge = smoothstep(0.5, 0.95, wn.y);
	col = mix(col, vec3(0.13, 0.125, 0.11), ledge * (0.35 + 0.4 * fbm(h * 5.0)));
	col = mix(clean, col, age);
	vec3 arm = texture(t_arm, uv).rgb;
	ALBEDO = col;
	NORMAL_MAP = texture(t_nor, uv).rgb;
	NORMAL_MAP_DEPTH = 1.0;
	ROUGHNESS = clamp(arm.g + 0.05, 0.0, 1.0);
	AO = arm.r;
	SPECULAR = 0.35;
}
