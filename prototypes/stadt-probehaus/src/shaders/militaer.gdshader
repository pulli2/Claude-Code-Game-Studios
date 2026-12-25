shader_type spatial;
render_mode cull_back;
// Militärfahrzeuge: Flecktarn aus Raumrauschen, Kantenabrieb, Staub, Schlamm, Ablaufspuren. Gerechnet in Bauteilkoordinaten,
// daher ohne Texturnähte; die UV trägt nur die gebackene Verschattung.

uniform vec3 grund : source_color = vec3(0.12, 0.15, 0.08);
uniform vec3 fleck_a : source_color = vec3(0.10, 0.065, 0.04);
uniform vec3 fleck_b : source_color = vec3(0.022, 0.024, 0.022);
uniform float tarn = 0.0;
uniform float metall = 0.0;
uniform float rauh = 0.62;
uniform float abrieb = 1.0;
uniform float staub = 1.0;
uniform float fein = 2.2; // Wiederholungen der Feinstruktur je Meter
uniform float tiefe = 0.35;
uniform vec3 blank : source_color = vec3(0.26, 0.25, 0.23);
uniform vec3 staubfarbe : source_color = vec3(0.30, 0.25, 0.17);
uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_grob : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform sampler3D t_fleck : filter_linear_mipmap, repeat_enable;
uniform sampler2D t_ao : hint_default_white, filter_linear_mipmap_anisotropic;
instance uniform float hoehe = 0.0;   // Höhe des Bauteilursprungs über dem Boden
instance uniform float dreck = 0.0;   // 1 = Laufwerk, rundum staubig
instance uniform float versatz = 0.0; // anderes Fleckbild je Fahrzeug

varying vec3 p;
varying vec3 n;

void vertex() {
	p = VERTEX;
	n = NORMAL;
}

vec3 tri(sampler2D t, vec3 q, vec3 w) {
	return texture(t, q.zy).rgb * w.x + texture(t, q.xz).rgb * w.y + texture(t, q.xy).rgb * w.z;
}

void fragment() {
	vec3 w = pow(abs(normalize(n)), vec3(4.0));
	w /= w.x + w.y + w.z;
	float h = p.y + hoehe;
	vec3 q = p + vec3(0.0, hoehe, 0.0) + versatz * vec3(3.1, 1.7, 5.3);
	vec3 grob = tri(t_grob, q * 0.55, w);
	float g = grob.r;
	float g2 = tri(t_grob, q * 2.7 + 0.37, w).r;
	vec3 farbe = grund * mix(0.86, 1.14, COLOR.g);
	if (tarn > 0.5) {
		float a = texture(t_fleck, q * vec3(0.20, 0.27, 0.17)).r + (g2 - 0.5) * 0.012;
		float b = texture(t_fleck, q * vec3(0.23, 0.30, 0.19) + vec3(0.43, 0.21, 0.67)).r + (g2 - 0.5) * 0.012;
		float weich = max(fwidth(a), 0.004);
		farbe = mix(farbe, fleck_a, smoothstep(0.545 - weich, 0.545 + weich, a));
		farbe = mix(farbe, fleck_b, smoothstep(0.585 - weich, 0.585 + weich, b));
	}
	farbe *= mix(0.80, 1.18, g);
	// Sonne bleicht Oberseiten, Regen zieht Schlieren an den Seiten
	float oben = clamp(normalize(n).y, 0.0, 1.0);
	farbe = mix(farbe, farbe * 1.22 + 0.006, oben * 0.45);
	float schliere = texture(t_grob, vec2((p.x + p.z) * 3.1, h * 0.16)).r;
	farbe *= 1.0 - (1.0 - w.y) * smoothstep(0.52, 0.72, schliere) * 0.16;
	float ao = mix(1.0, texture(t_ao, UV).r, COLOR.b);
	float r = rauh + (g - 0.5) * 0.22;
	float m = metall;
	// Abrieb: Kanten verlieren Lack, wo das Rauschen es zulässt
	float kante = COLOR.r * abrieb * smoothstep(0.50, 0.72, g2 * 0.6 + g * 0.5);
	farbe = mix(farbe, blank, kante * 0.75);
	m = mix(m, 0.75, kante * 0.7);
	r = mix(r, 0.42, kante * 0.6);
	// Staub liegt in Winkeln und auf flachen Stellen, Schlamm unten
	float winkel = 1.0 - smoothstep(0.25, 0.85, ao);
	float s = staub * (oben * 0.24 + winkel * 0.34) * smoothstep(0.28, 0.75, g);
	float unten = staub * smoothstep(1.35, 0.35, h + (g - 0.5) * 0.9);
	s = clamp(max(s, unten * 0.62 * smoothstep(0.25, 0.6, g2 * 0.5 + g * 0.6)) + dreck * staub * 0.42 * smoothstep(0.3, 0.7, g2), 0.0, 0.85);
	farbe = mix(farbe, staubfarbe * mix(0.62, 1.05, g2), s);
	r = mix(r, 0.93, s);
	m = mix(m, 0.0, s);
	ALBEDO = farbe * mix(1.0, ao, 0.35);
	METALLIC = m;
	ROUGHNESS = clamp(r, 0.05, 1.0);
	SPECULAR = 0.42;
	AO = ao;
	AO_LIGHT_AFFECT = 0.25;
	// Feinstruktur des Tarnlacks (Spritznebel, Sand)
	vec3 d = (tri(t_nor, q * fein, w) - 0.5) * 2.0;
	vec3 nn = normalize(n + (vec3(d.x, d.y, d.x) - normalize(n) * dot(vec3(d.x, d.y, d.x), normalize(n))) * tiefe * 0.35 * (1.0 + s));
	NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(nn, 0.0)).xyz);
}
