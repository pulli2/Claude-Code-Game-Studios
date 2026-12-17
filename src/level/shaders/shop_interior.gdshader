shader_type spatial;
// Schaufenster mit Innenraum-Illusion („interior mapping“): ein flaches Viereck zeigt einen
// beleuchteten Raum dahinter (Rückwand mit Regalen, Seitenwände, Boden, Decke mit Leuchten).
// Glas spiegelt über niedrige Rauheit. Fenstergröße in Metern kommt aus COLOR (r = Breite/10,
// g = Höhe/5), u läuft entlang der Fassade, v von oben (0) nach unten (1).
render_mode cull_back;

uniform sampler2D back_tex : source_color, filter_linear_mipmap;
// Auslage direkt hinter der Scheibe (mit Transparenz), 4 m breit und 2 m hoch ab Fußboden, wiederholt
uniform sampler2D front_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform float has_front = 0.0;
uniform float front_depth = 0.55;
uniform vec2 front_size = vec2(4.0, 2.0);
uniform vec3 wall_color : source_color = vec3(0.8);
uniform vec3 floor_color : source_color = vec3(0.4);
uniform vec3 light_color : source_color = vec3(1.0, 0.95, 0.85);
uniform float depth = 3.0;
uniform float lit = 1.0;
uniform float sill = 0.5;
uniform float glass_rough = 0.06;
uniform float reflect_strength = 0.8;

varying vec2 size_m;

void vertex() {
	size_m = vec2(COLOR.r * 10.0, COLOR.g * 5.0);
}

void fragment() {
	vec3 up_v = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	vec3 t = normalize(TANGENT);
	vec3 n = normalize(NORMAL);
	vec3 into = -VIEW;
	vec3 dir = vec3(dot(into, t), dot(into, up_v), dot(into, n));
	vec2 sz = max(size_m, vec2(0.1));
	vec3 p = vec3(UV.x * sz.x, (1.0 - UV.y) * sz.y, 0.0);
	// Raum: etwas breiter als das Fenster, Boden unter der Brüstung
	vec3 lo = vec3(-1.2, -sill, -depth);
	vec3 hi = vec3(sz.x + 1.2, sz.y + 0.35, 0.0);
	vec3 tt = vec3(
		(dir.x > 0.0 ? hi.x - p.x : lo.x - p.x) / (abs(dir.x) > 1e-4 ? dir.x : 1e-4),
		(dir.y > 0.0 ? hi.y - p.y : lo.y - p.y) / (abs(dir.y) > 1e-4 ? dir.y : 1e-4),
		(lo.z - p.z) / min(dir.z, -1e-4));
	float th = min(min(abs(tt.x), abs(tt.y)), abs(tt.z));
	vec3 h = p + dir * th;
	vec3 col;
	float shade = 1.0;
	if (th == abs(tt.z)) {
		vec2 buv = vec2((h.x - lo.x) / (hi.x - lo.x), 1.0 - (h.y - lo.y) / (hi.y - lo.y));
		col = texture(back_tex, buv).rgb;
	} else if (th == abs(tt.y)) {
		if (dir.y > 0.0) {
			// Decke mit Leuchtbändern
			float band = step(fract(h.z * 0.7 + 0.2), 0.12);
			col = mix(vec3(0.75), light_color * 2.2, band);
		} else {
			vec2 f = floor(vec2(h.x, h.z) * 2.5);
			col = floor_color * (0.85 + 0.15 * mod(f.x + f.y, 2.0));
			shade = 0.8;
		}
	} else {
		// Seitenwand: Regale aus der Rückwand-Textur, etwas dunkler
		vec2 suv = vec2(fract(-h.z / depth * 0.5 + 0.25), 1.0 - (h.y - lo.y) / (hi.y - lo.y));
		col = mix(wall_color, texture(back_tex, suv).rgb, 0.6);
		shade = 0.75;
	}
	// nach hinten etwas dunkler, Lichtkegel von oben auf der Rückwand
	shade *= mix(1.0, 0.65, clamp(-h.z / depth, 0.0, 1.0));
	shade *= 0.85 + 0.3 * smoothstep(0.0, 1.0, (h.y - lo.y) / (hi.y - lo.y)) * (0.6 + 0.4 * cos(h.x * 2.4));
	vec3 room = col * light_color * shade;
	// Auslage: Ebene kurz hinter dem Glas (vor dem Raum)
	if (has_front > 0.5) {
		float tf = -front_depth / min(dir.z, -1e-4);
		if (tf < th) {
			vec3 fp = p + dir * tf;
			vec2 fuv = vec2(fp.x / front_size.x + 0.13, 1.0 - (fp.y + sill) / front_size.y);
			if (fuv.y > 0.0 && fuv.y < 1.0) {
				vec4 fc = texture(front_tex, fuv);
				room = mix(room, fc.rgb * light_color * 1.05, fc.a);
			}
		}
	}
	// Spiegelung (Fresnel): oben Himmel, unten die Straße gegenüber
	float fr = 0.07 + 0.6 * pow(1.0 - clamp(dot(VIEW, n), 0.0, 1.0), 3.0);
	vec3 refl = mix(vec3(0.22, 0.22, 0.23), vec3(0.62, 0.66, 0.72), smoothstep(-0.15, 0.25, -dir.y));
	ALBEDO = vec3(0.02);
	EMISSION = mix(room * lit * 0.62, refl * reflect_strength, fr);
	ROUGHNESS = glass_rough;
	SPECULAR = 0.65;
	METALLIC = 0.0;
}
