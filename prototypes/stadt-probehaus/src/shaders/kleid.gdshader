shader_type spatial;
render_mode cull_disabled;
// Kleidung der Passanten: Farbe und Falten aus dem Schnittmuster, dazu feines Gewebe aus der Nähe und weicher Flor am Rand.
uniform sampler2D t_farbe : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D t_form : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D t_gewebe : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 ton : source_color = vec4(1.0);
uniform float kachel = 15.0;

void fragment() {
	vec3 c = texture(t_farbe, UV).rgb * ton.rgb;
	vec2 n = texture(t_form, UV).rg * 2.0 - 1.0;
	vec2 g = texture(t_gewebe, UV * kachel).rg * 2.0 - 1.0;
	float nah = 1.0 - smoothstep(2.0, 9.0, length(VERTEX));
	NORMAL_MAP = vec3((n + g * 0.55 * nah) * 0.5 + 0.5, 0.0);
	c *= 1.0 - 0.22 * nah * clamp(length(g), 0.0, 1.0);
	float rand = pow(1.0 - clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0), 3.0);
	ALBEDO = mix(c, c * 1.35 + 0.012, rand * 0.6);
	ROUGHNESS = 0.88;
	SPECULAR = 0.26;
}
