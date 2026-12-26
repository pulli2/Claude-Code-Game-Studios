shader_type spatial;
render_mode cull_disabled;
// Ampellinse. INSTANCE_CUSTOM: x = Richtung (0 Längsstraße, 1 Querstraße), y = Versatz der Kreuzung in s. Schaltplan wie StadtViertel.phase().
uniform int lampe = 0; // 0 rot, 1 gelb, 2 grün, 3 Fußgänger steht, 4 Fußgänger geht
global uniform float ampelzeit;
const float UMLAUF = 44.0;
const vec3 FARBE[5] = {vec3(1.0, 0.045, 0.02), vec3(1.0, 0.46, 0.02), vec3(0.03, 1.0, 0.42), vec3(1.0, 0.05, 0.02), vec3(0.05, 1.0, 0.40)};
varying flat float an;

void vertex() {
	float t = mod(ampelzeit + INSTANCE_CUSTOM.y + INSTANCE_CUSTOM.x * UMLAUF * 0.5, UMLAUF); // eigene Richtung: 0-17 grün, 17-20 gelb, sonst rot, 42-44 rot und gelb
	bool gruen = t < 17.0, gelb = (t >= 17.0 && t < 20.0) || t > 42.5;
	an = lampe == 0 ? float(!gruen && !(t >= 17.0 && t < 20.0)) : lampe == 1 ? float(gelb) : lampe == 2 ? float(gruen) : lampe == 3 ? float(!(t < 13.0)) : float(t < 13.0);
}

void fragment() {
	vec3 f = FARBE[lampe];
	ALBEDO = f * 0.10 + 0.01;
	ROUGHNESS = 0.18;
	EMISSION = f * an * 3.4;
}
