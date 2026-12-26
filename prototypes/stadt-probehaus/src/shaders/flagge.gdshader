shader_type spatial;
render_mode cull_disabled;
// Fahne im Wind: der Stoff hängt am Mast (UV.x = 0) und schlägt nach außen hin stärker.
uniform vec3 oben : source_color;
uniform vec3 mitte : source_color;
uniform vec3 unten : source_color;
uniform float sonne = 0.0; // Radius der Sonne in der Mitte, 0 = keine
uniform vec3 sonnenfarbe : source_color = vec3(0.95, 0.68, 0.12);
uniform float takt = 0.0;
void vertex() {
	float x = UV.x;
	float a = TIME * 3.1 + takt;
	float w = sin(x * 7.0 - a) * 0.16 + sin(x * 13.0 - a * 1.7 + UV.y * 2.0) * 0.05;
	VERTEX.z += w * x * 1.5;
	VERTEX.y -= x * x * 0.32 + sin(x * 5.0 - a * 0.8) * 0.05 * x;
	VERTEX.x *= 0.93;
	NORMAL = normalize(vec3(-(cos(x * 7.0 - a) * 0.7 + cos(x * 13.0 - a * 1.7) * 0.3) * x, 0.0, 1.0));
}
void fragment() {
	vec3 c = UV.y < 0.3333 ? oben : (UV.y < 0.6667 ? mitte : unten);
	if (sonne > 0.0) {
		vec2 q = (UV - vec2(0.42, 0.5)) * vec2(1.6, 1.0);
		float r = length(q);
		float s = sonne * (1.0 + 0.32 * step(0.0, sin(atan(q.y, q.x) * 12.0)) * step(sonne * 1.08, r));
		c = mix(c, sonnenfarbe, 1.0 - smoothstep(s - 0.004, s + 0.004, r));
	}
	ALBEDO = c;
	ROUGHNESS = 0.85;
	BACKLIGHT = c * 0.4;
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
}
