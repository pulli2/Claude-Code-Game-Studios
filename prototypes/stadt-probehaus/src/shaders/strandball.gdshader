shader_type spatial;
// Volleyball: drei Farben in gebogenen Bahnen mit Nähten
varying vec3 k;
void vertex() { k = normalize(VERTEX); }
void fragment() {
	vec3 a = abs(k);
	float achse = step(a.y, a.x) * step(a.z, a.x) + 2.0 * step(a.x, a.y) * step(a.z, a.y) * (1.0 - step(a.y, a.x) * step(a.z, a.x));
	vec2 q = achse > 1.5 ? k.xz / a.y : (achse > 0.5 ? k.yz / a.x : k.yx / a.z);
	float bahn = floor((q.x * 0.5 + 0.5) * 3.0);
	float naht = min(abs(fract((q.x * 0.5 + 0.5) * 3.0) - 0.5), 0.5);
	float kante = 1.0 - max(abs(q.x), abs(q.y));
	vec3 f = mod(bahn + achse, 3.0) < 1.0 ? vec3(0.90, 0.72, 0.10) : (mod(bahn + achse, 3.0) < 2.0 ? vec3(0.90, 0.88, 0.82) : vec3(0.06, 0.20, 0.45));
	f *= mix(0.45, 1.0, smoothstep(0.0, 0.06, 0.5 - naht) * smoothstep(0.0, 0.03, kante));
	ALBEDO = f;
	ROUGHNESS = 0.5;
	SPECULAR = 0.4;
}
