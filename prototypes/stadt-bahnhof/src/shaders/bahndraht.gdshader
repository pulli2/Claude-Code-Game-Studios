shader_type spatial;
render_mode cull_disabled;
// Maschendraht: Rauten von 5 cm, UV in Metern. Aus der Ferne wird daraus ein gleichmäßiger Schleier.

void fragment() {
	vec2 p = vec2(UV.x + UV.y, UV.x - UV.y) / 0.07;
	vec2 w = fwidth(p);
	vec2 d = abs(fract(p) - 0.5);
	float wire = max(smoothstep(0.43 - w.x, 0.46, d.x), smoothstep(0.43 - w.y, 0.46, d.y));
	float far = clamp(max(w.x, w.y) * 1.2, 0.0, 1.0);
	ALBEDO = mix(vec3(0.42, 0.44, 0.45), vec3(0.16, 0.17, 0.17), far);
	METALLIC = mix(0.6, 0.0, far);
	ROUGHNESS = 0.45;
	ALPHA = mix(wire, 0.10, far);
}
