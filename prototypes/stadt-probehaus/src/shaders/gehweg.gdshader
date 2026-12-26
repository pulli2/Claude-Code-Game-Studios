shader_type spatial;
// Gehwege der Innenstadt. UV: x = Meter entlang der Bordsteinkante, y = Abstand zur Kante. INSTANCE_CUSTOM.x wählt das Muster:
// 0 Granitplatten mit dunklen Bändern, 1 Mosaik mit Wellen, 2 Klinker im Fischgrät, 3 Sechseckplatten, 4 Terrazzoplatten im Schachbrett.
// Gemeinsam: Bordstein aus Granit (UV.y < 0,16) und drei Reihen dunkles Kleinpflaster dahinter.
uniform sampler2D t_korn : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_korn_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float naesse = 0.0;
uniform vec3 trocken = vec3(0.0, 0.0, 1.0e6); // Mitte (x, z) und Halbmesser, ab dem die Wege abgetrocknet sind
varying vec3 world;
varying flat float art;
varying float oben;
#include "res://src/shaders/naesse.gdshaderinc"

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	oben = NORMAL.y;
	art = floor(INSTANCE_CUSTOM.x * 8.0 + 0.5);
	TANGENT = vec3(1.0, 0.0, 0.0);
	BINORMAL = vec3(0.0, 0.0, 1.0);
}

// Abstand zur nächsten Fuge (x) und Steinnummer (yz) im rechtwinkligen Verband
vec3 verband(vec2 p, vec2 g, float versatz) {
	float reihe = floor(p.y / g.y);
	vec2 q = vec2(p.x / g.x + versatz * mod(reihe, 2.0), p.y / g.y);
	vec2 k = g * 0.5 - abs(fract(q) - 0.5) * g;
	return vec3(min(k.x, k.y), floor(q));
}

// Fischgrät aus Steinen 2:1, b = Breite
vec3 graet(vec2 p, float b) {
	p /= b;
	vec2 z = floor(p);
	float k = mod(z.x - z.y, 4.0);
	vec2 f = p - z, stein = z, mass = vec2(2.0, 1.0), lage;
	if (k < 0.5) { lage = f; }
	else if (k < 1.5) { lage = f + vec2(1.0, 0.0); stein.x -= 1.0; }
	else if (k < 2.5) { mass = vec2(1.0, 2.0); lage = f + vec2(0.0, 1.0); stein.y -= 1.0; }
	else { mass = vec2(1.0, 2.0); lage = f; }
	vec2 r = min(lage, mass - lage);
	return vec3(min(r.x, r.y) * b, stein + (k > 1.5 ? 0.5 : 0.0));
}

// Sechseck, Schlüsselweite s
vec3 wabe(vec2 p, float s) {
	const vec2 r = vec2(1.0, 1.7320508);
	p /= s;
	vec2 a = mod(p, r) - r * 0.5, b = mod(p - r * 0.5, r) - r * 0.5;
	vec2 g = dot(a, a) < dot(b, b) ? a : b;
	vec2 id = floor((p - g) * vec2(2.0, 1.1547005) + 0.5);
	vec2 q = abs(g);
	return vec3((0.5 - max(q.x, dot(q, vec2(0.5, 0.8660254)))) * s, id);
}

