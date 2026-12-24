shader_type spatial;
render_mode depth_draw_always, cull_back;
// Flusswasser: trübes Grünbraun, zwei gegeneinander laufende Wellenbilder, am Ufer durchsichtig.
uniform sampler2D wellen : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tiefe : hint_depth_texture, filter_nearest;
uniform vec3 farbe = vec3(0.030, 0.043, 0.026);
varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	TANGENT = vec3(1.0, 0.0, 0.0);
	BINORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	vec2 p = world.xz;
	float t = TIME;
	vec3 a = texture(wellen, p / vec2(5.0, 9.0) + vec2(0.004, 0.05) * t).xyz;
	vec3 b = texture(wellen, p.yx / vec2(17.0, 11.0) + vec2(0.03, -0.01) * t).xyz;
	vec3 c = texture(wellen, p / 1.7 + vec2(-0.03, 0.12) * t).xyz;
	vec2 n = (a.xy - 0.5) * 0.9 + (b.xy - 0.5) * 0.8 + (c.xy - 0.5) * 0.35;
	float fern = smoothstep(20.0, 220.0, length(VERTEX));
	NORMAL_MAP = vec3(n * mix(0.55, 0.22, fern) + 0.5, 1.0);
	NORMAL_MAP_DEPTH = 0.55;
	float d = texture(tiefe, SCREEN_UV).r;
	vec4 q = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, d, 1.0);
	float dick = max(0.0, -(q.z / q.w) + VERTEX.z);
	ALBEDO = farbe;
	ALPHA = clamp(1.0 - exp(-dick * 2.6), 0.0, 1.0) * 0.97;
	ROUGHNESS = mix(0.06, 0.16, fern);
	SPECULAR = 0.5;
	METALLIC = 0.0;
}
