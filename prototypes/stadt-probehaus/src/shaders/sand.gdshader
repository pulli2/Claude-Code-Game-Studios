shader_type spatial;
render_mode diffuse_burley;
// Strandsand: trocken mit Windrippeln und Trittmulden, feucht an der Hochwasserlinie, spiegelnd nass am Wasser.
// COLOR.R: Abstand zur Wasserlinie, -8 bis 24 m auf 0 bis 1.
uniform sampler2D trocken : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D trocken_nor : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D nass : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D nass_nor : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D rippel : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D flecken : repeat_enable, filter_linear_mipmap;
uniform sampler2D gischt : repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec3 ton = vec3(1.38, 1.27, 1.12);
varying vec2 w;

void vertex() {
	w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

void fragment() {
	float d = COLOR.r * 32.0 - 8.0;
	float gross = texture(flecken, w * 0.031).r;
	float fein = texture(flecken, w * 0.23).r;
	float lauf = d + (gross - 0.5) * 3.4 + (fein - 0.5) * 0.9;
	float feucht = 1.0 - smoothstep(3.2, 5.2, lauf);
	float spiegel = 1.0 - smoothstep(0.7, 2.4, lauf);
	vec3 c = mix(texture(trocken, w * 0.55).rgb, texture(trocken, w.yx * 0.19 + 0.4).rgb, 0.45) * ton;
	c *= mix(0.90, 1.08, gross) * mix(0.95, 1.05, fein);
	vec3 n = texture(nass, w * 0.40).rgb * vec3(1.12, 1.02, 0.90);
	c = mix(c, n, feucht * 0.85);
	c *= mix(1.0, 0.62, spiegel);
	// Saum aus Tang, Splitt und trockenem Schaum an der Hochwasserlinie
	float saum = smoothstep(0.55, 0.0, abs(lauf - 4.6)) * smoothstep(0.42, 0.68, texture(flecken, w * 1.7).r + fein * 0.18);
	c = mix(c, vec3(0.085, 0.065, 0.040), saum * 0.75);
	float schaum = smoothstep(0.35, 0.0, abs(lauf - 1.15)) * smoothstep(0.55, 0.20, texture(gischt, w * 0.55).r);
	c = mix(c, vec3(0.80, 0.80, 0.77), schaum * 0.55);
	ALBEDO = c;
	vec3 na = texture(trocken_nor, w * 0.55).rgb;
	vec3 nr = texture(rippel, w * 0.42).rgb;
	vec3 trock = vec3(na.xy + (nr.xy - 0.5) * 1.1, na.z);
	NORMAL_MAP = mix(trock, mix(texture(nass_nor, w * 0.40).rgb, vec3(0.5, 0.5, 1.0), spiegel * 0.85), feucht);
	NORMAL_MAP_DEPTH = 1.1;
	ROUGHNESS = mix(mix(0.93, 0.62, feucht), 0.13, spiegel);
	SPECULAR = mix(0.25, 0.5, feucht);
}
