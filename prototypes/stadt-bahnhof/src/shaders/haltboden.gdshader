shader_type spatial;
// Bodenmuster der kleinen Bahnhöfe, aus einzelnen Steinen, Fliesen und Stäben zusammengesetzt. Lage aus den Koordinaten der
// Station, damit das Muster beim Drehen und Versetzen an seinem Platz bleibt.
// art: 0 Wellenmosaik, 1 Zementfliesen, 2 Granitwürfel im Segmentbogen, 3 Terrazzo mit Messingfugen, 4 Fischgrätparkett

uniform int art = 0;
uniform vec3 a : source_color = vec3(0.8);
uniform vec3 b : source_color = vec3(0.1);
uniform vec3 c : source_color = vec3(0.4, 0.1, 0.1);
uniform float rau = 0.6;
uniform sampler2D t_diff : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_arm : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 ort;

void vertex() {
	ort = VERTEX;
	TANGENT = vec3(1.0, 0.0, 0.0);
	BINORMAL = vec3(0.0, 0.0, 1.0);
}

float hash(vec2 p) {
	p = fract(p * vec2(0.1031, 0.1030));
	p += dot(p, p.yx + 33.33);
	return fract((p.x + p.y) * p.x);
}

vec2 hash2(vec2 p) {
	return vec2(hash(p), hash(p + 71.7));
}

float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

// Zelle eines Pflasters mit krummen Fugen: xy Mitte, z Abstand zur Fuge (0..1)
vec3 stein(vec2 p, float g, float wild) {
	vec2 q = p / g;
	vec2 i = floor(q), f = fract(q);
	float d1 = 9.0, d2 = 9.0;
	vec2 m = i;
	for (int y = -1; y <= 1; y++) {
		for (int x = -1; x <= 1; x++) {
			vec2 k = vec2(float(x), float(y));
			vec2 o = k + 0.5 + (hash2(i + k) - 0.5) * wild;
			vec2 r = abs(o - f);
			float d = mix(max(r.x, r.y), length(r), 0.35);
			if (d < d1) {
				d2 = d1;
				d1 = d;
				m = i + o;
			} else if (d < d2) {
				d2 = d;
			}
		}
	}
	return vec3(m * g, clamp((d2 - d1) * 3.0, 0.0, 1.0));
}

