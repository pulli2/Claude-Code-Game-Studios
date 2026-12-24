shader_type spatial;
// Gelände am Bahnhof: COLOR.r = Kies und Schlacke des Bahngeländes, COLOR.g = Waldboden, sonst Wiese. Texturen nach Weltlage.

uniform sampler2D t_gras : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_gras_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_kies : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_kies_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	TANGENT = vec3(1.0, 0.0, 0.0);
	BINORMAL = vec3(0.0, 0.0, 1.0);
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
	vec2 p = world.xz;
	vec2 q = mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8)) * p;
	float k = smoothstep(0.35, 0.65, noise(p * 0.21));
	vec3 gras = mix(texture(t_gras, p / 2.6).rgb, texture(t_gras, q / 3.7).rgb, k);
	vec3 gn = mix(texture(t_gras_n, p / 2.6).rgb, texture(t_gras_n, q / 3.7).rgb, k);
	vec3 kies = mix(texture(t_kies, p / 2.1).rgb, texture(t_kies, q / 2.9).rgb, k);
	vec3 kn = mix(texture(t_kies_n, p / 2.1).rgb, texture(t_kies_n, q / 2.9).rgb, k);
	float big = noise(p * 0.045) * 0.6 + noise(p * 0.19 + 9.0) * 0.4;
	gras = mix(gras, vec3(dot(gras, vec3(0.3, 0.6, 0.1))) * vec3(0.72, 1.12, 0.42), 0.75); // sattere Wiese
	gras *= mix(vec3(0.24, 0.32, 0.22), vec3(0.38, 0.44, 0.28), big);
	vec3 wald = mix(vec3(0.050, 0.062, 0.024), vec3(0.085, 0.070, 0.038), noise(p * 0.6)) * (0.6 + 1.2 * gras.g);
	gras = mix(gras, wald, COLOR.g);
	kies *= mix(vec3(0.40, 0.37, 0.33), vec3(0.66, 0.60, 0.53), big);
	float w = COLOR.r + (noise(p * 0.45) * 0.6 + noise(p * 2.2) * 0.4 - 0.5) * 1.1 * smoothstep(0.0, 0.3, COLOR.r);
	w = smoothstep(0.36, 0.58, w);
	ALBEDO = mix(gras, kies, w);
	NORMAL_MAP = mix(gn, kn, w);
	ROUGHNESS = 0.95;
	SPECULAR = 0.25;
}
