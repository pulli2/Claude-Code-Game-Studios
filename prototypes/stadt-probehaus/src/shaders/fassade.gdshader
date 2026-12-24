shader_type spatial;
// Alternder Fassadenputz. Mit Maske (blender/putz.py) genau verortete Alterung, ohne Maske (Erker) derselbe Putz in gleicher Farbe.
// UV in Metern: x entlang der Fassade, 1 - UV.y = Höhe z.
uniform sampler2D t_diff : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D t_arm : filter_linear_mipmap_anisotropic;
uniform sampler2D t_korn : hint_normal, filter_linear_mipmap_anisotropic; // feiner Reibeputz für die Nähe
uniform sampler2D t_maske : hint_default_black, repeat_disable, filter_linear_mipmap_anisotropic; // R Schmutz, G Verwitterung, B Abstand Schadensrand, A Flicken
uniform sampler2D t_risse : hint_default_white, repeat_disable, filter_linear_mipmap_anisotropic; // RG Vektor zum Riss, B Abstand, A Breite
uniform bool mit_maske = false;
uniform float breite = 10.0; // Feld der Maske in Metern: x 0..breite, z z0..z0 + hoehe
uniform float hoehe = 10.0;
uniform float z0 = 0.0;
uniform vec2 versatz = vec2(0.0); // je Haus anderes Rauschen
uniform vec3 tint : source_color = vec3(1.0);
uniform vec3 alt_farbe : source_color = vec3(0.80, 0.73, 0.58); // älterer Anstrich unter der Farbschicht
uniform vec3 roh_farbe : source_color = vec3(0.72, 0.67, 0.58); // blanker Oberputz
uniform float tile = 2.2;
uniform float flatten = 0.8;
uniform float pflege = 0.0; // 1 = frisch gestrichen, 0 = seit Jahrzehnten nichts gemacht

