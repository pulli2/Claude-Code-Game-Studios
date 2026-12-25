shader_type spatial;
// Polierter Terrazzoboden in Platten: Fugen, Tonunterschiede, Laufspuren, Schlieren und matte Stellen. Texturen nach Weltlage.

uniform sampler2D t_diff : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_schramme : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 tint = vec3(0.80, 0.785, 0.75);
uniform float tile = 1.15;
uniform vec2 platte = vec2(1.5, 1.5);
varying vec3 world;

void vertex() {
	world = VERTEX; // Teile liegen im Netz schon in Hauskoordinaten, so bleibt das Muster auch bei gedrehtem Haus stehen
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
	vec2 cell = floor(p / platte);
	vec2 e = abs(fract(p / platte) - 0.5) * platte;
	float k = hash(cell + 3.7);
	vec2 uv = p / tile + vec2(k, fract(k * 7.3)) * 3.0; // jede Platte ein anderer Ausschnitt
	vec3 c = mix(vec3(0.62, 0.605, 0.58), texture(t_diff, uv).rgb, 0.55) * tint * mix(0.93, 1.05, k);
	vec2 w = fwidth(p);
	vec2 rand_ = platte * 0.5 - e;
	float line = max(1.0 - smoothstep(0.0022, 0.0022 + w.x * 1.2, rand_.x), 1.0 - smoothstep(0.0022, 0.0022 + w.y * 1.2, rand_.y));
	line *= clamp(0.006 / max(w.x, w.y), 0.15, 1.0);
	float big = noise(p * 0.22) * 0.6 + noise(p * 0.9 + 4.0) * 0.4;
	float walk = smoothstep(0.35, 0.75, big); // begangene Zonen: matter und eine Spur dunkler
	float scratch = texture(t_schramme, p / 2.7).g * texture(t_schramme, p.yx / 4.1 + 0.3).g;
	float smear = noise(p * vec2(1.7, 5.0)) * noise(p * vec2(6.0, 1.3) + 9.0);
	c *= 1.0 - 0.09 * walk - 0.10 * smoothstep(0.35, 0.75, smear);
	c *= mix(1.0, 0.50, line);
	ALBEDO = c;
	ROUGHNESS = clamp(0.07 + 0.09 * walk + 0.16 * smoothstep(0.25, 0.65, smear) + 0.06 * scratch + 0.35 * line, 0.05, 0.8);
	SPECULAR = 0.85;
	NORMAL_MAP = texture(t_nor, uv).rgb;
	NORMAL_MAP_DEPTH = 0.10;
	AO = 1.0 - 0.4 * line;
}
