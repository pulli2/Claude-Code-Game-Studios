shader_type spatial;
// Fernmodelle der Altbauten (src/fernhaus.gd). UV2.y = 0: gebackene Fassade, UV 0..1, Ebene UV2.x;
// UV2.y = 1: gekachelte Dach- und Wandflächen, UV in Metern. INSTANCE_CUSTOM: Zufall für Anstrich, Dach, Alterung, Licht.
uniform sampler2DArray t_farbe : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2DArray t_form : filter_linear_mipmap_anisotropic, repeat_disable; // RG Normale, B Glas, A gestrichene Wandfläche
uniform sampler2DArray t_dach : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float abend = 0.0;
varying flat vec4 zufall;
varying flat float ziegel;
varying vec3 ort;

const vec3 PUTZ[10] = {vec3(0.62, 0.53, 0.38), vec3(0.66, 0.62, 0.53), vec3(0.60, 0.42, 0.24), vec3(0.42, 0.46, 0.38), vec3(0.58, 0.38, 0.31),
	vec3(0.40, 0.46, 0.50), vec3(0.70, 0.67, 0.60), vec3(0.50, 0.47, 0.42), vec3(0.64, 0.50, 0.44), vec3(0.62, 0.47, 0.22)};
const vec3 STEIN[5] = {vec3(0.36, 0.15, 0.09), vec3(0.44, 0.22, 0.13), vec3(0.50, 0.37, 0.20), vec3(0.25, 0.13, 0.10), vec3(0.41, 0.27, 0.19)};

float hash(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float grau(vec3 c) { return dot(c, vec3(0.30, 0.55, 0.15)); }

void vertex() {
	zufall = INSTANCE_CUSTOM;
	ziegel = COLOR.r;
	ort = VERTEX;
}

void fragment() {
	vec2 s = zufall.xy * 91.0;
	if (UV2.y < 0.5) {
		vec3 c = texture(t_farbe, vec3(UV, UV2.x)).rgb;
		vec4 f = texture(t_form, vec3(UV, UV2.x));
		// Anstrich: gut ein Drittel behält die Farbe des Vorbilds, die übrigen bekommen einen anderen Ton gleicher Helligkeitszeichnung
		float mittel = max(grau(textureLod(t_farbe, vec3(0.5, 0.6, UV2.x), 7.0).rgb), 0.05);
		vec3 ton = ziegel > 0.5 ? STEIN[int(fract(zufall.x * 7.31) * 4.999)] : PUTZ[int(fract(zufall.x * 7.31) * 9.999)];
		float um = step(0.35, zufall.x) * f.a * (1.0 - f.b);
		c = mix(c, ton * clamp(grau(c) / mittel, 0.0, 1.9), um * 0.88);
		// Alterung: Läufer, dunkler Sockel, je Haus verschieden stark
		float l = noise(vec2(ort.x * 2.3 + s.x, ort.y * 0.13)) * noise(vec2(ort.x * 0.5 + s.y, ort.y * 0.35 + s.x));
		c *= 1.0 - (0.45 * l + 0.22 * exp(-ort.y * 0.7)) * (0.35 + 0.65 * zufall.z) * (1.0 - f.b);
		vec2 n = f.rg * 2.0 - 1.0;
		vec2 zelle = floor(vec2(ort.x / 1.45, ort.y / 3.35)) + floor(s) + step(-6.0, ort.z) * 17.0;
		float z = hash(zelle);
		c = mix(c, c * mix(0.55, 1.5, z), f.b);
		ALBEDO = c;
		NORMAL_MAP = vec3(f.rg + (vec2(hash(zelle + 3.0), hash(zelle + 9.0)) - 0.5) * 0.035 * f.b, 0.0);
		NORMAL_MAP_DEPTH = 1.0;
		ROUGHNESS = mix(0.86, 0.10, f.b);
		SPECULAR = mix(0.35, 0.75, f.b);
		EMISSION = f.b * smoothstep(0.0, 0.08, abend * 1.08 - fract(z * 57.0)) * step(0.55, z) * mix(vec3(1.0, 0.62, 0.30), vec3(1.0, 0.84, 0.62), fract(z * 13.0)) * (0.35 + 0.9 * fract(z * 29.0)) * 1.4;
	} else {
		float e = UV2.x;
		vec3 tint = vec3(1.0);
		if (e < 0.5) { // Steildach: Ziegel rot, braun oder Schiefer
			float d = zufall.y;
			e = d < 0.34 ? 0.0 : (d < 0.68 ? 1.0 : 2.0);
			tint = mix(vec3(0.50, 0.52, 0.54), vec3(0.84, 0.86, 0.90), fract(d * 17.0));
			if (e < 1.5 && e > 0.5) tint = vec3(mix(0.62, 1.0, fract(d * 17.0)));
			else if (fract(d * 31.0) < 0.35) tint *= vec3(0.66, 0.80, 0.92); // brauner Ton
		} else if (e < 2.5 && e > 1.5) {
			tint = vec3(mix(0.7, 1.7, zufall.y)); // Bitumen, Kies, alte Bahnen
		}
		float m = 2.2;
		if (UV2.x < 0.5 && e > 1.5) e = 6.0;
		vec3 c = texture(t_dach, vec3(UV / m, e)).rgb;
		c = mix(c, texture(t_dach, vec3(UV / (m * 3.7) + 0.3, e)).rgb, 0.35) * tint;
		float g = noise(UV * 0.45 + s), k = noise(UV * 1.9 + s.yx);
		c *= mix(0.72, 1.12, g * 0.65 + k * 0.35);
		if (UV2.x > 2.5 && UV2.x < 3.5) { // Brandwand: Putzreste und Rußfahnen
			float art = fract(zufall.z * 7.7); // 40 % frisch verputzt, 32 % blanker Ziegel, der Rest mit Putzresten (wie mauer.gdshader)
			float p = art < 0.40 ? 1.0 : (art < 0.72 ? 0.0 : smoothstep(0.52, 0.60, g * 0.62 + k * 0.38));
			vec3 putz = texture(t_dach, vec3(UV / 3.0, 4.0)).rgb;
			putz = mix(vec3(0.56, 0.52, 0.45), vec3(0.50, 0.49, 0.47), fract(zufall.x * 23.0)) * (0.45 + 0.55 * grau(putz) / max(grau(textureLod(t_dach, vec3(UV, 4.0), 9.0).rgb), 0.05));
			c = mix(c, putz * (0.92 + 0.12 * k), p);
			c *= 1.0 - (art < 0.40 ? 0.14 : 0.28) * noise(vec2(UV.x * 1.3 + s.x, UV.y * 0.08));
		}
		ALBEDO = c;
		ROUGHNESS = UV2.x > 4.5 && UV2.x < 5.5 ? 0.45 : 0.88;
		METALLIC = UV2.x > 4.5 && UV2.x < 5.5 ? 0.5 : 0.0;
		SPECULAR = 0.35;
	}
}
