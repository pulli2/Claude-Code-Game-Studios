shader_type spatial;
render_mode cull_disabled, alpha_to_coverage;
// Ferne Bäume (src/fernbaum.gd): Seitenansichten blenden aus, wenn man von oben schaut, die Krone von oben, wenn man flach schaut.
uniform sampler2D t_bild : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
varying flat vec2 zufall;
varying flat float sicht;

void vertex() {
	zufall = INSTANCE_CUSTOM.xy;
	vec3 mitte = (MODEL_MATRIX * vec4(0.0, 5.0, 0.0, 1.0)).xyz;
	float steil = abs(normalize(CAMERA_POSITION_WORLD - mitte).y);
	bool oben = UV.x > 0.667 || (UV.x > 0.6 && abs(VERTEX.x) > 0.01 && abs(VERTEX.z) > 0.01);
	sicht = oben ? smoothstep(0.55, 0.72, steil) : 1.0 - smoothstep(0.88, 0.97, steil);
	if (!oben) { // von schräg oben lehnen sich die Ansichten zurück, damit man nicht auf Kanten schaut
		vec3 weg = vec3(mitte.xz - CAMERA_POSITION_WORLD.xz, 0.0).xzy;
		weg.y = 0.0;
		VERTEX += (inverse(MODEL_MATRIX) * vec4(normalize(weg + vec3(0.0001, 0.0, 0.0)) * VERTEX.y * 0.55 * smoothstep(0.12, 0.8, steil) * length(MODEL_MATRIX[1].xyz), 0.0)).xyz;
	}
}

void fragment() {
	vec4 c = texture(t_bild, UV);
	float a = clamp((c.a - 0.35) / max(fwidth(c.a), 0.0001) + 0.5, 0.0, 1.0) * sicht;
	ALBEDO = c.rgb * mix(vec3(0.72, 0.80, 0.70), vec3(1.18, 1.10, 0.92), zufall.x);
	ALPHA = a;
	ALPHA_SCISSOR_THRESHOLD = 0.3;
	ALPHA_ANTIALIASING_EDGE = 0.3;
	ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(t_bild, 0));
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(0.0, 1.0, 0.0) * 0.5 + (INV_VIEW_MATRIX * vec4(FRONT_FACING ? NORMAL : -NORMAL, 0.0)).xyz), 0.0)).xyz);
	ROUGHNESS = 0.9;
	SPECULAR = 0.2;
	BACKLIGHT = c.rgb * 0.25;
}
