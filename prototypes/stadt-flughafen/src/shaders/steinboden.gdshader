shader_type spatial;
// Polierter Terrazzoboden in Platten: Fugen, Tonunterschiede, Laufspuren, Schlieren und matte Stellen. Texturen nach Weltlage.

uniform sampler2D t_diff : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_schramme : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 tint = vec3(0.80, 0.785, 0.75);
uniform float tile = 1.15;
uniform vec2 platte = vec2(1.5, 1.5);
uniform float splitt = 0.0; // 1: grobe bunte Marmorstücke im Grund
uniform float faecher = 0.0; // 1: Muschelmuster aus zwei Tönen mit Messingfugen
uniform float matt = 0.0; // Zuschlag zur Rauheit im Freien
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

// Muschelschuppen: x Tonwert 0..1 der Schuppe, y Abstand zum Messingrand in m
vec2 schuppe(vec2 p, float r) {
	for (int k = 0; k < 5; k++) { // die vorderste Schuppe, die p bedeckt
		float reihe = floor(p.y / (r * 0.5)) + 2.0 - float(k);
		float versatz = mod(reihe, 2.0) * r;
		float x = (floor((p.x - versatz) / (2.0 * r)) + 0.5) * 2.0 * r + versatz;
		vec2 m = vec2(x, reihe * r * 0.5);
		float d = r - distance(p, m);
		if (d > 0.0) {
			float ring = floor((r - d) / (r / 3.0));
			float rand_ = min(d, abs(fract((r - d) / (r / 3.0) + 0.5) - 0.5) * r / 3.0);
			return vec2(mod(ring, 2.0) * 0.6 + 0.4 * hash(m + 3.0), rand_);
		}
	}
	return vec2(0.5, 1.0);
}

// Marmorstück an p: Abstand zum Rand (größer null = im Stück) und Zufallswert des Stücks
vec2 stueck(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	float best = 9.0, zweit = 9.0, wert = 0.0;
	for (int y = -1; y <= 1; y++) {
		for (int x = -1; x <= 1; x++) {
			vec2 g = vec2(float(x), float(y));
			vec2 z = i + g;
			vec2 d = g + vec2(hash(z), hash(z + 19.7)) - f;
			float a = hash(z + 41.3) * 6.2832;
			d = vec2(d.x * cos(a) + d.y * sin(a), (d.y * cos(a) - d.x * sin(a)) * 1.7);
			float l = max(abs(d.x) + 0.35 * abs(d.y), abs(d.y) + 0.35 * abs(d.x));
			if (l < best) {
				zweit = best;
				best = l;
				wert = hash(z + 7.1);
			} else {
				zweit = min(zweit, l);
			}
		}
	}
	return vec2(0.16 + 0.24 * wert - best, wert);
}

void fragment() {
	vec2 p = world.xz;
	vec2 cell = floor(p / platte);
	vec2 e = abs(fract(p / platte) - 0.5) * platte;
	float k = hash(cell + 3.7);
	vec2 uv = p / tile + vec2(k, fract(k * 7.3)) * 3.0; // jede Platte ein anderer Ausschnitt
	vec3 c = mix(vec3(0.62, 0.605, 0.58), texture(t_diff, uv).rgb, 0.55) * tint * mix(0.93, 1.05, k);
	if (splitt > 0.0) {
		float nah = 1.0 - smoothstep(0.004, 0.022, max(fwidth(p.x), fwidth(p.y)));
		for (int i = 0; i < 2; i++) {
			vec2 s = stueck(p * (i == 0 ? 17.0 : 38.0) + float(i) * 5.3);
			vec3 stein = s.y < 0.34 ? vec3(0.86, 0.82, 0.74) : (s.y < 0.52 ? vec3(0.09, 0.13, 0.15) : (s.y < 0.70 ? vec3(0.72, 0.40, 0.26) : (s.y < 0.86 ? vec3(0.22, 0.42, 0.41) : vec3(0.78, 0.60, 0.30))));
			stein *= 0.85 + 0.3 * noise(p * 60.0);
			c = mix(c, mix(c, stein, 0.80), smoothstep(0.0, 0.05, s.x) * nah * (i == 0 ? 1.0 : 0.75));
		}
	}
	float messing = 0.0;
	if (faecher > 0.0) {
		vec2 s = schuppe(p, 1.5);
		c *= mix(vec3(0.84, 0.72, 0.60), vec3(1.04), s.x);
		float fw = max(fwidth(p.x), fwidth(p.y));
		messing = (1.0 - smoothstep(0.004, 0.004 + fw * 1.3, s.y)) * clamp(0.012 / max(fw, 1e-4), 0.0, 1.0);
	}
	vec2 w = fwidth(p);
	vec2 rand_ = platte * 0.5 - e;
	float line = max(1.0 - smoothstep(0.0022, 0.0022 + w.x * 1.2, rand_.x), 1.0 - smoothstep(0.0022, 0.0022 + w.y * 1.2, rand_.y));
	line *= clamp(0.006 / max(w.x, w.y), 0.15, 1.0);
	float big = noise(p * 0.22) * 0.6 + noise(p * 0.9 + 4.0) * 0.4;
	float walk = smoothstep(0.35, 0.75, big); // begangene Zonen: matter und eine Spur dunkler
	float scratch = texture(t_schramme, p / 2.7).g * texture(t_schramme, p.yx / 4.1 + 0.3).g;
	float smear = noise(p * vec2(1.7, 5.0)) * noise(p * vec2(6.0, 1.3) + 9.0);
	c *= 1.0 - 0.09 * walk - 0.10 * smoothstep(0.35, 0.75, smear);
	line *= 1.0 - 0.8 * faecher;
	c *= mix(1.0, 0.50, line);
	c = mix(c, vec3(0.66, 0.46, 0.20), messing * 0.85);
	ALBEDO = c;
	ROUGHNESS = clamp(0.07 + 0.09 * walk + 0.16 * smoothstep(0.25, 0.65, smear) + 0.06 * scratch + 0.35 * line + matt, 0.05, 0.9);
	SPECULAR = mix(0.85, 0.4, min(matt * 2.0, 1.0));
	METALLIC = messing * 0.8;
	NORMAL_MAP = texture(t_nor, uv).rgb;
	NORMAL_MAP_DEPTH = 0.10;
	AO = 1.0 - 0.4 * line;
}
