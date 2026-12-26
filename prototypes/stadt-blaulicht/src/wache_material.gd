class_name WacheMaterial
extends RefCounted
## Materialien für Polizei, Feuerwehr und Krankenhaus. Gleiche Schreibweise wie BahnMaterial; unbekannte Namen gehen dorthin weiter.
## `bild` = Bildtafel aus assets/bilder/wache, `hell` > 0 leuchtet als Bildschirm. `wand` = Paneelfläche, deren Raster am Haus hängt.

const T := {
	# Fassade und Außenanlagen
	"fassade_hell": {"wand": Color(0.66, 0.645, 0.605), "foto": "scan_beton", "bump": "scan_beton", "platte": Vector2(1.8, 0.7), "tile": 2.6, "tiefe": 0.75, "rau": 0.66, "schmutz": 0.5, "wetter": 0.75, "streuung": 0.07, "fuge": 0.005, "fase": 0.01, "nieten": 0.009},
	"platte_nacht": {"color": Color(0.022, 0.040, 0.068), "metal": 0.35, "rough": 0.36, "bump": "painted_plaster_wall", "tile": 1.4, "bumpy": 0.06},
	"platte_dunkel": {"tex": "granite_tile", "tile": 2.2, "tint": Color(0.23, 0.235, 0.25), "rough_mul": 0.7},
	"platte_dunkel_matt": {"color": Color(0.045, 0.048, 0.054), "rough": 0.55, "bump": "fabric_leather_01", "tile": 0.3, "bumpy": 0.10},
	"alu_anthrazit": {"color": Color(0.060, 0.064, 0.070), "metal": 0.55, "rough": 0.42, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.05},
	"alu_hell": {"color": Color(0.62, 0.63, 0.64), "metal": 0.9, "rough": 0.38},
	"attika_innen": {"color": Color(0.30, 0.30, 0.30), "rough": 0.9, "bump": "concrete_wall_008", "tile": 1.6, "bumpy": 0.4},
	"dach_kies": {"tex": "gravel_stones", "tile": 1.6, "tint": Color(0.80, 0.79, 0.76)},
	"sichtbeton_hell": {"tex": "concrete_wall_008", "tile": 2.6, "tint": Color(1.00, 1.04, 1.10)},
	"kantstein_hell": {"tex": "concrete_wall_008", "tile": 1.2, "tint": Color(0.84, 0.87, 0.91)},
	"stabmatte": {"shader": "stabmatte"},
	"zaun_anthrazit": {"color": Color(0.040, 0.044, 0.048), "metal": 0.3, "rough": 0.5},
	"farbe_weiss": {"aussen": "asphalt_02", "tint": Color(2.3, 2.3, 2.25), "tile": 3.0},
	"farbe_rot": {"aussen": "asphalt_02", "tint": Color(1.5, 0.16, 0.12), "tile": 3.0},
	"farbe_gelb": {"aussen": "asphalt_02", "tint": Color(2.0, 1.25, 0.12), "tile": 3.0},
	"rasen_flaeche": {"aussen": "leafy_grass", "tint": Color(0.62, 0.74, 0.42), "tile": 2.2},
	"solarzelle": {"color": Color(0.010, 0.016, 0.045), "metal": 0.6, "rough": 0.16, "coat": 1.0},
	"raum_wache": {"raum": {"gruppe": 1.0, "breite": 3.6, "felder": 2.0, "fenster": 2.9, "hoehe": 3.05, "tiefe": 6.2, "sturz": 2.95, "vorhang": 0.0, "rollo": 0.45, "lamellen": 1.0, "an": 0.4, "spiegel": 0.10}},
	"raum_klinik": {"raum": {"gruppe": 1.0, "breite": 3.6, "felder": 1.0, "fenster": 2.9, "hoehe": 3.05, "tiefe": 5.4, "sturz": 2.95, "vorhang": 0.55, "rollo": 0.25, "lamellen": 1.0, "an": 0.4, "spiegel": 0.10}},
	# Licht
	"leuchtblau": {"glow": Color(0.05, 0.22, 1.0), "energy": 2.6},
	"leuchtweiss_hell": {"glow": Color(0.96, 0.98, 1.0), "energy": 1.5},
	"leuchtrot_hell": {"glow": Color(1.0, 0.05, 0.03), "energy": 2.2},
	"leuchte_aussen": {"glow": Color(1.0, 0.94, 0.84), "energy": 2.0},
	"led_feld": {"glow": Color(1.0, 0.985, 0.95), "energy": 2.3},
	"leucht_rot_klein": {"glow": Color(1.0, 0.04, 0.02), "energy": 2.0},
	"schrift_licht": {"glow": Color(0.95, 1.0, 0.96), "energy": 1.3},
	"rettung_gruen": {"glow": Color(0.01, 0.40, 0.17), "energy": 0.9},
	# Schilder und Schrift
	"schild_nacht": {"color": Color(0.012, 0.040, 0.105), "rough": 0.42},
	"schrift_grau": {"color": Color(0.22, 0.24, 0.27), "rough": 0.6},
	"schrift_hellgrau": {"color": Color(0.52, 0.58, 0.66), "rough": 0.5},
	"schrift_blau": {"color": Color(0.02, 0.085, 0.24), "rough": 0.5},
	"leitlinie_blau": {"color": Color(0.03, 0.17, 0.46), "rough": 0.42},
	"folie_weiss": {"color": Color(0.78, 0.80, 0.80), "rough": 0.6},
	"folie_rot": {"color": Color(0.58, 0.03, 0.02), "rough": 0.4},
	# Innenflächen
	"akustikdecke": {"wand": Color(0.84, 0.84, 0.82), "foto": "concrete_floor_worn_001", "bump": "concrete_floor_worn_001", "platte": Vector2(0.6, 0.6), "tile": 0.55, "tiefe": 0.35, "rau": 0.92, "schmutz": 0.0, "zeichnung": 0.35, "streuung": 0.03, "fase": 0.006, "licht": 0.16},
	"wand_wache": {"wand": Color(0.80, 0.79, 0.76), "foto": "scan_putz", "bump": "painted_plaster_wall", "schmutz": 0.75, "tile": 2.2, "tiefe": 0.55, "rau": 0.7, "lambris": Color(0.085, 0.165, 0.27)},
	"wand_wache_blau": {"wand": Color(0.15, 0.245, 0.33), "foto": "scan_putz", "bump": "painted_plaster_wall", "schmutz": 0.6, "tile": 2.2, "tiefe": 0.55, "rau": 0.7},
	"wand_zelle": {"wand": Color(0.6, 0.625, 0.6), "foto": "scan_marmor", "bump": "eigen_lack", "platte": Vector2(0.4, 0.2), "versatz": 0.5, "fuge": 0.002, "fase": 0.006, "fugenton": 0.45, "tile": 1.4, "tiefe": 0.35, "rau": 0.26, "schmutz": 1.0, "streuung": 0.09},
	"wand_dunkelgrau": {"wand": Color(0.085, 0.09, 0.1), "foto": "scan_putz", "bump": "painted_plaster_wall", "schmutz": 0.5, "tile": 2.2, "tiefe": 0.55, "rau": 0.7},
	"wand_akustik": {"wand": Color(0.27, 0.295, 0.32), "foto": "rough_linen", "bump": "rough_linen", "platte": Vector2(1.15, 1.1), "tile": 0.5, "tiefe": 0.8, "rau": 0.95, "schmutz": 0.35, "fuge": 0.006, "fase": 0.018, "streuung": 0.06},
	"fliesen_wc": {"wand": Color(0.76, 0.785, 0.78), "foto": "scan_marmor", "bump": "eigen_lack", "platte": Vector2(0.2, 0.1), "versatz": 0.5, "fuge": 0.0018, "fase": 0.005, "fugenton": 0.68, "tile": 1.2, "tiefe": 0.3, "rau": 0.18, "schmutz": 0.7, "streuung": 0.06},
	"boden_wc": {"wand": Color(0.3, 0.32, 0.335), "foto": "granite_tile", "bump": "concrete_wall_008", "platte": Vector2(0.3, 0.3), "fuge": 0.002, "fase": 0.004, "fugenton": 0.55, "tile": 1.7, "tiefe": 0.4, "rau": 0.42, "schmutz": 0.8, "streuung": 0.1},
	"boden_wache": {"stein": Color(0.50, 0.535, 0.56), "platte": Vector2(0.6, 0.6)},
	"boden_halle": {"stein": Color(0.72, 0.74, 0.76), "platte": Vector2(1.2, 1.2)},
	"boden_eiche": {"tex": "laminate_floor_03", "tile": 2.0, "tint": Color(1.02, 0.92, 0.78), "rough_mul": 0.8},
	"epoxid_grau": {"tex": "concrete_floor_worn_001", "tile": 3.4, "tint": Color(0.66, 0.69, 0.72), "rough_mul": 0.55, "coat": 0.35},
	"teppich_grau": {"tex": "poly_wool_herringbone", "tile": 0.5, "tint": Color(0.40, 0.43, 0.48)},
	"teppich_nacht": {"tex": "poly_wool_herringbone", "tile": 0.5, "tint": Color(0.14, 0.17, 0.23)},
	"sockelleiste": {"color": Color(0.16, 0.17, 0.185), "rough": 0.5},
	"fussmatte": {"tex": "rough_linen", "tile": 0.16, "tint": Color(0.10, 0.105, 0.115)},
	"tuer_eiche": {"tex": "oak_veneer_01", "tile": 1.2, "rot": true, "tint": Color(0.86, 0.72, 0.55), "rough_mul": 0.7, "coat": 0.15},
	"tuer_blau": {"color": Color(0.035, 0.085, 0.150), "rough": 0.40, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.08},
	"einwegspiegel": {"color": Color(0.50, 0.54, 0.56), "metal": 1.0, "rough": 0.03},
	"glas_dunkel": {"glas": Color(0.015, 0.02, 0.025, 0.42)},
	# Möbel und Geräte
	"platte_hell": {"tex": "oak_veneer_01", "tile": 1.3, "rot": true, "tint": Color(1.0, 0.88, 0.70), "rough_mul": 0.75, "coat": 0.1},
	"kante_dunkel": {"color": Color(0.16, 0.13, 0.10), "rough": 0.6},
	"gestell_grau": {"color": Color(0.36, 0.375, 0.39), "metal": 0.4, "rough": 0.42},
	"gestell_schwarz": {"color": Color(0.028, 0.029, 0.031), "metal": 0.25, "rough": 0.46},
	"geraet_schwarz": {"color": Color(0.024, 0.025, 0.027), "rough": 0.42, "bump": "fabric_leather_01", "tile": 0.12, "bumpy": 0.10},
	"geraet_weiss": {"color": Color(0.76, 0.76, 0.745), "rough": 0.36},
	"geraet_grau": {"color": Color(0.44, 0.455, 0.47), "rough": 0.45, "metal": 0.15},
	"taste_grau": {"color": Color(0.10, 0.105, 0.112), "rough": 0.55},
	"lack_weiss_matt": {"color": Color(0.80, 0.80, 0.785), "rough": 0.5},
	"moebel_weiss": {"color": Color(0.74, 0.74, 0.72), "rough": 0.42, "bump": "painted_plaster_wall", "tile": 0.8, "bumpy": 0.05},
	"moebel_front": {"tex": "oak_veneer_01", "tile": 1.3, "rot": true, "tint": Color(0.92, 0.80, 0.64), "rough_mul": 0.8},
	"arbeitsplatte": {"tex": "granite_tile", "tile": 1.8, "tint": Color(0.27, 0.27, 0.28), "rough_mul": 0.6},
	"arbeitsplatte_weiss": {"color": Color(0.80, 0.81, 0.80), "rough": 0.28},
	"stuhl_schwarz": {"color": Color(0.036, 0.038, 0.042), "rough": 0.85, "bump": "poly_wool_herringbone", "tile": 0.22, "bumpy": 0.8},
	"stuhl_netz": {"tex": "rough_linen", "tile": 0.07, "tint": Color(0.10, 0.105, 0.115)},
	"sitz_blau": {"color": Color(0.028, 0.105, 0.24), "rough": 0.45, "bump": "fabric_leather_01", "tile": 0.18, "bumpy": 0.15},
	"sitz_senf": {"color": Color(0.62, 0.36, 0.045), "rough": 0.45, "bump": "fabric_leather_01", "tile": 0.18, "bumpy": 0.15},
	"sitz_salbei": {"color": Color(0.25, 0.38, 0.31), "rough": 0.45, "bump": "fabric_leather_01", "tile": 0.18, "bumpy": 0.15},
	"stellwand_blau": {"tex": "rough_linen", "tile": 0.35, "tint": Color(0.16, 0.27, 0.40)},
	"spind_blau": {"color": Color(0.085, 0.17, 0.27), "rough": 0.40, "bump": "painted_plaster_wall", "tile": 0.8, "bumpy": 0.12},
	"spind_rot": {"color": Color(0.42, 0.035, 0.025), "rough": 0.40, "bump": "painted_plaster_wall", "tile": 0.8, "bumpy": 0.12},
	"spind_korpus": {"color": Color(0.42, 0.44, 0.46), "rough": 0.45},
	"ordner_blau": {"color": Color(0.025, 0.09, 0.27), "rough": 0.55},
	"ordner_grau": {"color": Color(0.30, 0.31, 0.32), "rough": 0.6},
	"ordner_schwarz": {"color": Color(0.030, 0.030, 0.033), "rough": 0.6},
	"ordner_rot": {"color": Color(0.44, 0.030, 0.025), "rough": 0.55},
	"ordner_gruen": {"color": Color(0.03, 0.19, 0.085), "rough": 0.55},
	"becher_blau": {"color": Color(0.025, 0.105, 0.26), "rough": 0.18},
	"becher_weiss": {"color": Color(0.82, 0.81, 0.78), "rough": 0.18},
	"becher_rot": {"color": Color(0.50, 0.035, 0.025), "rough": 0.18},
	"kaffee": {"color": Color(0.035, 0.015, 0.007), "rough": 0.08},
	"klebeband": {"color": Color(0.46, 0.32, 0.17), "rough": 0.3},
	"wasserflasche": {"glas": Color(0.30, 0.55, 0.75, 0.42)},
	"decke_grau": {"tex": "wool_boucle", "tile": 0.4, "tint": Color(0.34, 0.37, 0.42)},
	"leder_schwarz": {"color": Color(0.022, 0.021, 0.021), "rough": 0.42, "bump": "fabric_leather_01", "tile": 0.25, "bumpy": 0.8},
	"weste_schwarz": {"tex": "rough_linen", "tile": 0.12, "tint": Color(0.075, 0.078, 0.088)},
	"stoff_nacht": {"tex": "rough_linen", "tile": 0.18, "tint": Color(0.030, 0.045, 0.095)},
	"stoff_gold": {"tex": "rough_linen", "tile": 0.5, "tint": Color(0.95, 0.62, 0.10)},
	"fries_stoff_tuerkis": {"tex": "rough_linen", "tile": 0.5, "tint": Color(0.10, 0.55, 0.56)},
	"visier": {"scheibe": Color(0.55, 0.62, 0.66, 0.22)},
	"folie_klar": {"scheibe": Color(0.75, 0.80, 0.82, 0.35)},
	# Fahrzeuge
	"feuerrot": {"color": Color(0.46, 0.008, 0.006), "rough": 0.24, "coat": 1.0},
	"reflex_gelb": {"color": Color(0.80, 0.72, 0.02), "rough": 0.38},
	"handlauf_gelb": {"color": Color(0.78, 0.50, 0.02), "rough": 0.42},
	"warn_rotweiss": {"streifen": [Color(0.62, 0.012, 0.010), Color(0.86, 0.78, 0.05), 0.42]},
	"kabine_innen": {"color": Color(0.16, 0.165, 0.175), "rough": 0.7},
	"chrom": {"color": Color(0.82, 0.83, 0.84), "metal": 1.0, "rough": 0.08},
	"messing": {"color": Color(0.72, 0.50, 0.20), "metal": 1.0, "rough": 0.22},
	"kupfer": {"color": Color(0.70, 0.36, 0.22), "metal": 1.0, "rough": 0.26},
	"platte_rot": {"color": Color(0.33, 0.016, 0.014), "metal": 0.35, "rough": 0.36, "bump": "painted_plaster_wall", "tile": 1.4, "bumpy": 0.06},
	"schild_rot": {"color": Color(0.42, 0.014, 0.012), "rough": 0.40},
	"leitlinie_rot": {"color": Color(0.46, 0.03, 0.024), "rough": 0.42},
	"leitlinie_gelb": {"color": Color(0.74, 0.50, 0.03), "rough": 0.5},
	"laminat_hell": {"tex": "laminate_floor_03", "tile": 2.0, "tint": Color(1.0, 0.95, 0.88), "rough_mul": 0.8},
	"teppich_rot": {"tex": "poly_wool_herringbone", "tile": 0.5, "tint": Color(0.42, 0.07, 0.055)},
	"stoff_rot": {"tex": "rough_linen", "tile": 0.12, "tint": Color(0.50, 0.03, 0.03)},
	"container_rot": {"color": Color(0.30, 0.045, 0.030), "rough": 0.6, "bump": "painted_plaster_wall", "tile": 1.2, "bumpy": 0.3},
	"container_sand": {"color": Color(0.46, 0.38, 0.26), "rough": 0.6, "bump": "painted_plaster_wall", "tile": 1.2, "bumpy": 0.3},
	"riffelblech": {"tex": "metal_plate", "tile": 0.8, "tint": Color(1.25, 1.27, 1.30), "metal": 0.8},
	"felge_silber": {"color": Color(0.66, 0.67, 0.68), "metal": 0.75, "rough": 0.36},
	"gummi": {"color": Color(0.020, 0.020, 0.021), "rough": 0.82},
	"leucht_scheinwerfer": {"glow": Color(1.0, 0.97, 0.90), "energy": 0.7},
	"leuchte_aus": {"color": Color(0.72, 0.74, 0.75), "rough": 0.12, "metal": 0.4},
	"blinker_orange": {"glow": Color(1.0, 0.30, 0.01), "energy": 0.35},
	"ruecklicht_rot": {"glow": Color(0.75, 0.01, 0.008), "energy": 0.40},
	"schirm_dunkel": {"color": Color(0.010, 0.013, 0.018), "rough": 0.10},
	"schlauch_weiss": {"tex": "rough_linen", "tile": 0.10, "tint": Color(0.88, 0.86, 0.78)},
	"schlauch_rot": {"tex": "rough_linen", "tile": 0.10, "tint": Color(0.62, 0.07, 0.05)},
	"helm_leucht": {"color": Color(0.80, 0.78, 0.10), "rough": 0.25, "coat": 0.6},
	"helm_rot": {"color": Color(0.55, 0.015, 0.012), "rough": 0.25, "coat": 0.6},
	"visier_gold": {"scheibe": Color(0.75, 0.55, 0.20, 0.45)},
	"kegel_orange": {"color": Color(0.85, 0.16, 0.015), "rough": 0.5},
	"kiste_rot": {"color": Color(0.46, 0.030, 0.022), "rough": 0.5, "bump": "fabric_leather_01", "tile": 0.2, "bumpy": 0.10},
	"kiste_grau": {"color": Color(0.27, 0.285, 0.30), "rough": 0.5, "bump": "fabric_leather_01", "tile": 0.2, "bumpy": 0.10},
	"kiste_blau": {"color": Color(0.030, 0.12, 0.30), "rough": 0.5, "bump": "fabric_leather_01", "tile": 0.2, "bumpy": 0.10},
	# Krankenhaus und gemeinsame neue Flächen
	"platz_band": {"wand": Color(0.10, 0.10, 0.105), "foto": "scan_beton", "bump": "concrete_wall_008", "platte": Vector2(0.3, 0.3), "tile": 1.4, "tiefe": 0.45, "rau": 0.8, "schmutz": 0.8, "streuung": 0.18, "fuge": 0.003, "fase": 0.006, "fugenton": 0.4},
	"platz_rot": {"wand": Color(0.30, 0.095, 0.065), "foto": "scan_beton", "bump": "concrete_wall_008", "platte": Vector2(0.2, 0.1), "versatz": 0.5, "tile": 1.2, "tiefe": 0.5, "rau": 0.85, "schmutz": 0.8, "streuung": 0.22, "fuge": 0.003, "fase": 0.006, "fugenton": 0.4},
	"rad_rot": {"color": Color(0.55, 0.035, 0.03), "metal": 0.3, "rough": 0.25, "coat": 0.8},
	"rad_gruen": {"color": Color(0.03, 0.22, 0.13), "metal": 0.3, "rough": 0.25, "coat": 0.8},
	"rad_orange": {"color": Color(0.70, 0.17, 0.02), "metal": 0.3, "rough": 0.25, "coat": 0.8},
	"rad_weiss": {"color": Color(0.70, 0.71, 0.70), "metal": 0.2, "rough": 0.25, "coat": 0.8},
	"rad_blau": {"color": Color(0.03, 0.13, 0.36), "metal": 0.3, "rough": 0.25, "coat": 0.8},
	"boden_foyer_rot": {"wand": Color(0.56, 0.535, 0.48), "farbe2": Color(0.27, 0.04, 0.032), "farbe3": Color(0, 0, 0), "muster": 5, "platte": Vector2(0.6, 0.6), "foto": "scan_marmor", "bump": "eigen_lack", "tile": 1.5, "tiefe": 0.3, "rau": 0.3, "schmutz": 0.8, "streuung": 0.05, "fuge": 0.0016, "fase": 0.004, "fugenton": 0.55},
	"boden_flur_schach": {"wand": Color(0.5, 0.485, 0.445), "farbe2": Color(0.255, 0.245, 0.235), "farbe3": Color(0, 0, 0), "muster": 1, "platte": Vector2(0.4, 0.4), "foto": "scan_marmor", "bump": "eigen_lack", "tile": 1.5, "tiefe": 0.3, "rau": 0.3, "schmutz": 0.8, "streuung": 0.05, "fuge": 0.0016, "fase": 0.004, "fugenton": 0.55},
	"fries_rot": {"wand": Color(0.26, 0.038, 0.03), "farbe2": Color(0, 0, 0), "farbe3": Color(0, 0, 0), "muster": 0, "platte": Vector2(0.4, 0.4), "foto": "scan_marmor", "bump": "eigen_lack", "tile": 1.5, "tiefe": 0.3, "rau": 0.3, "schmutz": 0.8, "streuung": 0.05, "fuge": 0.0016, "fase": 0.004, "fugenton": 0.55},
	"fries_dunkel": {"wand": Color(0.06, 0.062, 0.068), "farbe2": Color(0, 0, 0), "farbe3": Color(0, 0, 0), "muster": 0, "platte": Vector2(0.4, 0.4), "foto": "scan_marmor", "bump": "eigen_lack", "tile": 1.5, "tiefe": 0.3, "rau": 0.3, "schmutz": 0.8, "streuung": 0.05, "fuge": 0.0016, "fase": 0.004, "fugenton": 0.55},
	"boden_kueche": {"wand": Color(0.6, 0.575, 0.51), "farbe2": Color(0.055, 0.058, 0.064), "farbe3": Color(0, 0, 0), "muster": 1, "platte": Vector2(0.3, 0.3), "foto": "scan_marmor", "bump": "eigen_lack", "tile": 1.5, "tiefe": 0.3, "rau": 0.3, "schmutz": 0.8, "streuung": 0.05, "fuge": 0.0016, "fase": 0.004, "fugenton": 0.55},
	"boden_umkleide": {"wand": Color(0.36, 0.375, 0.385), "farbe2": Color(0.55, 0.555, 0.54), "farbe3": Color(0.3, 0.045, 0.035), "muster": 2, "platte": Vector2(0.2, 0.2), "foto": "scan_marmor", "bump": "eigen_lack", "tile": 1.5, "tiefe": 0.3, "rau": 0.42, "schmutz": 0.8, "streuung": 0.05, "fuge": 0.0016, "fase": 0.004, "fugenton": 0.55},
	"boden_umkleide_blau": {"wand": Color(0.36, 0.375, 0.385), "farbe2": Color(0.55, 0.555, 0.54), "farbe3": Color(0.045, 0.12, 0.26), "muster": 2, "platte": Vector2(0.2, 0.2), "foto": "scan_marmor", "bump": "eigen_lack", "tile": 1.5, "tiefe": 0.3, "rau": 0.42, "schmutz": 0.8, "streuung": 0.05, "fuge": 0.0016, "fase": 0.004, "fugenton": 0.55},
	"teppich_wach": {"wand": Color(0.045, 0.06, 0.088), "farbe2": Color(0.075, 0.1, 0.145), "farbe3": Color(0.25, 0.045, 0.035), "muster": 4, "platte": Vector2(0.5, 0.5), "foto": "poly_wool_herringbone", "bump": "poly_wool_herringbone", "tile": 0.5, "tiefe": 0.9, "rau": 0.95, "schmutz": 0.5, "streuung": 0.1, "fuge": 0.0008, "fase": 0.0012, "fugenton": 0.7, "zeichnung": 0.8},
	"teppich_wach_petrol": {"wand": Color(0.04, 0.115, 0.125), "farbe2": Color(0.075, 0.18, 0.19), "farbe3": Color(0.34, 0.235, 0.07), "muster": 4, "platte": Vector2(0.5, 0.5), "foto": "poly_wool_herringbone", "bump": "poly_wool_herringbone", "tile": 0.5, "tiefe": 0.9, "rau": 0.95, "schmutz": 0.5, "streuung": 0.1, "fuge": 0.0008, "fase": 0.0012, "fugenton": 0.7, "zeichnung": 0.8},
	"teppich_schulung": {"wand": Color(0.175, 0.155, 0.135), "farbe2": Color(0.255, 0.215, 0.17), "farbe3": Color(0.32, 0.085, 0.04), "muster": 3, "platte": Vector2(0.5, 0.5), "foto": "poly_wool_herringbone", "bump": "poly_wool_herringbone", "tile": 0.5, "tiefe": 0.9, "rau": 0.95, "schmutz": 0.5, "streuung": 0.1, "fuge": 0.0008, "fase": 0.0012, "fugenton": 0.7, "zeichnung": 0.8},
	"boden_pol_halle": {"wand": Color(0.56, 0.55, 0.51), "farbe2": Color(0.05, 0.085, 0.15), "farbe3": Color(0, 0, 0), "muster": 5, "platte": Vector2(0.8, 0.8), "foto": "scan_marmor", "bump": "eigen_lack", "tile": 1.5, "tiefe": 0.3, "rau": 0.3, "schmutz": 0.8, "streuung": 0.05, "fuge": 0.0016, "fase": 0.004, "fugenton": 0.55},
	"boden_pol_flur": {"wand": Color(0.46, 0.47, 0.47), "farbe2": Color(0.27, 0.29, 0.31), "farbe3": Color(0.05, 0.095, 0.17), "muster": 2, "platte": Vector2(0.4, 0.4), "foto": "scan_marmor", "bump": "eigen_lack", "tile": 1.5, "tiefe": 0.3, "rau": 0.3, "schmutz": 0.8, "streuung": 0.05, "fuge": 0.0016, "fase": 0.004, "fugenton": 0.55},
	"teppich_pol": {"wand": Color(0.07, 0.09, 0.125), "farbe2": Color(0.115, 0.145, 0.185), "farbe3": Color(0.3, 0.215, 0.06), "muster": 2, "platte": Vector2(0.5, 0.5), "foto": "poly_wool_herringbone", "bump": "poly_wool_herringbone", "tile": 0.5, "tiefe": 0.9, "rau": 0.95, "schmutz": 0.5, "streuung": 0.1, "fuge": 0.0008, "fase": 0.0012, "fugenton": 0.7, "zeichnung": 0.8},
	"teppich_pol_warm": {"wand": Color(0.165, 0.145, 0.125), "farbe2": Color(0.235, 0.2, 0.16), "farbe3": Color(0.045, 0.085, 0.14), "muster": 3, "platte": Vector2(0.5, 0.5), "foto": "poly_wool_herringbone", "bump": "poly_wool_herringbone", "tile": 0.5, "tiefe": 0.9, "rau": 0.95, "schmutz": 0.5, "streuung": 0.1, "fuge": 0.0008, "fase": 0.0012, "fugenton": 0.7, "zeichnung": 0.8},
	"fries_nacht": {"wand": Color(0.035, 0.065, 0.12), "farbe2": Color(0, 0, 0), "farbe3": Color(0, 0, 0), "muster": 0, "platte": Vector2(0.4, 0.4), "foto": "scan_marmor", "bump": "eigen_lack", "tile": 1.5, "tiefe": 0.3, "rau": 0.3, "schmutz": 0.8, "streuung": 0.05, "fuge": 0.0016, "fase": 0.004, "fugenton": 0.55},
	"boden_kl_halle": {"wand": Color(0.62, 0.61, 0.57), "farbe2": Color(0.055, 0.255, 0.265), "farbe3": Color(0, 0, 0), "muster": 5, "platte": Vector2(0.8, 0.8), "foto": "scan_marmor", "bump": "eigen_lack", "tile": 1.5, "tiefe": 0.3, "rau": 0.3, "schmutz": 0.8, "streuung": 0.05, "fuge": 0.0016, "fase": 0.004, "fugenton": 0.55},
	"boden_kl_flur": {"wand": Color(0.56, 0.57, 0.54), "farbe2": Color(0.44, 0.53, 0.51), "farbe3": Color(0.075, 0.33, 0.34), "muster": 4, "platte": Vector2(0.6, 0.6), "foto": "scan_marmor", "bump": "eigen_lack", "tile": 1.5, "tiefe": 0.3, "rau": 0.3, "schmutz": 0.8, "streuung": 0.05, "fuge": 0.0016, "fase": 0.004, "fugenton": 0.55},
	"boden_kl_labor": {"wand": Color(0.5, 0.53, 0.53), "farbe2": Color(0.13, 0.33, 0.35), "farbe3": Color(0, 0, 0), "muster": 5, "platte": Vector2(0.6, 0.6), "foto": "scan_marmor", "bump": "eigen_lack", "tile": 1.5, "tiefe": 0.3, "rau": 0.3, "schmutz": 0.8, "streuung": 0.05, "fuge": 0.0016, "fase": 0.004, "fugenton": 0.55},
	"boden_kl_warten": {"wand": Color(0.58, 0.56, 0.5), "farbe2": Color(0.075, 0.3, 0.31), "farbe3": Color(0.5, 0.2, 0.09), "muster": 2, "platte": Vector2(0.45, 0.45), "foto": "scan_marmor", "bump": "eigen_lack", "tile": 1.5, "tiefe": 0.3, "rau": 0.3, "schmutz": 0.8, "streuung": 0.05, "fuge": 0.0016, "fase": 0.004, "fugenton": 0.55},
	"fries_tuerkis": {"wand": Color(0.045, 0.225, 0.235), "farbe2": Color(0, 0, 0), "farbe3": Color(0, 0, 0), "muster": 0, "platte": Vector2(0.4, 0.4), "foto": "scan_marmor", "bump": "eigen_lack", "tile": 1.5, "tiefe": 0.3, "rau": 0.3, "schmutz": 0.8, "streuung": 0.05, "fuge": 0.0016, "fase": 0.004, "fugenton": 0.55},
	"boden_kl_cafe": {"wand": Color(0.58, 0.54, 0.46), "farbe2": Color(0.36, 0.155, 0.07), "farbe3": Color(0.065, 0.26, 0.27), "muster": 1, "platte": Vector2(0.3, 0.3), "foto": "scan_marmor", "bump": "eigen_lack", "tile": 1.5, "tiefe": 0.3, "rau": 0.3, "schmutz": 0.8, "streuung": 0.05, "fuge": 0.0016, "fase": 0.004, "fugenton": 0.55},
	"boden_kl_kind": {"wand": Color(0.62, 0.55, 0.33), "farbe2": Color(0.22, 0.48, 0.46), "farbe3": Color(0.62, 0.27, 0.1), "muster": 2, "platte": Vector2(0.5, 0.5), "foto": "scan_marmor", "bump": "eigen_lack", "tile": 1.5, "tiefe": 0.3, "rau": 0.42, "schmutz": 0.8, "streuung": 0.05, "fuge": 0.0016, "fase": 0.004, "fugenton": 0.55},
	"parkett_fisch": {"tex": "herringbone_parquet", "tile": 1.8, "tint": Color(1.08, 0.94, 0.76), "rough_mul": 0.95},
	"teppich_karo": {"tex": "wool_boucle", "tile": 0.55, "tint": Color(1.0, 0.70, 0.58)},
	"kork": {"tex": "linoleum_brown", "tile": 0.5, "tint": Color(1.25, 0.95, 0.70)},
	"zettel_gelb": {"color": Color(0.82, 0.7, 0.16), "rough": 0.8},
	"zettel_blau": {"color": Color(0.24, 0.5, 0.7), "rough": 0.8},
	"zettel_rosa": {"color": Color(0.78, 0.28, 0.38), "rough": 0.8},
	"mappe_sand": {"color": Color(0.56, 0.42, 0.25), "rough": 0.75},
	"mappe_rot": {"color": Color(0.45, 0.07, 0.05), "rough": 0.7},
	"mappe_blau": {"color": Color(0.06, 0.15, 0.32), "rough": 0.7},
	"mappe_gruen": {"color": Color(0.08, 0.24, 0.13), "rough": 0.7},
	"stoff_oliv": {"tex": "rough_linen", "tile": 0.16, "tint": Color(0.3, 0.32, 0.18)},
	"stoff_beige": {"tex": "rough_linen", "tile": 0.16, "tint": Color(0.85, 0.7, 0.5)},
	"stoff_grau": {"tex": "rough_linen", "tile": 0.16, "tint": Color(0.4, 0.41, 0.43)},
	"stoff_senf": {"tex": "rough_linen", "tile": 0.16, "tint": Color(0.9, 0.55, 0.12)},
	"leder_braun": {"color": Color(0.16, 0.070, 0.030), "rough": 0.45, "bump": "fabric_leather_01", "tile": 0.25, "bumpy": 0.4},
	"flasche_gruen": {"color": Color(0.03, 0.2, 0.08), "rough": 0.15},
	"flasche_braun": {"color": Color(0.10, 0.035, 0.010), "rough": 0.14},
	"tuete_rot": {"color": Color(0.6, 0.035, 0.025), "rough": 0.28},
	"tuete_gelb": {"color": Color(0.82, 0.55, 0.03), "rough": 0.28},
	"tuete_blau": {"color": Color(0.03, 0.14, 0.5), "rough": 0.28},
	"tuete_gruen": {"color": Color(0.07, 0.36, 0.07), "rough": 0.28},
	"tuete_orange": {"color": Color(0.8, 0.24, 0.02), "rough": 0.28},
	"fassade_stein": {"wand": Color(0.6, 0.555, 0.47), "foto": "scan_marmor", "bump": "sandstone_blocks_08", "platte": Vector2(1.2, 0.6), "versatz": 0.5, "tile": 2.4, "tiefe": 0.5, "rau": 0.72, "schmutz": 0.5, "wetter": 0.7, "streuung": 0.1, "fuge": 0.004, "fase": 0.008},
	"fassade_klinik": {"wand": Color(0.72, 0.725, 0.71), "foto": "scan_putz", "bump": "scan_beton", "platte": Vector2(1.8, 0.9), "tile": 2.8, "tiefe": 0.6, "rau": 0.58, "schmutz": 0.4, "wetter": 0.65, "streuung": 0.045, "fuge": 0.005, "fase": 0.009, "nieten": 0.009},
	"platz_platten": {"wand": Color(0.33, 0.325, 0.31), "foto": "scan_beton", "bump": "concrete_wall_008", "platte": Vector2(0.6, 0.4), "versatz": 0.5, "tile": 1.6, "tiefe": 0.45, "rau": 0.82, "schmutz": 1.0, "streuung": 0.16, "fuge": 0.003, "fase": 0.006, "fugenton": 0.35, "muster": 2, "farbe2": Color(0.27, 0.255, 0.24), "farbe3": Color(0.40, 0.36, 0.31)},
	"wand_klinik": {"wand": Color(0.82, 0.825, 0.80), "foto": "scan_putz", "bump": "painted_plaster_wall", "schmutz": 0.7, "tile": 2.2, "tiefe": 0.5, "rau": 0.6, "lambris": Color(0.42, 0.57, 0.56)},
	"wand_tuerkis": {"wand": Color(0.1, 0.33, 0.34), "foto": "scan_putz", "bump": "painted_plaster_wall", "schmutz": 0.6, "tile": 2.2, "tiefe": 0.5, "rau": 0.6},
	"wand_akzent": {"wand": Color(0.62, 0.4, 0.24), "foto": "scan_putz", "bump": "painted_plaster_wall", "schmutz": 0.6, "tile": 2.2, "tiefe": 0.55, "rau": 0.68},
	"wand_op": {"wand": Color(0.42, 0.56, 0.53), "foto": "scan_marmor", "bump": "eigen_lack", "platte": Vector2(0.6, 0.3), "fuge": 0.0018, "fase": 0.005, "fugenton": 0.6, "tile": 1.4, "tiefe": 0.3, "rau": 0.2, "schmutz": 0.5, "streuung": 0.05},
	"wand_kinder": {"wand": Color(0.7, 0.64, 0.44), "foto": "scan_putz", "bump": "painted_plaster_wall", "schmutz": 0.7, "tile": 2.2, "tiefe": 0.5, "rau": 0.62, "lambris": Color(0.30, 0.52, 0.50)},
	"wand_blei": {"wand": Color(0.4, 0.46, 0.47), "foto": "scan_putz", "bump": "eigen_lack", "tile": 1.2, "tiefe": 0.3, "rau": 0.42, "schmutz": 0.7},
	"linoleum_hell": {"wand": Color(0.46, 0.475, 0.46), "foto": "eigen_linoleum", "bump": "eigen_linoleum", "platte": Vector2(2.0, 9.0), "tile": 2.0, "tiefe": 0.35, "rau": 0.34, "schmutz": 0.7, "streuung": 0.02, "fuge": 0.0008, "fase": 0.001, "fugenton": 0.75},
	"linoleum_op": {"wand": Color(0.27, 0.4, 0.4), "foto": "eigen_linoleum", "bump": "eigen_linoleum", "platte": Vector2(2.0, 9.0), "tile": 2.0, "tiefe": 0.35, "rau": 0.34, "schmutz": 0.7, "streuung": 0.02, "fuge": 0.0008, "fase": 0.001, "fugenton": 0.75},
	"linoleum_gruen": {"wand": Color(0.36, 0.46, 0.27), "foto": "eigen_linoleum", "bump": "eigen_linoleum", "platte": Vector2(2.0, 9.0), "tile": 2.0, "tiefe": 0.35, "rau": 0.34, "schmutz": 0.7, "streuung": 0.02, "fuge": 0.0008, "fase": 0.001, "fugenton": 0.75},
	"platte_tuerkis": {"color": Color(0.025, 0.24, 0.26), "rough": 0.36, "metal": 0.3, "bump": "painted_plaster_wall", "tile": 1.4, "bumpy": 0.12},
	"platte_tuerkis_hell": {"color": Color(0.1, 0.4, 0.41), "rough": 0.36, "metal": 0.3, "bump": "painted_plaster_wall", "tile": 1.4, "bumpy": 0.12},
	"platte_tuerkis_tief": {"color": Color(0.012, 0.125, 0.15), "rough": 0.36, "metal": 0.3, "bump": "painted_plaster_wall", "tile": 1.4, "bumpy": 0.12},
	"platte_petrol": {"color": Color(0.01, 0.085, 0.1), "rough": 0.42, "bump": "painted_plaster_wall", "tile": 1.2, "bumpy": 0.15},
	"schild_tuerkis": {"color": Color(0.012, 0.165, 0.18), "rough": 0.4, "bump": "painted_plaster_wall", "tile": 1.0, "bumpy": 0.1},
	"leitlinie_tuerkis": {"color": Color(0.02, 0.3, 0.31), "rough": 0.42},
	"notfall_rot": {"color": Color(0.44, 0.018, 0.014), "rough": 0.36, "bump": "painted_plaster_wall", "tile": 1.0, "bumpy": 0.1},
	"leuchttuerkis": {"glow": Color(0.02, 0.72, 0.7), "energy": 1.6},
	"leuchtgruen": {"glow": Color(0.03, 1.0, 0.2), "energy": 2.5},
	"leuchtrot_matt": {"glow": Color(0.6, 0.02, 0.015), "energy": 0.55},
	"schirm_medizin": {"glow": Color(0.03, 0.22, 0.2), "energy": 0.8},
	"gummi_grau": {"color": Color(0.17, 0.175, 0.18), "rough": 0.75},
	"matratze_blau": {"color": Color(0.05, 0.13, 0.22), "rough": 0.55, "bump": "fabric_leather_01", "tile": 0.22, "bumpy": 0.35},
	"polster_petrol": {"color": Color(0.018, 0.12, 0.135), "rough": 0.45, "bump": "fabric_leather_01", "tile": 0.22, "bumpy": 0.35},
	"polster_orange": {"color": Color(0.62, 0.17, 0.02), "rough": 0.5, "bump": "fabric_leather_01", "tile": 0.22, "bumpy": 0.35},
	"sitz_tuerkis": {"color": Color(0.04, 0.27, 0.28), "rough": 0.55, "bump": "fabric_leather_01", "tile": 0.22, "bumpy": 0.35},
	"spind_tuerkis": {"color": Color(0.07, 0.28, 0.29), "rough": 0.4, "bump": "painted_plaster_wall", "tile": 0.8, "bumpy": 0.12},
	"tuer_petrol": {"color": Color(0.015, 0.12, 0.135), "rough": 0.4, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.1},
	"bettwaesche": {"tex": "rough_linen", "tile": 0.14, "tint": Color(1.15, 1.15, 1.12)},
	"bettdecke": {"tex": "rough_linen", "tile": 0.14, "tint": Color(0.62, 0.84, 0.86)},
	"bettdecke_kind": {"tex": "rough_linen", "tile": 0.14, "tint": Color(1.15, 0.8, 0.25)},
	"op_tuch": {"tex": "rough_linen", "tile": 0.12, "tint": Color(0.1, 0.42, 0.4)},
	"vorhang_tuerkis": {"tex": "rough_linen", "tile": 0.18, "tint": Color(0.32, 0.68, 0.68)},
	"vorhang_sand": {"tex": "rough_linen", "tile": 0.18, "tint": Color(0.88, 0.78, 0.6)},
	"vorhang_senf": {"tex": "rough_linen", "tile": 0.18, "tint": Color(0.95, 0.62, 0.14)},
	"beutel_klar": {"scheibe": Color(0.80, 0.86, 0.88, 0.40)},
	"schlauch_klar": {"scheibe": Color(0.72, 0.80, 0.82, 0.50)},
	"glas_braun": {"glas": Color(0.20, 0.07, 0.01, 0.80)},
	"desinfekt": {"scheibe": Color(0.20, 0.55, 0.75, 0.60)},
	"blutbeutel": {"color": Color(0.2, 0.004, 0.006), "rough": 0.16},
	"handschuh": {"color": Color(0.1, 0.22, 0.5), "rough": 0.6},
	"wandschutz": {"color": Color(0.36, 0.4, 0.4), "rough": 0.45, "bump": "fabric_leather_01", "tile": 0.2, "bumpy": 0.12},
	"platte_karbon": {"tex": "poly_wool_herringbone", "tile": 0.12, "tint": Color(0.10, 0.10, 0.11), "rough_mul": 0.5},
	"laminat_eiche": {"tex": "oak_veneer_01", "tile": 1.3, "rot": true, "tint": Color(0.98, 0.84, 0.64), "rough_mul": 0.8},
	"teppich_petrol": {"tex": "poly_wool_herringbone", "tile": 0.5, "tint": Color(0.24, 0.56, 0.60)},
	"teppich_kinder": {"tex": "wool_boucle", "tile": 0.5, "tint": Color(0.25, 0.60, 0.62)},
	"deck_gruen": {"aussen": "concrete_floor_worn_001", "tint": Color(0.55, 1.25, 0.85), "tile": 3.0},
	"farbe_blau": {"aussen": "asphalt_02", "tint": Color(0.10, 0.55, 1.90), "tile": 3.0},
	"gruendach": {"aussen": "withered_grass", "tint": Color(0.70, 0.85, 0.50), "tile": 2.4},
	"weg_kies": {"aussen": "gravel_floor_02", "tint": Color(1.05, 1.0, 0.90), "tile": 2.2},
	"wasser_brunnen": {"scheibe": Color(0.10, 0.26, 0.28, 0.62)},
	"sonne_gelb": {"color": Color(0.82, 0.5, 0.04), "rough": 0.5},
	"wiese_hell": {"color": Color(0.34, 0.52, 0.14), "rough": 0.6},
	"wiese_mittel": {"color": Color(0.19, 0.4, 0.12), "rough": 0.6},
	"wiese_dunkel": {"color": Color(0.09, 0.27, 0.13), "rough": 0.6},
	# Feuerwache
	"klinker_wache": {"wand": Color(0.27, 0.098, 0.066), "foto": "scan_ziegel_rot", "bump": "scan_ziegel_rot", "tile": 2.0, "tiefe": 1.0, "rau": 0.78, "schmutz": 0.6, "wetter": 0.45},
	"tor_rot": {"color": Color(0.42, 0.012, 0.010), "rough": 0.34, "coat": 0.4},
	"wand_halle": {"wand": Color(0.66, 0.655, 0.63), "foto": "scan_beton", "bump": "scan_beton", "platte": Vector2(1.2, 0.6), "tile": 2.4, "tiefe": 0.6, "rau": 0.6, "schmutz": 1.0, "fuge": 0.004, "streuung": 0.06, "lambris": Color(0.30, 0.045, 0.035), "lambris_hoehe": 1.2},
	"wand_rot": {"wand": Color(0.34, 0.03, 0.024), "foto": "scan_putz", "bump": "painted_plaster_wall", "schmutz": 0.6, "tile": 2.2, "tiefe": 0.55, "rau": 0.58},
	"wand_warm": {"wand": Color(0.80, 0.765, 0.69), "foto": "scan_putz", "bump": "painted_plaster_wall", "schmutz": 0.8, "tile": 2.2, "tiefe": 0.55, "rau": 0.7, "lambris": Color(0.36, 0.085, 0.060)},
	"hallenboden": {"tex": "concrete_floor_worn_001", "tile": 4.0, "tint": Color(0.60, 0.62, 0.64), "rough_mul": 0.75, "coat": 0.2},
	"sitz_rot": {"color": Color(0.36, 0.020, 0.016), "rough": 0.45, "bump": "fabric_leather_01", "tile": 0.18, "bumpy": 0.15},
	"jacke_sand": {"tex": "rough_linen", "tile": 0.16, "tint": Color(0.58, 0.44, 0.24)},
	"reflex_silber": {"color": Color(0.70, 0.71, 0.72), "metal": 0.4, "rough": 0.35},
	"blaulicht_glas": {"glas": Color(0.006, 0.035, 0.42, 0.90)},
	"blitz_blau": {"glow": Color(0.05, 0.20, 1.0), "energy": 14.0},
}

