shader_type spatial;
render_mode blend_mix, depth_draw_always, cull_back, diffuse_lambert;
// Brandung: Dünung läuft auf das Ufer zu, steilt sich auf, bricht und läuft als dünner Film mit Schaumkante aus.
// UV.x Abstand zur Wasserlinie in m (negativ = Land), UV.y Wassertiefe in m.
uniform sampler2D wellen : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D gischt : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D flecken : repeat_enable, filter_linear_mipmap;
uniform vec3 tief : source_color = vec3(0.03, 0.24, 0.36);
uniform vec3 flach : source_color = vec3(0.16, 0.56, 0.56);
uniform float abstand = 9.5; // m zwischen den Wellen
uniform float tempo = 0.16; // Wellen je Sekunde
uniform float kraft = 0.62; // Kammhöhe vor dem Brechen in m
varying vec3 w;
varying float d;
varying float kamm;
varying float phase;

float versatz(float x) {
	return (textureLod(flecken, vec2(x * 0.011, 0.37), 0.0).r - 0.5) * 1.0;
}

// Lage in der Welle: 0 = Kamm, wächst zur See hin bis 1
float lauf(float dist, float x) {
	return dist / abstand + TIME * tempo + versatz(x);
}

vec2 hoehe(vec2 p, float dist) { // x Höhe, y Kammnähe
	float f = fract(lauf(dist, p.x));
	float vorn = smoothstep(0.80, 1.0, f); // steile Seite zum Ufer
	float hinten = 1.0 - smoothstep(0.0, 0.55, f);
	float k = max(vorn * vorn, hinten * hinten);
	float reihe = floor(lauf(dist, p.x));
	float laengs = mix(0.35, 1.0, smoothstep(0.30, 0.62, textureLod(flecken, vec2(p.x * 0.022 + reihe * 0.37, reihe * 0.21), 0.0).r));
	float a = kraft * smoothstep(110.0, 13.0, dist) * smoothstep(0.5, 9.0, dist) * laengs + 0.05 * smoothstep(-2.0, 1.0, dist);
	float duenung = 0.10 * sin(dist * 0.21 + p.x * 0.05 + TIME * 0.7) * smoothstep(4.0, 30.0, dist);
	return vec2(k * a + duenung, k * laengs);
}

void vertex() {
	w = VERTEX; // eigene Achsen, damit die Fläche gedreht werden kann: x längs, z zum Land
	d = UV.x;
	vec2 h = hoehe(w.xz, d);
	float ex = hoehe(w.xz + vec2(0.3, 0.0), d).x;
	float ez = hoehe(w.xz, d + 0.15).x; // z nimmt zur See hin ab
	NORMAL = normalize(vec3(clamp((h.x - ex) / 0.3, -0.8, 0.8), 1.0, clamp((ez - h.x) / 0.15, -1.1, 1.1)));
	TANGENT = vec3(1.0, 0.0, 0.0);
	BINORMAL = vec3(0.0, 0.0, -1.0);
	VERTEX.y += h.x;
	// auslaufender Film: hebt sich mit dem Sand an
	VERTEX.y += max(-UV.y, 0.0) + 0.012;
	VERTEX.z += h.y * smoothstep(16.0, 5.0, d) * smoothstep(1.0, 5.0, d) * 0.55; // Kamm kippt nach vorn
	kamm = h.y;
	phase = fract(lauf(d, w.x));
}

