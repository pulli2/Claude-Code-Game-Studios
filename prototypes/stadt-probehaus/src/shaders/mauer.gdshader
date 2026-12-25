shader_type spatial;
// Altes Sicht- und Quadermauerwerk. form/stein (tools/mauerkarten.py) kennen jeden Stein der Fototextur: Töne, abgeplatzte Köpfe,
// Ausblühungen und ausgewaschene Fugen sitzen deshalb genau auf den Steinen. UV in Metern: x an der Fassade, 1 - UV.y = Höhe z.
uniform sampler2D t_diff : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D t_arm : filter_linear_mipmap_anisotropic;
uniform sampler2D t_form : hint_default_white, filter_linear_mipmap_anisotropic; // R Höhe, G Abstand Steinkante, B Fuge
uniform sampler2D t_stein : hint_default_black, filter_nearest; // RG Zufall je Stein, B Naht zur Nachbarkachel
uniform sampler2D t_ton : source_color, hint_default_white, filter_nearest; // mittlerer Farbton je Stein (tools/mauertoene.py)
uniform bool mit_ton = false;
uniform sampler2D t_maske : hint_default_black, repeat_disable, filter_linear_mipmap_anisotropic; // wie fassade.gdshader, A = neu verfugt
uniform bool mit_maske = false;
uniform float breite = 10.0;
uniform float hoehe = 10.0;
uniform float z0 = 0.0;
uniform vec2 versatz = vec2(0.0);
uniform vec3 tint : source_color = vec3(1.0);
uniform vec3 kern : source_color = vec3(0.62, 0.30, 0.18); // frischer Bruch
uniform vec3 moertel : source_color = vec3(0.62, 0.58, 0.51); // neue Fuge
uniform float tile = 2.0;
uniform float spiel = 0.22; // Tonunterschied von Stein zu Stein
uniform float quader = 0.0; // 1 = große Werksteine: Kanten brechen, statt dass ganze Köpfe abfallen
uniform float putzreste = 0.0; // Brandwände: Anteil, auf dem noch alter Putz hängt
uniform sampler2D t_putz : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D t_putz_n : hint_normal, filter_linear_mipmap_anisotropic;
uniform float menge = 0.3; // Schäden, Ausblühungen und Läufer außerhalb der Schadstellen
uniform float pflege = 0.0; // 1 = instand gehalten: die Maske wirkt kaum noch
varying flat float haus; // Zufall je Haus
varying float hoch; // Höhe über dem Gelände

void vertex() {
	vec2 o = floor(MODEL_MATRIX[3].xz * 0.5 + 0.5);
	haus = fract(sin(dot(o, vec2(12.9898, 78.233))) * 43758.5453);
	hoch = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y;
}

