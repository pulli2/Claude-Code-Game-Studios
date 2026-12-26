shader_type spatial;
render_mode cull_back;
// Gebäude und Anlagen des Stützpunkts: PBR-Textur je Hauptrichtung in Metern (ohne UV-Nähte), dazu Schmutz am Sockel,
// Wasserläufe, Rostfahnen, Moos und abgestoßene Kanten. Die UV trägt nur die gebackene Verschattung.

uniform sampler2D t_diff : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_arm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_spur : filter_linear_mipmap_anisotropic, repeat_enable; // Abnutzungskarte: Wolken, Platzer, Kratzer
uniform sampler2D t_ao : hint_default_white, filter_linear_mipmap_anisotropic;
uniform vec3 ton : source_color = vec3(1.0);
uniform float satt = 1.0;        // 0 = nur Helligkeit der Textur, gefärbt mit ton
uniform float mittel = 1.0;      // mittlere Helligkeit der Textur, damit ton die wirkliche Farbe ist
uniform float kachel = 2.0;      // Kantenlänge der Textur in m
uniform float dreh_oben = 0.0;   // 1 = auf Dächern um 90 Grad gedreht
uniform float dreh_seite = 0.0;  // 1 = an Wänden um 90 Grad gedreht
uniform float relief = 1.0;
uniform float rauh = 1.0;
uniform float metall = 0.0;
uniform float schmutz = 1.0;
uniform float rost_menge = 0.0;
uniform float moos = 0.0;
uniform float abrieb = 0.0;
uniform float hoehe = 0.0;       // Unterkante des Bauteils über dem Boden
uniform vec3 blank : source_color = vec3(0.34, 0.33, 0.31);
uniform vec3 rostfarbe : source_color = vec3(0.24, 0.10, 0.04);
instance uniform float versatz : instance_index(0) = 0.0;

varying vec3 p;
varying vec3 n;

void vertex() {
	p = VERTEX;
	n = NORMAL;
}

void fragment() {
	vec3 a = abs(n);
	vec3 q = p + versatz * vec3(3.1, 0.0, 5.3);
	vec2 uv;
	vec3 tu;
	vec3 tv;
	bool oben = a.y > 0.72;
	if (oben) {
		uv = dreh_oben > 0.5 ? vec2(q.z, q.x) : vec2(q.x, q.z);
		tu = dreh_oben > 0.5 ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0);
		tv = dreh_oben > 0.5 ? vec3(-1.0, 0.0, 0.0) : vec3(0.0, 0.0, -1.0);
	} else {
		bool seite = a.x > a.z;
		uv = vec2(seite ? q.z : q.x, -q.y);
		tu = seite ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0);
		tv = vec3(0.0, 1.0, 0.0);
		if (dreh_seite > 0.5) {
			uv = vec2(q.y, uv.x);
			vec3 t = tu;
			tu = vec3(0.0, 1.0, 0.0);
			tv = -t;
		}
	}
	// Ableitungen aus der stetigen Lage, sonst flimmert die Naht zwischen zwei Richtungen
	vec3 qx = dFdx(p);
	vec3 qy = dFdy(p);
	vec2 dx = vec2(dot(qx, tu), dot(qx, tv)) / kachel;
	vec2 dy = vec2(dot(qy, tu), dot(qy, tv)) / kachel;
	vec2 t = uv / kachel;
	vec3 d = textureGrad(t_diff, t, dx, dy).rgb;
	vec3 nr = textureGrad(t_nor, t, dx, dy).rgb * 2.0 - 1.0;
	vec3 arm = textureGrad(t_arm, t, dx, dy).rgb;
	vec3 gross = textureGrad(t_spur, uv * 0.071 + 0.31, dx * kachel * 0.071, dy * kachel * 0.071).rgb;
	vec3 fein = textureGrad(t_spur, uv * 0.43 + 0.13, dx * kachel * 0.43, dy * kachel * 0.43).rgb;
	float korn = textureGrad(t_spur, uv * 1.7 + 0.57, dx * kachel * 1.7, dy * kachel * 1.7).g;
	float h = p.y + hoehe;
	vec3 farbe = mix(vec3(dot(d, vec3(0.30, 0.59, 0.11))), d, satt) / mittel * ton * mix(0.90, 1.10, COLOR.g);
	farbe *= mix(0.80, 1.16, gross.r) * mix(0.94, 1.06, fein.r);
	float r = arm.g * rauh;
	farbe = min(farbe, vec3(0.88));
	float m = max(metall, arm.b * metall);
	float ao = mix(1.0, max(texture(t_ao, UV).r, 0.22), COLOR.b);
	float lauf = 0.0;
	if (!oben) {
		float s = uv.x;
		if (dreh_seite > 0.5) {
			s = uv.y;
		}
		lauf = smoothstep(0.52, 1.0, texture(t_spur, vec2(s * 0.55, p.y * 0.035)).r);
		farbe *= 1.0 - lauf * 0.34 * schmutz;
		float rl = smoothstep(0.72, 1.0, texture(t_spur, vec2(s * 0.83 + 0.4, p.y * 0.05 + 0.2)).g) * smoothstep(0.35, 0.9, gross.r);
		farbe = mix(farbe, rostfarbe * 0.8, rl * rost_menge * 0.75);
		// Spritzwasser und Erde am Sockel
		float sockel = smoothstep(0.85, 0.05, h + (gross.r - 0.5) * 0.7 + (fein.r - 0.5) * 0.25) * step(-0.05, h);
		farbe = mix(farbe, farbe * vec3(0.52, 0.45, 0.36) + vec3(0.012, 0.009, 0.005), sockel * schmutz * 0.85);
		r = mix(r, 0.95, sockel * schmutz * 0.7);
		farbe = mix(farbe, vec3(0.055, 0.072, 0.026), smoothstep(0.55, 0.0, h) * smoothstep(0.55, 0.85, fein.g) * moos * 0.7);
	} else {
		float fl = smoothstep(0.50, 0.95, gross.r * 0.6 + fein.r * 0.4);
		farbe = mix(farbe, farbe * vec3(0.60, 0.56, 0.50), fl * 0.55 * schmutz);
		farbe = mix(farbe, vec3(0.060, 0.076, 0.030), smoothstep(0.78, 0.97, fein.g * 0.7 + gross.r * 0.3) * moos);
	}
	// Schmutz sammelt sich in Winkeln
	farbe *= mix(1.0, mix(0.55, 1.0, smoothstep(0.15, 0.85, ao)), 0.7 * schmutz);
	// abgestoßene Kanten und Platzer im Lack
	float kante = smoothstep(0.35, 0.65, korn * 0.6 + 0.4 * gross.r) * COLOR.r * abrieb;
	float platz = smoothstep(0.990 - 0.045 * gross.r, 0.997 - 0.045 * gross.r, korn) * min(abrieb, 1.0);
	farbe = mix(farbe, mix(blank, rostfarbe, smoothstep(0.3, 0.9, gross.r) * min(rost_menge * 1.5, 1.0)), max(kante * 0.8, platz * 0.85));
	r = mix(r, 0.75, platz);
	ALBEDO = farbe * mix(1.0, ao, 0.30);
	ROUGHNESS = clamp(r + (gross.r - 0.5) * 0.12, 0.05, 1.0);
	METALLIC = m * (1.0 - platz) * (1.0 - 0.5 * lauf);
	SPECULAR = 0.42;
	AO = ao * mix(1.0, arm.r, 0.8);
	AO_LIGHT_AFFECT = 0.2;
	vec3 nn = normalize(n + (tu * nr.x + tv * nr.y) * relief);
	NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(nn, 0.0)).xyz);
}
