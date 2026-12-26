shader_type spatial;
// Doppelstabmatte auf einer Fläche: senkrechte Stäbe alle 5 cm, waagerechte alle 20 cm, UV in Metern.
// In der Ferne geht das Muster gleichmäßig in seine mittlere Deckung über, statt zu flimmern.
render_mode cull_disabled, depth_draw_opaque;
uniform vec3 farbe : source_color = vec3(0.22, 0.23, 0.24);

float stab(float x, float abstand, float b) {
	float w = max(fwidth(x), 1e-5);
	float d = abs(fract(x / abstand - 0.5) - 0.5) * abstand;
	float nah = clamp((b + 0.5 * w - d) / w, 0.0, 1.0) * min(1.0, 2.0 * b / w);
	return mix(nah, 2.0 * b / abstand, smoothstep(0.25, 0.6, w / abstand));
}

void fragment() {
	float a = stab(UV.x, 0.05, 0.0032);
	float c = stab(UV.y, 0.2, 0.006);
	ALBEDO = farbe;
	METALLIC = 0.3;
	ROUGHNESS = 0.5;
	ALPHA = 1.0 - (1.0 - a) * (1.0 - c);
}
