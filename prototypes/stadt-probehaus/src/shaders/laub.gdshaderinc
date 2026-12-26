// Laub mit Blattfoto: durchscheinend, weiche Kronennormalen, Wind.
// COLOR: R Himmelslicht am Blatt, G Farbton, B Windstärke, A Phase.
uniform sampler2D bild : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D normalen : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float relief : hint_range(0.0, 2.0) = 0.0;
uniform float glanz : hint_range(0.0, 1.0) = 0.2;
uniform float rau : hint_range(0.0, 1.0) = 0.66;
uniform float durchlass : hint_range(0.0, 2.0) = 0.7;
uniform float wind = 1.0;
global uniform float blatt_frei; // von hinten gesehen (src/kamera_hinten.gd): Blätter bis zu dieser Entfernung vor der Kamera lösen sich auf
varying vec4 blatt;
varying float nah;
#ifdef SCHNEE // Schneelast nach Höhe des Baums, liegt oben auf den Trieben
uniform vec2 schneegrenze = vec2(46.0, 92.0);
uniform float schnee_fest = -1.0; // 0 bis 1 erzwingt die Menge (tools/terrain3d_backen.gd)
varying flat float last;
varying float oben;
#endif

void vertex() {
	blatt = COLOR;
#ifdef SCHNEE
	vec3 fuss = MODEL_MATRIX[3].xyz;
	last = schnee_fest >= 0.0 ? schnee_fest : smoothstep(schneegrenze.x, schneegrenze.y, fuss.y + 14.0 * sin(fuss.x * 1.7 + fuss.z * 2.3));
	oben = normalize(MODEL_NORMAL_MATRIX * NORMAL).y;
#endif
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float t = TIME;
	float boe = 0.6 + 0.4 * sin(t * 0.45 + w.x * 0.05 + w.z * 0.07);
	vec3 zug = vec3(sin(t * 1.1 + w.x * 0.35), 0.35 * sin(t * 1.7 + w.z * 0.6), cos(t * 0.9 + w.z * 0.35)) * 0.030;
	vec3 zittern = vec3(sin(t * 5.3 + COLOR.a * 40.0 + VERTEX.y * 9.0), cos(t * 6.1 + COLOR.a * 60.0), sin(t * 4.7 + COLOR.a * 50.0 + VERTEX.x * 9.0)) * 0.005;
	VERTEX += (zug + zittern) * COLOR.b * boe * wind;
	nah = IN_SHADOW_PASS || blatt_frei <= 0.0 ? 1.0 : smoothstep(0.45, 1.0, length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz) / blatt_frei);
	if (IN_SHADOW_PASS) { // Schatten etwas hinter das Blatt rücken, sonst beschattet es sich selbst
		VERTEX -= (inverse(MODEL_MATRIX) * vec4(INV_VIEW_MATRIX[2].xyz * 0.055, 0.0)).xyz;
	}
}

void fragment() {
	if (nah < 0.999 && nah <= fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))))) {
		discard;
	}
	vec4 c = texture(bild, UV);
	c.rgb = mix(vec3(dot(c.rgb, vec3(0.3, 0.6, 0.1))), c.rgb, 0.86); // im Sonnenlicht sonst zu satt
	// kleine Mip-Stufen verlieren Deckung: Alpha nachziehen, damit ferne Kronen nicht ausdünnen
	float stufe = max(textureQueryLod(bild, UV).x, 0.0);
#ifdef NADELN // Teildeckung behalten: ferne Triebe bleiben fransig statt zu einer Blattfläche zuzulaufen
	float korn = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715)) + blatt.a));
	ALPHA = clamp(c.a + (korn - 0.5) * 0.30 * min(stufe, 1.0), 0.0, 1.0);
	ALPHA_SCISSOR_THRESHOLD = 0.30;
#else
	ALPHA = clamp(c.a * (1.0 + stufe * 0.28), 0.0, 1.0);
	ALPHA_SCISSOR_THRESHOLD = 0.42;
	ALPHA_ANTIALIASING_EDGE = 0.30;
	ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(bild, 0));
#endif
	float hell = mix(0.55, 1.0, blatt.r);
	vec3 ton = mix(vec3(0.80, 0.88, 0.90), vec3(1.10, 1.08, 0.92), blatt.g);
	ALBEDO = c.rgb * ton * hell;
	if (!FRONT_FACING) {
		NORMAL = -NORMAL; // Kronennormale gilt für beide Blattseiten
		ALBEDO *= vec3(1.06, 1.05, 1.02);
	}
	if (relief > 0.0) {
		NORMAL_MAP = texture(normalen, UV).rgb;
		NORMAL_MAP_DEPTH = relief;
	}
	ROUGHNESS = rau;
	SPECULAR = glanz * blatt.r;
	AO = mix(0.55, 1.0, blatt.r);
	AO_LIGHT_AFFECT = 0.25;
	BACKLIGHT = c.rgb * vec3(0.90, 1.12, 0.55) * durchlass * hell;
#ifdef SCHNEE
	float decke = last * smoothstep(0.30, 0.85, blatt.r * 0.55 + oben * 0.45 + (blatt.a - 0.5) * 0.5 + (dot(c.rgb, vec3(0.33)) - 0.12) * 0.6);
	ALBEDO = mix(ALBEDO, vec3(0.84, 0.87, 0.91), decke * 0.94);
	BACKLIGHT = mix(BACKLIGHT, vec3(0.10, 0.11, 0.13), decke);
	ROUGHNESS = mix(ROUGHNESS, 0.7, decke);
#endif
}
