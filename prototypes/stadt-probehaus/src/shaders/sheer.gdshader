shader_type spatial;
render_mode cull_disabled, blend_mix, depth_draw_opaque;
uniform float alpha = 0.6;
uniform sampler2D t_diff : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D t_arm : filter_linear_mipmap_anisotropic;
uniform vec3 tint : source_color = vec3(1.0);
uniform float tile = 0.5;
void fragment() {
	vec2 uv = UV / tile;
	float l = dot(texture(t_diff, uv).rgb, vec3(0.33)) / max(dot(textureLod(t_diff, uv, 10.0).rgb, vec3(0.33)), 0.05);
	ALBEDO = tint * mix(1.0, l, 0.8);
	NORMAL_MAP = texture(t_nor, uv).rgb;
	ROUGHNESS = 0.93;
	SPECULAR = 0.2;
	BACKLIGHT = tint * 0.6;
	ALPHA = alpha * (0.75 + 0.5 * pow(clamp(1.0 - abs(dot(NORMAL, VIEW)), 0.0, 1.0), 1.5));
}
