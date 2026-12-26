shader_type spatial;
// Außenbeläge nach Weltlage: zwei versetzte Lagen gegen das Kachelmuster, Schmutzzonen, Ölflecken und Moos in den Fugen.

uniform sampler2D t_diff : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_arm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 tint = vec3(1.0);
uniform float tile = 3.0;
uniform float oel = 0.0;
uniform float moos = 0.0;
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
	vec2 uv = p / tile;
	vec3 c = texture(t_diff, uv).rgb;
	vec3 arm = texture(t_arm, uv).rgb;
	float big = noise(p * 0.11) * 0.5 + noise(p * 0.43 + 7.0) * 0.3 + noise(p * 1.7) * 0.2;
	c *= tint * mix(0.80, 1.14, big);
	float fleck = smoothstep(0.62, 0.86, noise(p * 0.55 + 3.0) * 0.6 + noise(p * 2.3) * 0.4);
	c *= 1.0 - 0.22 * fleck;
	float o = oel * smoothstep(0.60, 0.80, noise(p * 0.8 + 21.0) * 0.65 + noise(p * 3.1 + 4.0) * 0.35);
	c = mix(c, c * 0.32, o);
	float m = moos * smoothstep(0.5, 0.75, noise(p * 0.35 + 40.0)) * (1.0 - smoothstep(0.55, 0.95, arm.r));
	c = mix(c, vec3(0.09, 0.13, 0.04), m * 0.7);
	ALBEDO = c;
	ROUGHNESS = clamp(arm.g * mix(1.0, 0.55, o), 0.15, 1.0);
	NORMAL_MAP = texture(t_nor, uv).rgb;
	AO = arm.r;
}
