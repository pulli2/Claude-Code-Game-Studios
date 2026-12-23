shader_type spatial;
render_mode cull_disabled, specular_schlick_ggx;
uniform float flow = 0.0; // 0 = ruhige Fläche im Trog, 1 = Strahl
uniform vec3 tint = vec3(0.03, 0.055, 0.05);
uniform float cover = 0.80; // Deckkraft der ruhigen Fläche
uniform vec2 repeat = vec2(1.0);
uniform sampler2D ripple : hint_normal, repeat_enable;
void fragment() {
	vec2 u = UV * repeat * mix(1.6, 3.0, flow) + vec2(TIME * 0.02, -TIME * mix(0.015, 2.4, flow));
	vec3 a = texture(ripple, u).rgb;
	vec3 b = texture(ripple, u * 1.7 - vec2(TIME * 0.025, 0.0)).rgb;
	NORMAL_MAP = mix(a, b, 0.5);
	NORMAL_MAP_DEPTH = mix(0.25, 1.2, flow);
	ALBEDO = mix(tint, vec3(0.75, 0.82, 0.85), flow);
	ALPHA = mix(cover, 0.26, flow);
	ROUGHNESS = 0.10;
	SPECULAR = 0.6;
}
