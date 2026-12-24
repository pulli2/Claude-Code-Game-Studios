shader_type spatial;
// Fassade: PBR-Textur plus Alterung (Spritzwasser am Sockel, Staub auf Simsen, großflächige Farbschwankung).
// Wasserspuren sitzen als eigene Flächen unter den Fensterbänken (laufspur.gdshader).
uniform sampler2D t_diff : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D t_arm : filter_linear_mipmap_anisotropic;
uniform vec3 tint : source_color = vec3(1.0);
uniform float tile = 2.0;
uniform float flatten = 0.0; // 1 = nur Helligkeitsstruktur der Textur, Farbe kommt aus tint
uniform sampler2D t_korn : hint_normal, filter_linear_mipmap_anisotropic; // feine zweite Schicht für die Nähe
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
	float nah = 1.0 - smoothstep(0.0012, 0.006, length(fwidth(UV)) * 0.7);
	vec2 h = vec2(wp.x + wp.z * 1.3, wp.y);
	float big = fbm(h * 0.35);
	vec3 d = texture(t_diff, uv).rgb, arm = texture(t_arm, uv).rgb;
	vec2 n = texture(t_nor, uv).rg * 2.0 - 1.0;
	if (flatten > 0.35) { // richtungslose Flächen: zweite, gedrehte Abfrage gegen sichtbare Wiederholung
		vec2 u2 = uv.yx * 0.79 + 0.37;
		float m = smoothstep(0.40, 0.60, fbm(h * 0.55 + 9.0));
		d = mix(d, texture(t_diff, u2).rgb, m);
		arm = mix(arm, texture(t_arm, u2).rgb, m);
		vec2 n2 = texture(t_nor, u2).rg * 2.0 - 1.0;
		n = mix(n, vec2(-n2.y, n2.x), m);
	}
	if (nah > 0.0) n += (texture(t_korn, mat2(vec2(0.93, 0.37), vec2(-0.37, 0.93)) * UV / 0.61).rg * 2.0 - 1.0) * 0.45 * nah;
	vec3 mean = textureLod(t_diff, uv, 10.0).rgb;
	vec3 rel = vec3(dot(d, vec3(0.33)) / max(dot(mean, vec3(0.33)), 0.02));
	vec3 col = mix(d * tint, rel * tint * 0.62, flatten);
	vec3 clean = col;
	col *= mix(0.90, 1.08, big);
	float streak = fbm(vec2(h.x * 3.2, h.y * 0.22)) * fbm(h * 0.8 + 11.0);
	col *= 1.0 - 0.12 * smoothstep(0.24, 0.50, streak) * step(abs(wn.y), 0.6);
	float splash = smoothstep(1.25, 0.0, wp.y + fbm(h * 2.2) * 0.9 - 0.25);
	col = mix(col, col * vec3(0.50, 0.46, 0.40), splash * 0.7);
	float ledge = smoothstep(0.5, 0.95, wn.y);
	col = mix(col, vec3(0.13, 0.125, 0.11), ledge * (0.35 + 0.4 * fbm(h * 5.0)));
	col = mix(clean, col, age);
	ALBEDO = col;
	NORMAL_MAP = vec3(clamp(n, vec2(-0.95), vec2(0.95)) * 0.5 + 0.5, 1.0);
	NORMAL_MAP_DEPTH = 1.0;
	ROUGHNESS = clamp(arm.g + 0.05, 0.0, 1.0);
	AO = arm.r;
	SPECULAR = 0.35;
}