void fragment() {
	vec2 p = ort.xz;
	float px = max(length(dFdx(p)), length(dFdy(p)));
	vec3 col = a;
	float r = rau;
	float fuge = 1.0; // 1 Stein, 0 Fuge
	vec2 kipp = vec2(0.0);
	float fein = 1.0;
	if (art == 0) {
		vec3 s = stein(p, 0.062, 0.45);
		fein = 1.0 - smoothstep(0.03, 0.16, px);
		vec2 m = mix(p, s.xy, fein);
		float w = fract((m.y + 0.42 * sin(m.x * 6.28318 / 3.2)) / 1.46);
		float aa = clamp(px * 1.2, 0.002, 0.2);
		float t = smoothstep(0.25 - aa, 0.25 + aa, abs(w - 0.5));
		float rand = smoothstep(4.02 - px, 4.02 + px, abs(m.y));
		col = mix(mix(a, b, t), c, rand);
		col *= mix(1.0, 0.80 + 0.40 * hash(s.xy * 91.0), fein);
		fuge = mix(0.90, smoothstep(0.02, 0.24, s.z), fein);
		kipp = (hash2(s.xy * 37.0) - 0.5) * 0.16 * fein;
	} else if (art == 1) {
		const float G = 0.20;
		vec2 q = p / G;
		vec2 i = floor(q), f = fract(q) - 0.5;
		float aa = clamp(px / G, 0.004, 0.6);
		vec2 e = abs(f);
		float ring = length(e - 0.5);
		float mitte = length(f);
		float raute = e.x + e.y;
		col = a;
		col = mix(col, b, (1.0 - smoothstep(0.36 - aa, 0.36 + aa, ring)) * smoothstep(0.26 - aa, 0.26 + aa, ring));
		col = mix(col, c, 1.0 - smoothstep(0.17 - aa, 0.17 + aa, ring));
		col = mix(col, c, 1.0 - smoothstep(0.20 - aa, 0.20 + aa, raute));
		col = mix(col, a, 1.0 - smoothstep(0.075 - aa, 0.075 + aa, mitte));
		fein = 1.0 - smoothstep(0.04, 0.16, px);
		col *= 0.92 + 0.16 * hash(i);
		fuge = mix(0.96, 1.0 - smoothstep(0.489 - aa * 0.5, 0.496, max(e.x, e.y)), fein);
		kipp = (hash2(i) - 0.5) * 0.012;
	} else if (art == 2) {
		const float W = 1.5; // Bogenfeld
		float feld = floor(p.x / W);
		float u = fract(p.x / W) - 0.5;
		float bogen = p.y + (0.25 - u * u) * 0.95;
		vec2 q = vec2(u * W * 1.07 + feld * W, bogen);
		vec3 s = stein(q, 0.098, 0.26);
		fein = 1.0 - smoothstep(0.03, 0.14, px);
		float h = hash(s.xy * 53.0);
		col = mix(a, b, smoothstep(0.35, 0.75, h) * 0.8);
		col = mix(col, c, step(0.93, h));
		col = mix(mix(a, b, 0.4), col, fein);
		fuge = mix(0.86, smoothstep(0.02, 0.30, s.z), fein);
		kipp = (hash2(s.xy * 17.0) - 0.5) * 0.20 * fein;
	} else if (art == 3) {
		vec3 s = stein(p, 0.034, 0.95);
		vec3 s2 = stein(p + 5.0, 0.013, 0.9);
		fein = 1.0 - smoothstep(0.020, 0.090, px);
		float h = hash(s.xy * 77.0);
		vec3 korn = h > 0.80 ? c : (h > 0.55 ? b : (h > 0.35 ? a * 1.18 : a * 0.80));
		vec3 grund = a * (0.90 + 0.18 * hash(s2.xy * 91.0));
		col = mix(mix(a, mix(b, c, 0.5), 0.30), mix(grund, korn, smoothstep(0.18, 0.30, s.z)), fein);
		vec2 g = abs(fract(p / 1.8 + vec2(0.0, 0.5)) - 0.5) * 1.8;
		float linie = 1.0 - smoothstep(0.0035, 0.0045 + px, 0.9 - max(g.x, g.y));
		col = mix(col, vec3(0.62, 0.44, 0.18), linie);
		r = mix(rau, 0.3, linie);
	} else if (art == 5) {
		// Webteppich: Rauten und Sterne in Reihen, je Masche ein Farbwert
		const float M = 0.022;
		vec2 i = floor(p / M);
		vec2 q = mod(i, vec2(32.0, 48.0));
		vec2 z = abs(q - vec2(15.5, 15.5));
		float ra = z.x + z.y;
		float st = min(z.x, z.y);
		bool stern = (ra < 14.0 && ra > 11.0) || (max(z.x, z.y) < 10.0 && st < 1.0 + 0.32 * abs(z.x - z.y) && ra > 3.0 && ra < 10.5) || ra < 2.0;
		bool zack = q.y > 33.0 && abs(mod(q.x, 8.0) - 3.5) + 1.0 > abs(q.y - 40.0) && abs(q.y - 40.0) > abs(mod(q.x, 8.0) - 3.5) - 2.0;
		bool streif = (q.y > 32.0 && q.y < 34.0) || q.y > 46.0;
		col = streif ? c : (stern || zack ? b : a);
		fein = 1.0 - smoothstep(0.03, 0.16, px);
		col = mix(mix(a, b, 0.35), col, fein);
		col *= 0.86 + 0.28 * mix(0.5, hash(i), fein);
		vec2 f = fract(p / M);
		fuge = mix(0.95, 0.80 + 0.2 * smoothstep(0.0, 0.3, min(min(f.x, 1.0 - f.x), min(f.y, 1.0 - f.y))), fein);
		r = 0.95;
	} else {
		const float B = 0.09, L = 0.54; // Stab
		vec2 q = mat2(vec2(0.70711, 0.70711), vec2(-0.70711, 0.70711)) * p / B;
		vec2 i = floor(q), f = fract(q);
		float n = L / B;
		float k = mod(i.x - i.y, 2.0 * n);
		bool quer = k < n;
		vec2 lage = quer ? vec2(k + f.x, f.y) : vec2(2.0 * n - 1.0 - k + f.y, f.x);
		vec2 id = quer ? vec2(i.x - k, i.y) : vec2(i.x, i.y - (2.0 * n - 1.0 - k)) + 500.0;
		float h = hash(id);
		vec2 uv = vec2(lage.x * B, lage.y * B) / 1.1 + hash2(id) * 7.0;
		col = texture(t_diff, uv).rgb * mix(a, b, h) * 2.0;
		fein = 1.0 - smoothstep(0.03, 0.16, px);
		vec2 e = vec2(min(lage.x, n - lage.x), min(lage.y, 1.0 - lage.y));
		fuge = mix(0.93, smoothstep(0.0, 0.05, min(e.x, e.y)), fein);
		r = rau * (0.8 + 0.4 * texture(t_arm, uv).g);
		kipp = (hash2(id) - 0.5) * 0.025;
	}
	// Gebrauch: Laufspuren, Flecken, feiner Schmutz
	vec3 k = texture(t_diff, p / 2.3).rgb;
	float korn = dot(k, vec3(0.33));
	float gross = noise(p * 0.23) * 0.5 + noise(p * 0.9 + 7.0) * 0.3 + noise(p * 3.1) * 0.2;
	if (art != 4) {
		col *= mix(0.88, 1.12, clamp(korn * 1.6, 0.0, 1.0));
	}
	col *= mix(0.80, 1.10, gross);
	float fleck = smoothstep(0.66, 0.86, noise(p * 0.7 + 3.0) * 0.6 + noise(p * 2.9) * 0.4);
	col *= 1.0 - 0.20 * fleck;
	col *= mix(0.42, 1.0, fuge);
	ALBEDO = col;
	ROUGHNESS = clamp(mix(0.92, r, fuge) + 0.14 * (gross - 0.5), 0.12, 1.0);
	SPECULAR = 0.4;
	AO = mix(0.7, 1.0, fuge);
	vec3 n = vec3(kipp, sqrt(max(0.0, 1.0 - dot(kipp, kipp))));
	NORMAL_MAP = n * 0.5 + 0.5;
}
