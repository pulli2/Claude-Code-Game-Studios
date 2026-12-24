shader_type spatial;
render_mode blend_mix, depth_draw_never, shadows_disabled, cull_back;
// Wasserspuren unter Fensterbänken und Gesimsen (blender/kit.py: spur). Deckung aus Fotos (ambientCG Leaking001 bis 005, je Kanal eins).
// UV in Metern, 1 - UV2.y = 1 an der Tropfkante, 0 am unteren Ende; UV2.x = Zufallszahl + 0..1 über die Breite.
uniform sampler2D t_spur : hint_default_black, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float staerke = 0.62;

void fragment() {
	float zufall = fract(sin(floor(UV2.x) * 12.9898 + 4.1) * 43758.5453), quer = fract(UV2.x);
	float unten = clamp(UV2.y, 0.0, 1.0);
	vec4 s = texture(t_spur, vec2(UV.x / 2.4 + zufall * 7.0, unten * 0.97 + 0.015));
	float k = fract(zufall * 5.7);
	float a = k < 0.3 ? s.r : k < 0.6 ? s.g : k < 0.8 ? s.b : s.a;
	float rand = smoothstep(0.0, 0.05, quer) * smoothstep(1.0, 0.95, quer);
	// an den Enden der Fensterbank läuft das meiste Wasser ab
	float ecke = 0.45 + 0.55 * smoothstep(0.30, 0.48, abs(quer - 0.5));
	ALBEDO = mix(vec3(0.075, 0.072, 0.060), vec3(0.06, 0.07, 0.04), fract(zufall * 3.1) * 0.6);
	ALPHA = a * rand * ecke * (1.0 - unten * unten) * staerke * mix(0.25, 1.0, fract(zufall * 11.3));
	ROUGHNESS = 0.95;
	SPECULAR = 0.2;
}
