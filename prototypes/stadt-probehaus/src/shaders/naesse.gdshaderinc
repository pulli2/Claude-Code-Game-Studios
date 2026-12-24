// Nässe nach dem Regen: feuchte Flächen (x) und stehende Pfützen (y). Von Fahrbahn und Platz gemeinsam benutzt.
float n_hash(vec2 p) {
	p = fract(p * vec2(0.1031, 0.1030));
	p += dot(p, p.yx + 33.33);
	return fract((p.x + p.y) * p.x);
}
float n_rauschen(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(n_hash(i), n_hash(i + vec2(1, 0)), f.x), mix(n_hash(i + vec2(0, 1)), n_hash(i + vec2(1, 1)), f.x), f.y);
}
// senke: 0..1, wo Wasser stehen bleibt (Fugen, Spurrinnen); hang: 0..1, wo es abläuft
vec3 n_pfuetze(vec2 p, float nass, float senke, float hang) {
	float a = n_rauschen(p * 0.13 + 7.3) * 0.55 + n_rauschen(p * 0.47 + 2.1) * 0.30 + n_rauschen(p * 1.9 + 5.0) * 0.12 + n_rauschen(p * 7.0) * 0.03;
	float grenze = mix(1.05, 0.50, nass) - senke * 0.10 + hang * 0.25;
	float wasser = smoothstep(grenze, grenze + 0.035, a) * step(0.01, nass);
	float feucht = smoothstep(grenze - 0.26, grenze - 0.02, a) * smoothstep(0.0, 0.25, nass);
	return vec3(max(feucht, wasser), wasser, a);
}
