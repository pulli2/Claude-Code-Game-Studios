shader_type spatial;
// Fahrzeuglack mit Beklebung: die Folie wird von der Seite, von oben und von vorn/hinten auf die Karosserie projiziert.
// Bildaufbau (blender/bilder.py): vier Bahnen, je laenge x laenge/2 Meter: +x-Seite, -x-Seite, von oben, vorn | hinten. Vorn ist -z.
uniform sampler2D t_folie : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D t_nor : hint_normal, filter_linear_mipmap, repeat_enable;
uniform vec3 lack : source_color = vec3(0.86);
uniform float laenge = 4.84;
uniform float schmutz = 0.35;
varying vec3 p;
varying vec3 n;

void vertex() {
	p = VERTEX;
	n = NORMAL;
}

float hash(vec2 a) { a = fract(a * vec2(0.1031, 0.1030)); a += dot(a, a.yx + 33.33); return fract((a.x + a.y) * a.x); }
float noise(vec2 a) {
	vec2 i = floor(a), f = fract(a);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

void fragment() {
	vec3 q = normalize(n);
	float L = laenge, h = L * 0.5;
	vec2 uv;
	float bahn;
	if (abs(q.x) > 0.62 || (abs(q.x) > abs(q.y) && abs(q.x) > abs(q.z))) {
		bahn = q.x > 0.0 ? 1.0 : 0.0; // im Fahrzeugsystem mit Front -z liegt +x rechts vom Fahrer
		uv = vec2(bahn > 0.5 ? (h - p.z) / L : (p.z + h) / L, 1.0 - p.y / h);
	} else if (q.y > 0.45) {
		bahn = 2.0;
		uv = vec2((p.z + h) / L, 0.5 - p.x / h);
	} else {
		bahn = 3.0;
		uv = q.z < 0.0 ? vec2(0.25 - p.x / L, 1.0 - p.y / h) : vec2(0.75 + p.x / L, 1.0 - p.y / h);
	}
	uv.y = (clamp(uv.y, 0.002, 0.998) + bahn) * 0.25;
	vec4 f = textureGrad(t_folie, uv, vec2(length(dFdx(p)) / L, 0.0), vec2(0.0, length(dFdy(p)) / h * 0.25));
	vec3 c = mix(lack, f.rgb, f.a);
	float s = schmutz * (exp(-max(p.y - 0.15, 0.0) * 3.4) * (0.35 + 0.5 * noise(p.zy * 6.0)) + 0.05 * noise(p.zx * 2.3));
	ALBEDO = mix(c, vec3(0.20, 0.18, 0.155), clamp(s, 0.0, 0.7));
	METALLIC = 0.0;
	ROUGHNESS = mix(0.26, 0.7, clamp(s * 1.5, 0.0, 1.0));
	CLEARCOAT = 0.8 * (1.0 - clamp(s * 2.0, 0.0, 1.0));
	CLEARCOAT_ROUGHNESS = 0.06;
}
