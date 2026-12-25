// Abstand zu allen befestigten Flächen des Flughafens (negativ = befestigt), p = Haus-x und Haus-y. Den Plan setzt flughafen.gd (_plan_an).
uniform mat4 ort = mat4(1.0); // Welt nach Flughafen
uniform vec4 fl_bahn = vec4(-560.0, 340.0, 2760.0, 400.0); // x0, y0, x1, y1
uniform vec4 fl_weg = vec4(-474.0, 171.0, 2654.0, 199.0);
uniform vec3 fl_quer = vec3(-460.0, 1100.0, 2640.0); // x der Querwege
uniform vec3 fl_zu = vec3(92.0, -96.0, 150.0); // x der beiden Zubringer, y Vorfeldkante
uniform vec4 fl_flaechen[14];
uniform int fl_zahl = 0;

float fl_box(vec2 p, vec2 a, vec2 b) {
	vec2 q = abs(p - (a + b) * 0.5) - (b - a) * 0.5;
	return length(max(q, vec2(0.0))) + min(max(q.x, q.y), 0.0);
}

float fl_rund(float a, float b, float r) { // Vereinigung mit runder Ecke
	vec2 u = max(vec2(r) - vec2(a, b), vec2(0.0));
	return max(r, min(a, b)) - length(u);
}

float flugflaeche(vec2 p) {
	float bahn = fl_box(p, fl_bahn.xy, fl_bahn.zw);
	float weg = fl_box(p, fl_weg.xy, fl_weg.zw);
	float d = min(bahn, weg);
	float quer = 1e6;
	for (int i = 0; i < 3; i++) {
		quer = min(quer, fl_box(p, vec2(fl_quer[i] - 14.0, fl_weg.w), vec2(fl_quer[i] + 14.0, fl_bahn.y)));
	}
	d = min(d, quer);
	if (p.x > fl_weg.x && p.x < fl_weg.z) {
		d = min(d, fl_rund(weg, quer, 26.0));
	}
	d = min(d, fl_rund(bahn, quer, 26.0));
	float zu = min(fl_box(p, vec2(fl_zu.x - 14.0, fl_zu.z - 1.0), vec2(fl_zu.x + 14.0, fl_weg.y)), fl_box(p, vec2(fl_zu.y - 14.0, fl_zu.z - 1.0), vec2(fl_zu.y + 14.0, fl_weg.y)));
	d = min(d, fl_rund(weg, zu, 16.0));
	for (int i = 0; i < fl_zahl; i++) {
		d = min(d, fl_box(p, fl_flaechen[i].xy, fl_flaechen[i].zw));
	}
	return d;
}
