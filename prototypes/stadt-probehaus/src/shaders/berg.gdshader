shader_type spatial;
render_mode diffuse_burley;
// Berge: Höhe aus der Textur, Beläge nach Höhe, Steigung und Masken. Alles im Raum der Szene berge (x, Höhe, z), die ganze Szene darf gedreht stehen.
// maske: R präparierte Piste, G Wald, B Bahntrasse, A Verschattung. seite: Abstand quer zur Pistenmitte in m.
uniform sampler2D hoehen : filter_linear, repeat_disable;
uniform sampler2D normalen : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D maske : filter_linear_mipmap, repeat_disable;
uniform sampler2D seite : filter_linear, repeat_disable;
uniform vec2 ursprung;
uniform vec2 punkte; // Rasterpunkte je Achse
uniform float raster = 2.0;
uniform float grenze = 56.0;
uniform bool piste = true;
uniform sampler2D schnee_bild : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D schnee_nor : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D tritt_bild : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D tritt_nor : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D fels_bild : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D fels_nor : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D wiese_bild : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D wiese_nor : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D streu_bild : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D streu_nor : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D flecken : repeat_enable, filter_linear_mipmap;
instance uniform vec2 versatz;
varying vec3 ort;

vec2 feld(vec2 p) {
	return ((p - ursprung) / raster + 0.5) / punkte;
}

void vertex() {
	vec2 p = VERTEX.xz + versatz;
	float h = textureLod(hoehen, feld(p), 0.0).r;
	ort = vec3(p.x, h, p.y);
	VERTEX = vec3(VERTEX.x, h - UV.y, VERTEX.z); // UV.y: Schürze am Kachelrand
	NORMAL = normalize(textureLod(normalen, feld(p), 0.0).rgb);
}

float hell(vec3 c) { return dot(c, vec3(0.3, 0.59, 0.11)); }

