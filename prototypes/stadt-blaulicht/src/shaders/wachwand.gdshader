shader_type spatial;
// Wand- und Plattenflächen der Einsatzgebäude. Die Zeichnung kommt aus einem fotografierten 4K-Satz und wird auf `farbe` umgetönt.
// Jede Platte zeigt einen eigenen Ausschnitt, hat gefaste Kanten und vertiefte Fugen; dazu Wasserläufer, Staub, Schuhstreifen und Nieten.
// Das Raster hängt am Gebäude (ursprung) und wandert beim Versetzen mit.

uniform sampler2D t_diff : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_arm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 farbe = vec3(0.8);
uniform float zeichnung = 1.0; // Anteil der fotografierten Tonunterschiede
uniform vec2 platte = vec2(0.0);
uniform float versatz = 0.0; // Halbverband: 0.5
uniform float tile = 1.6;
uniform float tiefe = 0.2;
uniform float rau = 0.6;
uniform float metall = 0.0;
uniform float schmutz = 1.0;
uniform float wetter = 0.0; // Wasserläufer und Algen, nur außen
uniform float streuung = 0.05; // Tonunterschied von Platte zu Platte
uniform float fuge = 0.004; // halbe Fugenbreite in Metern
uniform float fase = 0.007; // Breite der gefasten Kante
uniform float fugenton = 0.28;
uniform float nieten = 0.0; // Radius der Nieten in den Plattenecken
uniform vec3 lambris = vec3(-1.0); // abwaschbarer Anstrich unten, Höhe in lambris_hoehe
uniform float lambris_hoehe = 1.15;
uniform float licht = 0.0; // Aufhellung durch Rücklicht vom Boden, für Decken
uniform int muster = 0; // Böden: 1 Schachbrett, 2 gestreut, 3 Diagonalbänder, 4 Reihen, 5 Kabochon in den Plattenecken
uniform vec3 farbe2 = vec3(0.5);
uniform vec3 farbe3 = vec3(0.3);
instance uniform vec3 ursprung = vec3(0.0);
varying vec3 world;
varying vec3 dir;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - ursprung;
	dir = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}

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

