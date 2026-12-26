shader_type spatial;
render_mode cull_disabled, diffuse_burley, skip_vertex_transform, shadows_disabled;
// Ferner Baum: eine Bildtafel, die sich um die Hochachse zum Betrachter dreht; Normalen gewölbt wie eine Krone.
uniform sampler2D bild : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 mitte; // hier steht die Spielfigur: in diesem Umkreis stehen echte Bäume statt der Tafeln
uniform float nah = 90.0;
varying vec3 ton;

void vertex() {
	vec3 fuss = MODEL_MATRIX[3].xyz;
	float g = length(MODEL_MATRIX[1].xyz);
	vec3 zu = CAMERA_POSITION_WORLD - fuss;
	zu.y = 0.0;
	zu = normalize(zu + vec3(0.0001, 0.0, 0.0));
	vec3 rechts = vec3(zu.z, 0.0, -zu.x);
	if (distance(fuss.xz, mitte.xz) < nah) {
		g = 0.0;
	}
	float seite = fract(fuss.x * 0.37 + fuss.z * 0.71) > 0.5 ? 1.0 : -1.0;
	vec3 w = fuss + (rechts * VERTEX.x + vec3(0.0, VERTEX.y, 0.0)) * g;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0);
	VERTEX = (VIEW_MATRIX * vec4(w, 1.0)).xyz;
	vec3 n = normalize(rechts * (UV.x - 0.5) * 1.1 + vec3(0.0, 1.45 - UV.y * 1.1, 0.0) + zu * 0.25);
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	if (seite < 0.0) { // gespiegeltes Bild, ohne die Tafel umzudrehen
		UV.x = 1.0 - UV.x;
	}
	float a = fract(fuss.x * 0.137 + fuss.z * 0.291);
	ton = mix(vec3(0.88, 0.95, 0.84), vec3(1.10, 1.03, 0.84), a) * mix(0.88, 1.06, fract(a * 7.3));
}

void fragment() {
	vec4 t = texture(bild, UV);
	ALBEDO = t.rgb * ton;
	ALPHA = t.a;
	ALPHA_SCISSOR_THRESHOLD = 0.45;
	ROUGHNESS = 0.9;
	SPECULAR = 0.1;
	BACKLIGHT = t.rgb * ton * 0.6;
}