void fragment() {
	vec2 u = feld(ort.xz);
	vec3 n = normalize(texture(normalen, u).rgb);
	vec4 m = texture(maske, u);
	float weit = length(VERTEX);
	float nah = 1.0 - smoothstep(25.0, 160.0, weit);
	float gross = texture(flecken, ort.xz * 0.0031).r;
	float mittel = texture(flecken, ort.xz * 0.017).r;
	float klein = texture(flecken, ort.xz * 0.13 + ort.y * 0.02).r;

	// Fels: drei Ebenen, zwei Maßstäbe, entfärbt
	vec3 g = pow(abs(n), vec3(5.0));
	g /= g.x + g.y + g.z;
	vec3 fb = vec3(0.0);
	vec3 fn = vec3(0.0);
	float s1 = 1.0 / 7.0, s2 = 1.0 / 43.0;
	vec3 b1 = texture(fels_bild, ort.zy * vec2(1, -1) * s1).rgb * g.x + texture(fels_bild, ort.xz * s1).rgb * g.y + texture(fels_bild, ort.xy * vec2(1, -1) * s1).rgb * g.z;
	vec3 b2 = texture(fels_bild, ort.zy * vec2(1, -1) * s2 + 0.3).rgb * g.x + texture(fels_bild, ort.xz * s2 + 0.3).rgb * g.y + texture(fels_bild, ort.xy * vec2(1, -1) * s2 + 0.3).rgb * g.z;
	fb = mix(b2, b1, 0.25 + 0.4 * nah);
	vec2 tx = mix(texture(fels_nor, ort.zy * vec2(1, -1) * s2 + 0.3).rg, texture(fels_nor, ort.zy * vec2(1, -1) * s1).rg, 0.3 + 0.35 * nah) * 2.0 - 1.0;
	vec2 ty = mix(texture(fels_nor, ort.xz * s2 + 0.3).rg, texture(fels_nor, ort.xz * s1).rg, 0.3 + 0.35 * nah) * 2.0 - 1.0;
	vec2 tz = mix(texture(fels_nor, ort.xy * vec2(1, -1) * s2 + 0.3).rg, texture(fels_nor, ort.xy * vec2(1, -1) * s1).rg, 0.3 + 0.35 * nah) * 2.0 - 1.0;
	fn = normalize(n + (vec3(0, tx.y, tx.x) * g.x + vec3(ty.x, 0, -ty.y) * g.y + vec3(tz.x, tz.y, 0) * g.z) * 1.5);
	float fh = hell(fb);
	vec3 fels = mix(vec3(fh), fb, 0.30) * vec3(1.55, 1.58, 1.66) * mix(0.75, 1.25, gross) + 0.012;

	// Boden unter der Schneegrenze: Wiese, im Wald Nadelstreu
	vec3 wi = mix(texture(wiese_bild, ort.xz / 2.1).rgb, texture(wiese_bild, ort.xz / 9.7).rgb, 0.45) * vec3(0.42, 0.52, 0.27);
	vec3 na = texture(streu_bild, ort.xz / 2.3).rgb * vec3(0.44, 0.40, 0.33);
	float w = smoothstep(0.25, 0.65, m.g + (mittel - 0.5) * 0.6);
	vec3 boden = mix(wi, na, w) * mix(0.8, 1.2, mittel);
	vec2 bn = mix(texture(wiese_nor, ort.xz / 2.1).rg, texture(streu_nor, ort.xz / 2.3).rg, w) * 2.0 - 1.0;
	vec3 bodn = normalize(n + vec3(bn.x, 0, -bn.y) * 0.9 * nah);
	float steil = 1.0 - smoothstep(0.68, 0.80, n.y + (fh - 0.12) * 0.7 + (klein - 0.5) * 0.12);
	vec3 farbe = mix(boden, fels, steil);
	vec3 nn = normalize(mix(bodn, fn, steil));
	float rau = mix(0.95, 0.82, steil);

	// Schnee: ab der Grenze, auf flacheren Stellen und Felsbändern
	float hoch = smoothstep(-14.0, 20.0, ort.y - grenze + (mittel - 0.5) * 26.0 + (klein - 0.5) * 16.0 + (n.y - 0.9) * 30.0);
	float halt = smoothstep(0.56, 0.74, mix(n.y, fn.y, 0.55) + (fh - 0.13) * 0.55 + (mittel - 0.5) * 0.16 + (gross - 0.5) * 0.10);
	halt = mix(halt, 1.0, smoothstep(0.80, 0.90, n.y));
	float decke = hoch * halt * (1.0 - 0.35 * w * (1.0 - smoothstep(0.35, 0.6, klein + hoch * 0.25)));
	float pr = piste ? smoothstep(0.35, 0.65, m.r) * hoch : 0.0;
	decke = max(decke, pr);
	vec2 dreh = mat2(vec2(0.84, 0.54), vec2(-0.54, 0.84)) * ort.xz;
	vec2 sn = (texture(schnee_nor, ort.xz / 3.2).rg * 2.0 - 1.0) * 0.55 * nah + (texture(schnee_nor, dreh / 11.0).rg * 2.0 - 1.0) * 0.7;
	float sl = hell(texture(schnee_bild, ort.xz / 3.2).rgb) / 0.42;
	// Dorfplatz und Bergstation: festgetreten
	vec2 a = abs(ort.xz - vec2(0.0, 14.0)) - vec2(74.0, 58.0);
	vec2 b = abs(ort.xz - vec2(104.0, -770.0)) - vec2(42.0, 30.0);
	float platz = piste ? 1.0 - smoothstep(-6.0, 5.0, min(max(a.x, a.y), max(b.x, b.y)) + (mittel - 0.5) * 14.0) : 0.0;
	platz *= 1.0 - pr;
	vec2 tn = texture(tritt_nor, ort.xz / 2.6).rg * 2.0 - 1.0;
	vec2 tn2 = texture(tritt_nor, dreh.yx / 2.9 + 0.4).rg * 2.0 - 1.0;
	float tw = smoothstep(0.42, 0.58, klein);
	sn = mix(sn, mix(tn, tn2, tw) * 1.1 * nah, platz);
	sl = mix(sl, hell(mix(texture(tritt_bild, ort.xz / 2.6).rgb, texture(tritt_bild, dreh.yx / 2.9 + 0.4).rgb, tw)) / 0.50, platz);
	vec3 schneen = normalize(n + vec3(sn.x, 0, -sn.y) * 0.55);
	if (pr > 0.01) { // Rillen der Pistenraupe, alle 4,6 m eine Naht zwischen zwei Bahnen
		float q = texture(seite, u).r;
		vec2 quer = vec2(dFdx(q), dFdy(q));
		vec2 e = vec2(1.0 / punkte.x, 0.0);
		vec2 grad = vec2(texture(seite, u + e.xy).r - texture(seite, u - e.xy).r, texture(seite, u + e.yx).r - texture(seite, u - e.yx).r);
		float gl = length(grad);
		grad = gl > 0.001 && gl < 12.0 ? grad / gl : vec2(0.0);
		float breite = fwidth(q);
		float rille = cos(q * 6.2832 / 0.075) * (1.0 - smoothstep(0.012, 0.04, breite));
		float bahn = fract(q / 4.6 + 0.5) - 0.5;
		float naht = exp(-pow(bahn * 4.6 / 0.10, 2.0)) * (1.0 - smoothstep(0.1, 0.6, breite));
		float fahrt = floor(q / 4.6 + 0.5);
		float ton = 0.97 + 0.05 * fract(sin(fahrt * 12.9) * 43.7); // jede Bahn andersherum gewalzt
		vec3 pn = normalize(n + vec3(grad.x, 0, grad.y) * (rille * 0.42 + sign(bahn) * naht * 0.7) + vec3(sn.x, 0, -sn.y) * 0.10);
		schneen = normalize(mix(schneen, pn, pr));
		sl = mix(sl, ton - 0.05 * (0.5 - 0.5 * sin(q * 6.2832 / 0.075)) * (1.0 - smoothstep(0.012, 0.04, breite)) - naht * 0.06, pr);
	}
	vec3 schnee = vec3(0.86, 0.885, 0.92) * clamp(mix(1.0, sl, 0.55), 0.72, 1.06) * mix(0.965, 1.02, mittel);
	schnee = mix(schnee, schnee * vec3(0.93, 0.91, 0.88), platz * 0.7);
	schnee = mix(schnee, schnee * vec3(0.80, 0.79, 0.74), w * smoothstep(0.5, 0.75, klein) * nah * 0.8); // Nadeln unter Bäumen
	farbe = mix(farbe, schnee, decke);
	nn = normalize(mix(nn, schneen, decke));
	rau = mix(rau, 0.62, decke);
	// Trasse: Schotterplanum
	float tr = piste ? m.b * (1.0 - decke * 0.55) : 0.0;
	farbe = mix(farbe, fels * 0.9 + 0.03, tr * 0.8);

	ALBEDO = farbe;
	NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(nn, 0.0)).xyz);
	ROUGHNESS = rau;
	SPECULAR = mix(0.28, 0.34, decke);
	// einzelne Kristalle glitzern im Sonnenlicht
	AO = m.a;
	AO_LIGHT_AFFECT = 0.25;
	SSS_STRENGTH = 0.0;
}
