shader_type spatial;
render_mode diffuse_burley;
// Boden der Orte an der Ringstraße. Unten liegt dieselbe Wiese wie in strassengelaende.gdshader, darüber sieben Beläge.
// karte_a, karte_b aus tools/orte_boden.py: wie stark gilt welcher Belag (rgba = 1 bis 4, rgb = 5 bis 7), b.a = Spuren und Abnutzung.
// Belag 6 ist Fels und wird von der Seite projiziert.
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
#define SPARSAM // OpenGL erlaubt nur 16 Texturen: dort ohne die Reliefbilder der Beläge
#endif
uniform sampler2D karte_a : filter_linear, repeat_disable;
uniform sampler2D karte_b : filter_linear, repeat_disable;
uniform vec4 feld; // x0, z0, Breite, Tiefe in Weltmetern
uniform sampler2D t_gras : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_gras_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_kurz : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t1 : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
#ifndef SPARSAM
uniform sampler2D n1 : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
#endif
uniform sampler2D t2 : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
#ifndef SPARSAM
uniform sampler2D n2 : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
#endif
uniform sampler2D t3 : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
#ifndef SPARSAM
uniform sampler2D n3 : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
#endif
uniform sampler2D t4 : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
#ifndef SPARSAM
uniform sampler2D n4 : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
#endif
uniform sampler2D t5 : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
#ifndef SPARSAM
uniform sampler2D n5 : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
#endif
uniform sampler2D t6 : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
#ifndef SPARSAM
uniform sampler2D n6 : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
#endif
uniform sampler2D t7 : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
#ifndef SPARSAM
uniform sampler2D n7 : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
#endif
uniform vec4 ton[7];       // Farbton, w = Kantenlänge der Kachel in m
uniform vec4 art[7];       // x = Rauheit, y = Schärfe des Übergangs, z = Farbsättigung, w = nimmt Pfützen an
uniform float fels_ab = 0.0;   // Neigung (Normale y), unter der von selbst Fels erscheint; 0 = nie
uniform float schichten = 0.0; // waagerechte Gesteinsschichten im Fels
uniform float schnee = 0.0;    // Wiese unter Schnee
uniform float berg_ab = 1e9;
varying vec3 world;
varying vec3 wn;

float hash(vec2 p) {
	p = fract(p * vec2(0.1031, 0.1030));
	p += dot(p, p.yx + 33.33);
	return fract((p.x + p.y) * p.x);
}
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float lum(vec3 c) {
	return dot(c, vec3(0.3, 0.6, 0.1));
}
// Legt einen Belag über den bisherigen: hohe Steine schauen zuerst heraus.
void drauf(inout vec3 c, inout vec3 nm, inout float rauh, vec3 s, vec3 sn, float w, vec4 a) {
	if (w < 0.004) return;
	float h = clamp(lum(s) * 1.6, 0.0, 1.0);
	float breit = mix(0.45, 0.04, a.y);
	float k = smoothstep(0.5 - breit, 0.5 + breit, w + (h - 0.45) * 0.55 * (1.0 - a.y) * (1.0 - abs(2.0 * w - 1.0)));
	c = mix(c, s, k);
	nm = mix(nm, sn, k);
	rauh = mix(rauh, a.x, k);
}

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = NORMAL;
	TANGENT = normalize(vec3(1.0, 0.0, 0.0) - NORMAL * NORMAL.x);
	BINORMAL = cross(NORMAL, TANGENT);
}

