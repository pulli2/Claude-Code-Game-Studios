shader_type spatial;
// Boden des Militärstützpunkts. Zwei Karten aus tools/militaer_plan.py sagen, was wo liegt:
// karte_a = Asphalt, Beton, Schotter, Matsch; karte_b = Reifenspuren, Öl, Flicken, Rasenhöhe.

uniform sampler2D karte_a : filter_linear, repeat_disable;
uniform sampler2D karte_b : filter_linear, repeat_disable;
uniform vec4 feld; // x0, z0, Breite, Tiefe in Metern der Szene
uniform sampler2D asphalt : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D asphalt_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D beton : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D beton_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D schotter : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D schotter_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D matsch : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D matsch_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D gras : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D gras_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D spur : filter_linear_mipmap_anisotropic, repeat_enable; // Wolken, Platzer, Kratzer
uniform float platte = 5.0; // Kantenlänge der Betonplatten

varying vec3 p;

void vertex() {
	p = VERTEX;
}

float hash(vec2 q) {
	q = fract(q * vec2(0.1031, 0.1030));
	q += dot(q, q.yx + 33.33);
	return fract((q.x + q.y) * q.x);
}

float lum(vec3 c) {
	return dot(c, vec3(0.3, 0.6, 0.1));
}

void fragment() {
	vec2 u = p.xz;
	vec2 k = (u - feld.xy) / feld.zw;
	vec3 wolke = vec3(texture(spur, u / 41.0).r, texture(spur, u / 9.3 + 0.37).r, texture(spur, u / 2.7).r);
	vec2 zitter = (vec2(wolke.z, texture(spur, u / 2.3 + 0.5).r) - 0.5) * 0.5;
	vec4 a = texture(karte_a, k + zitter / feld.zw);
	vec4 b = texture(karte_b, k);
	vec4 b2 = texture(karte_b, k + zitter * 0.5 / feld.zw);
	float nah = 1.0 - smoothstep(25.0, 90.0, length(VERTEX));

	float w_a = smoothstep(0.42, 0.58, a.r);
	float w_b = smoothstep(0.46, 0.54, texture(karte_a, k + zitter * 0.12 / feld.zw).g);
	vec3 farbe = vec3(0.0);
	vec2 n = vec2(0.0);
	float rauh = 0.9;
	float ao = 1.0;
	float fest = max(w_a, w_b);

	// Natürlicher Grund: Gras, Schotter, Matsch greifen über ihre Höhe ineinander
	if (fest < 0.999) {
		vec3 g = texture(gras, u / 2.6).rgb;
		vec3 g2 = texture(gras, u / 7.9 + 0.3).rgb;
		g = mix(g, g2, 0.4);
		float trocken = smoothstep(0.25, 0.85, texture(spur, u / 187.0 + 0.2).r * 0.55 + mix(0.5, wolke.x, 0.35 + 0.65 * nah) * 0.25 + mix(0.5, wolke.y, nah) * 0.2);
		g *= mix(vec3(0.42, 0.60, 0.33), vec3(0.62, 0.66, 0.41), trocken);
		farbe = g * (0.7 + 0.5 * mix(0.5, wolke.y, nah));
		n = (texture(gras_n, u / 2.6).rg * 2.0 - 1.0) * 0.9;
		float w_s = a.b;
		if (w_s > 0.01) {
			vec3 s = texture(schotter, u / 3.1).rgb;
			float h = lum(s);
			float w = smoothstep(0.35, 0.62, w_s + (h - 0.2) * 0.9);
			s = mix(vec3(h), s, 0.25) * mix(vec3(1.75, 1.68, 1.52), vec3(1.15, 1.06, 0.90), wolke.y * 0.8);
			farbe = mix(farbe, s, w);
			n = mix(n, texture(schotter_n, u / 3.1).rg * 2.0 - 1.0, w);
		}
		float w_m = a.a;
		if (w_m > 0.01) {
			vec3 m = texture(matsch, u / 2.8).rgb;
			float h = lum(m);
			float w = smoothstep(0.30, 0.60, w_m + (0.25 - h) * 0.5);
			m = mix(m, texture(matsch, u / 6.7 + 0.21).rgb, 0.35) * mix(0.75, 1.25, wolke.y);
			float tief = clamp(b2.r, 0.0, 1.0);
			m *= mix(1.0, 0.52, tief);
			vec2 mn = (texture(matsch_n, u / 2.8).rg * 2.0 - 1.0) * 1.3;
			// In tiefen Spuren und Senken steht Wasser
			float pf = smoothstep(0.66, 0.78, wolke.y * 0.55 + wolke.x * 0.25 + tief * 0.42 - h * 0.35) * w;
			farbe = mix(farbe, mix(m, m * 0.42, pf), w);
			n = mix(n, mn * (1.0 - pf * 0.96), w);
			rauh = mix(rauh, mix(0.82, 0.05, pf), w);
		} else {
			farbe = mix(farbe, farbe * vec3(0.60, 0.52, 0.42), b2.r * 0.6);
		}
	}
	if (w_a > 0.001) {
		vec3 s = texture(asphalt, u / 3.4).rgb;
		s = mix(s, texture(asphalt, u.yx / 8.3).rgb, 0.35);
		s = vec3(lum(s)) * vec3(1.02, 1.0, 0.97) * (0.78 + 0.5 * wolke.x) ;
		vec2 sn = (texture(asphalt_n, u / 3.4).rg * 2.0 - 1.0) * 0.8;
		// Risse, zum Teil mit Bitumen vergossen
		float riss = smoothstep(0.55, 0.8, texture(spur, u / 5.2 + 0.11).b) * smoothstep(0.45, 0.65, wolke.x);
		s *= 1.0 - 0.45 * riss;
		farbe = mix(farbe, s, w_a);
		n = mix(n, sn, w_a);
		rauh = mix(rauh, 0.88 - 0.12 * wolke.y, w_a);
	}
	if (w_b > 0.001) {
		vec2 z = floor(u / platte);
		vec2 f = u - z * platte;
		float t = hash(z);
		vec2 q = t > 0.5 ? u : u.yx;
		vec3 s = texture(beton, q / 3.1 + t * 7.0).rgb;
		s = vec3(mix(lum(s), 0.42, 0.25)) * vec3(1.0, 0.965, 0.90) * 0.60;
		s *= 0.80 + 0.30 * hash(z + 3.7) ;
		s *= 0.70 + 0.42 * wolke.x + 0.22 * wolke.y;
		vec2 sn = (texture(beton_n, q / 3.1 + t * 7.0).rg * 2.0 - 1.0) * 0.8;
		// Dehnfugen mit Verguss, darin Unkraut
		vec2 r = min(f, platte - f);
		float d = min(r.x, r.y);
		float breit = 0.006 + 0.006 * wolke.z;
		float aa = fwidth(u.x) + fwidth(u.y);
		float fuge = (1.0 - smoothstep(breit, breit + max(aa, 0.006), d)) * clamp(breit * 2.6 / max(aa, 0.001), 0.25, 1.0);
		float dreck = (1.0 - smoothstep(0.0, 0.16 * wolke.y + 0.03, d));
		s *= 1.0 - 0.30 * dreck;
		float gruen = smoothstep(0.60, 0.72, texture(spur, u / 3.3 + 0.7).r) * (1.0 - smoothstep(0.012, 0.05, d + 0.03 * wolke.z));
		s = mix(s, vec3(0.030, 0.029, 0.028), fuge);
		s = mix(s, vec3(0.075, 0.105, 0.030) * (0.6 + wolke.z), gruen * 0.85);
		// abgeplatzte Ecken und Haarrisse
		float platz = smoothstep(0.35, 0.8, texture(spur, u / 4.1).g) * smoothstep(0.7, 0.1, d);
		s = mix(s, s * vec3(0.55, 0.52, 0.47), platz * 0.6);
		float riss = smoothstep(0.5, 0.75, texture(spur, u.yx / 6.1 + t).b) * step(0.62, hash(z + 9.1));
		s *= 1.0 - 0.5 * riss;
		farbe = mix(farbe, s, w_b);
		n = mix(n, sn * (1.0 - fuge), w_b);
		rauh = mix(rauh, 0.86 - 0.14 * wolke.x, w_b);
	}
	if (fest > 0.001) {
		// Ausgebesserte Stellen mit vergossenem Rand
		float fl = b.b;
		float drin = smoothstep(0.32, 0.42, fl) * fest;
		float rand = drin * (1.0 - smoothstep(0.46, 0.56, fl));
		vec3 neu = mix(texture(asphalt, u / 1.9).rgb * mix(0.55, 0.95, wolke.x), farbe * 1.25, w_b * step(0.52, wolke.x));
		farbe = mix(farbe, neu, drin * 0.85);
		farbe = mix(farbe, vec3(0.016), rand * 0.8);
		rauh = mix(rauh, 0.45, rand);
		// Gummi- und Kettenabrieb
		float gummi = smoothstep(0.10, 0.62, b2.r) * (0.15 + 0.75 * wolke.z) * fest;
		farbe = mix(farbe, farbe * 0.26 + vec3(0.004), clamp(gummi, 0.0, 0.88));
		rauh = mix(rauh, 0.62, gummi * 0.6);
		// Öl
		float oel = smoothstep(0.22, 0.62, b2.g + (wolke.z - 0.5) * 0.35) * fest;
		farbe = mix(farbe, vec3(0.017, 0.015, 0.013), oel * 0.82);
		rauh = mix(rauh, 0.26 + 0.3 * wolke.z, oel * 0.8);
		n *= 1.0 - 0.6 * oel;
		// Erde, die von den Fahrzeugen auf die Fläche getragen wurde
		float erde = clamp(a.a + a.b * 0.6, 0.0, 1.0) * 1.2 + smoothstep(0.62, 0.85, wolke.y + wolke.x * 0.25) * 0.35;
		farbe = mix(farbe, vec3(0.150, 0.112, 0.070) * (0.6 + 0.7 * wolke.z), clamp(erde, 0.0, 1.0) * 0.55 * smoothstep(0.25, 0.6, wolke.z + erde * 0.4));
	}
	ALBEDO = farbe;
	ROUGHNESS = rauh;
	SPECULAR = 0.4;
	AO = ao;
	n *= mix(0.35, 1.0, nah);
	NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(normalize(vec3(n.x, 1.0, -n.y)), 0.0)).xyz + NORMAL - (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
}
