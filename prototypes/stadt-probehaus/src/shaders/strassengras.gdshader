shader_type spatial;
render_mode cull_disabled, diffuse_burley;
// Halme rund um die Spielfigur auf dem Gelände des Straßennetzes. Höhe und Dichte kommen aus der Halmkarte
// (tools/strassennetz.py): R und G die Höhe mit 16 Bit, B die Dichte; Zeile 0 liegt im Norden.
uniform sampler2D karte : filter_nearest, repeat_disable;
uniform vec4 lage; // x0, y1, Maschenweite, tiefster Punkt
uniform float umfang = 64.0;
uniform vec3 mitte;
uniform float weite = 26.0;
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
vec2 punkt(ivec2 i) {
	vec3 c = floor(texelFetch(karte, clamp(i, ivec2(0), textureSize(karte, 0) - 1), 0).rgb * 255.0 + 0.5);
	return vec2(lage.w + (c.r * 256.0 + c.g) / 65535.0 * umfang, c.b / 255.0);
}
vec2 grund(vec2 w) {
	vec2 g = vec2(w.x - lage.x, lage.y + w.y) / lage.z;
	ivec2 i = ivec2(floor(g));
	vec2 f = fract(g);
	return mix(mix(punkt(i), punkt(i + ivec2(1, 0)), f.x), mix(punkt(i + ivec2(0, 1)), punkt(i + ivec2(1, 1)), f.x), f.y);
}

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec2 fuss = w.xz - (MODEL_MATRIX * vec4(vec3(CUSTOM0.x, 0.0, CUSTOM0.y), 0.0)).xz;
	hoch = UV.y;
	vec2 g = grund(fuss);
	float k = smoothstep(0.12, 0.7, g.y + (noise(fuss * 1.7) - 0.5) * 0.35);
	k *= 1.0 - smoothstep(weite * 0.62, weite, length(fuss - mitte.xz));
	k *= 0.5 + 1.1 * noise(fuss * 0.6);
	float wind = sin(TIME * 1.7 + fuss.x * 0.7 + fuss.y * 0.45) * 0.5 + sin(TIME * 3.9 + fuss.x * 2.1) * 0.25;
	vec2 bow = (w.xz - fuss) * k + vec2(1.0, 0.4) * wind * 0.035 * hoch * hoch * k;
	vec3 z = vec3(fuss.x + bow.x, g.x - 0.02 + (w.y - MODEL_MATRIX[3].y) * k, fuss.y + bow.y);
	if (k < 0.05) {
		z = vec3(fuss.x, g.x - 0.6, fuss.y);
	}
	VERTEX = (inverse(MODEL_MATRIX) * vec4(z, 1.0)).xyz;
	NORMAL = normalize(mix(NORMAL, vec3(0.0, 1.0, 0.0), 0.72));
	float dry = smoothstep(0.55, 0.9, noise(fuss * 0.11) + 0.35 * hash(floor(fuss * 40.0)));
	tone = mix(vec3(0.085, 0.130, 0.030), vec3(0.24, 0.20, 0.085), dry) * (0.75 + 0.5 * hash(floor(fuss * 57.0)));
}

void fragment() {
	ALBEDO = tone * mix(0.38, 1.25, hoch);
	ROUGHNESS = 0.7;
	SPECULAR = 0.25;
	BACKLIGHT = tone * 0.55 * hoch;
	AO = mix(0.45, 1.0, hoch);
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
}