void fragment() {
	vec2 p = world.xz;
	float dist = length(VERTEX);
	float far = smoothstep(18.0, 130.0, dist);
	float m1 = noise(p * 0.009 + 3.1) * 0.6 + noise(p * 0.033) * 0.4;
	float m2 = noise(p * 0.14 + 9.0) * 0.55 + noise(p * 0.5) * 0.45;
	float m3 = noise(p * 2.1) * 0.6 + noise(p * 6.3) * 0.4;
	vec3 g = texture(t_gras, p / 2.0).rgb;
	g = mix(g, texture(t_gras, p.yx / 9.7 + 0.31).rgb, 0.35 + 0.5 * far);
	vec3 k = texture(t_kurz, p / 2.7).rgb;
	k = mix(k, texture(t_kurz, p.yx / 12.0).rgb, 0.4 + 0.4 * far);
	g *= vec3(0.44, 0.68, 0.36);
	k *= vec3(0.27, 0.49, 0.24);
	vec3 c = mix(g, k, smoothstep(0.35, 0.65, m2));
	c *= mix(vec3(0.74, 0.92, 0.68), vec3(1.16, 1.04, 0.84), smoothstep(0.30, 0.72, m1 * 0.65 + m2 * 0.35));
	c *= 0.82 + 0.36 * m2;
	float steil = 1.0 - smoothstep(0.80, 0.93, wn.y);
	c = mix(c, mix(vec3(0.16, 0.145, 0.068), vec3(0.125, 0.10, 0.07), m3) * (0.75 + 0.5 * m2), steil * smoothstep(0.45, 0.75, m2 * 0.6 + m3 * 0.4) * 0.75);
	c *= mix(vec3(1.0), vec3(1.10, 1.0, 1.10), smoothstep(berg_ab - 420.0, berg_ab - 20.0, world.x + (m1 - 0.5) * 260.0));
	vec3 nm = texture(t_gras_n, p / 2.0).rgb;
	float rauh = 0.95;

	// Ränder ausfransen lassen, gemauerte Kanten bleiben gerade (art.y)
	vec2 zitter = vec2(noise(p * 0.9) + 0.5 * noise(p * 3.7) - 0.75, noise(p * 0.9 + 40.0) + 0.5 * noise(p * 3.7 + 17.0) - 0.75);
	vec2 kq = (p - feld.xy) / feld.zw;
	vec4 a0 = texture(karte_a, kq);
	vec4 a = texture(karte_a, kq + zitter * 1.5 / feld.zw);
	vec4 b0 = texture(karte_b, kq);
	vec4 b = texture(karte_b, kq + zitter * 1.5 / feld.zw);
	a = mix(a, a0, vec4(art[0].y, art[1].y, art[2].y, art[3].y));
	b.rgb = mix(b.rgb, b0.rgb, vec3(art[4].y, art[5].y, art[6].y));
	float spur = b0.a;
	float mix2 = 0.30 + 0.35 * far;
	#ifdef SPARSAM
	#define RELIEF(n, q) vec3(0.5, 0.5, 1.0)
	#else
	#define RELIEF(n, q) texture(n, q).rgb
	#endif
	#define BELAG(t, n, i) \
		vec3 s = texture(t, p / ton[i].w).rgb; \
		s = mix(s, texture(t, p.yx / (ton[i].w * 2.7) + 0.37).rgb, mix2 * (1.0 - art[i].y)); \
		s = mix(vec3(lum(s)), s, art[i].z) * ton[i].rgb * (0.80 + 0.40 * mix(m2, m1, 0.4)); \
		vec3 sn = RELIEF(n, p / ton[i].w);
	if (a.a > 0.004) { BELAG(t4, n4, 3) drauf(c, nm, rauh, s, sn, a.a, art[3]); }
	if (b.b > 0.004) { BELAG(t7, n7, 6) drauf(c, nm, rauh, s, sn, b.b, art[6]); }
	if (a.b > 0.004) { BELAG(t3, n3, 2) drauf(c, nm, rauh, s, sn, a.b, art[2]); }
	if (b.r > 0.004) { BELAG(t5, n5, 4) drauf(c, nm, rauh, s, sn, b.r, art[4]); }
	if (a.g > 0.004) { BELAG(t2, n2, 1) drauf(c, nm, rauh, s, sn, a.g, art[1]); }
	if (a.r > 0.004) { BELAG(t1, n1, 0) drauf(c, nm, rauh, s, sn, a.r, art[0]); }
	float w6 = max(b.g, fels_ab > 0.0 ? 1.0 - smoothstep(fels_ab - 0.10, fels_ab + 0.04, wn.y + (m3 - 0.5) * 0.14) : 0.0);
	if (w6 > 0.004) {
		vec3 q = pow(abs(wn), vec3(3.0));
		q /= q.x + q.y + q.z;
		float l = ton[5].w;
		vec3 s = texture(t6, world.zy / l).rgb * q.x + texture(t6, world.xz / l).rgb * q.y + texture(t6, world.xy / l).rgb * q.z;
		vec3 s2 = texture(t6, world.zy / (l * 3.9) + 0.2).rgb * q.x + texture(t6, world.xz / (l * 3.9) + 0.2).rgb * q.y + texture(t6, world.xy / (l * 3.9) + 0.2).rgb * q.z;
		s = mix(s, s2, 0.45);
		vec3 sn = RELIEF(n6, world.zy / l) * q.x + RELIEF(n6, world.xz / l) * q.y + RELIEF(n6, world.xy / l) * q.z;
		float y = world.y + 1.6 * noise(p * 0.045) + 0.35 * noise(p * 0.4);
		float band = noise(vec2(y * 0.85, 3.0)) * 0.65 + noise(vec2(y * 3.1, 9.0)) * 0.35;
		s = mix(vec3(lum(s)), s, art[5].z) * ton[5].rgb;
		s *= mix(1.0, mix(0.62, 1.32, band), schichten);
		s = mix(s, s * vec3(1.12, 0.92, 0.74), schichten * smoothstep(0.55, 0.8, noise(vec2(y * 0.33, 21.0))));
		s *= 1.0 - 0.35 * smoothstep(0.55, 0.85, noise(vec2((p.x + p.y) * 0.55, world.y * 0.06))) * (1.0 - q.y); // Wasserfahnen
		drauf(c, nm, rauh, s, sn, w6, art[5]);
	}
	// Schneereste auf der Wiese
	if (schnee > 0.0) {
		float w = smoothstep(0.62 - schnee * 0.6, 0.72 - schnee * 0.6 + 0.12, m2 * 0.7 + m1 * 0.3) * (1.0 - smoothstep(0.1, 0.5, max(max(a.r, a.g), max(a.b, a.a))));
		c = mix(c, vec3(0.80, 0.84, 0.90) * (0.92 + 0.12 * m3), w);
		rauh = mix(rauh, 0.85, w);
	}
	// Spuren: dunkler, glatter; in Mulden steht Wasser
	float nass = spur * (0.55 + 0.7 * m3);
	float nimmt = clamp(a.r * art[0].w + a.b * art[2].w + a.a * art[3].w + b.r * art[4].w, 0.0, 1.0);
	c *= 1.0 - 0.42 * clamp(nass, 0.0, 1.0);
	float pf = smoothstep(0.60, 0.74, m2 * 0.62 + spur * 0.42) * nimmt * smoothstep(0.90, 0.985, wn.y);
	c = mix(c, c * 0.45, pf);
	rauh = mix(rauh, 0.06, pf);
	nm = mix(nm, vec3(0.5, 0.5, 1.0), pf * 0.94);
	ALBEDO = c;
	NORMAL_MAP = nm;
	NORMAL_MAP_DEPTH = mix(1.15, 0.25, far);
	ROUGHNESS = rauh;
	SPECULAR = mix(0.28, 0.5, pf);
}