void fragment() {
	bool flat_ = abs(dir.y) > 0.6;
	vec2 p = flat_ ? world.xz : vec2(abs(dir.x) > abs(dir.z) ? world.z : world.x, world.y);
	vec2 w = max(fwidth(p), vec2(1e-5));
	float px = max(w.x, w.y);
	vec2 uv = p / tile, dx = dFdx(uv), dy = dFdy(uv);
	float ton = 1.0, line = 0.0, oben = 10.0, niete = 0.0, dreh = 1.0;
	vec2 kante = vec2(0.0);
	vec3 boden = farbe;
	if (platte.x > 0.0) {
		vec2 q = p / platte;
		q.x += versatz * mod(floor(q.y), 2.0);
		vec2 cell = floor(q), f = fract(q);
		float k = hash(cell + 1.3);
		ton = 1.0 + streuung * (k - 0.5) * 2.0;
		uv += vec2(k, fract(k * 7.31)) * 5.0;
		if (fract(k * 13.7) > 0.5) {
			uv = -uv; // halbe Drehung, damit sich nichts sichtbar wiederholt
			dx = -dx;
			dy = -dy;
			dreh = -1.0;
		}
		vec2 rand_ = (0.5 - abs(f - 0.5)) * platte;
		float z = fract(k * 23.17);
		if (muster == 1) {
			boden = mod(cell.x + cell.y, 2.0) < 0.5 ? farbe : farbe2;
		} else if (muster == 2) {
			boden = z < 0.12 ? farbe3 : (z < 0.45 ? farbe2 : farbe);
		} else if (muster == 3) {
			float m = mod(cell.x + cell.y, 7.0);
			boden = m < 0.5 ? farbe3 : (m < 2.5 ? farbe2 : farbe);
		} else if (muster == 4) {
			float m = mod(cell.y, 5.0);
			boden = m < 0.5 ? (z < 0.6 ? farbe3 : farbe2) : (z < 0.35 ? farbe2 : farbe);
		} else if (muster == 5) {
			float m = rand_.x + rand_.y - platte.x * 0.2;
			boden = mix(farbe2, farbe, smoothstep(-px, px, m));
		}
		line = max(1.0 - smoothstep(fuge, fuge + w.x, rand_.x), 1.0 - smoothstep(fuge, fuge + w.y, rand_.y));
		line *= clamp(fuge * 2.5 / px, 0.12, 1.0);
		if (muster == 5) {
			float m = rand_.x + rand_.y - platte.x * 0.2;
			line = max(line * step(0.0, m), (1.0 - smoothstep(fuge, fuge + px * 1.4, abs(m))) * clamp(fuge * 2.5 / px, 0.12, 1.0));
		}
		vec2 b = (1.0 - smoothstep(vec2(fuge), vec2(fuge + fase), rand_)) * sign(f - 0.5);
		kante = b * clamp(fase / px, 0.0, 1.0) * 0.55;
		oben = (1.0 - f.y) * platte.y;
		if (nieten > 0.0) {
			vec2 n = rand_ - vec2(0.045);
			float r = length(n);
			niete = (1.0 - smoothstep(nieten - w.x, nieten + w.x, r)) * clamp(nieten / px, 0.0, 1.0);
			kante += niete * n / nieten * sign(f - 0.5) * -0.6;
		}
	}
	vec3 foto = textureGrad(t_diff, uv, dx, dy).rgb;
	vec3 mittel = textureLod(t_diff, vec2(0.5), 12.0).rgb;
	vec3 arm = textureGrad(t_arm, uv, dx, dy).rgb;
	float h = max(world.y, 0.0);
	float strich = 0.0;
	vec3 grund = flat_ ? boden : farbe;
	float glanz = 0.0;
	if (lambris.x >= 0.0 && !flat_) { // Farbkante mit Zierstrich, wie abgeklebt
		float kantig = lambris_hoehe + 0.0012 * (noise(vec2(p.x * 90.0, 1.0)) - 0.5);
		float unten = 1.0 - smoothstep(kantig - w.y, kantig + w.y, p.y);
		strich = 1.0 - smoothstep(0.009, 0.009 + w.y, abs(p.y - lambris_hoehe - 0.045));
		grund = mix(mix(farbe, lambris, unten), lambris * 0.8, strich);
		glanz = max(unten, strich);
	}
	vec3 c = grund * ton * mix(vec3(1.0), clamp(foto / max(mittel, vec3(0.02)), 0.2, 4.0), zeichnung);
	float n = noise(p * 0.7) * 0.6 + noise(p * 3.1) * 0.4;
	float gross = noise(p * vec2(0.19, 0.13) + 5.0);
	c *= mix(0.90, 1.05, n) * mix(0.94, 1.04, gross);
	float r = rau - 0.24 * glanz + 0.16 * (n - 0.5) + 0.30 * (arm.g - 0.6);
	if (schmutz > 0.0 && !flat_) {
		float low = exp(-h * 3.0);
		float scuff = smoothstep(0.55, 0.85, noise(p * vec2(3.1, 48.0))) * exp(-pow((h - 0.22) / 0.16, 2.0));
		float stoss = smoothstep(0.72, 0.9, noise(p * vec2(6.0, 44.0) + 3.0)) * exp(-pow((h - 0.85) / 0.22, 2.0)); // Tragen, Wagen, Stuhllehnen
		float griff = smoothstep(0.5, 0.9, noise(p * vec2(1.3, 1.9) + 11.0)) * exp(-pow((h - 1.15) / 0.35, 2.0)); // speckige Stellen in Handhöhe
		c = mix(c, c * vec3(0.52, 0.49, 0.45), schmutz * clamp(low * (0.16 + 0.4 * n) + 0.30 * scuff + 0.16 * stoss + 0.07 * griff, 0.0, 0.7));
		r += (0.15 * low - 0.12 * griff) * schmutz;
	}
	if (schmutz > 0.0 && flat_) {
		float fleck = smoothstep(0.52, 0.86, noise(p * 0.45 + 3.0) * 0.6 + noise(p * 2.3) * 0.4);
		c *= 1.0 - schmutz * 0.30 * fleck;
		float schuh = smoothstep(0.80, 0.93, noise(p * vec2(9.0, 2.2) + 31.0)) * smoothstep(0.45, 0.8, noise(p * 0.8 + 17.0)); // Absatzstriche
		c *= 1.0 - schmutz * 0.35 * schuh;
		r += 0.10 * fleck * schmutz;
	}
	if (wetter > 0.0 && !flat_) {
		float lauf = noise(vec2(p.x * 17.0, p.y * 0.35)) * noise(vec2(p.x * 5.3 + 4.0, p.y * 0.12));
		float bahn = smoothstep(0.30, 0.62, lauf);
		float unterfuge = exp(-oben / 0.16) * smoothstep(0.25, 0.8, noise(vec2(p.x * 26.0, floor(p.y / max(platte.y, 0.5)) * 3.0)));
		float nass = exp(-h * 1.1) * (0.35 + 0.65 * noise(p * vec2(1.1, 3.0)));
		c = mix(c, c * vec3(0.55, 0.54, 0.50), wetter * clamp(0.50 * bahn * mix(0.4, 1.0, gross) + 0.42 * unterfuge, 0.0, 0.7));
		c = mix(c, c * vec3(0.50, 0.53, 0.40), wetter * 0.55 * nass);
		r = mix(r, 0.85, wetter * 0.4 * (bahn + nass));
	}
	c = mix(c, c * 0.42, niete * 0.6);
	ALBEDO = c * mix(1.0, fugenton, line);
	EMISSION = ALBEDO * licht;
	ROUGHNESS = clamp(r + 0.2 * line, 0.1, 1.0);
	METALLIC = metall * (1.0 - line);
	vec3 t = textureGrad(t_nor, uv, dx, dy).rgb * 2.0 - 1.0; // Struktur ohne UV: Achsen aus der Wandrichtung
	vec2 rel = t.xy * tiefe * dreh + kante;
	vec3 au = flat_ ? vec3(1, 0, 0) : (abs(dir.x) > abs(dir.z) ? vec3(0, 0, 1) : vec3(1, 0, 0));
	vec3 av = flat_ ? vec3(0, 0, 1) : vec3(0, 1, 0);
	NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4(au * rel.x + av * rel.y, 0.0)).xyz);
	AO = mix(1.0, arm.r, 0.7) * (1.0 - 0.6 * line);
	AO_LIGHT_AFFECT = 0.25;
}
