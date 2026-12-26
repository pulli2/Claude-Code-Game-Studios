shader_type sky;
// Himmel für jede Uhrzeit: Lichtstreuung in der Lufthülle (Rayleigh, Mie, Ozon), Haufen- und Schleierwolken, Sonne, Mond, Sterne und
// der Widerschein der Stadt. Maße in Kilometern. Die Richtungen setzt src/tageszeit.gd.
uniform float boden_licht = 0.0; // 0 aus; 0.5 heller Beton oder Sand ringsum
uniform vec3 sonne = vec3(0.0, 1.0, 0.0);
uniform vec3 mond = vec3(0.0, -1.0, 0.0);
uniform float nacht = 0.0;
uniform float bewoelkung = 0.46;
uniform float dunst = 1.0;
uniform vec2 zug = vec2(0.0); // Wolkenzug
uniform float kraft = 13.0;
uniform vec3 stadtlicht = vec3(0.060, 0.036, 0.020);
uniform sampler2D t_wolke : filter_linear_mipmap, repeat_enable;

const float R0 = 6371.0;
const float RA = 6451.0;
const vec3 BR = vec3(5.8e-3, 13.5e-3, 33.1e-3);
const vec3 BO = vec3(0.65e-3, 1.881e-3, 0.085e-3);

float weg(vec3 p, vec3 d, float r) {
	float b = dot(p, d), h = b * b - dot(p, p) + r * r;
	return h < 0.0 ? -1.0 : -b + sqrt(h);
}

vec3 dichte(float h) {
	return vec3(exp(-h / 8.0), exp(-h / 1.2), max(0.0, 1.0 - abs(h - 25.0) / 15.0));
}

vec3 daempfung(vec3 t) {
	return exp(-(BR * t.x + 4.4e-3 * dunst * t.y + BO * t.z));
}

vec3 zur_sonne(vec3 p, vec3 s) {
	float b = dot(p, s), boden = b * b - dot(p, p) + R0 * R0;
	float schatten = b < 0.0 ? smoothstep(60.0, -220.0, boden) : 1.0; // weicher Erdschatten
	float l = weg(p, s, RA) / 6.0;
	vec3 t = vec3(0.0);
	for (int i = 0; i < 6; i++) t += dichte(max(length(p + s * l * (float(i) + 0.5)) - R0, 0.0)) * l;
	return daempfung(t) * schatten;
}

vec3 luft(vec3 d, vec3 s) {
	vec3 p = vec3(0.0, R0 + 0.15, 0.0);
	float ende = weg(p, d, RA), mu = dot(d, s), x0 = 0.0;
	float pr = 0.0597 * (1.0 + mu * mu), g = 0.78;
	float pm = 0.1194 * (1.0 - g * g) * (1.0 + mu * mu) / ((2.0 + g * g) * pow(1.0 + g * g - 2.0 * g * mu, 1.5));
	vec3 t = vec3(0.0), sr = vec3(0.0), sm = vec3(0.0), viel = vec3(0.0);
	for (int i = 0; i < 14; i++) {
		float q = (float(i) + 1.0) / 14.0, x1 = ende * q * q, l = x1 - x0;
		vec3 o = p + d * (x0 + l * 0.5);
		x0 = x1;
		vec3 n = dichte(max(length(o) - R0, 0.0)) * l;
		t += n;
		vec3 licht = zur_sonne(o, s) * daempfung(t);
		sr += licht * n.x;
		sm += licht * n.y;
		viel += daempfung(t) * (n.x * BR + n.y * 4.0e-3) * smoothstep(-0.16, 0.25, s.y);
	}
	// zweiter Summand: mehrfach gestreutes Licht, sonst wäre der Horizont zu dunkel und zu gelb
	return (sr * BR * pr + sm * 4.0e-3 * dunst * pm) * kraft + viel * vec3(0.55, 0.72, 1.0) * 0.052 * kraft * 0.55;
}

float hash3(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }

float haufen(vec2 p) {
	float a = textureLod(t_wolke, p * 0.045, 0.0).r, b = textureLod(t_wolke, p * 0.16 + 0.3, 0.0).r, c = textureLod(t_wolke, p * 0.61 + 0.7, 0.0).r;
	float grenze = 1.0 - bewoelkung;
	return smoothstep(grenze, grenze + 0.26, a * 0.62 + b * 0.27 + c * 0.13);
}