void fragment() {
	// Auf Wellenkanten am Horizont rechnet MSAA die Werte über das Dreieck hinaus hoch. Ohne Grenze läuft exp(-tiefe) dann ins
	// Unendliche, und es bleibt ein greller Punkt mit schwarzer Mitte.
	float welle = clamp(kamm, 0.0, 1.0);
	float fern = smoothstep(20.0, 160.0, d);
	vec3 n1 = texture(wellen, w.xz * 0.23 + vec2(TIME * 0.02, TIME * 0.03)).rgb;
	vec3 n2 = texture(wellen, w.zx * 0.071 + vec2(-TIME * 0.012, 0.3)).rgb;
	vec3 n3 = texture(wellen, w.xz * vec2(0.012, 0.021) + 0.6).rgb;
	vec3 nt = mix((n1 + n2) * 0.5, (n2 + n3) * 0.5, fern) * 2.0 - 1.0;
	nt.xy *= mix(0.75, 0.22, fern) * smoothstep(-1.5, 2.0, d);
	vec3 n = normalize(TANGENT * nt.x + BINORMAL * nt.y + NORMAL * max(nt.z, 0.2));
	n += VIEW * max(0.0, 0.08 - dot(n, VIEW)); // nie vom Betrachter weg, sonst entstehen flach gesehen gleißende Fehlpixel
	n = normalize(n);
	NORMAL = n;
	float tiefe = clamp(UV.y, 0.0, 60.0) + welle * 0.35 * smoothstep(1.0, 8.0, d);
	vec3 c = mix(flach, tief, 1.0 - exp(-tiefe * 0.55));
	c = mix(c, c * vec3(0.75, 0.92, 1.0), (texture(flecken, w.xz * 0.006).r - 0.3) * fern);
	c += vec3(0.03, 0.12, 0.10) * welle * smoothstep(40.0, 8.0, d); // Licht scheint durch den Kamm
	// Schaum: Brecher, Teppich dahinter, Kante am Sand
	float zellen = texture(gischt, w.xz * 0.16 + vec2(0.0, TIME * 0.015)).r;
	float fein = texture(gischt, w.xz * 0.47 + vec2(TIME * 0.01, 0.4)).r;
	float netz = 1.0 - smoothstep(0.10, 0.42, mix(zellen, fein, 0.45));
	float unruhe = texture(flecken, w.xz * 0.09).r;
	float zone = smoothstep(17.0, 9.0, d + (unruhe - 0.5) * 8.0);
	float brecher = zone * smoothstep(0.45, 0.80, welle + (fein - 0.35) * -0.45);
	float teppich = zone * (1.0 - smoothstep(0.10, 0.75, phase)) * smoothstep(0.25, 0.75, netz + unruhe * 0.35) * 0.8;
	float grenze = -0.9 + 1.5 * sin(TIME * tempo * 6.283 + versatz(w.x) * 6.283) * 0.6 + (unruhe - 0.5) * 2.6;
	float kante = smoothstep(0.55, 0.0, abs(d - grenze - 0.35)) * smoothstep(0.15, 0.6, netz + 0.30);
	float schleier = smoothstep(5.0, 0.0, d) * netz * 0.75;
	float kapp = fern * smoothstep(0.74, 0.84, texture(flecken, w.xz * vec2(0.02, 0.07)).r) * 0.25 * (1.0 - smoothstep(150.0, 400.0, d));
	float s = clamp(max(max(brecher, teppich), max(max(kante, schleier), kapp)), 0.0, 1.0);
	ALBEDO = mix(c * 0.62, vec3(0.86, 0.89, 0.90), s);
	ROUGHNESS = mix(mix(0.12, 0.30, fern), 0.85, s);
	SPECULAR = 0.5;
	float klar = mix(0.22, 1.0, 1.0 - exp(-tiefe * 2.1));
	ALPHA = clamp(max(klar, s) * smoothstep(grenze - 0.10, grenze + 0.12, d), 0.0, 1.0);
	BACKLIGHT = c * 0.35;
}

// Eigenes Sonnenlicht mit gedeckeltem Glanz: streifend wird der eingebaute Glanz unendlich und hinterlässt grelle Fehlpixel.
void light() {
	float nl = max(dot(NORMAL, LIGHT), 0.0);
	vec3 h = normalize(LIGHT + VIEW + vec3(0.0001));
	float nh = clamp(dot(NORMAL, h), 0.0, 1.0);
	float a = max(ROUGHNESS * ROUGHNESS, 0.02);
	float q = nh * nh * (a * a - 1.0) + 1.0;
	float blitz = a * a / (PI * q * q);
	float f = 0.03 + 0.97 * pow(1.0 - clamp(dot(LIGHT, h), 0.0, 1.0), 5.0);
	float g = 0.25 / max(max(nl, dot(NORMAL, VIEW)), 0.08);
	vec3 glanz = min(blitz * f * g * nl, 40.0) * ATTENUATION * LIGHT_COLOR * SPECULAR_AMOUNT;
	vec3 streu = (vec3(nl) + BACKLIGHT * (1.0 - nl)) * ATTENUATION * LIGHT_COLOR / PI;
	DIFFUSE_LIGHT += streu;
	SPECULAR_LIGHT += glanz;
}