## Bildtafeln: Name -> Leuchtkraft (0 = Papier)
const BILDER := {"karte_stadt": 0.0, "urkunde": 0.0}

static var _cache := {}
static var extra: Dictionary = _fremde() ## Materialien anderer Bauten (Name -> Eintrag wie in T), aus prototypes/stadt-gewerbe


static func _fremde() -> Dictionary:
	var pfad := "res://src/gewerbe_material.gd"
	return (load(pfad) as GDScript).get_script_constant_map()["T"] if ResourceLoader.exists(pfad) else {}


## Bildtafel mit vielen Ausschnitten (assets/bilder/gewerbe); `licht` > 0 leuchtet als Bildschirm oder Leuchtkasten.
static func _atlas(n: String, c: Dictionary) -> Material:
	var b := StandardMaterial3D.new()
	b.resource_name = n
	var t := load("res://assets/bilder/gewerbe/%s.jpg" % c.atlas) as Texture2D
	b.albedo_texture = t
	b.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	b.roughness = c.get("rough", 0.5)
	b.metallic_specular = c.get("glanz", 0.5)
	if c.get("licht", 0.0) > 0.0:
		b.albedo_color = Color(0.06, 0.06, 0.06)
		b.emission_enabled = true
		b.emission_texture = t
		b.emission_energy_multiplier = c.licht
	return b


