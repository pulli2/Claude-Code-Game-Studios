shader_type spatial;
render_mode cull_disabled;
// Fernmodelle der Einfamilienhäuser (blender/fernvilla.py). UV.x = Rolle / 8, COLOR = fester Ton,
// INSTANCE_CUSTOM.x = Farbfassung (StadtRand.FASSUNG), y Helligkeit, z Licht am Abend.
uniform vec3 wand[10];
uniform vec3 dach[10];
uniform vec3 holz[10];
uniform float abend = 0.0;
varying flat vec4 zufall;
varying vec3 ort;
varying flat float rolle;

float hash(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }

void vertex() {
	zufall = INSTANCE_CUSTOM;
	ort = VERTEX;
	rolle = floor(UV.x * 8.0);
}

void fragment() {
	int k = int(zufall.x * 9.99);
	vec3 c = COLOR.rgb;
	ROUGHNESS = 0.85;
	SPECULAR = 0.35;
	if (rolle == 1.0) {
		c = wand[k] * (1.0 - 0.18 * exp(-ort.y * 0.8));
	} else if (rolle == 2.0) {
		c = dach[k] * (0.86 + 0.22 * hash(floor(vec2(ort.x * 3.2, ort.y * 4.5))));
	} else if (rolle == 3.0) {
		c = holz[k];
	} else if (rolle == 4.0) {
		float z = hash(floor(vec2(ort.x / 2.2, ort.z / 3.0)) + floor(ort.y / 2.7) * 7.0 + floor(zufall.z * 91.0));
		c = mix(vec3(0.010, 0.013, 0.016), vec3(0.05, 0.05, 0.045), z * z);
		ROUGHNESS = 0.08;
		SPECULAR = 0.7;
		EMISSION = smoothstep(0.0, 0.08, abend * 1.08 - fract(z * 57.0)) * step(0.45, z) * vec3(1.0, 0.66, 0.36) * (0.4 + fract(z * 29.0));
	}
	ALBEDO = c * mix(0.88, 1.10, zufall.y);
}
