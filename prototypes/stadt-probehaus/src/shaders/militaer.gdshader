shader_type spatial;
render_mode cull_back;
// Militärfahrzeuge: Flecktarn aus Raumrauschen, Kantenabrieb, Staub, Schlamm, Ablaufspuren. Gerechnet in Bauteilkoordinaten,
// daher ohne Texturnähte; die UV trägt nur die gebackene Verschattung.

uniform vec3 grund : source_color = vec3(0.12, 0.15, 0.08);
uniform vec3 fleck_a : source_color = vec3(0.10, 0.065, 0.04);
uniform vec3 fleck_b : source_color = vec3(0.022, 0.024, 0.022);
uniform float tarn = 0.0;
uniform float tarngroesse = 1.0; // größer = kleinere Flecken (Uniformen)
uniform float metall = 0.0;
uniform float rauh = 0.62;
uniform float abrieb = 1.0;
uniform float staub = 1.0;
uniform float fein = 2.2; // Wiederholungen der Feinstruktur je Meter
uniform float tiefe = 0.35;
uniform vec3 blank : source_color = vec3(0.26, 0.25, 0.23);
uniform vec3 staubfarbe : source_color = vec3(0.30, 0.25, 0.17);
uniform vec3 rost : source_color = vec3(0.20, 0.082, 0.030);
uniform float rostig = 0.6;
uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_grob : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform sampler3D t_fleck : filter_linear_mipmap, repeat_enable;
uniform sampler2D t_ao : hint_default_white, filter_linear_mipmap_anisotropic;
instance uniform float hoehe : instance_index(1) = 0.0;   // Höhe des Bauteilursprungs über dem Boden
instance uniform float dreck : instance_index(2) = 0.0;   // 1 = Laufwerk, rundum staubig
instance uniform float versatz : instance_index(0) = 0.0; // anderes Fleckbild je Fahrzeug

varying vec3 p;
varying vec3 n;

void vertex() {
	p = VERTEX;
	n = NORMAL;
}

vec3 tri(vec3 q, vec3 w) {
	return texture(t_grob, q.zy).rgb * w.x + texture(t_grob, q.xz).rgb * w.y + texture(t_grob, q.xy).rgb * w.z;
}

vec3 tri_n(vec3 q, vec3 w) {
	return texture(t_nor, q.zy).rgb * w.x + texture(t_nor, q.xz).rgb * w.y + texture(t_nor, q.xy).rgb * w.z;
}