static func has(n: String) -> bool:
	return extra.has(n) or T.has(n) or _bild(n) or BahnMaterial.has(n)


static func _bild(n: String) -> bool:
	return BILDER.has(n) or n.begins_with("mon_") or n.begins_with("tafel_") or n.begins_with("plakat_") or n.begins_with("foto_wache")


static func get_mat(n: String) -> Material:
	if not _cache.has(n):
		if extra.has(n):
			_cache[n] = _make(n, extra[n])
		elif _bild(n) and n != "tafel_schwarz":
			_cache[n] = _tafel(n)
		elif T.has(n):
			_cache[n] = _make(n, T[n])
		else:
			_cache[n] = BahnMaterial.get_mat(n)
	return _cache[n]


static func _tafel(n: String) -> Material:
	var b := StandardMaterial3D.new()
	b.resource_name = n
	var t := load("res://assets/bilder/wache/%s.jpg" % n) as Texture2D
	b.albedo_texture = t
	b.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	b.roughness = 0.55
	if n.begins_with("mon_"):
		b.albedo_color = Color(0.05, 0.05, 0.05)
		b.roughness = 0.18
		b.emission_enabled = true
		b.emission_texture = t
		b.emission_energy_multiplier = 0.85
	return b


static func _make(n: String, c: Dictionary) -> Material:
	if c.has("atlas"):
		return _atlas(n, c)
	if c.has("scan"):
		return _scan(n, c.scan)
	if c.has("shader"):
		var z := ShaderMaterial.new()
		z.resource_name = n
		z.shader = load("res://src/shaders/%s.gdshader" % c.shader)
		return z
	if c.has("wand"):
		var g := ShaderMaterial.new()
		g.resource_name = n
		g.shader = load("res://src/shaders/wachwand.gdshader")
		g.set_shader_parameter("t_diff", StadtMaterials.tex(c.foto, "diff"))
		g.set_shader_parameter("t_nor", StadtMaterials.tex(c.bump, "nor"))
		g.set_shader_parameter("t_arm", StadtMaterials.tex(c.bump, "arm"))
		g.set_shader_parameter("farbe", c.wand)
		for k: String in ["platte", "tile", "tiefe", "rau", "metall", "schmutz", "fuge", "fugenton", "fase", "zeichnung", "versatz", "wetter", "streuung", "nieten", "lambris", "lambris_hoehe", "licht", "muster", "farbe2", "farbe3"]:
			if c.has(k):
				g.set_shader_parameter(k, c[k])
		return g
	if c.has("streifen"):
		return _streifen(n, c.streifen)
	var m := BahnMaterial._make(n, c)
	m.resource_name = n
	return m


