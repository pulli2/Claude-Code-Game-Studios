shader_type spatial;
// Fensterscheibe mit Blick in ein eingerichtetes Zimmer. Der Blickstrahl wird mit den Wänden des Zimmers geschnitten und in das Bild
// aus blender/fensterraeume.py zurückgerechnet. UV2: x = Fensterfeld rund um das Haus, 1 - UV2.y = Höhe im Geschoss (blender/hochhaus.py).
uniform sampler2D t_tag : source_color, filter_linear_mipmap, repeat_disable; // Tageslicht, v / (1 + v)
uniform sampler2D t_lampe : source_color, filter_linear_mipmap, repeat_disable; // nur Lampen, 4 v / (1 + 4 v)
uniform float gruppe = 0.0; // 0 Wohnungen, 1 Büros
uniform float felder = 1.0; // Fensterfelder je Zimmer
uniform float breite = 3.25; // Meter je Feld
uniform float boden = 0.0; // Fußboden über der Geschossunterkante
uniform float hoehe = 2.7; // lichte Höhe
uniform float tiefe = 4.6;
uniform float fenster = 1.5; // Glasbreite je Feld, für Vorhänge
uniform float sturz = 2.35; // Oberkante der Scheibe über der Geschossunterkante
uniform float vorhang = 0.6; // Anteil der Fenster mit Vorhang
uniform float rollo = 0.2; // Anteil mit Rollo
uniform float lamellen = 0.0; // Rollo als Jalousie
uniform vec3 glas : source_color = vec3(0.86, 0.90, 0.90);
uniform float spiegel = 0.03; // Metallanteil: beschichtetes Glas spiegelt stärker
uniform float abend = 0.0;
uniform float an = 0.25; // Anteil der Zimmer mit Licht am Tag
varying vec3 wp;
varying vec3 wn;
varying flat float haus;

float hash(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
vec3 weit(vec3 c) { return c / max(vec3(1.0) - c, vec3(0.04)); }

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;
	haus = dot(floor(MODEL_MATRIX[3].xyz * 2.0 + 0.5), vec3(1.0, 7.13, 3.7));
}

