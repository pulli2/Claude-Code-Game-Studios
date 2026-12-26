shader_type spatial;
// Teppichfliesen 50 cm, abwechselnd verlegt, mit feinen Streifen und Laufspuren. Lage nach Weltmaß.
uniform sampler2D t_diff : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 farbe : source_color = vec3(0.1, 0.16, 0.3);
uniform vec3 akzent : source_color = vec3(0.3, 0.4, 0.6);
varying vec3 world;

void vertex() {
	world = VERTEX; // Teile liegen im Netz schon in Hauskoordinaten, so bleibt das Muster auch bei gedrehtem Haus stehen
	TANGENT = vec3(1.0, 0.0, 0.0);
	BINORMAL = vec3(0.0, 0.0, 1.0);
}

float hash(vec2 p) {
	p = fract(p * vec2(0.1031, 0.1030));
	p += dot(p, p.yx + 33.33);
	return fract((p.x + p.y) * p.x);
}

float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

void fragment() {
	vec2 p = world.xz;
	vec2 cell = floor(p / 0.5);
	bool quer = mod(cell.x + cell.y, 2.0) > 0.5;
	vec2 q = quer ? p.yx : p;
	float weave = dot(texture(t_diff, q / 0.35).rgb, vec3(0.333));
	float line = floor(q.x / 0.0125);
	float fade = 1.0 - smoothstep(0.004, 0.02, fwidth(q.x));
	float k = mix(0.5, hash(vec2(line, floor(q.y / 0.5) + cell.x * 7.0)), fade);
	vec3 c = mix(farbe, akzent, smoothstep(0.72, 1.0, k) * 0.55 + 0.07 * hash(cell));
	c *= (0.55 + 0.9 * weave) * (quer ? 0.90 : 1.06) * mix(0.93, 1.06, hash(cell + 5.0));
	float walk = noise(p * 0.35) * 0.6 + noise(p * 1.3) * 0.4;
	c = mix(c, c * 0.72 + vec3(0.012), smoothstep(0.5, 0.8, walk));
	vec2 e = abs(fract(p / 0.5) - 0.5) * 0.5;
	float w = fwidth(p.x) + fwidth(p.y);
	c *= 1.0 - 0.35 * (1.0 - smoothstep(0.0, 0.002 + w, 0.25 - max(e.x, e.y))) * clamp(0.006 / w, 0.0, 1.0);
	ALBEDO = c;
	ROUGHNESS = 0.96;
	SPECULAR = 0.2;
	NORMAL_MAP = texture(t_nor, q / 0.35).rgb;
	NORMAL_MAP_DEPTH = 0.8;
}
