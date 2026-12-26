shader_type spatial;
render_mode cull_disabled;
// Karierter Stoff aus der Lage im Haus: Streifen quer und hoch, wo beide treffen am dunkelsten.
uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 q;
void vertex() {
	q = VERTEX;
	UV = VERTEX.xy * 2.0;
}
void fragment() {
	vec2 p = q.xy / 0.045;
	vec2 w = fwidth(p);
	vec2 f = abs(fract(p * 0.5) - 0.5) * 2.0;
	vec2 s = mix(smoothstep(0.5 - w, 0.5 + w, f), vec2(0.5), clamp(w * 1.5 - 0.5, 0.0, 1.0));
	ALBEDO = mix(vec3(0.80, 0.77, 0.70), vec3(0.50, 0.025, 0.025), (s.x + s.y) * 0.5);
	ROUGHNESS = 0.92;
	NORMAL_MAP = texture(t_nor, UV).rgb;
	BACKLIGHT = vec3(0.22, 0.14, 0.12);
}
