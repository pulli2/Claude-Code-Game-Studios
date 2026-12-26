shader_type spatial;
// Gemusterte Böden des Strandflughafens nach Hauskoordinaten: 0 Glasmosaik, 1 Zementfliesen, 2 Wellenteppich, 3 Wellenpflaster der Promenade.
uniform sampler2D t_diff : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_arm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform int art = 0;
uniform vec3 f0 : source_color;
uniform vec3 f1 : source_color;
uniform vec3 f2 : source_color;
uniform vec3 f3 : source_color;
varying vec3 world;
varying vec3 dir;

void vertex() {
	world = VERTEX;
	dir = NORMAL;
	TANGENT = abs(NORMAL.y) > 0.6 ? vec3(1.0, 0.0, 0.0) : normalize(vec3(-NORMAL.z, 0.0, NORMAL.x) + 1e-5);
	BINORMAL = abs(NORMAL.y) > 0.6 ? vec3(0.0, 0.0, 1.0) : vec3(0.0, -1.0, 0.0);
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

vec3 palette(float k) {
	return k < 0.25 ? f0 : (k < 0.5 ? f1 : (k < 0.75 ? f2 : f3));
}

// weiche Fuge an den Rändern eines Rasters
float fuge(vec2 q, float g, float b) {
	vec2 r = (0.5 - abs(fract(q / g) - 0.5)) * g;
	float w = max(fwidth(q.x), fwidth(q.y));
	return (1.0 - smoothstep(b, b + w * 1.3, min(r.x, r.y))) * clamp(b * 2.0 / max(w, 1e-4), 0.0, 1.0);
}

void fragment() {
	vec2 p = abs(dir.y) > 0.6 ? world.xz : vec2(abs(dir.x) > abs(dir.z) ? world.z : world.x, world.y);
	float w = max(fwidth(p.x), fwidth(p.y));
	float n = noise(p * 0.45) * 0.6 + noise(p * 1.7 + 3.0) * 0.4;
	vec3 c;
	float rau = 0.5;
	float tief = 0.4;
	vec2 uv = p;
	if (art == 0) { // Glasmosaik 25 mm, Farben in Wolken
		vec2 z = floor(p / 0.025);
		float nah = 1.0 - smoothstep(0.006, 0.025, w);
		float k = clamp(noise(p * 1.6) * 0.75 + (hash(z) - 0.5) * 0.55 * nah + 0.12, 0.0, 0.999);
		c = mix(mix(mix(f0, f1, smoothstep(0.15, 0.40, k)), f2, smoothstep(0.45, 0.65, k)), f3, smoothstep(0.80, 0.95, k));
		c *= mix(1.0, 0.75 + 0.5 * hash(z + 9.0), nah);
		float l = fuge(p, 0.025, 0.0014);
		c = mix(c, vec3(0.62, 0.60, 0.55), l * 0.8);
		rau = mix(0.14 + 0.2 * hash(z + 3.0) * nah, 0.8, l);
		tief = 0.0;
	} else if (art == 1) { // Zementfliesen 20 cm mit Stern und Viertelkreisen
		vec2 z = floor(p / 0.2);
		vec2 q = fract(p / 0.2) - 0.5;
		float r = length(q);
		float a = atan(q.y, q.x);
		float k = fwidth(p.x) / 0.2 * 1.2 + 0.004;
		c = f0;
		float ecke = length(abs(q) - 0.5);
		c = mix(c, f1, 1.0 - smoothstep(0.36, 0.36 + k, ecke));
		c = mix(c, f0, 1.0 - smoothstep(0.28, 0.28 + k, ecke));
		c = mix(c, f3, 1.0 - smoothstep(0.17, 0.17 + k, ecke));
		float stern = 0.20 + 0.085 * cos(a * 8.0);
		c = mix(c, f2, 1.0 - smoothstep(stern, stern + k, r));
		c = mix(c, f0, 1.0 - smoothstep(0.075, 0.075 + k, r));
		c *= mix(0.86, 1.08, hash(z + 2.0)) * mix(0.90, 1.05, noise(p * 9.0));
		float l = fuge(p, 0.2, 0.0012);
		c = mix(c, vec3(0.34, 0.32, 0.29), l * 0.7);
		c *= 1.0 - 0.16 * smoothstep(0.45, 0.8, n);
		rau = 0.40 + 0.22 * n + 0.3 * l;
		tief = 0.15;
		uv = p / 2.0;
	} else if (art == 2) { // Teppich mit breiten Wellenbändern
		float y = p.y + 0.42 * sin(p.x * 0.75) + 0.16 * sin(p.x * 1.9 + 1.3);
		float b = fract(y / 3.6) * 9.0;
		float i = floor(b);
		float e = smoothstep(0.0, 0.02 + w * 3.0, min(fract(b), 1.0 - fract(b)));
		vec3 band = i < 3.0 ? f0 : (i < 4.0 ? f2 : (i < 6.0 ? f1 : (i < 7.0 ? f3 : (i < 8.0 ? f2 : f1))));
		c = mix(f2 * 0.7, band, e);
		uv = p / 0.35;
		c *= 0.55 + 0.95 * dot(texture(t_diff, uv).rgb, vec3(0.333));
		c *= mix(1.0, 0.78 + 0.44 * hash(floor(p / 0.008)), 1.0 - smoothstep(0.002, 0.010, w));
		c *= 1.0 - 0.20 * smoothstep(0.5, 0.8, n);
		rau = 0.95;
		tief = 0.8;
	} else { // Kleinpflaster in Wellen, wie an einer Strandpromenade
		uv = p / 1.2;
		vec3 t = texture(t_diff, uv).rgb;
		float hell = dot(t, vec3(0.333));
		float y = p.y + 0.55 * sin(p.x * 1.05);
		float b = fract(y / 3.2);
		vec3 band = b < 0.30 ? f1 : (b < 0.36 ? f3 : (b < 0.86 ? f0 : f0));
		float kopf = noise(floor(p / 0.10) * 3.1);
		band = mix(band, f2, step(0.965, hash(floor(p / 0.10))) * 0.6);
		c = band * (0.35 + 1.6 * hell) * (0.86 + 0.28 * kopf);
		c *= 1.0 - 0.18 * smoothstep(0.5, 0.85, n);
		rau = 0.62 + 0.2 * n;
		tief = 1.0;
	}
	ALBEDO = c;
	ROUGHNESS = clamp(rau * mix(1.0, texture(t_arm, uv).g * 1.4, tief > 0.9 ? 0.6 : 0.0), 0.08, 1.0);
	SPECULAR = art == 2 ? 0.2 : 0.5;
	NORMAL_MAP = mix(vec3(0.5, 0.5, 1.0), texture(t_nor, uv).rgb, step(0.01, tief));
	NORMAL_MAP_DEPTH = tief;
}
