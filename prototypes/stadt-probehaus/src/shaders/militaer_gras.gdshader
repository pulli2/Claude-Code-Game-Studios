shader_type spatial;
render_mode cull_disabled, diffuse_burley;
// Halme rund um die Kamera. Die Büschel liegen fest auf einem Feld von umfang × umfang Metern und werden hier so
// weitergereicht, dass das Feld der Kamera folgt; Höhe und Bewuchs kommen aus den Karten des Lageplans.
uniform sampler2D karte_b : filter_linear, repeat_disable;
uniform sampler2D hoehen : filter_linear, repeat_disable;
uniform vec4 feld;
uniform float umfang = 24.0;
uniform float innen = 0.0; // näher stehen die feinen Halme
uniform mat4 welt; // Szene -> Welt
uniform mat4 lokal;
varying vec3 tone;
varying float hoch;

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

void vertex() {
	vec3 cam = (lokal * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz;
	vec3 o = (lokal * MODEL_MATRIX[3]).xyz;
	vec2 fuss = o.xz + floor((cam.xz - o.xz) / umfang + 0.5) * umfang;
	vec2 k = (fuss - feld.xy) / feld.zw;
	float h = textureLod(karte_b, k, 0.0).a;
	float y = textureLod(hoehen, k * (1.0 - 1.0 / vec2(textureSize(hoehen, 0))) + 0.5 / vec2(textureSize(hoehen, 0)), 0.0).r;
	float d = length(fuss - cam.xz);
	float da = smoothstep(0.05, 0.30, h) * (1.0 - smoothstep(umfang * 0.38, umfang * 0.5, d)) * smoothstep(innen * 0.7, innen + 0.01, d + 0.02);
	if (k.x < 0.0 || k.y < 0.0 || k.x > 1.0 || k.y > 1.0) {
		da = 0.0;
	}
	float lang = pow(h, 1.6) * 0.62 * (0.55 + 0.9 * noise(fuss * 0.8));
	hoch = UV.y;
	vec3 v = mat3(MODEL_MATRIX) * VERTEX;
	v.y *= lang * da;
	v.xz *= mix(1.0, 1.0 + lang * 1.6, hoch) * step(0.01, da);
	float wind = sin(TIME * 1.7 + fuss.x * 0.7 + fuss.y * 0.45) * 0.5 + sin(TIME * 3.9 + fuss.x * 2.1) * 0.25;
	v.xz += vec2(1.0, 0.4) * wind * 0.14 * hoch * hoch * lang;
	VERTEX = (welt * vec4(fuss.x + v.x, y - 0.015 + v.y, fuss.y + v.z, 1.0)).xyz;
	if (da < 0.02) {
		VERTEX = (welt * vec4(fuss.x, y - 1.0, fuss.y, 1.0)).xyz;
	}
	VERTEX = (inverse(MODEL_MATRIX) * vec4(VERTEX, 1.0)).xyz;
	NORMAL = normalize(mix(NORMAL, vec3(0.0, 1.0, 0.0), 0.75));
	float dry = smoothstep(0.50, 0.95, noise(fuss * 0.11) * 0.8 + 0.35 * hash(floor(fuss * 40.0)) + h * 0.15);
	tone = mix(vec3(0.075, 0.118, 0.028), vec3(0.20, 0.185, 0.080), dry) * (0.75 + 0.5 * hash(floor(fuss * 57.0)));
}

void fragment() {
	ALBEDO = tone * mix(0.42, 1.25, hoch);
	ROUGHNESS = 0.72;
	SPECULAR = 0.2;
	BACKLIGHT = tone * 0.5 * hoch;
	AO = mix(0.5, 1.0, hoch);
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
}
