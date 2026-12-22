shader_type spatial;
// Heller Marmor mit feinen Adern (Verzerrtes Rauschen im Raum, dadurch nahtlos um Kanten).
uniform float tile = 1.0;
varying vec3 wp;
float hash(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float noise(vec3 x) {
	vec3 i = floor(x), f = fract(x);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
float fbm(vec3 p) { float s = 0.0, a = 0.5; for (int i = 0; i < 5; i++) { s += a * noise(p); p = p * 2.03 + 5.0; a *= 0.5; } return s; }
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 q = wp * 2.2 + 1.6 * vec3(fbm(wp * 1.7), fbm(wp * 1.7 + 9.0), fbm(wp * 1.7 + 4.0));
	float v = pow(clamp(1.0 - abs(2.0 * fbm(q) - 1.0), 0.0, 1.0), 14.0);
	float v2 = pow(clamp(1.0 - abs(2.0 * fbm(q * 2.7 + 3.0) - 1.0), 0.0, 1.0), 18.0);
	vec3 c = mix(vec3(0.80, 0.79, 0.77), vec3(0.66, 0.66, 0.67), fbm(wp * 1.3));
	c = mix(c, vec3(0.30, 0.30, 0.32), v * 0.65);
	c = mix(c, vec3(0.45, 0.43, 0.40), v2 * 0.35);
	ALBEDO = c;
	ROUGHNESS = 0.14;
	SPECULAR = 0.55;
}
