shader_type spatial;
render_mode cull_disabled;
// Feldanzug: Falten und Schnitt aus der Kleidung der Passanten, darüber Tarndruck im Schnittmuster, feines Gewebe aus der Nähe.
uniform sampler2D t_farbe : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D t_form : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D t_gewebe : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_tarn : filter_linear_mipmap, repeat_enable;
uniform vec3 hell : source_color = vec3(0.50, 0.48, 0.34);
uniform vec3 mitte : source_color = vec3(0.36, 0.41, 0.25);
uniform vec3 braun : source_color = vec3(0.34, 0.26, 0.18);
uniform vec3 dunkel : source_color = vec3(0.17, 0.18, 0.14);
uniform float mittel = 0.15; // mittlere Helligkeit des Stoffs
uniform float kachel = 15.0;
uniform float tarn = 1.0;

void fragment() {
	vec3 s = texture(t_farbe, UV).rgb;
	float falten = clamp(dot(s, vec3(0.33)) / mittel, 0.0, 2.2);
	falten = mix(1.0, falten, 0.35);
	vec3 t = vec3(texture(t_tarn, UV * 2.6).r, texture(t_tarn, UV * 2.9 + 0.41).r, texture(t_tarn, UV * 3.7 + 0.77).r);
	vec3 c = mitte;
	c = mix(c, hell, smoothstep(0.55, 0.57, t.x) * tarn);
	c = mix(c, braun, smoothstep(0.57, 0.59, t.y) * tarn);
	c = mix(c, dunkel, smoothstep(0.63, 0.65, t.z) * tarn);
	c *= falten;
	vec2 n = texture(t_form, UV).rg * 2.0 - 1.0;
	vec2 g = texture(t_gewebe, UV * kachel).rg * 2.0 - 1.0;
	float nah = 1.0 - smoothstep(2.0, 9.0, length(VERTEX));
	NORMAL_MAP = vec3((n * 1.2 + g * 0.6 * nah) * 0.5 + 0.5, 0.0);
	c *= 1.0 - 0.22 * nah * clamp(length(g), 0.0, 1.0);
	float rand = pow(1.0 - clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0), 3.0);
	ALBEDO = mix(c, c * 1.3 + 0.01, rand * 0.6);
	ROUGHNESS = 0.9;
	SPECULAR = 0.22;
}