float hash(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float grau(vec3 c) { return dot(c, vec3(0.30, 0.55, 0.15)); }

void fragment() {
	vec2 p = vec2(UV.x, 1.0 - UV.y);
	vec2 q = p + versatz;
	float fw = max(length(fwidth(p)) * 0.7, 1e-5); // ein Bildpunkt in Metern
	float nah = 1.0 - smoothstep(0.0012, 0.006, fw);

	// Putz: zwei Abfragen, die zweite um 90 Grad gedreht und anders skaliert, dazwischen Rauschgrenze mit Helligkeitsvorrang
	vec2 ua = vec2(q.x, -q.y) / tile, ub = q.yx / (tile * 1.27) + 0.37;
	vec3 da = texture(t_diff, ua).rgb, db = texture(t_diff, ub).rgb;
	float gross = noise(q * 0.62) * 0.65 + noise(q * 1.7 + 5.0) * 0.35;
	float mischt = smoothstep(0.40, 0.60, gross + (grau(da) - grau(db)) * 0.8);
	vec3 d = mix(da, db, mischt);
	vec3 arm = mix(texture(t_arm, ua).rgb, texture(t_arm, ub).rgb, mischt);
	vec2 na = texture(t_nor, ua).rg * 2.0 - 1.0, nb = texture(t_nor, ub).rg * 2.0 - 1.0;
	vec2 n = mix(na, vec2(-nb.y, nb.x), mischt) * 0.8;
	float korn = 0.0;
	if (nah > 0.0) { // Sandkorn für den Blick aus der Nähe
		vec2 uc = vec2(q.x * 0.93 + q.y * 0.37, q.x * 0.37 - q.y * 0.93) / 0.83;
		n += (texture(t_korn, uc).rg * 2.0 - 1.0 + (texture(t_korn, uc.yx * 1.9 + 0.3).rg * 2.0 - 1.0) * 0.7) * 1.1 * nah;
		korn = (noise(mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8)) * q * 230.0) + noise(q * 410.0) - 1.0) * nah;
	}
	float mittel = max(grau(textureLod(t_diff, ua, 10.0).rgb), 0.02);
	float rel = grau(d) / mittel;
	vec3 col = mix(d * tint, rel * tint * 0.62, flatten) * (1.0 + 0.10 * korn);
	col *= mix(0.94, 1.05, gross);
	float rauh = clamp(arm.g + 0.05, 0.0, 1.0), ao = arm.r;

	if (mit_maske) {
		vec2 um = vec2(p.x / breite, 1.0 - (p.y - z0) / hoehe);
		vec4 m = texture(t_maske, um), r = texture(t_risse, um);
		m = mix(m, vec4(m.r * 0.35, mix(m.g, 0.5, 0.7), 1.0, m.a * 0.4), pflege);
		r = mix(r, vec4(0.502, 0.502, 1.0, 0.0), step(0.5, pflege)); // Risse sind verspachtelt
		float n1 = noise(q * 7.0), n2 = noise(q * 31.0), n3 = noise(q * 118.0);
		vec3 blank = roh_farbe * rel * 0.60 * (0.92 + 0.12 * n2 + 0.25 * korn);

		// Verwitterung und Schmutz
		float hell = m.g - 0.5;
		col = mix(col, vec3(grau(col)) * vec3(1.06, 1.04, 0.98), clamp(hell * 1.1, 0.0, 0.45));
		col *= 1.0 + hell * 0.75;

		// Flicken: glatter mit der Kelle verrieben, neuerer Farbton
		float fl = smoothstep(0.18, 0.42, m.a);
		vec3 neu = mix(tint * 0.62, vec3(grau(tint)) * 0.64, 0.04 + 0.16 * m.a) * (0.95 + 0.12 * m.a) * (0.93 + 0.14 * noise(q * vec2(3.0, 11.0) + noise(q * 4.0) * 2.0)) * (1.0 + 0.05 * korn);
		col = mix(col, neu * mix(1.0, rel, 0.55), fl * 0.85);
		n *= 1.0 - 0.62 * fl;
		rauh = mix(rauh, rauh * 0.90, fl);

		// Risse: Abstand aus dem Vektorfeld, der Ersatzabstand verhindert Geisterlinien zwischen Nachbarrissen
		vec2 ab = (r.rg - 0.502) * 0.05;
		float du = r.b * 0.040;
		float dr = max(length(ab), du - 0.008);
		float w = r.a * 0.006 * (0.65 + 0.7 * n2);
		float da2 = dr + (n3 - 0.5) * 0.0011 * nah;
		float riss = du > 0.034 ? 0.0 : clamp(min(w, w * 0.5 - da2 + fw * 0.5) / fw, 0.0, 1.0);

		// Farbschicht: am Schadensrand und stellenweise an Rissen abgeplatzt
		float rand_ab = m.b * 0.08;
		float breit1 = 0.002 + 0.060 * smoothstep(0.38, 0.85, n1) + (n2 - 0.4) * 0.022 + (n3 - 0.5) * 0.006;
		float stark = smoothstep(0.0010, 0.0016, r.a * 0.006); // Haarrisse behalten ihre Farbe
		float breit2 = stark * (0.045 * smoothstep(0.60, 0.95, noise(q * 5.0 + 31.0)) + (n2 - 0.62) * 0.012 + (n3 - 0.5) * 0.003);
		float s = max(breit1 - rand_ab, breit2 - max(du, dr)); // > 0: Farbe fehlt
		if (rand_ab > 0.078) s = breit2 - max(du, dr);
		if (du > 0.036 && rand_ab > 0.078) s = -0.02;
		float ab1 = smoothstep(-fw, fw, s);
		float tief = smoothstep(-fw, fw, s - 0.010 - 0.022 * noise(q * 13.0 + 3.0)); // ganz am Rand auch der ältere Anstrich weg
		vec3 aelter = alt_farbe * rel * 0.58 * (0.94 + 0.10 * n2 + 0.2 * korn);
		vec3 frei = mix(aelter, blank, tief);
		frei = mix(frei, vec3(0.74, 0.72, 0.67) * 0.75, (1.0 - smoothstep(0.0008, 0.0026, s)) * 0.55 * nah); // heller Bruch der Farbschicht
		col = mix(col, frei, ab1);
		float schatten = smoothstep(-0.0035, 0.0, s) * (1.0 - ab1);
		col *= 1.0 + 0.10 * schatten * nah; // aufgestellte Farbkante

		// Schmutz liegt über allem
		float sm = m.r * (0.85 + 0.4 * n1);
		col = mix(col, col * vec3(0.44, 0.415, 0.38) + vec3(0.012, 0.011, 0.009), clamp(sm, 0.0, 1.0) * 0.92);
		col *= 1.0 - 0.10 * (1.0 - smoothstep(0.0, 0.014, du)) * stark;
		col = mix(col, col * 0.16, riss * 0.93);
		ao *= 1.0 - 0.5 * riss;

		// Relief aus Farbkante, Kelle und Rissflanken
		if (nah > 0.0) {
			float k = max(0.0010, fw * 2.5); // Kante nie schmaler als einige Bildpunkte, sonst zerfällt die Ableitung in Striche
			float h = -0.0011 * smoothstep(-k, k, s) + 0.0010 * smoothstep(0.02, 0.55, m.a + (n2 - 0.5) * 0.12);
			mat2 J = mat2(dFdx(p), dFdy(p));
			if (abs(determinant(J)) > 1e-12) {
				vec2 g = vec2(dFdx(h), dFdy(h)) * inverse(J);
				n -= clamp(g, vec2(-0.6), vec2(0.6)) * nah;
			}
			float flanke = exp(-max(dr - w * 0.5, 0.0) / 0.0016) * step(0.0005, w) * step(du, 0.034);
			n += ab / max(length(ab), 1e-5) * flanke * 0.55 * smoothstep(0.0, 0.0022, w) * nah * (1.0 - riss);
		}
		rauh = mix(rauh, 0.96, clamp(sm + ab1, 0.0, 1.0));
	}
	if (!mit_maske || p.y < z0) { // Erdgeschoss und Nebenflächen: Spritzwasser am Sockel, leichte Läufer
		float a = noise(q * 7.0), b = noise(q * 31.0);
		float nass = smoothstep(1.2, 0.1, p.y + gross * 0.9 - 0.3 + (a - 0.5) * 0.25);
		float lauf = noise(vec2(q.x * 7.0 + a * 0.4, q.y * 0.5)) * 0.65 + noise(vec2(q.x * 19.0, q.y * 1.1)) * 0.35;
		float sm = max(nass * (0.45 + 0.45 * a), 0.14 * smoothstep(0.58, 0.88, lauf + (gross - 0.5) * 0.3));
		col = mix(col, col * vec3(0.46, 0.43, 0.38), sm * (0.8 + 0.3 * b));
		rauh = mix(rauh, 0.95, sm);
	}
	n = clamp(n, vec2(-0.95), vec2(0.95));
	ALBEDO = col;
	NORMAL_MAP = vec3(n * 0.5 + 0.5, 1.0);
	NORMAL_MAP_DEPTH = 1.0;
	ROUGHNESS = rauh;
	AO = ao;
	AO_LIGHT_AFFECT = 0.25;
	SPECULAR = 0.32;
}
