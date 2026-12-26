shader_type spatial;
render_mode diffuse_burley;
// Gehweg: Pflaster mit Sand in den Fugen und hellem Staub am Rand. UV in Metern (x quer, y längs), COLOR.R Randnähe, COLOR.G feuchter Schmutz.
uniform sampler2D bild : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D normalen : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D arm : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D sand : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D flecken : repeat_enable, filter_linear_mipmap;
uniform vec3 ton = vec3(1.0);
uniform float mass = 2.0;
uniform float versandung : hint_range(0.0, 1.0) = 0.5;
uniform float relief = 1.4;

void fragment() {
	vec3 c = texture(bild, UV / mass).rgb * ton;
	vec3 a = texture(arm, UV / mass).rgb;
	float gross = texture(flecken, UV * 0.06).r;
	float fein = texture(flecken, UV * 0.43 + 0.3).r;
	c *= mix(0.78, 1.18, gross) * mix(0.92, 1.06, fein);
	float tief = 1.0 - smoothstep(0.45, 0.95, a.r); // Fugen liegen im Verdeckungsbild dunkel
	float s = clamp(tief * 0.75 + smoothstep(0.35, 1.0, COLOR.r + (fein - 0.5) * 0.9 + (gross - 0.5) * 0.5) * 0.85, 0.0, 1.0) * versandung;
	c = mix(c, texture(sand, UV * 0.7).rgb * vec3(1.05, 0.98, 0.86), s);
	c *= 1.0 - 0.35 * COLOR.g;
	ALBEDO = c;
	NORMAL_MAP = texture(normalen, UV / mass).rgb;
	NORMAL_MAP_DEPTH = relief * (1.0 - s * 0.7);
	ROUGHNESS = mix(clamp(a.g, 0.45, 1.0), 0.95, s);
	AO = a.r;
	SPECULAR = 0.35;
}