void fragment() {
	vec2 p = world.xz, k = UV; // k: entlang der Kante, von der Kante weg
	float px = max(fwidth(p.x), fwidth(p.y));
	float fern = length(VERTEX);
	float gross = n_rauschen(p * 0.11), mittel = n_rauschen(p * 0.55 + 4.0);
	vec3 c;
	vec3 s; // Fugenabstand und Steinnummer
	float rauh = 0.62, breit = 0.0025, streu = 0.20;
	vec3 fugenton = vec3(0.060, 0.055, 0.048);
	if (k.y < 0.16 || oben < 0.5) { // Bordstein
		s = verband(vec2(k.x, 0.5), vec2(1.0, 1.0), 0.0);
		s.x = min(s.x, 1.0);
		c = vec3(0.36, 0.355, 0.345);
		streu = 0.12;
		breit = 0.004;
	} else if (k.y < 0.48 && art != 5.0) { // Rinne aus Kleinpflaster
		s = verband(vec2(k.x, k.y - 0.16), vec2(0.107, 0.1067), 0.5);
		c = vec3(0.085, 0.087, 0.093);
		streu = 0.42;
		breit = 0.006;
		rauh = 0.50;
	} else if (art < 0.5) {
		float b = abs(fract(k.x / 7.2) - 0.5) * 7.2;
		if (b < 0.225) { s = verband(p, vec2(0.225), 0.0); c = vec3(0.11, 0.113, 0.12); }
		else { s = verband(p, vec2(0.80, 0.40), 0.5); c = vec3(0.36, 0.355, 0.34); }
	} else if (art < 1.5) { // Kalkstein und Basalt, von Hand gelegt
		vec2 w = p + (vec2(n_rauschen(p * 5.0), n_rauschen(p * 5.0 + 9.0)) - 0.5) * 0.035;
		s = verband(w, vec2(0.074), 0.5);
		vec2 m = floor(w / 0.074) * 0.074 - w + 0.037; // je Stein eine Farbe: Wellenlage in der Steinmitte
		vec2 u = k + vec2(0.0, 0.0);
		float welle = fract((u.y + 0.24 * sin(u.x * 2.0944)) / 0.92 + 0.12);
		float rand_ = fwidth(welle) + 0.03;
		float dunkel = smoothstep(0.5 - rand_, 0.5 + rand_, welle + (n_hash(s.yz) - 0.5) * 0.07) * (1.0 - smoothstep(1.0 - rand_, 1.0, welle));
		c = mix(vec3(0.60, 0.57, 0.50), vec3(0.070, 0.072, 0.078), dunkel);
		streu = 0.34;
		breit = 0.0045;
		rauh = 0.46;
	} else if (art < 2.5) {
		float b = abs(fract(k.x / 5.6) - 0.5) * 5.6;
		s = graet(p, 0.105);
		float h = n_hash(s.yz + 3.0);
		c = mix(vec3(0.27, 0.115, 0.070), vec3(0.36, 0.19, 0.115), h);
		if (b < 0.21) { s = verband(p, vec2(0.21, 0.105), 0.5); c = vec3(0.34, 0.32, 0.285); }
		streu = 0.34;
		rauh = 0.74;
	} else if (art < 3.5) {
		s = wabe(p, 0.30);
		float n = mod(s.y + s.z * 3.0, 7.0); // Blüten: eine Mitte, sechs Blätter
		c = n < 0.5 ? vec3(0.44, 0.25, 0.10) : mod(floor((s.y + s.z * 3.0) / 7.0) + s.z, 3.0) < 1.0 ? vec3(0.20, 0.235, 0.25) : vec3(0.43, 0.405, 0.355);
		streu = 0.18;
		rauh = 0.55;
	} else {
		s = verband(p, vec2(0.60), 0.0);
		float n = mod(s.y + s.z, 2.0);
		c = n < 0.5 ? vec3(0.47, 0.435, 0.385) : vec3(0.32, 0.20, 0.165);
		float splitt = n_hash(floor(p * 95.0));
		float nahsp = 1.0 - smoothstep(0.003, 0.012, px);
		c = mix(c, splitt > 0.86 ? vec3(0.62, 0.60, 0.55) : splitt < 0.10 ? vec3(0.09) : c, nahsp * 0.7);
		streu = 0.10;
		rauh = 0.40;
	}
	float klein = 1.0 - smoothstep(0.02, 0.10, px);
	float h = n_hash(s.yz + 7.0), h2 = n_hash(s.yz + 31.0);
	float fuge = (1.0 - smoothstep(breit, breit + max(px, 0.003), s.x)) * (1.0 - smoothstep(0.02, 0.10, px) * 0.8);
	vec2 tu = p / 1.3 + h * 7.0;
	vec2 dx = dFdx(p) / 1.3, dy = dFdy(p) / 1.3;
	float korn = dot(textureGrad(t_korn, tu, dx, dy).rgb, vec3(0.333)), grob = dot(textureLod(t_korn, vec2(0.5), 9.0).rgb, vec3(0.333));
	c *= mix(1.0 - streu, 1.0 + streu, mix(0.5, h, klein)) * clamp(korn / grob, 0.6, 1.4);
	c *= 1.0 + (n_hash(floor(p * 260.0)) - 0.5) * 0.35 * (1.0 - smoothstep(0.001, 0.005, px));
	c *= mix(0.78, 1.08, gross * 0.6 + mittel * 0.4);
	float kaugummi = smoothstep(0.022, 0.016, length(fract(p * 1.7 + n_hash(floor(p * 1.7)) * 0.5) - 0.5) / 1.7) * step(0.86, n_hash(floor(p * 1.7) + 5.0));
	c *= 1.0 - 0.45 * kaugummi * step(0.5, oben);
	c = mix(c, vec3(0.10, 0.085, 0.065), 0.35 * smoothstep(0.55, 0.0, k.y) * smoothstep(0.4, 0.8, mittel)); // Straßenstaub an der Kante
	c = mix(c, fugenton, fuge * 0.62);
	vec3 nm = textureGrad(t_korn_n, tu, dx, dy).rgb;
	nm.xy += (vec2(h, h2) - 0.5) * 0.06 * klein;
	rauh += 0.10 * (h2 - 0.5);
	float nass = naesse * (1.0 - smoothstep(trocken.z, trocken.z + 250.0, distance(p, trocken.xy)));
	vec3 pf = n_pfuetze(p, nass * step(0.5, oben), fuge, 0.25);
	c *= mix(1.0, 0.56, pf.x);
	rauh = mix(mix(rauh, 0.30, pf.x * 0.8), 0.035, pf.y);
	nm = mix(nm, vec3(0.5, 0.5, 1.0), pf.y);
	ALBEDO = c;
	NORMAL_MAP = nm;
	NORMAL_MAP_DEPTH = mix(0.10, 0.75, 1.0 - smoothstep(4.0, 30.0, fern));
	ROUGHNESS = clamp(rauh, 0.03, 1.0);
	SPECULAR = mix(0.42, 0.55, pf.y);
	AO = 1.0 - 0.4 * fuge;
}
