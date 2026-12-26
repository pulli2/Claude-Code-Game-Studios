shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// Lichtschein ferner Laternen auf dem Boden. Nah übernehmen echte Lampen (src/stadtleben.gd), deshalb blendet der Schein dort aus.
uniform float staerke = 0.0;
uniform vec3 farbe : source_color = vec3(1.0, 0.70, 0.38);

void vertex() {
	POSITION = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	POSITION.z *= 1.0 + min(POSITION.w * 6.0e-6, 0.02);
}

void fragment() {
	float r = length(UV - 0.5) * 2.0;
	float h = pow(max(1.0 - r, 0.0), 2.0);
	float weg = smoothstep(75.0, 125.0, length(VERTEX)) * (1.0 - smoothstep(900.0, 1500.0, length(VERTEX)));
	ALBEDO = farbe * h * staerke * weg;
}
