shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// Klare Scheibe vor einem echten Raum: senkrecht fast unsichtbar, im flachen Winkel ein Spiegel für Himmel und Häuserzeile.
#include "res://src/shaders/spiegelung.gdshaderinc"
uniform vec3 glas : source_color = vec3(0.80, 0.88, 0.87);
varying vec3 wp;
varying vec3 wn;

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;
}

void fragment() {
	vec3 n = normalize(wn);
	vec3 t = normalize(cross(vec3(0.0, 1.0, 0.0), n) + vec3(1e-5, 0.0, 0.0));
	vec3 r = normalize(wp - CAMERA_POSITION_WORLD);
	float f = 0.08 + 0.92 * pow(1.0 - clamp(-dot(r, n), 0.0, 1.0), 4.0); // zwei Glasflächen
	ALBEDO = spiegelung(wp, reflect(r, n), n, t) * glas;
	ALPHA = clamp(f, 0.0, 0.92);
}
