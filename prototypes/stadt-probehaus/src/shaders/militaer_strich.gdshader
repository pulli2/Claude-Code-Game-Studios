shader_type spatial;
render_mode blend_mix, depth_draw_never;
// Abgefahrene Fahrbahnfarbe auf Beton und Asphalt. COLOR.r: 0 weiß, 1 gelb.
uniform sampler2D spur : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 p;
void vertex() {
	p = VERTEX;
}
void fragment() {
	float w = texture(spur, p.xz / 3.7).r;
	float f = texture(spur, p.xz / 0.9).r;
	float g = texture(spur, p.xz / 1.3 + 0.3).g;
	vec3 c = mix(vec3(0.60, 0.60, 0.57), vec3(0.62, 0.36, 0.03), COLOR.r);
	ALBEDO = c * (0.65 + 0.45 * w);
	ALPHA = clamp((1.15 - smoothstep(0.35, 0.8, w * 0.6 + f * 0.5)) * 0.9 - g * 0.5, 0.06, 0.92);
	ROUGHNESS = 0.7;
}