void fragment() {
	vec3 n = normalize(wn);
	vec3 t = normalize(cross(vec3(0.0, 1.0, 0.0), n) + vec3(1e-5, 0.0, 0.0));
	vec3 r = normalize(wp - CAMERA_POSITION_WORLD);
	float W = breite * felder, D = tiefe;
	float u = UV2.x / felder, zelle = floor(u), feld = floor(UV2.x);
	vec3 id = vec3(zelle, haus, 3.0), idf = vec3(feld, haus, 11.0);
	vec3 p = vec3(fract(u) * W, clamp(1.0 - UV2.y - boden, 0.0, hoehe), 0.0);
	vec3 d = vec3(dot(r, t), r.y, max(-dot(r, n), 0.02));

	// Treffer im Zimmer
	vec3 q = max((step(vec3(0.0), d) * vec3(W, hoehe, D) - p) / mix(vec3(-1e-4), d, step(vec3(1e-4), abs(d))), vec3(0.0));
	q.z = D / d.z;
	vec3 h = p + d * min(q.x, min(q.y, q.z));
	float auge = D / 1.2;
	vec2 b = (h.xy / vec2(W, hoehe) - 0.5) * auge / (auge + h.z);
	if (hash(id + 5.0) > 0.5) b.x = -b.x;
	b = clamp(vec2(b.x + 0.5, 0.5 - b.y), vec2(0.004), vec2(0.996));
	float z = floor(hash(id) * 7.999) + gruppe * 8.0;
	vec2 at = (vec2(mod(z, 4.0), floor(z / 4.0)) + b) / 4.0;
	// Maßstab aus der Scheibe, damit an den Zimmerkanten keine Nähte aus groben Mip-Stufen entstehen
	float mass = length(fwidth(wp)) * (1.0 + h.z / max(distance(wp, CAMERA_POSITION_WORLD), 0.5)) * auge / (auge + h.z) / W / 4.0;
	vec2 gx = vec2(mass, 0.0) * 0.7, gy = vec2(0.0, mass * W / hoehe * 0.75) * 0.7;
	vec3 tag = weit(textureGrad(t_tag, at, gx, gy).rgb);
	vec3 lampe = weit(textureGrad(t_lampe, at, gx, gy).rgb) * 0.25;
	float licht = step(hash(id + 9.0), mix(an, 0.62, abend));
	float waerme = hash(id + 17.0);
	vec3 innen = tag * 0.30 * (1.0 - abend) * mix(0.7, 1.1, hash(id + 21.0)) + lampe * licht * mix(0.75, 1.5, waerme) * mix(vec3(1.0), vec3(1.0, 0.92, 0.80), waerme);

	// Vorhang, Gardine oder Rollo eine Handbreit hinter der Scheibe
	vec2 v = vec2(fract(UV2.x) * breite, 1.0 - UV2.y) + d.xy / d.z * 0.14;
	float links = (breite - fenster) * 0.5, x = clamp((v.x - links) / fenster, 0.0, 1.0);
	float a = hash(idf), auf = mix(0.10, 0.42, hash(idf + 2.0)), px = length(fwidth(wp.xz)) + 1e-4;
	float deckt = 0.0, falte = 0.5, dicht = 1.0;
	vec3 stoff = vec3(0.80, 0.77, 0.70);
	if (a < vorhang) {
		float w = min(x, 1.0 - x) + (hash(idf + floor(x * 2.0) + 4.0) - 0.5) * 0.10;
		deckt = 1.0 - smoothstep(auf - px, auf + px, w);
		float f = v.x * 58.0 + sin(v.x * 17.0) * 2.0 + sin(v.y * 1.3) * 0.7;
		falte = mix(0.5, 0.5 + 0.5 * sin(f), 1.0 - smoothstep(0.012, 0.04, px));
		float c = hash(idf + 6.0);
		stoff = c < 0.3 ? vec3(0.78, 0.74, 0.66) : c < 0.5 ? vec3(0.55, 0.20, 0.13) : c < 0.68 ? vec3(0.28, 0.38, 0.42) : c < 0.84 ? vec3(0.66, 0.46, 0.20) : vec3(0.36, 0.42, 0.30);
		if (hash(idf + 8.0) < 0.35) { // durchscheinende Gardine über die ganze Breite
			deckt = max(deckt, 0.55 + 0.2 * falte);
			stoff = vec3(0.82, 0.81, 0.77);
			dicht = 0.75;
		}
	} else if (a < vorhang + rollo) {
		float unten = mix(0.35, 0.95, hash(idf + 3.0)) * sturz;
		deckt = smoothstep(unten - px, unten + px, v.y);
		stoff = mix(vec3(0.80, 0.76, 0.64), vec3(0.72, 0.73, 0.72), step(0.5, hash(idf + 7.0)));
		float l = fract(v.y / 0.05);
		float fein = 1.0 - smoothstep(0.008, 0.025, px);
		falte = mix(0.75, mix(1.0, l, lamellen), fein);
		deckt *= mix(1.0, mix(0.86, smoothstep(0.10, 0.22, l), fein), lamellen);
	}
	vec3 tuch = stoff * mix(0.45, 1.0, falte);
	innen = mix(innen, tuch * (vec3(1.0, 0.78, 0.52) * licht * mix(0.03, 0.20, abend) + 0.02), deckt * dicht);

	float nv = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float f0 = mix(0.04, 0.8, spiegel), fr = f0 + (1.0 - f0) * pow(1.0 - nv, 5.0);
	ALBEDO = mix(tuch * deckt * dicht * 0.55 * glas, vec3(0.80, 0.88, 0.92), spiegel);
	EMISSION = innen * glas * glas * (1.0 - fr);
	METALLIC = spiegel;
	SPECULAR = 0.5;
	ROUGHNESS = 0.045;
	// Scheiben sind nie ganz plan: leicht verzogene Spiegelungen, je Scheibe anders
	vec2 kipp = vec2(hash(idf + 31.0), hash(idf + 37.0)) - 0.5;
	kipp += vec2(sin(wp.y * 1.9 + kipp.x * 40.0), cos((wp.x + wp.z) * 1.7 + kipp.y * 40.0)) * 0.25;
	NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4(t * kipp.x + vec3(0.0, kipp.y, 0.0), 0.0)).xyz * 0.012);
}