void fragment() {
	vec3 w = pow(abs(normalize(n)), vec3(4.0));
	w /= w.x + w.y + w.z;
	float h = p.y + hoehe;
	vec3 q = p + vec3(0.0, hoehe, 0.0) + versatz * vec3(3.1, 1.7, 5.3);
	// Abnutzungskarte: Rot = Wolken, Grün = feine Platzer, Blau = Kratzer, alle 0..1 gleichverteilt
	vec3 gr = tri(q * 0.31, w);
	vec3 fn = tri(q * 1.35 + 0.37, w);
	float g = gr.r;
	float g2 = fn.g;
	vec3 farbe = grund * mix(0.86, 1.14, COLOR.g);
	if (tarn > 0.5) {
		float a = texture(t_fleck, q * tarngroesse * vec3(0.20, 0.27, 0.17)).r + (fn.r - 0.5) * 0.010;
		float b = texture(t_fleck, q * tarngroesse * vec3(0.23, 0.30, 0.19) + vec3(0.43, 0.21, 0.67)).r + (fn.r - 0.5) * 0.010;
		float weich = max(fwidth(a), 0.004);
		farbe = mix(farbe, fleck_a, smoothstep(0.545 - weich, 0.545 + weich, a));
		farbe = mix(farbe, fleck_b, smoothstep(0.585 - weich, 0.585 + weich, b));
	}
	farbe *= mix(0.78, 1.20, g) * mix(0.93, 1.07, fn.r);
	// Sonne bleicht Oberseiten, Regen zieht Schlieren an den Seiten
	float oben = clamp(normalize(n).y, 0.0, 1.0);
	farbe = mix(farbe, farbe * 1.22 + 0.006, oben * 0.45);
	float schliere = texture(t_grob, vec2((p.x + p.z) * 1.9, h * 0.07)).r;
	farbe *= 1.0 - (1.0 - w.y) * smoothstep(0.55, 0.95, schliere) * 0.26;
	float ao = mix(1.0, texture(t_ao, UV).r, COLOR.b);
	float r = rauh + (g - 0.5) * 0.16 + (fn.r - 0.5) * 0.10;
	float m = metall;
	// Abrieb: Kanten verlieren Lack, wo das Rauschen es zulässt
	float kante = COLOR.r * abrieb * smoothstep(0.42, 0.62, g2 * 0.6 + g * 0.4);
	farbe = mix(farbe, blank, kante * 0.6);
	m = mix(m, 0.75, kante * 0.7);
	r = mix(r, 0.42, kante * 0.6);
	// Lackplatzer und Kratzer auf der Fläche: dunkle Grundierung, darin Rost, darunter Rostfahnen
	float lack = min(abrieb, 1.0) * (1.0 - metall);
	float pl = tri(q * 2.6 + 0.19, w).g;
	float schwelle = 1.0 - 0.035 * smoothstep(0.5, 0.95, g) - 0.13 * COLOR.r - 0.012 * smoothstep(1.3, 0.5, h);
	float platz = smoothstep(schwelle, schwelle + 0.008, pl) * lack;
	float kratz = fn.b * smoothstep(0.35, 0.8, g) * lack;
	farbe = mix(farbe, farbe * 1.9 + 0.015, kratz * 0.55);
	farbe = mix(farbe, mix(vec3(0.050, 0.036, 0.028), rost, smoothstep(schwelle + 0.006, schwelle + 0.03, pl) * rostig), platz * 0.9);
	r = mix(r, 0.86, platz);
	float fahne = smoothstep(0.70, 1.0, texture(t_grob, vec2((q.x + q.z) * 2.3 + 0.3, h * 0.09 + 0.4)).r) * smoothstep(0.45, 0.8, tri(q * 0.43 + 0.7, w).r);
	farbe = mix(farbe, rost * 0.7, fahne * (1.0 - w.y) * rostig * lack * 0.5);
	// Staub liegt in Winkeln und auf flachen Stellen, Schlamm unten
	float winkel = 1.0 - smoothstep(0.25, 0.85, ao);
	float s = staub * (oben * 0.24 + winkel * 0.34) * mix(0.35, 1.25, g);
	float unten = staub * smoothstep(1.35, 0.35, h + (g - 0.5) * 0.9);
	s = clamp(max(s, unten * 0.62 * mix(0.35, 1.1, fn.r * 0.6 + g * 0.4)) + dreck * staub * 0.42 * mix(0.4, 1.2, fn.r), 0.0, 0.85);
	farbe = mix(farbe, staubfarbe * mix(0.60, 1.08, fn.r), s);
	r = mix(r, 0.93, s);
	m = mix(m, 0.0, s);
	ALBEDO = farbe * mix(1.0, ao, 0.35);
	METALLIC = m;
	ROUGHNESS = clamp(r, 0.05, 1.0);
	SPECULAR = 0.42;
	AO = ao;
	AO_LIGHT_AFFECT = 0.25;
	// Feinstruktur des Tarnlacks (Spritznebel, Sand)
	vec3 d = (tri_n(q * fein, w) - 0.5) * 2.0;
	vec3 nn = normalize(n + (vec3(d.x, d.y, d.x) - normalize(n) * dot(vec3(d.x, d.y, d.x), normalize(n))) * tiefe * 0.35 * (1.0 + s));
	NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(nn, 0.0)).xyz);
}
