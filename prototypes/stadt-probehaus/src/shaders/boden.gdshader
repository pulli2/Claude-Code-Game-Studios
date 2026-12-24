shader_type spatial;
render_mode diffuse_burley;
// Gewachsener Boden aus zwei Belägen in Weltkoordinaten. COLOR.R mischt sie, die hellen Stellen des Bildes brechen die Kante auf.
uniform sampler2D a_bild : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D a_nor : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D a_arm : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D b_bild : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D b_nor : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D b_arm : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D flecken : repeat_enable, filter_linear_mipmap;
uniform vec3 a_ton = vec3(1.0);
uniform vec3 b_ton = vec3(1.0);
uniform vec2 satt = vec2(1.0); // Farbsättigung beider Beläge
uniform float a_mass = 2.0;
uniform float b_mass = 2.0;
varying vec2 w;

void vertex() {
	w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

// zweite, gedrehte Lage gegen sichtbare Wiederholung
vec4 lage(sampler2D t, vec2 u, float k) {
	vec2 v = mat2(vec2(0.819, 0.574), vec2(-0.574, 0.819)) * u * 0.83 + 0.37;
	return mix(texture(t, u), texture(t, v), k);
}

void fragment() {
	float gross = texture(flecken, w * 0.021).r;
	float k = smoothstep(0.40, 0.60, texture(flecken, w * 0.11 + 0.5).r);
	vec4 ca = lage(a_bild, w / a_mass, k);
	vec4 cb = lage(b_bild, w / b_mass, k);
	ca.rgb = mix(vec3(dot(ca.rgb, vec3(0.3, 0.6, 0.1))), ca.rgb, satt.x);
	cb.rgb = mix(vec3(dot(cb.rgb, vec3(0.3, 0.6, 0.1))), cb.rgb, satt.y);
	float m = smoothstep(0.38, 0.62, COLOR.r + (dot(ca.rgb, vec3(0.33)) - 0.25) * 0.5 + (texture(flecken, w * 0.35).r - 0.5) * 0.35);
	ALBEDO = mix(ca.rgb * a_ton, cb.rgb * b_ton, m) * mix(0.82, 1.16, gross);
	NORMAL_MAP = mix(lage(a_nor, w / a_mass, 0.0), lage(b_nor, w / b_mass, 0.0), m).rgb;
	NORMAL_MAP_DEPTH = 1.2;
	vec3 arm = mix(lage(a_arm, w / a_mass, k), lage(b_arm, w / b_mass, k), m).rgb;
	ROUGHNESS = clamp(arm.g, 0.6, 1.0);
	AO = arm.r;
	SPECULAR = 0.25;
}
