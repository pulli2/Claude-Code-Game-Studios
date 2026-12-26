shader_type spatial;
// Fahrbahnmarkierung: abgefahren, mit Asphaltkorn in den Lücken; liegt in der Tiefe leicht vor der Fahrbahn.
uniform sampler2D t_korn : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 farbe = vec3(0.62, 0.62, 0.60);
varying vec3 world;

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
	POSITION = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	POSITION.z *= 1.0 + min(POSITION.w * 4.0e-6, 0.012);
}

void fragment() {
	vec2 p = world.xz;
	float far = smoothstep(10.0, 45.0, length(VERTEX));
	float korn = dot(texture(t_korn, p / 1.7).rgb, vec3(0.33));
	float zone = noise(p * 0.23 + 3.0) * 0.6 + noise(p * 1.4) * 0.4;
	float ab = korn * 1.5 + noise(p * 23.0) * 0.42 + noise(p * 7.0) * 0.25;
	float weg = smoothstep(0.10, 0.02, ab - 0.40 * zone - 0.04);
	ALPHA = 1.0 - weg * (1.0 - far);
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	vec3 c = farbe * mix(0.72, 1.0, noise(p * 3.0) * 0.5 + 0.5 * (1.0 - zone));
	ALBEDO = c * (0.86 + 0.5 * korn);
	ROUGHNESS = 0.62;
	SPECULAR = 0.4;
}
