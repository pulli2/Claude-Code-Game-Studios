class_name BahnMaterial
extends RefCounted
## Materialien für Bahnhof und Züge. Gleiche Schreibweise wie StadtMaterials.T, die Tabelle dort bleibt unberührt.
## `zug` = Fahrzeuglack mit Bremsstaub, Läufern und Rost (shaders/zuglack.gdshader); `scheibe` = Glas; `glas` = getöntes Glas.

const T := {
	# Lackierungen
	"lok_rot": {"zug": Color(0.36, 0.018, 0.022), "lack": 0.9, "rauh": 0.30, "schmutz": 0.42},
	"lok_creme": {"zug": Color(0.74, 0.66, 0.50), "lack": 0.8, "rauh": 0.32, "schmutz": 0.42},
	"lok_dach": {"zug": Color(0.20, 0.205, 0.21), "rauh": 0.55, "lack": 0.1, "schmutz": 0.75},
	"lok_grau": {"zug": Color(0.13, 0.135, 0.145), "rauh": 0.45, "lack": 0.3, "schmutz": 0.6},
	"eclair_perl": {"zug": Color(0.80, 0.80, 0.785), "lack": 1.0, "rauh": 0.24, "schmutz": 0.30},
	"eclair_petrol": {"zug": Color(0.008, 0.075, 0.095), "lack": 1.0, "rauh": 0.22, "schmutz": 0.34},
	"eclair_kupfer": {"zug": Color(0.62, 0.24, 0.09), "metall": 0.75, "lack": 1.0, "rauh": 0.28, "schmutz": 0.25},
	"regio_creme": {"zug": Color(0.80, 0.77, 0.69), "lack": 0.9, "rauh": 0.28, "schmutz": 0.36},
	"regio_gelb": {"zug": Color(0.80, 0.40, 0.025), "lack": 0.9, "rauh": 0.28, "schmutz": 0.34},
	"regio_blau": {"zug": Color(0.014, 0.075, 0.17), "lack": 0.9, "rauh": 0.28, "schmutz": 0.40},
	"fret_gruen": {"zug": Color(0.022, 0.105, 0.072), "lack": 0.6, "rauh": 0.36, "schmutz": 0.62, "rost": 0.10},
	"fret_ocker": {"zug": Color(0.72, 0.36, 0.03), "lack": 0.6, "rauh": 0.38, "schmutz": 0.55, "rost": 0.10},
	"werk_gelb": {"zug": Color(0.74, 0.40, 0.02), "lack": 0.4, "rauh": 0.42, "schmutz": 0.62, "rost": 0.20},
	"werk_blau": {"zug": Color(0.03, 0.10, 0.19), "lack": 0.4, "rauh": 0.42, "schmutz": 0.62, "rost": 0.16},
	"dampf_schwarz": {"zug": Color(0.013, 0.013, 0.015), "lack": 0.7, "rauh": 0.34, "schmutz": 0.38, "metall": 0.2},
	"dampf_gruen": {"zug": Color(0.014, 0.082, 0.046), "lack": 0.9, "rauh": 0.27, "schmutz": 0.40},
	"dampf_rot": {"zug": Color(0.40, 0.022, 0.016), "lack": 0.6, "rauh": 0.36, "schmutz": 0.38},
	"dampf_kessel": {"zug": Color(0.055, 0.060, 0.068), "metall": 0.55, "lack": 0.5, "rauh": 0.34, "schmutz": 0.22},
	"wagen_wein": {"zug": Color(0.155, 0.012, 0.020), "lack": 0.95, "rauh": 0.26, "schmutz": 0.36},
	"wagen_elfenbein": {"zug": Color(0.72, 0.62, 0.43), "lack": 0.95, "rauh": 0.28, "schmutz": 0.32},
	"wagen_nacht": {"zug": Color(0.012, 0.022, 0.055), "lack": 0.95, "rauh": 0.25, "schmutz": 0.36},
	"gueter_grau": {"zug": Color(0.42, 0.43, 0.44), "lack": 0.2, "rauh": 0.5, "schmutz": 0.80, "rost": 0.20},
	"gueter_braun": {"zug": Color(0.20, 0.060, 0.032), "lack": 0.15, "rauh": 0.55, "schmutz": 0.72, "rost": 0.26},
	"gueter_weiss": {"zug": Color(0.66, 0.66, 0.63), "lack": 0.4, "rauh": 0.42, "schmutz": 0.75, "rost": 0.12},
	"gueter_silber": {"zug": Color(0.60, 0.61, 0.62), "metall": 0.85, "lack": 0.0, "rauh": 0.38, "schmutz": 0.55, "rost": 0.05},
	"container_blau": {"zug": Color(0.020, 0.105, 0.27), "lack": 0.2, "rauh": 0.45, "schmutz": 0.5, "rost": 0.15},
	"container_rot": {"zug": Color(0.36, 0.035, 0.022), "lack": 0.2, "rauh": 0.45, "schmutz": 0.5, "rost": 0.15},
	"container_gruen": {"zug": Color(0.035, 0.16, 0.10), "lack": 0.2, "rauh": 0.45, "schmutz": 0.5, "rost": 0.15},
	"container_grau": {"zug": Color(0.50, 0.51, 0.50), "lack": 0.2, "rauh": 0.45, "schmutz": 0.55, "rost": 0.15},
	"container_orange": {"zug": Color(0.62, 0.17, 0.025), "lack": 0.2, "rauh": 0.45, "schmutz": 0.5, "rost": 0.15},
	# Fahrwerk und Technik
	"zug_dg": {"zug": Color(0.062, 0.064, 0.068), "rauh": 0.55, "lack": 0.1, "schmutz": 0.72, "relief": 0.4},
	"zug_dg_hell": {"zug": Color(0.17, 0.175, 0.18), "rauh": 0.5, "lack": 0.1, "schmutz": 0.66, "relief": 0.4},
	"zug_dg_rost": {"zug": Color(0.085, 0.062, 0.050), "rauh": 0.7, "lack": 0.0, "schmutz": 0.8, "rost": 0.42, "relief": 0.6},
	"zug_feder": {"zug": Color(0.045, 0.05, 0.055), "rauh": 0.45, "lack": 0.3, "schmutz": 0.6},
	"zug_feder_rost": {"zug": Color(0.075, 0.055, 0.045), "rauh": 0.7, "lack": 0.0, "schmutz": 0.8, "rost": 0.4},
	"zug_welle": {"zug": Color(0.20, 0.19, 0.18), "metall": 0.6, "rauh": 0.55, "lack": 0.0, "schmutz": 0.75},
	"zug_lauf": {"color": Color(0.56, 0.55, 0.54), "metal": 1.0, "rough": 0.24},
	"zug_radscheibe": {"zug": Color(0.105, 0.090, 0.078), "rauh": 0.7, "lack": 0.0, "schmutz": 0.8},
	"zug_bremse": {"zug": Color(0.30, 0.27, 0.24), "metall": 0.7, "rauh": 0.5, "lack": 0.0, "schmutz": 0.45},
	"zug_schraube": {"zug": Color(0.16, 0.155, 0.15), "metall": 0.6, "rauh": 0.5, "lack": 0.0, "schmutz": 0.6},
	"zug_daempfer": {"zug": Color(0.055, 0.075, 0.12), "rauh": 0.4, "lack": 0.3, "schmutz": 0.55},
	"zug_balg": {"color": Color(0.028, 0.028, 0.030), "rough": 0.78, "bump": "rough_linen", "tile": 0.4, "bumpy": 0.4},
	"schlauch_zug": {"color": Color(0.028, 0.028, 0.030), "rough": 0.68},
	"zug_schild": {"color": Color(0.55, 0.54, 0.50), "metal": 0.7, "rough": 0.4},
	"zug_unterflur": {"zug": Color(0.115, 0.12, 0.125), "rauh": 0.55, "lack": 0.1, "schmutz": 0.74, "relief": 0.4},
	"zug_schwarz": {"zug": Color(0.024, 0.024, 0.026), "rauh": 0.5, "lack": 0.2, "schmutz": 0.5},
	"zug_blank": {"zug": Color(0.42, 0.40, 0.37), "metall": 0.95, "rauh": 0.34, "lack": 0.0, "schmutz": 0.38},
	"zug_teller": {"zug": Color(0.20, 0.185, 0.165), "metall": 0.85, "rauh": 0.42, "lack": 0.0, "schmutz": 0.4},
	"zug_strom": {"zug": Color(0.30, 0.05, 0.035), "rauh": 0.45, "lack": 0.2, "schmutz": 0.6},
	"zug_kohle": {"color": Color(0.03, 0.03, 0.032), "rough": 0.6, "metal": 0.3},
	"zug_isolator": {"color": Color(0.27, 0.10, 0.055), "rough": 0.22},
	"zug_gitter": {"zug": Color(0.10, 0.105, 0.11), "rauh": 0.5, "lack": 0.1, "schmutz": 0.6},
	"zug_dunkel": {"color": Color(0.012, 0.012, 0.013), "rough": 0.8},
	"zug_riffel": {"color": Color(0.20, 0.205, 0.21), "metal": 0.75, "rough": 0.42, "bump": "metal_plate", "tile": 0.7, "bumpy": 1.0},
	"zug_warngelb": {"color": Color(0.82, 0.52, 0.03), "rough": 0.5},
	"zug_hahn_rot": {"color": Color(0.55, 0.03, 0.02), "rough": 0.45},
	"zug_hahn_gelb": {"color": Color(0.78, 0.50, 0.03), "rough": 0.45},
	"zug_griff": {"color": Color(0.72, 0.71, 0.69), "metal": 0.9, "rough": 0.30},
	"zug_gelbgriff": {"color": Color(0.85, 0.50, 0.03), "rough": 0.32},
	"zug_gummi": {"color": Color(0.018, 0.018, 0.019), "rough": 0.62},
	"zug_chrom": {"color": Color(0.78, 0.78, 0.78), "metal": 1.0, "rough": 0.14},
	"zug_maske": {"zug": Color(0.010, 0.011, 0.013), "lack": 1.0, "rauh": 0.16, "schmutz": 0.18, "relief": 0.05},
	"zug_glaslinse": {"scheibe": Color(0.85, 0.90, 0.92, 0.16)},
	"glas_zug": {"glas": Color(0.030, 0.042, 0.045, 0.46)},
	"glas_front": {"glas": Color(0.020, 0.028, 0.030, 0.55)},
	"glas_klar": {"scheibe": Color(0.62, 0.70, 0.70, 0.12)},
	"zug_licht": {"glow": Color(1.0, 0.93, 0.80), "energy": 4.0},
	"zug_licht_rot": {"glow": Color(1.0, 0.03, 0.02), "energy": 2.5},
	"zug_licht_aus": {"color": Color(0.75, 0.74, 0.70), "rough": 0.12},
	"zug_licht_rot_aus": {"color": Color(0.30, 0.012, 0.010), "rough": 0.12},
	# Innenraum
	"zug_innen": {"color": Color(0.74, 0.73, 0.70), "rough": 0.48, "bump": "fabric_leather_01", "tile": 0.35, "bumpy": 0.12},
	"zug_innen_warm": {"color": Color(0.70, 0.64, 0.53), "rough": 0.50, "bump": "fabric_leather_01", "tile": 0.35, "bumpy": 0.12},
	"zug_decke": {"color": Color(0.84, 0.83, 0.80), "rough": 0.55},
	"zug_schale": {"color": Color(0.19, 0.20, 0.215), "rough": 0.42, "bump": "fabric_leather_01", "tile": 0.25, "bumpy": 0.2},
	"zug_schale_hell": {"color": Color(0.46, 0.46, 0.45), "rough": 0.42, "bump": "fabric_leather_01", "tile": 0.25, "bumpy": 0.2},
	"zug_netz": {"tex": "rough_linen", "tile": 0.12, "tint": Color(0.12, 0.12, 0.13)},
	"zug_boden": {"tex": "poly_wool_herringbone", "tile": 0.5, "tint": Color(0.30, 0.31, 0.34)},
	"zug_boden_gang": {"tex": "poly_wool_herringbone", "tile": 0.5, "tint": Color(0.22, 0.36, 0.38)},
	"zug_boden_kabine": {"color": Color(0.055, 0.058, 0.062), "rough": 0.62, "bump": "metal_plate", "tile": 0.5, "bumpy": 0.7},
	"zug_boden_regio": {"tex": "terrazzo_tiles", "tile": 1.2, "tint": Color(0.40, 0.42, 0.45), "rough_mul": 0.8},
	"zug_boden_holz": {"tex": "wood_floor_worn", "tile": 1.8, "tint": Color(0.72, 0.62, 0.55)},
	"zug_mahagoni": {"tex": "oak_veneer_01", "tile": 1.2, "tint": Color(0.50, 0.24, 0.13), "rough_mul": 0.55, "coat": 0.5},
	"zug_nussbaum": {"tex": "oak_veneer_01", "tile": 1.2, "tint": Color(0.56, 0.40, 0.28), "rough_mul": 0.6, "coat": 0.4},
	"zug_lichtband": {"glow": Color(1.0, 0.92, 0.80), "energy": 2.4},
	"polster_petrol": {"tex": "poly_wool_herringbone", "tile": 0.28, "tint": Color(0.16, 0.42, 0.48)},
	"polster_gelb": {"tex": "poly_wool_herringbone", "tile": 0.28, "tint": Color(0.28, 0.42, 0.66)},
	"polster_rot": {"tex": "velour_velvet", "tile": 0.4, "tint": Color(0.52, 0.22, 0.20)},
	"polster_gruen": {"tex": "velour_velvet", "tile": 0.4, "tint": Color(0.42, 0.95, 0.55)},
	"polster_leder": {"color": Color(0.23, 0.095, 0.045), "rough": 0.45, "bump": "fabric_leather_01", "tile": 0.45, "bumpy": 0.8},
	"polster_grau": {"color": Color(0.060, 0.066, 0.075), "rough": 0.60, "bump": "poly_wool_herringbone", "tile": 0.25, "bumpy": 1.0},
	"pult_grau": {"color": Color(0.16, 0.175, 0.19), "rough": 0.55, "bump": "fabric_leather_01", "tile": 0.22, "bumpy": 0.35},
	"pult_dunkel": {"color": Color(0.020, 0.021, 0.023), "rough": 0.6, "bump": "fabric_leather_01", "tile": 0.2, "bumpy": 0.3},
	"taste_weiss": {"color": Color(0.80, 0.80, 0.76), "rough": 0.45},
	"taste_rot": {"color": Color(0.62, 0.025, 0.02), "rough": 0.35},
	"taste_gruen": {"glow": Color(0.10, 0.85, 0.30), "energy": 1.1},
	"taste_gelb": {"glow": Color(1.0, 0.55, 0.06), "energy": 1.1},
	"koffer_a": {"color": Color(0.03, 0.10, 0.13), "rough": 0.38},
	"koffer_b": {"color": Color(0.42, 0.07, 0.05), "rough": 0.38},
	"marmor_theke": {"color": Color(0.80, 0.79, 0.76), "rough": 0.12},
	"gebaeck_a": {"color": Color(0.52, 0.26, 0.09), "rough": 0.6},
	"gebaeck_b": {"color": Color(0.13, 0.055, 0.03), "rough": 0.4},
	"gebaeck_c": {"color": Color(0.80, 0.62, 0.30), "rough": 0.55},
	"glas_flasche_gruen": {"glas": Color(0.02, 0.13, 0.05, 0.75)},
	"glas_flasche_braun": {"glas": Color(0.14, 0.05, 0.012, 0.8)},
	"zug_teppich_rot": {"tex": "poly_wool_herringbone", "tile": 0.4, "tint": Color(0.44, 0.10, 0.09)},
	"vorhang_rot": {"tex": "velour_velvet", "tile": 0.5, "tint": Color(0.55, 0.20, 0.17)},
	"tischdecke": {"color": Color(0.86, 0.85, 0.81), "rough": 0.85, "bump": "rough_linen", "tile": 0.3, "bumpy": 0.3},
	"lampenschirm_rot": {"glow": Color(0.95, 0.24, 0.10), "energy": 0.8},
	"zug_kupfer": {"color": Color(0.62, 0.30, 0.17), "metal": 1.0, "rough": 0.34},
	"holz_rinde": {"tex": "pine_bark", "tile": 1.6},
	"holz_schnitt": {"color": Color(0.62, 0.43, 0.24), "rough": 0.8, "bump": "oak_veneer_01", "tile": 0.8, "bumpy": 0.5},
	"schotter_ladung": {"tex": "gray_rocks", "tile": 1.6, "tint": Color(0.62, 0.60, 0.58)},
	"plane_grau": {"color": Color(0.28, 0.30, 0.31), "rough": 0.55, "bump": "rough_linen", "tile": 0.3, "bumpy": 0.3},
	"dampf_kabine": {"color": Color(0.36, 0.40, 0.33), "rough": 0.5, "bump": "painted_plaster_wall", "tile": 1.5, "bumpy": 0.4},
	"feuer_glut": {"glow": Color(1.0, 0.30, 0.04), "energy": 5.0},
	"zug_wasser": {"color": Color(0.10, 0.22, 0.26), "rough": 0.1},
	"kohle": {"color": Color(0.018, 0.018, 0.020), "rough": 0.42, "bump": "gray_rocks", "tile": 0.8, "bumpy": 1.4},
	"schirm": {"color": Color(0.008, 0.010, 0.013), "rough": 0.12},
	"schrift_weiss": {"color": Color(0.88, 0.87, 0.83), "rough": 0.4},
	"schrift_dunkel": {"color": Color(0.030, 0.032, 0.036), "rough": 0.45},
	"schrift_kupfer": {"color": Color(0.70, 0.33, 0.15), "metal": 0.85, "rough": 0.3},
	"schrift_messing": {"color": Color(0.80, 0.58, 0.24), "metal": 0.95, "rough": 0.26},
	# Bahnhof: Einrichtung (übernommen vom Flughafen)
	"dose_blau": {"color": Color(0.02, 0.12, 0.50), "metal": 0.6, "rough": 0.28},
	"dose_gelb": {"color": Color(0.85, 0.50, 0.03), "metal": 0.5, "rough": 0.28},
	"dose_gruen": {"color": Color(0.04, 0.36, 0.10), "metal": 0.6, "rough": 0.28},
	"dose_rot": {"color": Color(0.62, 0.015, 0.02), "metal": 0.6, "rough": 0.28},
	"feuerrot": {"color": Color(0.62, 0.020, 0.015), "rough": 0.38, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.10},
	"flug_dunkel": {"color": Color(0.016, 0.017, 0.020), "rough": 0.30, "coat": 0.5},
	"flug_grau": {"color": Color(0.47, 0.49, 0.51), "rough": 0.38, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.10},
	"flug_gruen": {"color": Color(0.012, 0.155, 0.115), "rough": 0.38, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.10},
	"flug_metall": {"color": Color(0.62, 0.625, 0.63), "metal": 1.0, "rough": 0.32, "bump": "fine_grained_wood", "tile": 0.6, "bumpy": 0.06},
	"gummi_band": {"color": Color(0.030, 0.031, 0.033), "rough": 0.72, "bump": "rubber_tiles", "tile": 0.3, "bumpy": 0.25},
	"gurt": {"tex": "rough_linen", "tile": 0.08, "tint": Color(0.13, 0.14, 0.16)},
	"gurt_blau": {"tex": "rough_linen", "tile": 0.08, "tint": Color(0.03, 0.12, 0.42)},
	"holz_wand": {"tex": "oak_veneer_01", "tile": 2.2, "tint": Color(0.80, 0.66, 0.50), "rough_mul": 0.8, "coat": 0.25},
	"hydraulik": {"color": Color(0.86, 0.86, 0.87), "metal": 1.0, "rough": 0.11},
	"kabine_decke": {"color": Color(0.88, 0.88, 0.87), "rough": 0.6},
	"kabine_licht": {"glow": Color(1.0, 0.93, 0.83), "energy": 2.2},
	"karton_lila": {"color": Color(0.17, 0.04, 0.24), "rough": 0.38},
	"karton_rosa": {"color": Color(0.76, 0.36, 0.42), "rough": 0.42},
	"karton_rot": {"color": Color(0.46, 0.025, 0.03), "rough": 0.38},
	"karton_schwarz": {"color": Color(0.020, 0.019, 0.022), "rough": 0.30},
	"koffer_blau": {"color": Color(0.03, 0.10, 0.24), "rough": 0.34, "bump": "fabric_leather_01", "tile": 0.15, "bumpy": 0.25, "coat": 0.3},
	"koffer_gelb": {"color": Color(0.74, 0.42, 0.05), "rough": 0.34, "bump": "fabric_leather_01", "tile": 0.15, "bumpy": 0.25, "coat": 0.3},
	"koffer_rot": {"color": Color(0.42, 0.03, 0.04), "rough": 0.34, "bump": "fabric_leather_01", "tile": 0.15, "bumpy": 0.25, "coat": 0.3},
	"leucht_blau": {"glow": Color(0.12, 0.42, 1.0), "energy": 1.6},
	"leucht_gruen_klein": {"glow": Color(0.12, 0.95, 0.35), "energy": 1.3},
	"leucht_linie": {"glow": Color(1.0, 0.90, 0.74), "energy": 1.7},
	"messing_matt": {"color": Color(0.72, 0.53, 0.27), "metal": 1.0, "rough": 0.32},
	"reifen": {"color": Color(0.022, 0.022, 0.023), "rough": 0.88, "bump": "concrete_wall_008", "tile": 0.5, "bumpy": 0.35},
	"schalter_rot": {"color": Color(0.66, 0.03, 0.02), "rough": 0.4},
	"schild_blau": {"color": Color(0.02, 0.11, 0.38), "rough": 0.4},
	"schild_dunkel": {"color": Color(0.028, 0.030, 0.034), "rough": 0.45},
	"schild_gelb": {"glow": Color(1.0, 0.62, 0.03), "energy": 0.45},
	"schild_gelb_matt": {"tex": "rough_linen", "tile": 0.4, "tint": Color(1.0, 0.62, 0.10)},
	"schild_rot": {"color": Color(0.60, 0.03, 0.02), "rough": 0.45},
	"schild_weiss": {"glow": Color(0.95, 0.95, 0.93), "energy": 0.35},
	"schild_weiss_matt": {"color": Color(0.80, 0.80, 0.78), "rough": 0.5},
	"schirm_sitz": {"glow": Color(0.10, 0.24, 0.42), "energy": 0.9},
	"stahl_gebuerstet": {"color": Color(0.58, 0.585, 0.59), "metal": 1.0, "rough": 0.30, "bump": "fine_grained_wood", "tile": 0.5, "bumpy": 0.10},
	"tonne_gruen": {"color": Color(0.05, 0.28, 0.08), "rough": 0.45},
	"trennwand": {"color": Color(0.16, 0.22, 0.27), "rough": 0.45},
	"warngelb": {"color": Color(0.86, 0.52, 0.03), "rough": 0.38, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.10},
	"maschendraht": {"draht": true},
	"sichtbeton": {"tex": "concrete_wall_008", "tile": 3.2, "tint": Color(1.05, 1.05, 1.03)},
	"klinker_rot": {"tex": "red_brick_03", "tile": 1.8},
	"trapezblech": {"color": Color(0.64, 0.66, 0.68), "metal": 0.35, "rough": 0.5, "bump": "painted_plaster_wall", "tile": 1.6, "bumpy": 0.2},
	"epoxid": {"tex": "concrete_floor_worn_001", "tile": 4.0, "tint": Color(0.70, 0.73, 0.76), "rough_mul": 0.85},
	"kiste": {"tex": "wood_planks_grey", "tile": 1.1, "tint": Color(1.25, 1.02, 0.74)},
	# Bahnhof: Gebäude
	"bahn_sandstein": {"tex": "sandstone_blocks_08", "tile": 3.0, "tint": Color(1.12, 1.07, 0.98), "wall": true, "flat": 0.25},
	"wand_halle": {"wand": Color(0.74, 0.665, 0.52), "platte": Vector2(1.45, 0.94), "bump": "painted_plaster_wall", "tile": 1.6, "tiefe": 0.14, "rau": 0.55},
	"wand_creme": {"wand": Color(0.76, 0.71, 0.60), "bump": "white_stucco", "tile": 1.6, "tiefe": 0.35, "rau": 0.7},
	"stuck_halle": {"wand": Color(0.80, 0.755, 0.66), "bump": "painted_plaster_wall", "tile": 1.6, "tiefe": 0.18, "rau": 0.75, "schmutz": 0.0},
	"stuck_halle_ton": {"wand": Color(0.36, 0.43, 0.41), "bump": "painted_plaster_wall", "tile": 1.6, "tiefe": 0.18, "rau": 0.75, "schmutz": 0.0},
	"stuck_gold": {"color": Color(0.62, 0.49, 0.29), "metal": 0.55, "rough": 0.42, "bump": "painted_plaster_wall", "tile": 0.8, "bumpy": 0.3},
	"boden_bahnhof": {"stein": Color(0.90, 0.80, 0.655), "platte": Vector2(1.0, 1.0)},
	"boden_bahnhof_hell": {"stein": Color(0.98, 0.935, 0.85), "platte": Vector2(9.0, 9.0)},
	"boden_bahnsteig": {"aussen": "precast_stone_paving", "tint": Color(0.92, 0.90, 0.86), "tile": 3.0},
	"granit_hell": {"tex": "granite_tile", "tile": 2.2, "tint": Color(0.88, 0.85, 0.80), "rough_mul": 0.6},
	"marmor_rot": {"tex": "granite_tile", "tile": 2.4, "tint": Color(0.46, 0.17, 0.115), "rough_mul": 0.3, "coat": 0.5},
	"bronze": {"color": Color(0.25, 0.165, 0.085), "metal": 0.85, "rough": 0.38, "bump": "concrete_wall_008", "tile": 0.8, "bumpy": 0.15},
	"bahn_gruen": {"color": Color(0.028, 0.085, 0.070), "rough": 0.38, "bump": "painted_plaster_wall", "tile": 1.1, "bumpy": 0.22, "coat": 0.2},
	"bahn_gruen_hell": {"color": Color(0.05, 0.34, 0.16), "rough": 0.42},
	"bahn_petrol": {"color": Color(0.012, 0.085, 0.105), "rough": 0.36, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.10, "coat": 0.3},
	"bahn_creme": {"color": Color(0.80, 0.755, 0.65), "rough": 0.42, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.10},
	"bahn_gelb": {"color": Color(0.80, 0.47, 0.025), "rough": 0.55, "bump": "concrete_floor_worn_001", "tile": 1.2, "bumpy": 0.4},
	"bahn_stahl": {"color": Color(0.115, 0.125, 0.135), "metal": 0.55, "rough": 0.42, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.15},
	"bank_holz": {"tex": "oak_veneer_01", "tile": 1.2, "tint": Color(0.60, 0.46, 0.33), "rough_mul": 0.62, "coat": 0.35},
	"lochblech": {"color": Color(0.30, 0.33, 0.35), "metal": 0.75, "rough": 0.40, "bump": "rubber_tiles", "tile": 0.35, "bumpy": 0.8},
	"fach_blau": {"color": Color(0.030, 0.155, 0.185), "rough": 0.36, "bump": "painted_plaster_wall", "tile": 0.6, "bumpy": 0.12},
	"glas_milch": {"milch": Color(0.80, 0.84, 0.82, 0.42)},
	"gusseisen_blau": {"color": Color(0.02, 0.075, 0.115), "metal": 0.2, "rough": 0.34, "bump": "concrete_wall_008", "tile": 0.7, "bumpy": 0.3, "coat": 0.4},
	"klavierlack": {"color": Color(0.008, 0.008, 0.009), "rough": 0.14, "coat": 1.0},
	"taste_elfenbein": {"color": Color(0.86, 0.82, 0.72), "rough": 0.25},
	"uhr_blatt": {"glow": Color(0.93, 0.90, 0.80), "energy": 0.30},
	"terrakotta_glasiert": {"color": Color(0.05, 0.20, 0.19), "rough": 0.22, "coat": 0.7, "bump": "plastered_wall", "tile": 0.6, "bumpy": 0.25},
	"lamelle_holz": {"tex": "fine_grained_wood", "tile": 1.6, "tint": Color(1.55, 1.25, 0.92), "rot": true},
	"glas_dach": {"milch": Color(0.72, 0.80, 0.80, 0.22)},
	"decke_bretter": {"tex": "brown_planks_03", "tile": 1.8, "tint": Color(0.95, 0.78, 0.58)},
	"leitstreifen": {"color": Color(0.80, 0.77, 0.68), "rough": 0.7, "bump": "concrete_floor_worn_001", "tile": 0.8, "bumpy": 0.5},
	"balg_leder": {"color": Color(0.05, 0.04, 0.033), "rough": 0.7, "bump": "fabric_leather_01", "tile": 0.3, "bumpy": 0.9},
	"modell_gras": {"tex": "leafy_grass", "tile": 0.35, "tint": Color(0.60, 0.80, 0.40)},
	"modell_baum": {"color": Color(0.05, 0.14, 0.035), "rough": 0.95},
	"stiel_gruen": {"color": Color(0.09, 0.22, 0.05), "rough": 0.6},
	"bluete_rot": {"color": Color(0.60, 0.02, 0.03), "rough": 0.6},
	"bluete_gelb": {"color": Color(0.88, 0.55, 0.03), "rough": 0.6},
	"bluete_weiss": {"color": Color(0.88, 0.86, 0.80), "rough": 0.6},
	"bluete_rosa": {"color": Color(0.85, 0.32, 0.42), "rough": 0.6},
	"bluete_lila": {"color": Color(0.32, 0.12, 0.50), "rough": 0.6},
	"bluete_orange": {"color": Color(0.88, 0.28, 0.03), "rough": 0.6},
	# Kleine Bahnhöfe und Bahnlinie
	"halt_akzent": {"color": Color(0.015, 0.36, 0.40), "rough": 0.34, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.12, "coat": 0.35},
	"halt_akzent_koralle": {"color": Color(0.78, 0.16, 0.085), "rough": 0.34, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.12, "coat": 0.35},
	"halt_akzent_gelb": {"color": Color(0.80, 0.40, 0.02), "rough": 0.34, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.12, "coat": 0.35},
	"halt_akzent_rot": {"color": Color(0.46, 0.035, 0.028), "rough": 0.34, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.12, "coat": 0.35},
	"halt_akzent_blau": {"color": Color(0.012, 0.085, 0.26), "rough": 0.34, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.12, "coat": 0.35},
	"halt_akzent_gruen": {"color": Color(0.015, 0.17, 0.085), "rough": 0.34, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.12, "coat": 0.35},
	"halt_akzent_violett": {"color": Color(0.17, 0.045, 0.22), "rough": 0.34, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.12, "coat": 0.35},
	"halt_weiss": {"color": Color(0.80, 0.80, 0.77), "rough": 0.36, "bump": "painted_plaster_wall", "tile": 1.1, "bumpy": 0.18, "coat": 0.2},
	"halt_weiss_glatt": {"color": Color(0.83, 0.835, 0.83), "rough": 0.27, "bump": "painted_plaster_wall", "tile": 2.4, "bumpy": 0.05, "coat": 0.4},
	"halt_gruen": {"color": Color(0.030, 0.050, 0.046), "metal": 0.35, "rough": 0.40, "bump": "painted_plaster_wall", "tile": 1.1, "bumpy": 0.18, "coat": 0.2},
	"halt_stahl_hell": {"color": Color(0.50, 0.52, 0.53), "metal": 0.7, "rough": 0.38, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.10},
	"halt_membran": {"color": Color(0.86, 0.85, 0.81), "rough": 0.50, "bump": "rough_linen", "tile": 0.5, "bumpy": 0.15},
	"halt_leimholz": {"tex": "oak_veneer_01", "tile": 1.5, "tint": Color(1.12, 0.92, 0.70), "rough_mul": 0.75, "coat": 0.2},
	"halt_deck": {"tex": "wood_planks_grey", "tile": 1.5, "tint": Color(1.35, 1.12, 0.88)},
	"halt_bretter_weiss": {"tex": "wood_planks_grey", "tile": 1.4, "tint": Color(1.95, 1.95, 1.90)},
	"halt_beton": {"tex": "concrete_wall_008", "tile": 3.4, "tint": Color(1.10, 1.09, 1.05)},
	"halt_klinker": {"tex": "red_brick_03", "tile": 1.8, "tint": Color(0.92, 0.84, 0.80), "wall": true},
	"halt_markise": {"tex": "rough_linen", "tile": 0.5, "gray": Color(0.05, 0.42, 0.46), "cloth": true},
	"bruchstein": {"tex": "sandstone_blocks_08", "tile": 2.2, "tint": Color(1.05, 1.0, 0.92), "wall": true},
	"halt_bruchstein": {"tex": "sandstone_blocks_08", "tile": 2.3, "tint": Color(0.62, 0.62, 0.63), "wall": true},
	"halt_kaminstein": {"tex": "sandstone_blocks_08", "tile": 1.15, "tint": Color(0.80, 0.80, 0.82), "wall": true},
	"halt_bohle": {"tex": "fine_grained_wood", "tile": 1.2, "tint": Color(1.35, 1.32, 1.28), "rough_mul": 1.1},
	"halt_laerche": {"tex": "fine_grained_wood", "tile": 1.2, "tint": Color(1.72, 1.42, 1.06)},
	"halt_laerche_dunkel": {"tex": "fine_grained_wood", "tile": 1.2, "tint": Color(0.88, 0.69, 0.50)},
	"halt_fensterholz": {"tex": "oak_veneer_01", "tile": 1.1, "tint": Color(0.86, 0.60, 0.40), "rough_mul": 0.7},
	"halt_schnee": {"color": Color(0.88, 0.91, 0.95), "rough": 0.72, "bump": "white_stucco", "tile": 1.9, "bumpy": 0.45},
	"halt_plattenschnee": {"aussen": "precast_stone_paving", "tint": Color(1.45, 1.62, 1.95), "tile": 3.0},
	"halt_eis": {"scheibe": Color(0.78, 0.90, 0.98, 0.42)},
	"duft_blau": {"scheibe": Color(0.12, 0.30, 0.62, 0.72)},
	"duft_gold": {"scheibe": Color(0.86, 0.56, 0.16, 0.75)},
	"duft_gruen": {"scheibe": Color(0.20, 0.55, 0.32, 0.72)},
	"duft_klar": {"scheibe": Color(0.86, 0.90, 0.92, 0.5)},
	"duft_rosa": {"scheibe": Color(0.90, 0.45, 0.52, 0.72)},
	"halt_welle": {"muster": 0, "a": Color(0.62, 0.60, 0.54), "b": Color(0.055, 0.060, 0.066), "c": Color(0.030, 0.20, 0.22), "rau": 0.62},
	"halt_fliese_strand": {"muster": 1, "a": Color(0.74, 0.70, 0.60), "b": Color(0.03, 0.26, 0.31), "c": Color(0.66, 0.26, 0.10), "rau": 0.42},
	"halt_wuerfel": {"muster": 2, "a": Color(0.33, 0.32, 0.31), "b": Color(0.17, 0.165, 0.165), "c": Color(0.36, 0.20, 0.15), "rau": 0.66},
	"halt_fliese_stadt": {"muster": 1, "a": Color(0.72, 0.69, 0.62), "b": Color(0.050, 0.055, 0.060), "c": Color(0.36, 0.055, 0.045), "rau": 0.38},
	"halt_terrazzo": {"muster": 3, "a": Color(0.66, 0.655, 0.64), "b": Color(0.05, 0.13, 0.30), "c": Color(0.74, 0.42, 0.07), "rau": 0.24},
	"halt_terrazzo_rot": {"muster": 3, "a": Color(0.56, 0.54, 0.50), "b": Color(0.10, 0.10, 0.105), "c": Color(0.46, 0.10, 0.07), "rau": 0.34},
	"halt_parkett": {"muster": 4, "a": Color(0.88, 0.70, 0.50), "b": Color(0.52, 0.37, 0.25), "c": Color(0, 0, 0), "rau": 0.42},
	"halt_teppich": {"muster": 5, "a": Color(0.42, 0.035, 0.03), "b": Color(0.78, 0.70, 0.55), "c": Color(0.03, 0.10, 0.12), "rau": 0.95},
	"halt_karo": {"karo": true},
	"halt_tanne": {"color": Color(0.030, 0.085, 0.032), "rough": 0.7},
	"lichterkette": {"glow": Color(1.0, 0.72, 0.36), "energy": 5.0},
	"plan_himmel": {"color": Color(0.20, 0.45, 0.68), "rough": 0.5},
	"plan_fern": {"color": Color(0.32, 0.42, 0.52), "rough": 0.5},
	"halt_latten": {"tex": "fine_grained_wood", "tile": 1.6, "tint": Color(2.5, 1.95, 1.38), "rot": true},
	"stromschiene": {"color": Color(0.30, 0.29, 0.28), "metal": 0.85, "rough": 0.42},
	"stromdeckel": {"color": Color(0.72, 0.42, 0.03), "rough": 0.55},
	# Bahngelände
	"schwelle_beton": {"tex": "concrete_wall_008", "tile": 1.6, "tint": Color(0.56, 0.53, 0.49)},
	"schwelle_holz": {"tex": "wood_planks_grey", "tile": 1.3, "tint": Color(0.36, 0.29, 0.24)},
	"schiene_lauf": {"color": Color(0.52, 0.51, 0.50), "metal": 1.0, "rough": 0.20},
	"schiene_rost": {"color": Color(0.155, 0.082, 0.050), "metal": 0.25, "rough": 0.82, "bump": "rust_coarse_01", "tile": 0.8, "bumpy": 0.6},
	"schotter": {"schotter": true},
	"gelaende": {"gelaende": true},
	"titel_hefte": {"bild": "bahn_hefte", "rau": 0.28},
	"titel_buecher": {"bild": "bahn_buecher", "rau": 0.5},
	"titel_kartons": {"bild": "bahn_kartons", "rau": 0.38},
	"titel_etiketten": {"bild": "bahn_etiketten", "rau": 0.6},
	"flasche_gruen": {"color": Color(0.010, 0.045, 0.018), "rough": 0.05, "coat": 1.0},
	"flasche_braun": {"color": Color(0.085, 0.028, 0.006), "rough": 0.05, "coat": 1.0},
	"flasche_blau": {"color": Color(0.03, 0.13, 0.24), "rough": 0.05, "coat": 1.0},
	"flasche_bernstein": {"color": Color(0.42, 0.17, 0.02), "rough": 0.06, "coat": 1.0},
	"flasche_rot": {"color": Color(0.34, 0.015, 0.01), "rough": 0.05, "coat": 1.0},
	"mast_zink": {"color": Color(0.36, 0.38, 0.385), "metal": 0.55, "rough": 0.52, "bump": "concrete_wall_008", "tile": 0.9, "bumpy": 0.2},
	"werk_rot": {"zug": Color(0.42, 0.035, 0.022), "lack": 0.3, "rauh": 0.45, "schmutz": 0.6, "rost": 0.22},
	"kran_gelb": {"zug": Color(0.74, 0.42, 0.02), "lack": 0.3, "rauh": 0.42, "schmutz": 0.5, "rost": 0.14},
	"signal_schwarz": {"color": Color(0.016, 0.016, 0.018), "rough": 0.6},
	"signal_optik": {"color": Color(0.03, 0.03, 0.03), "rough": 0.08},
	"signal_rot": {"glow": Color(1.0, 0.03, 0.015), "energy": 7.0},
	"signal_gruen": {"glow": Color(0.05, 1.0, 0.32), "energy": 5.0},
	"signal_gelb": {"glow": Color(1.0, 0.52, 0.02), "energy": 6.0},
	"portal_stein": {"tex": "sandstone_blocks_08", "tile": 3.4, "tint": Color(0.74, 0.70, 0.64), "wall": true, "flat": 0.4},
	"fuge_dunkel": {"color": Color(0.07, 0.065, 0.058), "rough": 0.95},
	"tunnel_wand": {"tex": "red_brick_03", "tile": 2.2, "tint": Color(0.20, 0.17, 0.155), "rough_mul": 0.9},
	"tunnel_licht": {"glow": Color(1.0, 0.80, 0.52), "energy": 3.0},
	"hof_beton": {"aussen": "concrete_floor_worn_001", "tint": Color(0.82, 0.80, 0.77), "tile": 4.0, "oel": 0.8, "moos": 0.4},
	"hof_asphalt": {"aussen": "asphalt_02", "tint": Color(0.80, 0.80, 0.81), "tile": 4.0, "oel": 0.35},
	"platz_pflaster": {"aussen": "cobblestone_floor_04", "tint": Color(0.60, 0.66, 0.76), "tile": 1.9, "moos": 0.30},
	"platz_stein": {"aussen": "precast_stone_paving", "tint": Color(0.92, 0.96, 1.02), "tile": 3.0, "moos": 0.25},
	"platz_granit": {"tex": "concrete_wall_008", "tile": 1.3, "tint": Color(0.92, 0.91, 0.88), "rough_mul": 0.8},
	"strich_weiss": {"aussen": "asphalt_02", "tint": Color(2.1, 2.1, 2.05), "tile": 3.0},
	"wand_werk": {"wand": Color(0.62, 0.60, 0.54), "bump": "red_brick_03", "tile": 1.8, "tiefe": 0.5, "rau": 0.75, "schmutz": 0.6},
	"stein_lose": {"color": Color(0.215, 0.195, 0.175), "rough": 0.95},
	"fahrdraht": {"color": Color(0.10, 0.075, 0.06), "metal": 0.6, "rough": 0.5},
	"stufe": {"color": Color(0.30, 0.31, 0.32), "metal": 0.9, "rough": 0.42},
	"werk_blau_matt": {"color": Color(0.03, 0.10, 0.19), "rough": 0.5},
	"karton": {"color": Color(0.42, 0.29, 0.17), "rough": 0.85},
}

