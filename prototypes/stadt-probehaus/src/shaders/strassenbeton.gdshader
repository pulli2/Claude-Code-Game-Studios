shader_type spatial;
render_mode diffuse_burley;
// Beton und Naturstein im Freien: Textur in Metern, Regenfahnen an senkrechten Flächen, Schmutz und Moos auf waagerechten, Wasserlinie.
uniform sampler2D t_diff : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_arm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 tint = vec3(1.0);
uniform float tile = 2.4;
uniform float fahnen = 1.0;
uniform float moos = 0.5;
uniform float wasser = -1000.0;
uniform float grau = 0.0;
varying vec3 wp;
varying vec3 wn;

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
float fbm(vec2 p) { return noise(p) * 0.5 + noise(p * 2.1 + 7.0) * 0.27 + noise(p * 4.3 + 3.0) * 0.15 + noise(p * 9.1) * 0.08; }

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec2 uv = UV / tile;
	vec3 c = texture(t_diff, uv).rgb;
	vec3 big = texture(t_diff, uv * 0.23 + 0.4).rgb;
	c = mix(c, c * big / max(textureLod(t_diff, uv, 9.0).rgb, vec3(0.02)), 0.5);
	c = mix(c, vec3(dot(c, vec3(0.33))), grau) * tint;
	vec3 arm = texture(t_arm, uv).rgb;
	float rough = arm.g;
	vec2 h = vec2(dot(wp.xz, normalize(vec2(-wn.z, wn.x) + 0.0001)), wp.y);
	float steil = 1.0 - smoothstep(0.35, 0.75, abs(wn.y));
	c *= mix(0.80, 1.14, fbm(h * 0.42 + wp.xz * 0.05));
	float st = noise(vec2(h.x * 5.0, h.y * 0.16)) * 0.6 + noise(vec2(h.x * 13.0, h.y * 0.35)) * 0.4;
	float f = smoothstep(0.55, 0.86, st) * smoothstep(0.25, 0.7, noise(h * vec2(0.6, 0.25) + 11.0));
	c *= 1.0 - 0.52 * f * steil * fahnen;
	float kalk = smoothstep(0.74, 0.92, noise(vec2(h.x * 3.1 + 50.0, h.y * 0.22))) * steil * fahnen;
	c = mix(c, vec3(0.42, 0.41, 0.38), kalk * 0.28);
	float auf = smoothstep(0.55, 0.95, wn.y);
	float m = smoothstep(0.42, 0.75, fbm(wp.xz * 1.7)) * moos * (auf + 0.35 * smoothstep(0.6, 0.85, fbm(h * 1.1 + 4.0)) * steil);
	c = mix(c, vec3(0.055, 0.068, 0.028), m * 0.6);
	c *= 1.0 - 0.22 * auf * fbm(wp.xz * 3.0);
	float nass = 1.0 - smoothstep(wasser + 0.1, wasser + 1.0 + 0.5 * noise(h * 2.0), wp.y);
	c = mix(c, c * vec3(0.36, 0.40, 0.30), nass);
	ALBEDO = c;
	NORMAL_MAP = texture(t_nor, uv).rgb;
	NORMAL_MAP_DEPTH = 0.9;
	ROUGHNESS = clamp(mix(rough, 0.45, nass * 0.8), 0.3, 1.0);
	AO = arm.r;
	SPECULAR = 0.38;
}
