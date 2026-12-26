shader_type spatial;
render_mode diffuse_burley;
// Schotterrand einer Landstraße: außen fransen Gras und Erde unregelmäßig hinein, innen liegt feiner Splitt auf dem Asphalt.
uniform sampler2D farbe : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D normale : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D flecken : repeat_enable, filter_linear_mipmap;
uniform float halb = 6.6; // Außenkante, gemessen von der Straßenmitte
uniform bool laengs = true;
varying vec2 w;
varying float quer;

void vertex() {
	w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
	quer = laengs ? VERTEX.z : VERTEX.x;
}

void fragment() {
	vec3 c = texture(farbe, w / 1.5).rgb;
	float rau = texture(flecken, w * 0.045).r * 0.55 + texture(flecken, w * 0.31).r * 0.45;
	float innen = halb - abs(quer); // m bis zur Außenkante
	float korn = dot(c, vec3(0.33));
	ALPHA = smoothstep(0.0, 0.22, innen - rau * 1.7 + 0.15 + (korn - 0.3) * 0.7) * step(0.01, innen);
	float gross = texture(flecken, w * 0.021 + 0.3).r;
	ALBEDO = c * mix(vec3(0.50, 0.46, 0.38), vec3(0.74, 0.70, 0.62), gross);
	NORMAL_MAP = texture(normale, w / 1.5).rgb;
	ROUGHNESS = 0.95;
	SPECULAR = 0.25;
}
