shader_type spatial;
// Schotterbett: UV.x = Querlage y im Gleisplan, UV.y = Weg am Gleis. Rostspuren an den Schienen, Öl in der Gleismitte, Kraut am Rand.

uniform sampler2D t_diff : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_arm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float tile = 1.7;
uniform float gleise[8];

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
	vec2 p = UV;
	float d = 99.0;
	for (int i = 0; i < 8; i++) {
		d = min(d, abs(p.x - gleise[i]));
	}
	vec2 uv = p / tile;
	vec2 uw = mat2(vec2(0.80, 0.60), vec2(-0.60, 0.80)) * p / (tile * 1.31) + 0.37;
	float k = smoothstep(0.42, 0.58, noise(p * 0.55));
	vec3 c = mix(texture(t_diff, uv).rgb, texture(t_diff, uw).rgb, k);
	vec3 arm = mix(texture(t_arm, uv).rgb, texture(t_arm, uw).rgb, k);
	float g = dot(c, vec3(0.33));
	c = mix(vec3(g), c, 0.55) * vec3(0.86, 0.80, 0.74);
	float big = noise(p * vec2(0.5, 0.08)) * 0.6 + noise(p * 0.9) * 0.4;
	c *= mix(0.72, 1.16, big);
	float rost = exp(-(d - 0.75) * (d - 0.75) / 0.1156); // Abrieb neben den Schienen
	c = mix(c, c * vec3(1.02, 0.66, 0.44), rost * mix(0.45, 0.85, noise(p * 2.0)));
	float oel = (1.0 - smoothstep(0.12, 0.42, d)) * mix(0.35, 0.8, noise(vec2(p.x * 2.0, p.y * 0.14)));
	c *= 1.0 - 0.62 * oel;
	float kraut = smoothstep(2.0, 2.9, d) * smoothstep(0.52, 0.72, noise(p * 0.7) * 0.6 + noise(p * 3.1) * 0.4);
	c = mix(c, vec3(0.07, 0.095, 0.03) * (0.6 + g), kraut * 0.75);
	ALBEDO = c;
	ROUGHNESS = clamp(arm.g * mix(1.0, 0.7, oel), 0.3, 1.0);
	AO = arm.r;
	NORMAL_MAP = mix(texture(t_nor, uv).rgb, texture(t_nor, uw).rgb, k);
	NORMAL_MAP_DEPTH = 1.35;
}
