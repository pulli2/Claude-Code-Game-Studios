shader_type spatial;
// Lackierte und hölzerne Möbel und Spielgeräte mit Gebrauchsspuren: abgegriffene Kanten, abgeplatzter Lack, Kratzer, Griffspuren.
// Vertexfarbe aus blender/kit.py: RG Lage auf der Fläche (0..1), BA Wurzel der Kantenlängen / 4 m. Weiß = Fläche ohne Kantenmaß.
uniform bool mit_bild = false;
uniform sampler2D t_diff : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D t_arm : hint_default_white, filter_linear_mipmap_anisotropic;
uniform sampler2D t_spuren : filter_linear_mipmap_anisotropic; // R Kratzer, G Schmutz, B Abplatzen
uniform vec3 farbe : source_color = vec3(0.5);
uniform vec3 grund : source_color = vec3(0.50, 0.36, 0.22); // was unter dem Lack liegt
uniform float grund_metall = 0.0;
uniform float tile = 1.2;
uniform float rauh = 0.44;
uniform float metall = 0.0;
uniform float bumpy = 0.3;
uniform float menge = 1.0;
varying vec3 wp;
varying flat float stueck;

float hash(float n) { return fract(sin(n * 12.9898) * 43758.5453); }

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	stueck = hash(dot(floor(MODEL_MATRIX[3].xyz * 9.0 + 0.5), vec3(1.0, 5.31, 2.77))); // jedes Möbel altert anders
}

void fragment() {
	vec2 uv = UV / tile;
	vec2 us = UV / 1.5 + vec2(stueck * 7.3, stueck * 3.1);
	vec3 s = texture(t_spuren, us).rgb;
	float fein = texture(t_spuren, us * 3.7 + 0.4).b;
	float px = length(fwidth(UV)) * 0.7;
	vec2 m = COLOR.ba * COLOR.ba * 4.0;
	bool daten = COLOR.r + COLOR.g + COLOR.b + COLOR.a < 3.98;
	float d = 1.0;
	if (daten) {
		vec2 e = min(COLOR.rg, 1.0 - COLOR.rg) * m;
		d = min(m.x, m.y) < 0.007 ? 0.0 : min(e.x, e.y);
	}
	vec3 col = farbe, n = texture(t_nor, uv).rgb * 2.0 - 1.0;
	float r = rauh, ao = 1.0;
	if (mit_bild) {
		vec3 arm = texture(t_arm, uv).rgb;
		col = texture(t_diff, uv).rgb * farbe;
		r = clamp(arm.g * rauh, 0.0, 1.0);
		ao = arm.r;
	} else {
		n.xy *= bumpy;
	}
	float alt = menge * mix(0.55, 1.25, stueck);
	// Lack blättert an den Kanten, vereinzelt auch auf der Fläche
	float ab = s.b * 0.65 + fein * 0.35;
	float grenze = 1.06 - 0.27 * exp(-d / 0.0035) - 0.09 * exp(-d / 0.014) - (alt - 1.0) * 0.06;
	float w = 0.012 + px * 1.5;
	float weg = smoothstep(grenze - w, grenze + w, ab) * smoothstep(0.2, 0.5, alt);
	float rand = smoothstep(grenze - w * 4.0, grenze, ab) * (1.0 - weg);
	float kratz = s.r * clamp(alt * 0.8, 0.0, 1.0);
	float dreck = clamp((s.g - 0.40) * 1.5 + 0.25 * exp(-d / 0.03), 0.0, 1.0) * alt;
	col *= 1.0 - 0.30 * dreck * vec3(0.85, 1.0, 1.25);
	col = mix(col, col * 1.12 + 0.035, exp(-d / 0.010) * 0.6); // blank geriebene Kante
	if (mit_bild) { // Holz: Kanten dunkel von Händen, Kerben heller
		col *= 1.0 - 0.35 * weg;
		col = mix(col, col * 1.35 + 0.02, kratz * 0.55);
	} else {
		col = mix(col, grund * (0.75 + 0.5 * fein), weg);
		col = mix(col, mix(col * 1.3 + 0.05, grund, 0.35), kratz * 0.45 * (1.0 - weg));
		col *= 1.0 - 0.25 * rand;
	}
	ALBEDO = clamp(col, 0.0, 0.92);
	ROUGHNESS = clamp(r + dreck * 0.16 + kratz * 0.18 + weg * 0.30 - exp(-d / 0.012) * 0.06, 0.08, 1.0);
	METALLIC = mix(metall, grund_metall, mit_bild ? 0.0 : weg);
	vec2 g = vec2(dFdx(weg), dFdy(weg)) * 0.12 / (1.0 + px * 900.0);
	NORMAL_MAP = vec3(clamp(n.xy - (mit_bild ? vec2(0.0) : g), -0.9, 0.9) * 0.5 + 0.5, 1.0);
	NORMAL_MAP_DEPTH = 1.0;
	AO = ao;
	SPECULAR = 0.45;
}
