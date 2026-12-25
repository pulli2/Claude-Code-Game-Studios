shader_type spatial;
render_mode cull_disabled, diffuse_burley, alpha_to_coverage;
// Nadelbaum in der Ferne: eine Fläche, die sich um die Hochachse zur Kamera dreht. bild: links ohne, rechts mit Schnee (tools/terrain3d_backen.gd).
uniform sampler2D bild : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec2 schneegrenze = vec2(46.0, 92.0);
varying flat float last;
varying flat float ton;
varying flat float seite;

void vertex() {
	vec3 fuss = MODEL_MATRIX[3].xyz;
	last = smoothstep(schneegrenze.x, schneegrenze.y, fuss.y + 14.0 * sin(fuss.x * 1.7 + fuss.z * 2.3));
	ton = fract(sin(dot(fuss.xz, vec2(12.9898, 78.233))) * 43758.5);
	seite = ton > 0.5 ? 1.0 : 0.0;
	vec3 blick = CAMERA_POSITION_WORLD - fuss;
	vec3 quer = normalize(vec3(blick.z, 0.0, -blick.x));
	float gross = length(MODEL_MATRIX[0].xyz);
	vec3 welt = fuss + quer * VERTEX.x * gross + MODEL_MATRIX[1].xyz * VERTEX.y;
	vec3 vor = normalize(vec3(blick.x, 0.0, blick.z));
	// Krone als Kegel beleuchtet
	vec3 n = normalize(quer * VERTEX.x * 0.28 + vor * 0.55 + vec3(0.0, 0.55, 0.0));
	VERTEX = (inverse(MODEL_MATRIX) * vec4(welt, 1.0)).xyz;
	NORMAL = normalize(transpose(mat3(MODEL_MATRIX)) * n);
}

void fragment() {
	vec2 u = vec2(mix(UV.x, 1.0 - UV.x, seite) * 0.5, UV.y);
	vec4 a = texture(bild, u);
	vec4 b = texture(bild, u + vec2(0.5, 0.0));
	vec4 c = mix(a, b, last);
	ALBEDO = c.rgb * mix(0.86, 1.08, ton);
	float stufe = max(textureQueryLod(bild, UV).x, 0.0);
	ALPHA = clamp(c.a * (1.0 + stufe * 0.22), 0.0, 1.0);
	ALPHA_SCISSOR_THRESHOLD = 0.4;
	ALPHA_ANTIALIASING_EDGE = 0.3;
	ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(bild, 0)) * vec2(0.5, 1.0);
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL;
	ROUGHNESS = 0.8;
	SPECULAR = 0.2;
}
