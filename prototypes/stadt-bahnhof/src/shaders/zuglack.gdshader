shader_type spatial;
render_mode cull_back;
// Lack und Metall der Schienenfahrzeuge: Bremsstaub von unten, Regenläufer an den Seiten, Ruß auf dem Dach, Rost an
// abgeplatzten Stellen. UV in Metern. Die Höhe über der Schiene kommt aus der Weltlage (Schienenoberkante = `schiene`).

uniform sampler2D t_maske : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_rost : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 farbe : source_color = vec3(0.5);
uniform float metall = 0.0;
uniform float rauh = 0.35;
uniform float lack = 0.6;
uniform float schmutz = 0.4;
uniform float rost = 0.0;
uniform float relief = 0.25;
uniform float kachel = 2.5;
uniform float schiene = 0.0;
varying vec3 welt;
varying vec3 wn;

void vertex() {
	welt = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	float h = welt.y - schiene;
	vec3 m = texture(t_maske, UV * 0.41 + 0.13).rgb;
	vec3 m2 = texture(t_maske, UV * 0.11 + 0.57).rgb;
	float fleck = m.b * 0.6 + m2.b * 0.7;
	float lauf = texture(t_maske, vec2(UV.x * 1.3, UV.y * 0.045 + 0.2)).b; // senkrecht gezogen
	float seite = 1.0 - smoothstep(0.35, 0.8, abs(wn.y));
	float oben = smoothstep(0.45, 0.95, wn.y) * smoothstep(2.6, 3.4, h);
	float staub = (1.0 - smoothstep(0.55, 2.1, h + (fleck - 0.5) * 0.9)) * 0.85 + 0.10 * fleck;
	float ablauf = smoothstep(0.40, 0.95, lauf) * seite * 0.42;
	float d = clamp((staub + ablauf + oben * (0.55 + 0.5 * fleck)) * schmutz, 0.0, 0.93);
	vec3 dreck = mix(vec3(0.115, 0.088, 0.066), vec3(0.055, 0.052, 0.050), oben);
	vec3 c = farbe * (0.96 + 0.08 * m2.g);
	c = mix(c, dreck, d);
	float grenze = mix(0.047, 0.063, rost) + 0.05 * (0.5 - m2.b) + 0.05 * (1.0 - smoothstep(0.5, 1.5, h)); // Rost sitzt eher unten
	float r = (1.0 - smoothstep(grenze - 0.02, grenze + 0.02, m.b)) * step(0.001, rost);
	c = mix(c, texture(t_rost, UV * 0.7).rgb * 0.85, r);
	ALBEDO = c;
	METALLIC = metall * (1.0 - max(d * 0.85, r));
	ROUGHNESS = clamp(mix(rauh, 0.88, max(d, r)) + (m2.g - 0.4) * 0.10, 0.05, 1.0);
	SPECULAR = 0.5;
	NORMAL_MAP = texture(t_nor, UV / kachel).rgb;
	NORMAL_MAP_DEPTH = relief + r * 0.5;
	CLEARCOAT = lack * (1.0 - max(d, r));
	CLEARCOAT_ROUGHNESS = 0.06 + 0.25 * d;
}
