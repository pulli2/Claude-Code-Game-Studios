shader_type spatial;
render_mode cull_back, diffuse_burley;
// Rinde: COLOR.R Verdeckung, B Windstärke, A Phase.
uniform sampler2D bild : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normalen : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D arm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 ton : source_color = vec3(1.0);
uniform float farbe : hint_range(0.0, 1.0) = 0.6;
uniform float wind = 1.0;

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float t = TIME;
	float boe = 0.6 + 0.4 * sin(t * 0.45 + w.x * 0.05 + w.z * 0.07);
	VERTEX += vec3(sin(t * 1.1 + w.x * 0.35), 0.35 * sin(t * 1.7 + w.z * 0.6), cos(t * 0.9 + w.z * 0.35)) * 0.030 * COLOR.b * boe * wind;
}

void fragment() {
	vec3 c = texture(bild, UV).rgb;
	vec3 a = texture(arm, UV).rgb;
	c = mix(vec3(dot(c, vec3(0.3, 0.6, 0.1))), c, farbe) * ton;
	ALBEDO = c * mix(0.45, 1.0, COLOR.r);
	NORMAL_MAP = texture(normalen, UV).rgb;
	NORMAL_MAP_DEPTH = 1.2;
	ROUGHNESS = clamp(a.g, 0.55, 1.0);
	SPECULAR = 0.3;
	AO = a.r * COLOR.r;
	AO_LIGHT_AFFECT = 0.2;
}
