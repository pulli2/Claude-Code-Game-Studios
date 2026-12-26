shader_type spatial;
// Alter Stuck und Werkstein: Texturen dreiseitig aus der Weltlage, Alterung aus Vertexfarben (blender/abnutzung.py).
// COLOR: R Kantenabnutzung, G Verdeckung, B Wasser; reines Weiß = keine Daten, dann nur Rauschen und Flächenlage.
uniform sampler2D t_stein : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D t_stein_n : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D t_haut : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D t_haut_n : hint_normal, filter_linear_mipmap_anisotropic;
uniform vec3 haut : source_color = vec3(0.87, 0.83, 0.74); // Anstrich oder gewachsene Patina
uniform vec3 darunter : source_color = vec3(0.70, 0.66, 0.58); // ältere Farbschicht
uniform vec3 stein : source_color = vec3(0.76, 0.66, 0.50); // blanker Stein im Ausbruch
uniform float anstrich = 1.0; // 1 = gestrichen (blättert), 0 = Naturstein
uniform float korn = 0.0; // Kristalle im Granit
uniform sampler2D t_orn : hint_default_white, filter_linear_mipmap_anisotropic, repeat_disable; // Stuckatlas (UV2): RG Normale, B Tiefen
varying vec3 wp;
varying vec3 wn;

