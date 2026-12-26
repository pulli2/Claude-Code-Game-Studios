shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never;
uniform sampler2D noise : repeat_enable;
uniform float power = 1.0;
void vertex() {
	mat4 m = VIEW_MATRIX * MODEL_MATRIX;
	vec3 x = normalize(INV_VIEW_MATRIX[0].xyz); // zur Kamera drehen, Hochachse bleibt
	vec3 c = MODEL_MATRIX[3].xyz;
	vec3 s = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), 1.0);
	VERTEX = (inverse(MODEL_MATRIX) * vec4(c + normalize(vec3(x.x, 0.0, x.z)) * VERTEX.x * s.x + vec3(0.0, VERTEX.y * s.y, 0.0), 1.0)).xyz;
}
void fragment() {
	vec2 u = vec2(UV.x, 1.0 - UV.y);
	float o = NODE_POSITION_WORLD.x * 3.7 + NODE_POSITION_WORLD.z * 5.1;
	float n = texture(noise, vec2(u.x * 0.55 + o, u.y * 0.45 - TIME * 0.75)).r;
	float n2 = texture(noise, vec2(u.x * 1.2 - o, u.y * 0.9 - TIME * 1.3)).r;
	float d = abs(u.x - 0.5 + (n - 0.5) * 0.45 * u.y) * 2.0;
	float shape = smoothstep(1.0, 0.15, d / (0.95 - 0.75 * u.y)) * smoothstep(1.0, 0.25, u.y + (n2 - 0.4) * 0.9);
	shape *= smoothstep(0.0, 0.10, u.y);
	ALBEDO = mix(vec3(1.0, 0.16, 0.02), vec3(1.0, 0.72, 0.28), shape * shape) * shape * 3.2 * power;
}
