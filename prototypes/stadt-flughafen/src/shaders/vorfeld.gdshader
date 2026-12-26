shader_type spatial;
// Flächen im Freien: Asphalt, Betonplatten, Markierung, Wiese. Texturen nach Weltlage, damit nichts gestreckt ist.
// `lage` zieht aufeinanderliegende Schichten in der Tiefe leicht vor, sonst flimmern sie aus großer Höhe.

#include "res://src/shaders/flugflaechen.gdshaderinc"

uniform sampler2D t_diff : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_arm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 tint = vec3(1.0);
uniform float tile = 4.0;
uniform float lage = 0.0;
uniform float abrieb = 0.0;
uniform float gummi = 0.0;
uniform float fugen = 0.0;
uniform float feld = 0.0;
uniform float frisch = 0.0; // 1: sattes statt trockenes Gras
uniform float rand_schmutz = 0.0;
uniform vec4 st_linie = vec4(9999.0); // Standplätze: x, Lage des Bugrads, Radstand
uniform vec4 st_bug = vec4(0.0);
uniform vec4 st_spur = vec4(1.0);
varying vec3 world;

void vertex() {
	world = (ort * MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	POSITION = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	if (lage > 0.0) {
		POSITION.z *= 1.0 + lage * min(POSITION.w * 1.2e-6, 0.006);
	}
	TANGENT = vec3(1.0, 0.0, 0.0);
	BINORMAL = vec3(0.0, 0.0, 1.0);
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
	vec2 p = world.xz;
	vec2 uv = p / tile;
	vec3 c = texture(t_diff, uv).rgb;
	vec3 big = texture(t_diff, uv * 0.137 + 0.31).rgb; // zweite Größe gegen sichtbares Kachelmuster
	float far = smoothstep(25.0, 160.0, length(VERTEX));
	c = mix(c, mix(c, big, 0.65), 0.35 + 0.65 * far);
	vec3 arm = texture(t_arm, uv).rgb;
	float n = noise(p * 0.05) * 0.6 + noise(p * 0.21) * 0.4;
	c *= tint * mix(0.86, 1.12, n);
	float rough = arm.g;
	if (feld > 0.5) {
		vec2 q = p + vec2(noise(p * 0.004), noise(p * 0.004 + 7.0)) * 60.0;
		float d = length(p - vec2(600.0, -200.0));
		vec2 cell = floor(vec2(q.x / 310.0 + 0.35 * floor(q.y / 220.0), q.y / 220.0));
		vec2 e = fract(vec2(q.x / 310.0 + 0.35 * floor(q.y / 220.0), q.y / 220.0));
		float k = hash(cell);
		vec3 land = k < 0.30 ? vec3(0.30, 0.33, 0.10) : (k < 0.5 ? vec3(0.42, 0.34, 0.15) : (k < 0.72 ? vec3(0.12, 0.20, 0.055) : (k < 0.86 ? vec3(0.23, 0.16, 0.095) : vec3(0.20, 0.27, 0.08))));
		land *= 0.86 + 0.22 * noise(q * vec2(0.02, 0.4)) * (1.0 - far) + 0.12 * n;
		float edge = min(min(e.x, 1.0 - e.x) * 310.0, min(e.y, 1.0 - e.y) * 220.0);
		land = mix(vec3(0.045, 0.085, 0.025), land, smoothstep(2.0, 6.0, edge)); // Hecken und Feldwege
		float farm = smoothstep(0.0, 60.0, max(max(fl_bahn.x - 340.0 - p.x, p.x - fl_bahn.z - 240.0), max(-p.y - 640.0, p.y - 2350.0)));
		c = mix(c, land * 0.8, farm);
		// Großflächige Unterschiede: trockene Kuppen, sattes Grün in Senken, Klee und Moos
		float m1 = noise(p * 0.0085 + 3.1) * 0.6 + noise(p * 0.031) * 0.4;
		float m2 = noise(p * 0.13 + 9.0) * 0.55 + noise(p * 0.47) * 0.45;
		vec3 wiese = c * mix(vec3(0.78, 0.92, 0.70), vec3(1.42, 1.18, 0.86), smoothstep(0.32, 0.72, m1 * 0.65 + m2 * 0.35));
		wiese *= 0.80 + 0.42 * m2;
		wiese = mix(wiese, vec3(0.15, 0.135, 0.06), 0.55 * smoothstep(0.66, 0.84, m2 * 0.7 + m1 * 0.3));
		// Rand an Asphalt und Beton: Schotter, Erde, dann trockenes Gras
		float rand = flugflaeche(vec2(p.x, -p.y));
		float zack = (noise(p * 1.9) + 0.6 * noise(p * 6.1)) * 1.5;
		vec3 erde = mix(vec3(0.115, 0.092, 0.066), vec3(0.24, 0.225, 0.20), step(0.62, hash(floor(p * 38.0))) * (1.0 - far)) * (0.7 + 0.6 * m2);
		wiese = mix(vec3(0.185, 0.165, 0.078) * (0.7 + 0.6 * m2), wiese, smoothstep(0.8, 7.0, rand + zack));
		wiese = mix(erde, wiese, smoothstep(0.15, 1.1, rand - zack * 0.7 + 0.35));
		wiese = mix(wiese, wiese * vec3(0.50, 0.90, 0.62), frisch * smoothstep(1.0, 6.0, rand + zack));
		c = mix(wiese, land * 0.8, farm);
		rough = 0.95;
	}
	if (fugen > 0.0) {
		vec2 g = abs(fract(p / fugen) - 0.5) * fugen;
		vec2 w = fwidth(p / fugen) * fugen;
		float j = max(smoothstep(fugen * 0.5 - 0.025 - w.x, fugen * 0.5 - 0.012, g.x), smoothstep(fugen * 0.5 - 0.025 - w.y, fugen * 0.5 - 0.012, g.y));
		c *= mix(1.0, 0.38, j * clamp(0.05 / max(w.x, w.y), 0.0, 1.0));
		c *= 0.93 + 0.12 * hash(floor(p / fugen));
		float oil = smoothstep(0.62, 0.95, noise(p * 0.33) * noise(p * 1.7 + 3.0) * 1.6);
		c *= 1.0 - 0.35 * oil;
	}
	if (fugen > 5.0) { // Betriebsspuren: Reifen auf den Einrolllinien, Tropfen unter den Triebwerken, Ausbesserungen
		vec2 h = vec2(p.x, -p.y);
		float dirt = 0.0;
		float wet = 0.0;
		for (int i = 0; i < 4; i++) {
			float dx = abs(h.x - st_linie[i] + (noise(vec2(h.y * 0.03, float(i) * 5.0)) - 0.5) * 1.4);
			float an = smoothstep(st_bug[i] - 4.0, st_bug[i] + 3.0, h.y) * (1.0 - smoothstep(fl_zu.z - 10.0, fl_zu.z - 1.0, h.y));
			float reifen = exp(-pow((dx - st_spur[i]) / 0.42, 2.0)) + 0.8 * exp(-pow((dx - st_spur[i] - 0.9) / 0.35, 2.0)) + 0.9 * exp(-pow(dx / 0.30, 2.0));
			dirt += an * reifen * (0.35 + 0.65 * noise(vec2(h.x * 5.0, h.y * 0.16)));
			vec2 o = vec2((h.x - st_linie[i]) / (st_spur[i] * 3.2), (h.y - st_bug[i] - st_spur[i] * 4.6) / (st_spur[i] * 3.4));
			float f = 1.0 - smoothstep(0.3, 1.0, length(o));
			wet += f * smoothstep(0.56, 0.72, noise(h * 0.9 + 3.0) * 0.6 + noise(h * 2.7) * 0.4);
			dirt += 0.35 * f * noise(h * 0.5);
		}
		float gasse = abs(h.y - 57.0 + (noise(vec2(h.x * 0.02, 2.0)) - 0.5) * 1.6); // Betriebsstraße vor dem Terminal
		dirt += 0.75 * exp(-pow((gasse - 0.95) / 0.38, 2.0)) * (0.3 + 0.7 * noise(vec2(h.x * 0.14, h.y * 4.0)));
		float bogen = abs(length(h - vec2(10.0, 118.0)) - 31.0); // Wendekreise der Schlepper
		dirt += 0.45 * exp(-pow((bogen - 1.0) / 0.25, 2.0)) * smoothstep(0.4, 0.7, noise(h * 0.05));
		vec2 platte = floor(h / fugen);
		float neu = step(0.955, hash(platte + 17.0));
		c = mix(c, c * vec3(1.20, 1.19, 1.16), neu);
		c *= 1.0 - 0.16 * smoothstep(0.45, 0.8, noise(h * 0.09 + 5.0));
		c *= 1.0 - 0.62 * clamp(dirt, 0.0, 1.0);
		c *= 1.0 - 0.66 * clamp(wet, 0.0, 1.0);
		rough = mix(rough, 0.30, clamp(wet, 0.0, 1.0) * 0.8);
	}
	if (rand_schmutz > 0.0) { // Erde und Sand vom Rand her auf dem Asphalt
		float d = -flugflaeche(vec2(p.x, -p.y));
		float z = noise(p * 1.3) * 0.6 + noise(p * 5.0) * 0.4;
		c = mix(c, vec3(0.15, 0.125, 0.092), rand_schmutz * (1.0 - smoothstep(0.0, 1.7, d + (z - 0.3) * 1.6)));
	}
	if (gummi > 0.0) { // Gummiabrieb in den Aufsetzzonen, Längsstreifen
		float a0 = p.x - fl_bahn.x - 60.0; // Abstand zu beiden Schwellen
		float a1 = fl_bahn.z - 60.0 - p.x;
		float along = max(smoothstep(120.0, 300.0, a0) * (1.0 - smoothstep(700.0, 1100.0, a0)), smoothstep(120.0, 300.0, a1) * (1.0 - smoothstep(700.0, 1100.0, a1)));
		float r = abs(p.y + (fl_bahn.y + fl_bahn.w) * 0.5);
		float track = exp(-pow((r - 4.6) / 2.6, 2.0));
		float s = noise(vec2(p.x * 0.012, p.y * 2.2)) * 0.6 + noise(vec2(p.x * 0.05, p.y * 6.0)) * 0.4;
		c *= 1.0 - 0.72 * along * track * smoothstep(0.25, 0.75, s);
		c *= 1.0 - 0.10 * smoothstep(0.965, 1.0, abs(fract(p.y / 7.5) - 0.5) * 2.0);
	}
	if (abrieb > 0.0) {
		float s = noise(p * 1.3) * 0.5 + noise(p * 6.0) * 0.3 + texture(t_diff, uv * 2.0).r * 0.5;
		c = mix(c, vec3(0.075, 0.075, 0.078), smoothstep(0.75, 1.05, s) * abrieb);
		rough = 0.6;
	}
	ALBEDO = c;
	NORMAL_MAP = texture(t_nor, uv).rgb;
	NORMAL_MAP_DEPTH = mix(0.9, 0.0, far);
	ROUGHNESS = clamp(rough, 0.25, 1.0);
	SPECULAR = 0.4;
	AO = arm.r;
}
