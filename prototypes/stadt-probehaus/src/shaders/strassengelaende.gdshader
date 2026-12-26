shader_type spatial;
render_mode diffuse_burley;
// Gelände neben der Straße. COLOR.r Abstand zur Straße (0..8 m), COLOR.g Höhe über dem Fluss (0..6 m), COLOR.b Wald.
uniform sampler2D t_gras : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_gras_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_kurz : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_schotter : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_schotter_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_kies : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float berg_ab = 1e9; // Welt x, ab hier trägt das Bergland den Boden: davor gleitet das Grün in den Ton der Bergwiesen
varying vec3 world;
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

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = NORMAL;
	TANGENT = normalize(vec3(1.0, 0.0, 0.0) - NORMAL * NORMAL.x);
	BINORMAL = cross(NORMAL, TANGENT);
}

void fragment() {
	vec2 p = world.xz;
	float dist = length(VERTEX);
	float far = smoothstep(18.0, 130.0, dist);
	float m1 = noise(p * 0.009 + 3.1) * 0.6 + noise(p * 0.033) * 0.4;
	float m2 = noise(p * 0.14 + 9.0) * 0.55 + noise(p * 0.5) * 0.45;
	float m3 = noise(p * 2.1) * 0.6 + noise(p * 6.3) * 0.4;
	vec3 g = texture(t_gras, p / 2.0).rgb;
	g = mix(g, texture(t_gras, p.yx / 9.7 + 0.31).rgb, 0.35 + 0.5 * far);
	vec3 k = texture(t_kurz, p / 2.7).rgb;
	k = mix(k, texture(t_kurz, p.yx / 12.0).rgb, 0.4 + 0.4 * far);
	g *= vec3(0.44, 0.68, 0.36);
	k *= vec3(0.27, 0.49, 0.24);
	vec3 c = mix(g, k, smoothstep(0.35, 0.65, m2));
	c *= mix(vec3(0.74, 0.92, 0.68), vec3(1.16, 1.04, 0.84), smoothstep(0.30, 0.72, m1 * 0.65 + m2 * 0.35));
	c *= 0.82 + 0.36 * m2;
	// Waldboden
	c = mix(c, vec3(0.060, 0.046, 0.026) * (0.7 + 0.8 * m3) + c * 0.18, smoothstep(0.35, 0.9, COLOR.b) * 0.85);
	// steile Böschung: magerer, etwas Erde
	float steil = 1.0 - smoothstep(0.80, 0.93, wn.y);
	c = mix(c, mix(vec3(0.16, 0.145, 0.068), vec3(0.125, 0.10, 0.07), m3) * (0.75 + 0.5 * m2), steil * smoothstep(0.45, 0.75, m2 * 0.6 + m3 * 0.4) * 0.75);
	c *= mix(vec3(1.0), vec3(1.10, 1.0, 1.10), smoothstep(berg_ab - 420.0, berg_ab - 20.0, world.x + (m1 - 0.5) * 260.0));
	// Bankett: Schotter, dann trockener Saum
	float d = COLOR.r * 8.0;
	float zack = (noise(p * 1.7) + 0.6 * noise(p * 5.3) - 0.8) * 0.9;
	vec3 s = texture(t_schotter, p / 1.6).rgb * vec3(0.72, 0.70, 0.66);
	c = mix(vec3(0.135, 0.140, 0.062) * (0.7 + 0.6 * m2) * (0.55 + 3.0 * dot(k, vec3(0.6))), c, smoothstep(1.2, 5.5, d + zack));
	float schotter = 1.0 - smoothstep(0.35, 1.05, d + zack);
	c = mix(c, s, schotter);
	// Ufer: Kies und Schlick
	float ufer = 1.0 - smoothstep(0.10, 0.34, COLOR.g + (m3 - 0.5) * 0.12);
	vec3 u = texture(t_kies, p / 1.9).rgb * mix(vec3(0.52, 0.48, 0.42), vec3(0.24, 0.22, 0.17), 1.0 - smoothstep(0.0, 0.12, COLOR.g));
	c = mix(c, u, ufer);
	ALBEDO = c;
	NORMAL_MAP = mix(texture(t_gras_n, p / 2.0).rgb, texture(t_schotter_n, p / 1.6).rgb, max(schotter, ufer));
	NORMAL_MAP_DEPTH = mix(1.0, 0.0, far);
	ROUGHNESS = mix(0.95, 0.6, ufer * (1.0 - smoothstep(0.0, 0.1, COLOR.g)));
	SPECULAR = 0.28;
}