## Material eines Poly-Haven-Modells aus assets/models/<modell>/textures, für vereinfachte Netze.
static func _scan(n: String, modell: String) -> Material:
	var m := StandardMaterial3D.new()
	m.resource_name = n
	var bild := func(art: String) -> Texture2D:
		var pfad := "res://assets/models/%s/textures/%s_%s_2k.jpg" % [modell, modell, art]
		return load(pfad) if ResourceLoader.exists(pfad) else null
	m.albedo_texture = bild.call("diff")
	m.normal_enabled = true
	m.normal_texture = bild.call("nor_gl")
	var rau: Texture2D = bild.call("rough")
	m.roughness_texture = rau if rau else bild.call("arm")
	m.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
	return m


## Warnschraffur aus zwei Farben, Kachelgröße in Metern.
static func _streifen(n: String, c: Array) -> Material:
	var bild := Image.create(128, 128, false, Image.FORMAT_RGB8)
	for y in 128:
		for x in 128:
			var k := fposmod((x + y) / 128.0, 1.0)
			bild.set_pixel(x, y, ((c[0] if k < 0.5 else c[1]) as Color).linear_to_srgb())
	bild.generate_mipmaps()
	var m := StandardMaterial3D.new()
	m.resource_name = n
	m.albedo_texture = ImageTexture.create_from_image(bild)
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	m.uv1_scale = Vector3.ONE / float(c[2])
	m.uv1_triplanar = true # am Fahrzeug ausgerichtet, sonst folgen die Streifen den Rundungen des Hecks
	m.uv1_triplanar_sharpness = 8.0
	m.roughness = 0.35
	return m


## Setzt alle Materialien eines geladenen Modells nach ihren Namen.
static func dress(root: Node) -> void:
	for m: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		if m.mesh == null:
			continue
		for i in m.mesh.get_surface_count():
			var mat := m.mesh.surface_get_material(i)
			if mat and not has(mat.resource_name):
				push_warning("Material fehlt: " + mat.resource_name)
			elif mat and mat != _cache.get(mat.resource_name):
				m.mesh.surface_set_material(i, get_mat(mat.resource_name))


## Dämmerung der Fenster wie StadtMaterials.daemmerung (src/tageszeit.gd ruft beide auf).
static func daemmerung(wert: float, ton: Color) -> void:
	for n: String in ["raum_wache", "raum_klinik"]:
		var m := get_mat(n) as ShaderMaterial
		m.set_shader_parameter("abend", wert)
		m.set_shader_parameter("himmel_ton", Vector3(ton.r, ton.g, ton.b))
