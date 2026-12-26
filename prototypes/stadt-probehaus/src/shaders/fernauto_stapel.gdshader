shader_type spatial;
// Parkende Autos aus der Ferne als Stapel (src/viertel.gd): Farben in den Ecken, COLOR.a = 0 heißt Lack; INSTANCE_CUSTOM.rgb ist die Lackfarbe.
varying vec3 ton;

void vertex() {
	ton = COLOR.a < 0.5 ? INSTANCE_CUSTOM.rgb * COLOR.rgb : COLOR.rgb;
}

void fragment() {
	ALBEDO = ton;
	ROUGHNESS = 0.30;
	METALLIC = 0.1;
	SPECULAR = 0.55;
}
