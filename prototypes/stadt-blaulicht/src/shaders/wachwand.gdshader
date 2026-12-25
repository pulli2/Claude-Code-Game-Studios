shader_type spatial;
// Wie bahnwand.gdshader, das Fugenraster hängt aber am Gebäude (ursprung) und wandert beim Versetzen mit. Wand- und Paneelflächen: Plattenfugen, Tonunterschiede, Putzstruktur, Schuhstreifen und Staub über dem Boden.

uniform sampler2D t_nor : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_arm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 farbe = vec3(0.8);
uniform vec2 platte = vec2(0.0);
uniform float tile = 1.6;
uniform float tiefe = 0.2;
uniform float rau = 0.6;
uniform float metall = 0.0;
uniform float schmutz = 1.0;
uniform float fuge = 0.004; // halbe Fugenbreite in Metern
uniform float fugenton = 0.28;
uniform float geschoss = 100.0;
instance uniform vec3 ursprung = vec3(0.0);
varying vec3 world;
varying vec3 dir;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - ursprung;
	dir = normalize(MODEL_NORMAL_MATRIX * NORMAL);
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
	bool flat_ = abs(dir.y) > 0.6;
	vec2 p = flat_ ? world.xz : vec2(abs(dir.x) > abs(dir.z) ? world.z : world.x, world.y);
	vec3 c = farbe;
	float line = 0.0;
	float h = mod(world.y + 0.001, geschoss); // Höhe über dem Boden des Geschosses
	if (platte.x > 0.0) {
		vec2 cell = floor(p / platte);
		c *= mix(0.94, 1.04, hash(cell + 1.3));
		vec2 rand_ = (0.5 - abs(fract(p / platte) - 0.5)) * platte;
		vec2 w = fwidth(p);
		line = max(1.0 - smoothstep(fuge, fuge + w.x, rand_.x), 1.0 - smoothstep(fuge, fuge + w.y, rand_.y));
		line *= clamp(fuge * 2.5 / max(w.x, w.y), 0.12, 1.0);
	}
	float n = noise(p * 0.7) * 0.6 + noise(p * 3.1) * 0.4;
	c *= mix(0.93, 1.03, n);
	float r = rau + 0.16 * (n - 0.5) + 0.10 * (texture(t_arm, p / tile).g - 0.6);
	if (schmutz > 0.0 && !flat_) {
		float low = exp(-max(h, 0.0) * 3.2);
		float scuff = smoothstep(0.55, 0.85, noise(p * vec2(2.6, 26.0))) * exp(-pow((h - 0.22) / 0.16, 2.0));
		float drip = smoothstep(0.62, 0.95, noise(vec2(p.x * 9.0, p.y * 0.5))) * 0.5;
		c = mix(c, c * vec3(0.52, 0.49, 0.45), schmutz * clamp(low * (0.25 + 0.5 * n) + 0.5 * scuff + 0.10 * drip * n, 0.0, 0.7));
		r += 0.15 * low * schmutz;
	}
	ALBEDO = c * mix(1.0, fugenton, line);
	ROUGHNESS = clamp(r, 0.1, 1.0);
	METALLIC = metall * (1.0 - line);
	vec3 t = texture(t_nor, p / tile).rgb * 2.0 - 1.0; // Struktur ohne UV: Achsen aus der Wandrichtung
	vec3 au = flat_ ? vec3(1, 0, 0) : (abs(dir.x) > abs(dir.z) ? vec3(0, 0, 1) : vec3(1, 0, 0));
	vec3 av = flat_ ? vec3(0, 0, 1) : vec3(0, 1, 0);
	NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4(au * t.x + av * t.y, 0.0)).xyz * tiefe);
	AO = 1.0 - 0.5 * line;
}