static var _cache := {}


static func has(n: String) -> bool:
	return T.has(n) or StadtMaterials.T.has(n)


static func get_mat(n: String) -> Material:
	if not T.has(n):
		return StadtMaterials.get_mat(n)
	if not _cache.has(n):
		_cache[n] = _make(n, T[n])
	return _cache[n]


static func _make(n: String, c: Dictionary) -> Material:
	if c.has("zug"):
		var z := ShaderMaterial.new()
		z.resource_name = n
		z.shader = load("res://src/shaders/zuglack.gdshader")
		z.set_shader_parameter("t_maske", StadtMaterials.tex("rusty_metal_04", "diff"))
		z.set_shader_parameter("t_rost", StadtMaterials.tex("rust_coarse_01", "diff"))
		z.set_shader_parameter("t_nor", StadtMaterials.tex("painted_plaster_wall", "nor"))
		z.set_shader_parameter("farbe", c.zug)
		for k: String in ["metall", "rauh", "lack", "schmutz", "rost", "relief", "kachel"]:
			if c.has(k):
				z.set_shader_parameter(k, c[k])
		return z
	if c.has("glas") or c.has("scheibe"):
		var g := StandardMaterial3D.new()
		g.resource_name = n
		g.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		g.albedo_color = c.glas if c.has("glas") else c.scheibe
		g.roughness = 0.05
		g.metallic_specular = 0.8 if c.has("glas") else 0.6
		g.cull_mode = BaseMaterial3D.CULL_DISABLED
		return g
	if c.has("milch"):
		var g := StandardMaterial3D.new()
		g.resource_name = n
		g.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		g.albedo_color = c.milch
		g.roughness = 0.35
		g.cull_mode = BaseMaterial3D.CULL_DISABLED
		g.backlight_enabled = true
		g.backlight = Color(0.5, 0.52, 0.5)
		return g
	if c.has("stein"):
		var g := ShaderMaterial.new()
		g.resource_name = n
		g.shader = load("res://src/shaders/bahnboden.gdshader")
		g.set_shader_parameter("t_diff", StadtMaterials.tex("bahn_terrazzo", "diff"))
		g.set_shader_parameter("t_nor", StadtMaterials.tex("bahn_terrazzo", "nor"))
		g.set_shader_parameter("t_schramme", StadtMaterials.tex("concrete_floor_worn_001", "arm"))
		g.set_shader_parameter("tint", c.stein)
		g.set_shader_parameter("platte", c.platte)
		return g
	if c.has("karo"): # rot-weiß karierter Vorhangstoff
		var g := ShaderMaterial.new()
		g.resource_name = n
		g.shader = load("res://src/shaders/haltkaro.gdshader")
		g.set_shader_parameter("t_nor", StadtMaterials.tex("rough_linen", "nor"))
		return g
	if c.has("muster"): # Bodenmuster der kleinen Bahnhöfe
		var g := ShaderMaterial.new()
		g.resource_name = n
		g.shader = load("res://src/shaders/haltboden.gdshader")
		var holz: bool = c.muster == 4
		g.set_shader_parameter("t_diff", StadtMaterials.tex("oak_veneer_01" if holz else "concrete_floor_worn_001", "diff"))
		g.set_shader_parameter("t_arm", StadtMaterials.tex("oak_veneer_01" if holz else "concrete_floor_worn_001", "arm"))
		g.set_shader_parameter("art", c.muster)
		for k: String in ["a", "b", "c", "rau"]:
			g.set_shader_parameter(k, c[k])
		return g
	if c.has("wand"):
		var g := ShaderMaterial.new()
		g.resource_name = n
		g.shader = load("res://src/shaders/bahnwand.gdshader")
		g.set_shader_parameter("t_nor", StadtMaterials.tex(c.bump, "nor"))
		g.set_shader_parameter("t_arm", StadtMaterials.tex(c.bump, "arm"))
		g.set_shader_parameter("farbe", c.wand)
		for k: String in ["platte", "tile", "tiefe", "rau", "metall", "schmutz"]:
			if c.has(k):
				g.set_shader_parameter(k, c[k])
		return g
	if c.has("aussen"):
		var g := ShaderMaterial.new()
		g.resource_name = n
		g.shader = load("res://src/shaders/bahnpflaster.gdshader")
		for k: String in ["diff", "nor", "arm"]:
			g.set_shader_parameter("t_" + k, StadtMaterials.tex(c.aussen, k))
		for k: String in ["tint", "tile", "oel", "moos"]:
			if c.has(k):
				g.set_shader_parameter(k, c[k])
		return g
	if c.has("schotter"):
		var g := ShaderMaterial.new()
		g.resource_name = n
		g.shader = load("res://src/shaders/bahnschotter.gdshader")
		for k: String in ["diff", "nor", "arm"]:
			g.set_shader_parameter("t_" + k, StadtMaterials.tex("gray_rocks", k))
		g.set_shader_parameter("tile", 1.15)
		g.set_shader_parameter("gleise", PackedFloat32Array(BahnGleis.GLEISE.values()))
		return g
	if c.has("gelaende"):
		var g := ShaderMaterial.new()
		g.resource_name = n
		g.shader = load("res://src/shaders/bahngelaende.gdshader")
		g.set_shader_parameter("t_gras", StadtMaterials.tex("leafy_grass", "diff"))
		g.set_shader_parameter("t_gras_n", StadtMaterials.tex("leafy_grass", "nor"))
		g.set_shader_parameter("t_kies", StadtMaterials.tex("gravel_stones", "diff"))
		g.set_shader_parameter("t_kies_n", StadtMaterials.tex("gravel_stones", "nor"))
		return g
	if c.has("draht"):
		var g := ShaderMaterial.new()
		g.resource_name = n
		g.shader = load("res://src/shaders/bahndraht.gdshader")
		return g
	if c.has("bild"): # Bildtafel aus assets/bilder
		var b := StandardMaterial3D.new()
		b.resource_name = n
		b.albedo_texture = load("res://assets/bilder/%s.jpg" % c.bild)
		b.roughness = c.rau
		b.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		return b
	var m := StadtMaterials._make(n, c)
	if m is StandardMaterial3D:
		var s := m as StandardMaterial3D
		s.resource_name = n
		if c.has("tex") and c.has("metal"):
			s.metallic = c.metal
		if c.has("coat"):
			s.clearcoat_enabled = true
			s.clearcoat = c.coat
			s.clearcoat_roughness = 0.1
	return m


## Setzt alle Materialien eines geladenen Modells nach ihren Namen.
static func dress(root: Node) -> void:
	for m: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		if m.mesh:
			dress_mesh(m.mesh)


static func dress_mesh(mesh: Mesh) -> void:
	for i in mesh.get_surface_count():
		var mat := mesh.surface_get_material(i)
		if mat and not has(mat.resource_name):
			push_warning("Material fehlt: " + mat.resource_name)
		elif mat and mat != _cache.get(mat.resource_name):
			var neu := get_mat(mat.resource_name)
			neu.resource_name = mat.resource_name # dasselbe Modell kann mehrmals aufgestellt werden
			mesh.surface_set_material(i, neu)
