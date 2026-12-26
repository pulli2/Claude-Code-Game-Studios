shader_type spatial;
render_mode cull_disabled, diffuse_burley;
// Grashalme als Netz. COLOR: R Höhe am Halm, G Farbton, B Anteil trocken, A Phase. INSTANCE_CUSTOM.x Ton des Büschels.
uniform vec3 unten : source_color = vec3(0.10, 0.14, 0.04);
uniform vec3 oben : source_color = vec3(0.30, 0.40, 0.12);
uniform vec3 trocken : source_color = vec3(0.58, 0.50, 0.28);
uniform sampler2D flecken : repeat_enable, filter_linear_mipmap;
uniform float wind = 1.0;
varying vec4 halm;
varying float fleck;

void vertex() {
	halm = COLOR;
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	fleck = mix(texture(flecken, w.xz * 0.045).r, INSTANCE_CUSTOM.x, 0.45);
	float boe = 0.5 + 0.5 * sin(TIME * 0.9 + w.x * 0.22 + w.z * 0.31);
	float zug = (sin(TIME * 1.9 + w.x * 0.9 + COLOR.a * 2.0) * 0.6 + sin(TIME * 4.3 + COLOR.a * 30.0) * 0.25) * boe;
	VERTEX += vec3(zug, 0.0, zug * 0.6) * COLOR.r * COLOR.r * 0.16 * length(vec2(VERTEX.y, 0.02)) * wind;
}

void fragment() {
	vec3 c = mix(unten, oben, smoothstep(0.0, 0.9, halm.r));
	c *= mix(vec3(0.70, 0.78, 0.70), vec3(1.28, 1.18, 1.05), halm.g);
	c *= mix(vec3(0.74, 0.86, 0.80), vec3(1.24, 1.10, 1.0), fleck);
	c = mix(c, trocken * mix(0.7, 1.1, halm.g), smoothstep(0.86, 0.90, halm.b + fleck * 0.10));
	ALBEDO = c;
	vec3 auf = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	NORMAL = normalize(mix(NORMAL * (FRONT_FACING ? 1.0 : -1.0), auf, 0.62));
	ROUGHNESS = 0.62;
	SPECULAR = 0.22 * halm.r;
	AO = mix(0.30, 1.0, smoothstep(0.0, 0.7, halm.r));
	AO_LIGHT_AFFECT = 0.55;
	BACKLIGHT = c * vec3(0.9, 1.05, 0.5) * 0.55 * halm.r;
}
