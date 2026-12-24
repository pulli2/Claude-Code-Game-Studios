shader_type spatial;
// Auto aus der Ferne: ein Netz, Farben in den Ecken; COLOR.a = 0 heißt Lack, der je Wagen eine eigene Farbe hat.
instance uniform vec3 lack = vec3(0.5);
varying vec3 ton;

void vertex() {
	ton = COLOR.a < 0.5 ? lack * COLOR.rgb : COLOR.rgb;
}

void fragment() {
	ALBEDO = ton;
	ROUGHNESS = 0.30;
	METALLIC = 0.1;
	SPECULAR = 0.55;
}
