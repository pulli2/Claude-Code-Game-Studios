shader_type spatial;
render_mode cull_disabled, diffuse_burley;
// Blätter und Halme ohne Textur: Farbe je Exemplar, Durchleuchtung, leichter Wind.
uniform vec3 dark : source_color = vec3(0.06, 0.13, 0.03);
uniform vec3 light : source_color = vec3(0.22, 0.34, 0.09);
uniform float sway = 0.02;
uniform float tall = 0.08; // Höhe, ab der der Wind voll wirkt
varying float tone;
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	tone = fract(sin(dot(floor(MODEL_MATRIX[3].xyz * 37.0), vec3(12.99, 78.23, 37.72))) * 43758.5);
	float k = clamp(VERTEX.y / tall, 0.0, 1.0);
	VERTEX.xz += sway * k * vec2(sin(TIME * 1.7 + w.x * 1.3 + w.z), cos(TIME * 1.3 + w.z * 1.7));
	COLOR.r = k;
}
void fragment() {
	vec3 c = mix(dark, light, clamp(tone * 0.75 + COLOR.r * 0.35, 0.0, 1.0));
	ALBEDO = c * mix(0.55, 1.0, COLOR.r);
	ROUGHNESS = 0.62;
	SPECULAR = 0.35;
	BACKLIGHT = c * 0.7;
}