float hash(vec3 p) {
	p = fract(p * vec3(0.1031, 0.1030, 0.0973));
	p += dot(p, p.yxz + 33.33);
	return fract((p.x + p.y) * p.z);
}
float noise(vec3 p) {
	vec3 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
			mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

// Dreiseitige Abfrage: rgb = Farbe, bump = Neigung in Weltachsen.
vec3 drei(sampler2D td, sampler2D tn, vec3 p, vec3 dx, vec3 dy, vec3 w, vec3 s, inout vec3 bump) {
	vec3 c = vec3(0.0);
	if (w.z > 0.01) {
		vec2 u = vec2(p.x * s.z, -p.y), gx = vec2(dx.x * s.z, -dx.y), gy = vec2(dy.x * s.z, -dy.y);
		c += textureGrad(td, u, gx, gy).rgb * w.z;
		vec2 n = textureGrad(tn, u, gx, gy).rg * 2.0 - 1.0;
		bump += w.z * vec3(n.x * s.z, n.y, 0.0);
	}
	if (w.x > 0.01) {
		vec2 u = vec2(-p.z * s.x, -p.y) + 0.37, gx = vec2(-dx.z * s.x, -dx.y), gy = vec2(-dy.z * s.x, -dy.y);
		c += textureGrad(td, u, gx, gy).rgb * w.x;
		vec2 n = textureGrad(tn, u, gx, gy).rg * 2.0 - 1.0;
		bump += w.x * vec3(0.0, n.y, -n.x * s.x);
	}
	if (w.y > 0.01) {
		vec2 u = vec2(p.x, p.z * s.y) + 0.71, gx = vec2(dx.x, dx.z * s.y), gy = vec2(dy.x, dy.z * s.y);
		c += textureGrad(td, u, gx, gy).rgb * w.y;
		vec2 n = textureGrad(tn, u, gx, gy).rg * 2.0 - 1.0;
		bump += w.y * vec3(n.x, 0.0, -n.y * s.y);
	}
	return c;
}

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 n = normalize(wn), dx = dFdx(wp), dy = dFdy(wp);
	float weit = length(fwidth(wp)); // Meter je Bildpunkt
	vec3 w = pow(abs(n), vec3(6.0));
	w /= w.x + w.y + w.z;
	vec3 s = sign(n + 0.0001);
	float daten = step(COLOR.r + COLOR.g + COLOR.b, 2.9);
	float oben = smoothstep(0.35, 0.8, n.y), unten = smoothstep(0.2, 0.8, -n.y), wand = 1.0 - max(oben, unten);
	vec3 alt = mix(vec3(0.10, 0.18, oben * 0.4), COLOR.rgb, daten);

	vec3 o = texture(t_orn, UV2).rgb;
	alt.g = max(alt.g, smoothstep(0.95, 0.25, o.b) * 0.95);

	float gross = noise(wp * 0.9) * 0.6 + noise(wp * 2.3 + 5.0) * 0.4;
	float mittel = noise(wp * 8.0) * 0.6 + noise(wp * 19.0 + 3.0) * 0.4;
	float fein = noise(wp * 47.0) * 0.55 + noise(wp * 113.0 + 9.0) * 0.45;
	fein = mix(fein, 0.5, smoothstep(0.004, 0.012, weit));

	// Stein und Haut
	vec3 b_s = vec3(0.0), b_h = vec3(0.0);
	vec3 d_s = drei(t_stein, t_stein_n, wp / 1.05, dx / 1.05, dy / 1.05, w, s, b_s);
	vec3 d_h = drei(t_haut, t_haut_n, wp / 1.45 + 0.13, dx / 1.45, dy / 1.45, w, s, b_h);
	float r_s = dot(d_s, vec3(0.333)) / max(dot(textureLod(t_stein, vec2(0.5), 11.0).rgb, vec3(0.333)), 0.02);
	float r_h = dot(d_h, vec3(0.333)) / max(dot(textureLod(t_haut, vec2(0.5), 11.0).rgb, vec3(0.333)), 0.02);

	// Abrieb: erst die ältere Farbschicht, dann der Stein
	float bruch = smoothstep(0.80, 0.90, alt.r);
	float reib = alt.r * 0.95 + (mittel - 0.5) * 0.55 + (fein - 0.5) * 0.45 + (r_h - 1.0) * 0.5;
	float weich = 0.03 + weit * 45.0;
	float blatt = noise(wp * 3.7 + 21.0) * 0.55 + noise(wp * 15.0 + 2.0) * 0.27 + fein * 0.18; // Farbschollen in der Fläche
	float a1 = max(smoothstep(0.52, 0.52 + weich, reib), smoothstep(0.735, 0.735 + weich, blatt + alt.g * 0.05)) * anstrich;
	float a2 = max(max(smoothstep(0.66, 0.66 + weich * mix(5.0, 1.0, anstrich), reib), smoothstep(0.775, 0.775 + weich, blatt) * anstrich), bruch);
	a1 = max(a1, a2);

	vec3 c_h = haut * mix(1.0, r_h, 0.9) * mix(0.90, 1.07, gross);
	c_h = mix(haut * mix(0.72, 1.0, r_s) * mix(0.84, 1.10, gross) * mix(vec3(1.0), vec3(1.03, 1.0, 0.94), mittel), c_h, anstrich);
	vec3 c_s = stein * mix(0.55, 1.0, r_s) * mix(0.94, 1.10, mittel);
	vec3 col = mix(c_h, darunter * mix(1.0, r_h, 0.8) * mix(0.88, 1.05, mittel), a1 * anstrich);
	col = mix(col, c_s, a2);
	float rau = mix(mix(0.86, 0.66, anstrich), 0.93, a2);
	vec3 bump = mix(b_h * 0.9, b_s * 0.9, max(a2, (1.0 - anstrich) * 0.55));

	// Kristalle und Poren
	float nah = 1.0 - smoothstep(0.0008, 0.003, weit);
	float kr = noise(wp * 260.0) * nah + 0.5 * (1.0 - nah);
	col *= mix(1.0, mix(0.45, 1.55, smoothstep(0.25, 0.75, kr)), korn);
	col *= 1.0 - 0.35 * smoothstep(0.74, 0.86, noise(wp * 170.0 + 4.0)) * nah * (1.0 - anstrich * (1.0 - a2));

	// Schmutz in Vertiefungen, Ruß unter Vorsprüngen
	float frisch = 1.0 - 0.55 * a2;
	float tief = smoothstep(0.22, 0.85, alt.g + (mittel - 0.5) * 0.35 + (fein - 0.5) * 0.15);
	col = mix(col, col * vec3(0.40, 0.355, 0.30), tief * 0.72 * frisch);
	float russ = unten * smoothstep(0.0, 1.0, 0.5 + (mittel - 0.5) * 0.45 + (gross - 0.5) * 0.9);
	col = mix(col, col * vec3(0.40, 0.375, 0.35), russ * 0.75 * frisch);

	// Wasserspuren unter Tropfkanten, Spritzwasser am Sockel
	vec3 sp = vec3(wp.x * 10.0, wp.y * 1.1, wp.z * 5.0) + (mittel - 0.5) * vec3(0.9, 0.5, 0.0) + (gross - 0.5) * vec3(1.6, 0.0, 0.0);
	float lauf = noise(sp) * 0.7 + noise(sp * vec3(2.3, 1.6, 2.3) + 8.0) * 0.3;
	lauf = smoothstep(0.50, 0.74, lauf + (gross - 0.5) * 0.35) * wand;
	col = mix(col, col * vec3(0.50, 0.46, 0.40), lauf * (0.12 + 0.55 * alt.b) * frisch * mix(1.0, 0.4, anstrich) * (0.65 + 0.7 * fein));
	float nass = smoothstep(0.85, 0.0, wp.y + (mittel - 0.5) * 0.5 + (gross - 0.5) * 0.6);
	col = mix(col, col * vec3(0.52, 0.47, 0.40), nass * 0.6);

	// Oberseiten: ausgewaschen und hell, Staub im Winkel, wenig Moos
	float regen = oben * alt.b;
	float grau = dot(col, vec3(0.333));
	col = mix(col, vec3(grau) * vec3(1.10, 1.09, 1.05), regen * 0.45);
	col = mix(col, col * vec3(0.46, 0.44, 0.40), oben * smoothstep(0.42, 0.72, mittel * 0.7 + fein * 0.3 + alt.g * 0.35) * 0.75);
	float moos = oben * smoothstep(0.60, 0.74, noise(wp * 5.0 + 40.0) * 0.55 + fein * 0.35 + alt.g * 0.30) * step(1.0, wp.y);
	col = mix(col, vec3(0.085, 0.095, 0.040) * mix(0.6, 1.5, fein), moos * 0.65);
	rau = mix(rau, 0.96, max(max(tief, russ), moos));

	// Schichtdicke der Farbe als kleine Stufe
	float hoch = -(a1 * 0.35 + a2 * 0.9) * mix(0.35, 1.0, anstrich) * 0.0011 - fein * 0.0006 * mix(0.35, 1.0, a2);
	hoch *= 1.0 - smoothstep(0.0015, 0.005, weit);
	vec3 q = cross(dy, n), t = cross(n, dx);
	float det = dot(dx, q);
	vec3 grad = sign(det) * (dFdx(hoch) * q + dFdy(hoch) * t) / max(abs(det), 1e-10);
	grad *= min(1.0, 0.9 / max(length(grad), 1e-4));
	vec2 on = (o.xy * 2.0 - 1.0) * step(0.02, dot(o, vec3(1.0))) * step(dot(o, vec3(1.0)), 2.98); // schwarz oder weiß = kein Atlas
	n = normalize(n + mat3(INV_VIEW_MATRIX) * (TANGENT * on.x + BINORMAL * on.y));
	vec3 nn = normalize(n + bump - n * dot(bump, n) - grad);
	NORMAL = normalize((VIEW_MATRIX * vec4(nn, 0.0)).xyz);
	ALBEDO = clamp(col, 0.0, 0.95);
	ROUGHNESS = rau;
	SPECULAR = 0.35;
	AO = (1.0 - 0.45 * alt.g) * mix(0.6, 1.0, o.b);
	AO_LIGHT_AFFECT = 0.15;
}