void sky() {
	vec3 d = normalize(vec3(EYEDIR.x, max(EYEDIR.y, 0.004), EYEDIR.z));
	vec3 c = luft(d, sonne);
	vec3 tag = zur_sonne(vec3(0.0, R0 + 2.0, 0.0), sonne);
	float nah_mond = max(dot(d, mond), 0.0);
	vec3 mondlicht = vec3(0.55, 0.68, 1.0) * smoothstep(-0.05, 0.15, mond.y) * nacht;

	// Nacht: Grundhelligkeit, Sterne, Mond, Widerschein der Stadt am Horizont
	c += vec3(0.0032, 0.0050, 0.0105) * nacht;
	float hoch = exp(-d.y * 5.5);
	c += stadtlicht * nacht * hoch;
	if (!AT_CUBEMAP_PASS) {
		vec3 q = d * 210.0, z = floor(q);
		float h = hash3(z), e = length(fract(q) - 0.5 - (vec3(hash3(z + 1.0), hash3(z + 2.0), hash3(z + 3.0)) - 0.5) * 0.6);
		float stern = smoothstep(0.17, 0.02, e) * step(0.9875, h) * pow(fract(h * 731.0), 3.0) * smoothstep(0.05, 0.35, d.y);
		c += stern * mix(vec3(1.0, 0.82, 0.62), vec3(0.72, 0.85, 1.0), fract(h * 97.0)) * 0.55 * nacht;
		float scheibe = smoothstep(cos(0.0066), cos(0.0060), nah_mond);
		if (scheibe > 0.0) {
			vec3 rechts = normalize(cross(vec3(0.0, 1.0, 0.0), mond));
			vec2 m = vec2(dot(d, rechts), dot(d, cross(mond, rechts))) / 0.0063;
			float fleck = textureLod(t_wolke, m * 0.21 + 0.13, 1.0).r;
			c = mix(c, vec3(1.0, 0.96, 0.88) * mix(0.55, 1.25, smoothstep(0.35, 0.65, fleck)) * mix(0.6, 1.0, sqrt(max(1.0 - dot(m, m), 0.0))), scheibe * smoothstep(-0.01, 0.03, mond.y) * mix(0.25, 1.0, nacht));
		}
	}
	c += mondlicht * (0.020 * pow(nah_mond, 400.0) + 0.006 * pow(nah_mond, 24.0));

	// Schleierwolken in großer Höhe
	vec2 e2 = d.xz / (d.y + 0.10);
	float schleier = textureLod(t_wolke, e2 * vec2(0.09, 0.30) + zug * 0.4, 0.0).r * textureLod(t_wolke, e2 * 0.05 + 0.2, 0.0).r;
	schleier = smoothstep(0.24, 0.62, schleier) * smoothstep(0.02, 0.22, d.y) * 0.42;
	float mu = max(dot(d, sonne), 0.0);
	vec3 oben = zur_sonne(vec3(0.0, R0 + 9.0, 0.0), sonne);
	c = mix(c, oben * (0.62 + 1.5 * pow(mu, 12.0)) + vec3(0.10, 0.14, 0.20) * smoothstep(-0.1, 0.3, sonne.y) + mondlicht * 0.02, schleier);

	// Haufenwolken: Dichte im Blick und in Richtung der Sonne, daraus helle Ränder und dunkle Unterseiten
	vec2 p = d.xz / (d.y + 0.055) * 1.35 + zug;
	float dicht = haufen(p);
	if (dicht > 0.002) {
		vec3 s = sonne.y > -0.09 ? sonne : mond;
		vec2 r = s.xz / (abs(s.y) + 0.25);
		float davor = haufen(p + r * 0.18) * 0.9 + haufen(p + r * 0.42) * 0.8 + haufen(p + r * 0.80) * 0.5;
		float hell = exp(-davor * 1.55) * mix(1.0, 0.72, dicht) + 0.16;
		float saum = pow(mu, 9.0) * (1.0 - dicht) * 2.6;
		vec3 himmel = mix(luft(normalize(vec3(-sonne.x * 0.4, 0.75, -sonne.z * 0.4)), sonne) * 1.25, vec3(0.012, 0.010, 0.010), nacht);
		vec3 w = tag * (0.95 * hell + saum) + himmel * mix(0.9, 0.55, dicht) + stadtlicht * nacht * (0.35 + 0.9 * hoch) + mondlicht * 0.030 * hell;
		float fern = exp(-d.y * 13.0); // zum Horizont hin im Dunst
		w = mix(w, c, clamp(fern * 1.15, 0.0, 1.0));
		c = mix(c, w, dicht * smoothstep(0.0, 0.05, d.y) * 0.96);
	}
	if (!AT_CUBEMAP_PASS) { // die Sonne selbst; ihr Licht kommt aus der Lichtquelle
		float rund = smoothstep(cos(0.0058), cos(0.0048), dot(d, sonne)) * step(0.0, EYEDIR.y);
		c += zur_sonne(vec3(0.0, R0 + 0.15, 0.0), sonne) * rund * 60.0 * (1.0 - 0.97 * dicht);
	}
	COLOR = c * mix(0.55, 1.0, smoothstep(-0.10, 0.0, EYEDIR.y));
	if (AT_CUBEMAP_PASS) { // von hellem Boden zurückgeworfenes Sonnenlicht hebt die Schattenseiten
		COLOR += tag * boden_licht * max(sonne.y, 0.0) * smoothstep(0.0, -0.25, EYEDIR.y);
	}
}