float hash(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float grau(vec3 c) { return dot(c, vec3(0.30, 0.55, 0.15)); }

void fragment() {
	vec2 p = vec2(UV.x, 1.0 - UV.y);
	vec2 q = p + versatz + haus * vec2(53.0, 31.0);
	float fw = max(length(fwidth(p)) * 0.7, 1e-5);
	float nah = 1.0 - smoothstep(0.0015, 0.007, fw);
	vec4 m = vec4(0.0, 0.5, 1.0, 0.0);
	if (mit_maske) {
		m = texture(t_maske, vec2(p.x / breite, 1.0 - (p.y - z0) / hoehe));
		float drin = smoothstep(-0.02, 0.05, p.y - z0);
		m = mix(vec4(0.0, 0.5, 1.0, 0.0), m, drin);
		m = mix(m, vec4(m.r * 0.45, 0.5, 1.0, m.a), pflege);
	}
	float gross = noise(q * 0.62) * 0.65 + noise(q * 1.7 + 5.0) * 0.35;
	float n1 = noise(q * 7.0), n2 = noise(q * 31.0), n3 = noise(q * 118.0);
	float rand_ab = m.b * 0.08; // Abstand zur Schadstelle
	float zone = 1.0 - smoothstep(0.0, 0.075, rand_ab);
	float boden = smoothstep(1.0, 0.0, hoch + gross * 0.8 - 0.2) * step(-1.0, hoch);
	float wasch = clamp(smoothstep(0.52, 0.74, gross + (n1 - 0.5) * 0.12) * menge + zone + boden * 0.4, 0.0, 1.0); // ausgewaschene Fugen
	float neu = smoothstep(0.18, 0.42, m.a);
	wasch *= 1.0 - neu;
	float fugentief = mix(0.003, 0.015, wasch) * (1.0 - 0.8 * neu);

	// Tiefe der Fugen durch Verschieben entlang des Blicks
	vec2 uv = UV / tile, gx = dFdx(uv), gy = dFdy(uv);
	if (nah > 0.0) {
		vec3 dx = dFdx(VERTEX), dy = dFdy(VERTEX), a = cross(dy, NORMAL), b = cross(NORMAL, dx);
		float det = dot(dx, a);
		if (abs(det) > 1e-12) {
			vec3 gu = (gx.x * a + gy.x * b) / det, gv = (gx.y * a + gy.y * b) / det; // Kachelanteil je Meter
			float nv = max(dot(NORMAL, VIEW), 0.18);
			vec2 weg = -vec2(dot(VIEW, gu), dot(VIEW, gv)) / nv * 0.016 * nah;
			float t = 0.0, alt_t = 0.0, alt_d = 0.0;
			for (int i = 0; i < 9; i++) {
				float d = textureGrad(t_form, uv + weg * t, gx, gy).b * fugentief / 0.016;
				if (d <= t) {
					float u = (alt_d - alt_t) / max(alt_d - alt_t + t - d, 1e-5);
					t = mix(alt_t, t, clamp(u, 0.0, 1.0));
					break;
				}
				alt_t = t;
				alt_d = d;
				t += 0.125;
			}
			uv += weg * t;
			q += vec2(weg.x, -weg.y) * t * tile;
		}
	}
	vec3 f = textureGrad(t_form, uv, gx, gy).rgb;
	float kante = (f.g - 0.5) * 48.0 / 2048.0 * tile; // Meter bis zur Steinkante, innen positiv
	float fuge = f.b;
	vec3 st = texelFetch(t_stein, ivec2(fract(uv) * (vec2(textureSize(t_stein, 0)) - 0.01)), 0).rgb;
	float code = floor(st.b * 255.0 + 0.5);
	vec2 kachel = floor(uv) - vec2(step(127.0, code), step(63.0, mod(code, 128.0)));
	vec2 id = floor(st.rg * 255.0 + 0.5) + kachel * vec2(37.0, 71.0) + versatz;
	float z1 = hash(id), z2 = hash(id.yx + 19.7), z3 = hash(id * 1.7 + 5.3);

	vec3 d = textureGrad(t_diff, uv, gx, gy).rgb, arm = textureGrad(t_arm, uv, gx, gy).rgb;
	vec2 n = (textureGrad(t_nor, uv, gx, gy).rg * 2.0 - 1.0);
	float mittel = max(grau(textureLod(t_diff, uv, 10.0).rgb), 0.02);
	if (mit_ton) { // Töne zwischen den Steinen tauschen, damit dunkle Steine nicht im Kachelmaß wiederkehren
		vec4 eigen = textureLod(t_ton, uv, 0.0);
		vec3 fremd = textureLod(t_ton, vec2(hash(id + 3.1), hash(id.yx * 1.3 + 41.0)), 0.0).rgb;
		float fern = smoothstep(0.02, 0.07, fw); // ein Stein ist nur noch ein bis drei Bildpunkte hoch
		vec3 neu_d = d * clamp(fremd / max(eigen.rgb, vec3(0.004)), vec3(0.15), vec3(4.0));
		float glatt = 0.80 + 0.22 * noise(q * vec2(16.0, 30.0) + z3 * 40.0) + 0.18 * n3 * nah;
		neu_d = mix(fremd * glatt, neu_d, eigen.a); // verbrannte Steine bekommen eine schlichte Fläche
		d = mix(d, neu_d, (1.0 - fuge) * (1.0 - fern) * step(0.12 * (1.0 - eigen.a), z3)); // jeder achte von ihnen bleibt, wie er ist
		d = mix(d, textureLod(t_diff, uv, 10.0).rgb, fern * 0.65);
	}
	float rel = grau(d) / mittel;
	vec3 col = d * tint * mix(0.94, 1.05, gross);
	float stein = 1.0 - fuge;
	float ton = (z1 - 0.5) * 2.0;
	col *= mix(1.0, 1.0 + ton * spiel, stein);
	col = mix(col, col * mix(vec3(1.10, 0.97, 0.88), vec3(0.88, 0.95, 1.06), z2), stein * spiel * 1.8);
	float rauh = clamp(arm.g + 0.05, 0.0, 1.0), ao = arm.r;

	// Fugen: tief ausgewaschen dunkel und sandig, neu verfugt hell und glatt
	col = mix(col, col * mix(vec3(1.0), vec3(0.50, 0.47, 0.43), wasch) * (0.9 + 0.25 * n3 * nah), fuge * 0.85);
	ao *= 1.0 - 0.45 * fuge * wasch;
	col = mix(col, moertel * (0.72 + 0.12 * n2 + 0.10 * n3), smoothstep(0.012, -0.002, kante + (n2 - 0.5) * 0.010) * neu * 0.9);

	// Abplatzung: bei Ziegeln bricht der Kopf ab, bei Quadern Kanten und Schalen
	float chance = menge * (0.006 + 0.03 * wasch) + 0.80 * smoothstep(0.03, 0.0, rand_ab) + 0.16 * zone;
	float form = noise(q * vec2(9.0, 13.0) + z3 * 61.0) * 0.6 + noise(q * vec2(27.0, 33.0) + z3 * 17.0) * 0.28 + n3 * 0.12;
	float weg_ziegel = (z2 < chance ? form - 0.34 : -1.0);
	float ecke = 0.014 - kante + (noise(q * 14.0 + 7.0) - 0.62) * 0.050 + (n2 - 0.5) * 0.012;
	float weg_quader = max(ecke * 12.0 * smoothstep(0.50, 0.62, noise(q * 1.9 + 3.0) + zone * 0.25), (z2 < chance * 1.6 ? noise(q * 2.3 + z3 * 29.0 + vec2(n1, noise(q * 6.0 + 9.0)) * 0.9) * 0.72 + n1 * 0.13 + n2 * 0.10 + n3 * 0.05 - 0.57 : -1.0));
	float s = mix(weg_ziegel, weg_quader, quader) * mix(0.10, 0.055, quader); // in Metern, > 0 fehlt
	s = min(s, (kante + 0.004) * 1.5);
	float ab = smoothstep(-fw, fw, s);
	float mulde = clamp(s / 0.022, 0.0, 1.0);
	vec3 korn = textureGrad(t_diff, uv.yx * 1.7 + 0.31, gx.yx * 1.7, gy.yx * 1.7).rgb;
	vec3 bruch = kern * (0.62 + 0.30 * grau(korn) / mittel * 0.5 + 0.22 * n2 + 0.16 * n3 * nah) * mix(1.0, 0.72, mulde * n1);
	bruch = mix(bruch, vec3(grau(bruch)) * vec3(0.98, 0.95, 0.90), 0.25 + 0.35 * z3); // Brüche sind verschieden alt
	col = mix(col, bruch, ab * 0.92);
	col *= 1.0 - 0.45 * smoothstep(-0.0005, 0.004, s) * (1.0 - smoothstep(0.004, 0.011, s)) * nah; // Schatten der Bruchkante
	ao *= 1.0 - 0.25 * ab;

	float frisch = 0.0; // neu verputzte Brandwand
	if (putzreste > 0.0) { // Reste des alten Putzes mit gebrochenem Rand, darunter Ruß früherer Kamine
		float zug = noise(vec2(q.x * 0.55 + 7.0, q.y * 0.03)) + (n1 - 0.5) * 0.10;
		col *= 1.0 - 0.30 * smoothstep(0.70, 0.86, zug);
		// Brandwände: gut ein Drittel frisch verputzt, ein Drittel blanker Ziegel, der Rest mit Putzresten
		float anteil = haus < 0.40 ? 2.0 : (haus < 0.72 ? -1.0 : putzreste);
		float r = noise(q * 0.21 + 17.0) * 0.52 + noise(q * 0.63 + 3.0) * 0.24 + noise(q * 2.1) * 0.12 + n1 * 0.075 + n2 * 0.045;
		float k = r - mix(0.80, 0.30, anteil);
		float decke = smoothstep(-0.004 - fw * 0.2, 0.004 + fw * 0.2, k);
		vec3 pd = textureGrad(t_putz, uv * 0.91 + 0.2, gx, gy).rgb;
		vec3 ton_p = mix(vec3(0.56, 0.51, 0.43), mix(vec3(0.60, 0.57, 0.51), vec3(0.50, 0.49, 0.47), fract(haus * 23.0)), step(1.0, anteil));
		vec3 putz = ton_p * (0.35 + 0.65 * grau(pd) / max(grau(textureLod(t_putz, uv, 10.0).rgb), 0.02)) * mix(mix(0.72, 0.94, step(1.0, anteil)), mix(1.12, 1.04, step(1.0, anteil)), noise(q * 0.9 + 29.0));
		frisch = step(1.0, anteil);
		putz *= 1.0 - mix(0.35, 0.05, frisch) * smoothstep(0.55, 0.8, noise(vec2(q.x * 5.0, q.y * 0.35)));
		col *= 1.0 - 0.5 * (1.0 - decke) * smoothstep(-0.020, 0.0, k) * nah; // Schatten unter der Bruchkante
		putz = mix(putz * 1.18, putz, smoothstep(0.0, 0.012, k));
		col = mix(col, putz, decke);
		n = mix(n, (textureGrad(t_putz_n, uv * 0.91 + 0.2, gx, gy).rg * 2.0 - 1.0), decke);
		rauh = mix(rauh, 0.95, decke);
		ao = mix(ao, 1.0, decke);
		ab *= 1.0 - decke;
		fuge *= 1.0 - decke;
		mulde *= 1.0 - decke;
	}

	// Verwitterung, Salzausblühung
	float hell = m.g - 0.5;
	col = mix(col, vec3(grau(col)) * vec3(1.05, 1.03, 0.98), clamp(hell * 0.9, 0.0, 0.4));
	col *= 1.0 + hell * 0.65;
	float salz = smoothstep(0.60, 0.80, noise(q * vec2(0.55, 0.9) + 41.0) + (n1 - 0.5) * 0.25) * smoothstep(0.35, 0.8, n2 * 0.5 + n1 * 0.5 + fuge * 0.25);
	col = mix(col, vec3(0.62, 0.60, 0.56), salz * 0.15 * menge * (1.0 - ab) * (1.0 - quader * 0.7));

	// Ruß, Wasserläufer, nasser Sockel
	float lauf = noise(vec2(q.x * 7.0 + n1 * 0.4, q.y * 0.5)) * 0.65 + noise(vec2(q.x * 19.0, q.y * 1.1)) * 0.35;
	float sm = max(m.r * (0.85 + 0.4 * n1), (mit_maske && p.y > z0 ? 0.0 : 0.45 * menge) * smoothstep(0.55, 0.85, lauf + (gross - 0.5) * 0.3));
	sm *= 1.0 - 0.75 * frisch;
	col = mix(col, col * vec3(0.42, 0.40, 0.37) + vec3(0.010, 0.009, 0.008), clamp(sm, 0.0, 1.0) * 0.85);
	col = mix(col, col * vec3(0.50, 0.48, 0.41), boden * (0.55 + 0.4 * n1) * 0.75);

	if (nah > 0.0) {
		float k = -mulde * 0.007 - ab * 0.003 + ab * (n2 * 0.0030 + n3 * 0.0010) - fuge * fugentief * 0.35;
		mat2 J = mat2(dFdx(p), dFdy(p));
		if (abs(determinant(J)) > 1e-12) {
			vec2 g = vec2(dFdx(k), dFdy(k)) * inverse(J);
			n = n * (1.0 - 0.6 * ab) - clamp(g, vec2(-0.75), vec2(0.75)) * nah;
		}
	}
	n = clamp(n, vec2(-0.95), vec2(0.95));
	ALBEDO = clamp(col, 0.0, 0.95);
	NORMAL_MAP = vec3(n * 0.5 + 0.5, 1.0);
	NORMAL_MAP_DEPTH = 1.0;
	ROUGHNESS = mix(rauh, 0.96, clamp(sm + ab, 0.0, 1.0));
	AO = ao;
	AO_LIGHT_AFFECT = 0.3;
	SPECULAR = 0.3;
}
