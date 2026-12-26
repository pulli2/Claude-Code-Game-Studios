shader_type spatial;
// Glasierte Metrofliesen im Verband, ganz aus UV in Metern gerechnet: Ton je Fliese, Glasurrand, Risse, Abplatzer, Fehlstellen, Schmutz.
uniform vec3 tint : source_color = vec3(0.13, 0.27, 0.23);
uniform vec2 mass = vec2(0.15, 0.075); // Rastermaß einer Fliese samt Fuge
uniform float fuge = 0.0032;
varying vec3 wp;

float hash(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	vec2 p = vec2(UV.x, 1.0 - UV.y); // y nach oben
	float weit = max(length(dFdx(p)), length(dFdy(p)));
	float reihe = floor(p.y / mass.y);
	float qx = p.x / mass.x + 0.5 * mod(reihe, 2.0);
	vec2 id = vec2(floor(qx), reihe) + 200.0;
	float h1 = hash(id), h2 = hash(id + 57.0), h3 = hash(id + 113.0), h4 = hash(id + 211.0);
	vec2 l = (vec2(fract(qx), fract(p.y / mass.y)) - 0.5) * mass; // Meter ab Fliesenmitte
	l += (vec2(h2, h3) - 0.5) * 0.0011; // nicht ganz im Lot verlegt
	vec2 halb = 0.5 * mass - 0.5 * fuge;
	vec2 rand = halb - abs(l);
	float d = min(rand.x, rand.y) + (noise(p * 160.0) - 0.5) * 0.0007;
	float aa = max(weit, 0.0004);
	float platte = smoothstep(-aa, aa, d);
	float voll = 1.0 - smoothstep(0.002, 0.010, weit); // Einzelheiten nur nah
	platte = mix(1.0 - 2.0 * fuge / mass.y * 0.75, platte, 1.0 - smoothstep(0.012, 0.04, weit));

	// Ton: Brennfarbe je Fliese, Glasur sammelt sich zur Mitte und läuft an der Kante dünn
	float gross = noise(p * 0.8) * 0.6 + noise(p * 2.7 + 9.0) * 0.4;
	vec3 c = tint * mix(0.52, 1.16, h1 * 0.55 + h2 * 0.45);
	c = mix(c, c * vec3(1.35, 1.05, 0.72), step(0.86, h3) * 0.8);
	c = mix(c, c * vec3(0.72, 0.95, 1.22), step(h3, 0.12) * 0.7);
	float wolke = noise(p * 38.0 + h1 * 90.0) * 0.6 + noise(p * 95.0) * 0.4;
	c *= mix(1.0, mix(0.82, 1.18, wolke), voll);
	c = mix(c, c * 1.55 + 0.012, (1.0 - smoothstep(0.0005, 0.0035, d)) * 0.65 * voll);
	float rau = mix(0.13, 0.26, h4) + 0.10 * (1.0 - voll);

	// Kissenrand, leicht verkippte und wellige Glasur
	vec2 nei = vec2(0.0);
	nei += sign(l) * (1.0 - smoothstep(vec2(0.0), vec2(0.0042), rand)) * 0.75 * voll;
	nei += (vec2(h4, h1) - 0.5) * 0.050;
	nei += (vec2(noise(p * 24.0 + h2 * 50.0), noise(p * 24.0 + 31.0 + h3 * 50.0)) - 0.5) * 0.085;

	vec3 scherben = vec3(0.42, 0.29, 0.19) * mix(0.7, 1.15, noise(p * 210.0));
	vec3 moertel = vec3(0.15, 0.135, 0.112) * mix(0.65, 1.15, noise(p * 85.0)) * mix(0.75, 1.1, gross);
	float matt = 0.0;

	// Gesprungene Fliesen: gezackte Linie quer durch, eine Hälfte etwas verkippt
	if (hash(id + 301.0) < 0.022) {
		float w = (h2 - 0.5) * 1.6;
		vec2 r = vec2(cos(w), sin(w));
		float e = dot(l, r) + (h4 - 0.5) * 0.05 + (noise(l * 70.0 + id) - 0.5) * 0.012 + (noise(l * 260.0) - 0.5) * 0.003;
		float riss = 1.0 - smoothstep(0.0004, 0.0004 + aa, abs(e));
		c = mix(c, vec3(0.030, 0.027, 0.022), riss * 0.9);
		nei += r * (step(0.0, e) - 0.5) * 0.06;
		matt = max(matt, riss);
	}
	// Bestoßene Ecken und Kanten: der Scherben liegt frei
	if (hash(id + 401.0) < 0.035) {
		vec2 e = halb * vec2(sign(h1 - 0.5), sign(h2 - 0.5));
		float r = length((l - e) * vec2(0.8, 1.0)) + (noise(p * 120.0) - 0.5) * 0.010;
		float g = 0.007 + 0.014 * h3;
		float ab = 1.0 - smoothstep(g - aa, g + aa, r);
		c = mix(c, scherben, ab);
		nei = mix(nei, (vec2(noise(p * 190.0), noise(p * 190.0 + 7.0)) - 0.5) * 0.9 * voll, ab);
		matt = max(matt, ab);
	}
	// Fehlstelle: Mörtelbett mit Kammspuren, oben im Schatten der Nachbarfliese
	float fehlt = step(hash(id + 501.0), 0.0035);
	float kamm = sin(p.x * 900.0 + noise(p * 30.0) * 5.0);
	vec3 bett = moertel * 1.7 * (1.0 + 0.07 * kamm * voll) * mix(1.0, 0.35, (1.0 - smoothstep(0.002, 0.010, rand.y)) * step(0.0, l.y));
	c = mix(c, bett, fehlt);
	nei = mix(nei, vec2(cos(p.x * 900.0 + noise(p * 30.0) * 5.0) * 0.16 * voll, (noise(p * 150.0) - 0.5) * 0.6 * voll), fehlt);
	matt = max(matt, fehlt);

	c = mix(moertel, c, platte);
	nei *= platte;
	matt = max(matt, 1.0 - platte);
	rau = mix(rau, 0.92, matt);

	// Schmutz: Schleier in Randnähe, Ablauffahnen, Spritzwasser über dem Boden
	float lx = p.x + (noise(p * 5.0 + 3.0) - 0.5) * 0.05 + (noise(p * 31.0) - 0.5) * 0.012;
	float lauf = noise(vec2(lx * 13.0, p.y * 1.3)) * 0.6 + noise(vec2(lx * 37.0, p.y * 3.1)) * 0.4;
	float schleier = smoothstep(0.50, 0.88, lauf + (gross - 0.5) * 0.4) * 0.42 * mix(0.6, 1.3, wolke);
	schleier += (1.0 - smoothstep(0.0, 0.007, d)) * 0.22 * voll;
	float boden = smoothstep(0.95, 0.05, wp.y + (gross - 0.5) * 0.7 + (wolke - 0.5) * 0.15);
	float dreck = clamp(schleier + boden * (0.62 + 0.3 * (noise(p * 60.0) - 0.5)), 0.0, 0.85);
	c = mix(c, vec3(0.085, 0.074, 0.058), dreck * 0.62);
	rau = mix(rau, 0.78, dreck);

	ALBEDO = c;
	ROUGHNESS = rau;
	SPECULAR = mix(0.55, 0.3, matt);
	NORMAL_MAP = vec3(nei * 0.5 + 0.5, 1.0);
	NORMAL_MAP_DEPTH = 1.0;
	AO = mix(0.6, 1.0, platte);
}
