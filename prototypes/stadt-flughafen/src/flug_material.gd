class_name FlugMaterial
extends RefCounted
## Materialien für Flughafen und Flugzeuge. Gleiche Schreibweise wie StadtMaterials.T; die Tabelle dort bleibt unberührt.
## `coat` = Klarlack.

const T := {
	# Lack und Metall
	"flug_weiss": {"skin": Color(0.78, 0.785, 0.79)},
	"flug_creme": {"skin": Color(0.86, 0.81, 0.70)},
	"flug_grau": {"skin": Color(0.47, 0.49, 0.51)},
	"flug_navy": {"skin": Color(0.012, 0.030, 0.095)},
	"flug_gold": {"skin": Color(0.72, 0.45, 0.13), "metal": 0.55},
	"flug_koralle": {"skin": Color(0.78, 0.115, 0.065)},
	"flug_sand": {"skin": Color(0.85, 0.50, 0.24)},
	"flug_gruen": {"skin": Color(0.012, 0.155, 0.115)},
	"flug_limette": {"skin": Color(0.42, 0.60, 0.10)},
	"flug_wein": {"skin": Color(0.20, 0.014, 0.030)},
	"flug_fluegel": {"skin": Color(0.50, 0.52, 0.54), "rough_mul": 0.46},
	"flug_metall": {"tex": "flug_haut", "tile": 4.0, "tint": Color(0.74, 0.75, 0.76), "metal": 1.0, "rough_mul": 0.36},
	"flug_chrom": {"color": Color(0.80, 0.81, 0.82), "metal": 1.0, "rough": 0.13},
	"flug_rahmen": {"color": Color(0.55, 0.56, 0.57), "metal": 0.8, "rough": 0.35},
	"flug_spalt": {"color": Color(0.035, 0.036, 0.038), "rough": 0.7},
	"flug_schacht": {"color": Color(0.30, 0.33, 0.30), "rough": 0.65},
	"flug_dunkel": {"color": Color(0.016, 0.017, 0.020), "rough": 0.30, "coat": 0.5},
	"flug_akustik": {"color": Color(0.20, 0.21, 0.22), "metal": 0.4, "rough": 0.6, "bump": "rubber_tiles", "tile": 0.25, "bumpy": 0.3},
	"flug_heiss": {"color": Color(0.27, 0.23, 0.20), "metal": 1.0, "rough": 0.42},
	"schaufel": {"color": Color(0.25, 0.26, 0.28), "metal": 0.95, "rough": 0.30},
	"fahrwerk": {"color": Color(0.70, 0.71, 0.71), "rough": 0.42, "bump": "painted_plaster_wall", "tile": 0.6, "bumpy": 0.2},
	"hydraulik": {"color": Color(0.86, 0.86, 0.87), "metal": 1.0, "rough": 0.11},
	"schlauch": {"color": Color(0.05, 0.05, 0.055), "rough": 0.6},
	"felge": {"color": Color(0.60, 0.61, 0.62), "metal": 0.7, "rough": 0.38},
	"reifen": {"color": Color(0.022, 0.022, 0.023), "rough": 0.88, "bump": "concrete_wall_008", "tile": 0.5, "bumpy": 0.35},
	"glas_kabine": {"glas": Color(0.05, 0.065, 0.075, 0.50)},
	"glas_cockpit": {"glas": Color(0.03, 0.045, 0.05, 0.42)},
	"licht_rot": {"glow": Color(1.0, 0.05, 0.03), "energy": 3.0},
	"licht_gruen": {"glow": Color(0.05, 1.0, 0.25), "energy": 3.0},
	"licht_weiss": {"glow": Color(1.0, 0.98, 0.92), "energy": 3.0},
	"lampe_klar": {"color": Color(0.92, 0.94, 0.95), "metal": 0.6, "rough": 0.06},
	# Kabine
	"kabine_wand": {"color": Color(0.80, 0.79, 0.765), "rough": 0.50, "bump": "fabric_leather_01", "tile": 0.35, "bumpy": 0.12},
	"kabine_decke": {"color": Color(0.88, 0.88, 0.87), "rough": 0.6},
	"kabine_blende": {"color": Color(0.70, 0.70, 0.69), "rough": 0.55},
	"kabine_boden": {"tex": "poly_wool_herringbone", "tile": 0.5, "tint": Color(0.20, 0.24, 0.34)},
	"kabine_gang": {"tex": "poly_wool_herringbone", "tile": 0.5, "tint": Color(0.30, 0.36, 0.48)},
	"kabine_vinyl": {"tex": "granite_tile", "tile": 0.9, "tint": Color(0.62, 0.62, 0.66), "rough_mul": 0.8},
	"kabine_wc": {"color": Color(0.84, 0.85, 0.85), "rough": 0.28},
	"kabine_licht": {"glow": Color(1.0, 0.93, 0.83), "energy": 2.2},
	"kabine_rot": {"color": Color(0.58, 0.03, 0.02), "rough": 0.4},
	"sitz_blau": {"tex": "poly_wool_herringbone", "tile": 0.28, "tint": Color(0.22, 0.36, 0.72)},
	"sitz_grau": {"tex": "poly_wool_herringbone", "tile": 0.28, "tint": Color(1.1, 1.13, 1.2)},
	"sitz_gruen": {"tex": "poly_wool_herringbone", "tile": 0.28, "tint": Color(0.20, 0.72, 0.55)},
	"sitz_koralle": {"color": Color(0.56, 0.115, 0.07), "rough": 0.50, "bump": "fabric_leather_01", "tile": 0.45, "bumpy": 0.8},
	"sitz_leder": {"color": Color(0.055, 0.075, 0.125), "rough": 0.50, "bump": "fabric_leather_01", "tile": 0.45, "bumpy": 0.8},
	"sitz_creme": {"color": Color(0.66, 0.57, 0.45), "rough": 0.48, "bump": "fabric_leather_01", "tile": 0.45, "bumpy": 0.8},
	"sitz_navy": {"color": Color(0.040, 0.075, 0.18), "rough": 0.45, "bump": "fabric_leather_01", "tile": 0.45, "bumpy": 0.8},
	"sitz_pilot": {"color": Color(0.085, 0.095, 0.115), "rough": 0.62, "bump": "poly_wool_herringbone", "tile": 0.25, "bumpy": 1.0},
	"sitz_filz": {"tex": "poly_wool_herringbone", "tile": 0.4, "tint": Color(0.42, 0.44, 0.48)},
	"sitz_schale": {"color": Color(0.42, 0.43, 0.45), "rough": 0.42, "bump": "fabric_leather_01", "tile": 0.25, "bumpy": 0.15},
	"sitz_tisch": {"color": Color(0.60, 0.605, 0.61), "rough": 0.40},
	"sitz_netz": {"tex": "rough_linen", "tile": 0.12, "tint": Color(0.10, 0.10, 0.12)},
	"stoff_kissen": {"tex": "rough_linen", "tile": 0.3, "tint": Color(1.1, 1.1, 1.15)},
	"gurt": {"tex": "rough_linen", "tile": 0.08, "tint": Color(0.13, 0.14, 0.16)},
	"papier_bunt": {"color": Color(0.75, 0.42, 0.22), "rough": 0.4},
	"schirm_sitz": {"glow": Color(0.10, 0.24, 0.42), "energy": 0.9},
	"schirm": {"color": Color(0.008, 0.010, 0.013), "rough": 0.12},
	"tafel_blau": {"color": Color(0.02, 0.12, 0.36), "rough": 0.4},
	# Cockpit
	"cockpit_grau": {"color": Color(0.235, 0.255, 0.275), "rough": 0.62, "bump": "fabric_leather_01", "tile": 0.22, "bumpy": 0.22},
	"cockpit_schwarz": {"color": Color(0.022, 0.023, 0.025), "rough": 0.72, "bump": "fabric_leather_01", "tile": 0.2, "bumpy": 0.3},
	"cockpit_taste": {"color": Color(0.075, 0.08, 0.085), "rough": 0.5},
	"cockpit_boden": {"tex": "poly_wool_herringbone", "tile": 0.4, "tint": Color(0.16, 0.17, 0.20)},
	"schalter_weiss": {"color": Color(0.80, 0.80, 0.77), "rough": 0.5},
	"schalter_rot": {"color": Color(0.66, 0.03, 0.02), "rough": 0.4},
	"leucht_gruen_klein": {"glow": Color(0.12, 0.95, 0.35), "energy": 1.3},
	"leucht_weiss_klein": {"glow": Color(0.95, 0.95, 0.9), "energy": 1.1},
	"leucht_amber_klein": {"glow": Color(1.0, 0.55, 0.08), "energy": 1.4},
	# Flughafen: Gebäude
	"boden_terrazzo": {"stein": Color(0.80, 0.785, 0.75)},
	"holz_boden": {"tex": "laminate_floor_03", "tile": 2.4, "tint": Color(0.92, 0.80, 0.66), "rough_mul": 0.55, "coat": 0.2},
	"holz_wand": {"tex": "oak_veneer_01", "tile": 2.2, "tint": Color(0.80, 0.66, 0.50), "rough_mul": 0.8, "coat": 0.25},
	"karton_braun": {"tex": "rough_linen", "tile": 1.4, "tint": Color(0.62, 0.44, 0.27)},
	"kiste": {"tex": "wood_planks_grey", "tile": 1.1, "tint": Color(1.25, 1.02, 0.74)},
	"messing_matt": {"color": Color(0.72, 0.53, 0.27), "metal": 1.0, "rough": 0.32},
	"stahl_gebuerstet": {"color": Color(0.58, 0.585, 0.59), "metal": 1.0, "rough": 0.30, "bump": "fine_grained_wood", "tile": 0.5, "bumpy": 0.10},
	"rillen": {"color": Color(0.80, 0.76, 0.66), "rough": 0.55},
	"warngelb": {"skin": Color(0.86, 0.52, 0.03)},
	"kegel": {"color": Color(0.80, 0.13, 0.02), "rough": 0.55, "bump": "fabric_leather_01", "tile": 0.3, "bumpy": 0.3},
	"container_alu": {"tex": "flug_haut", "tile": 2.0, "tint": Color(0.70, 0.71, 0.72), "metal": 0.9, "rough_mul": 0.75, "normal": 0.6},
	"plane_blau": {"tex": "rough_linen", "tile": 0.5, "tint": Color(0.10, 0.20, 0.42)},
	"schild_weiss_matt": {"color": Color(0.80, 0.80, 0.78), "rough": 0.5},
	"schild_gelb_matt": {"tex": "rough_linen", "tile": 0.4, "tint": Color(1.0, 0.62, 0.10)},
	"papierflieger": {"color": Color(0.86, 0.84, 0.80), "metal": 0.15, "rough": 0.35},
	"granit_dunkel": {"tex": "granite_tile", "tile": 1.8, "tint": Color(0.33, 0.33, 0.36), "rough_mul": 0.4},
	"decke_metall": {"wand": Color(0.70, 0.70, 0.69), "platte": Vector2(1.2, 1.2), "bump": "painted_plaster_wall", "tile": 1.4, "tiefe": 0.03, "rau": 0.75},
	"zink_dach": {"color": Color(0.60, 0.63, 0.65), "metal": 0.75, "rough": 0.42, "bump": "concrete_wall_008", "tile": 2.4, "bumpy": 0.25},
	"lamelle": {"tex": "fine_grained_wood", "tile": 1.6, "tint": Color(1.75, 1.52, 1.22), "rot": true},
	"paneel": {"wand": Color(0.56, 0.575, 0.585), "bump": "painted_plaster_wall", "tile": 2.0, "tiefe": 0.06, "rau": 0.40, "metall": 0.5},
	"wand_airport": {"wand": Color(0.72, 0.705, 0.675), "platte": Vector2(1.5, 1.533), "bump": "white_stucco", "tile": 1.6, "tiefe": 0.10, "rau": 0.55},
	"glas_halle": {"scheibe": Color(0.60, 0.70, 0.70, 0.10)},
	"sichtbeton": {"tex": "concrete_wall_008", "tile": 3.2, "tint": Color(1.05, 1.05, 1.03)},
	"klinker_rot": {"tex": "red_brick_03", "tile": 1.8},
	"trapezblech": {"color": Color(0.64, 0.66, 0.68), "metal": 0.35, "rough": 0.5, "bump": "painted_plaster_wall", "tile": 1.6, "bumpy": 0.2},
	"trapezblech_blau": {"color": Color(0.055, 0.12, 0.24), "metal": 0.25, "rough": 0.45, "bump": "painted_plaster_wall", "tile": 1.6, "bumpy": 0.2},
	"epoxid": {"tex": "concrete_floor_worn_001", "tile": 4.0, "tint": Color(0.70, 0.73, 0.76), "rough_mul": 0.85},
	"trennwand": {"color": Color(0.16, 0.22, 0.27), "rough": 0.45},
	"schild_dunkel": {"color": Color(0.028, 0.030, 0.034), "rough": 0.45},
	"schild_gelb": {"glow": Color(1.0, 0.62, 0.03), "energy": 0.45},
	"schild_weiss": {"glow": Color(0.95, 0.95, 0.93), "energy": 0.35},
	"schild_blau": {"color": Color(0.02, 0.11, 0.38), "rough": 0.4},
	"schild_rot": {"color": Color(0.60, 0.03, 0.02), "rough": 0.45},
	"schriftgold": {"color": Color(0.83, 0.62, 0.30), "metal": 0.9, "rough": 0.28},
	"leuchtweiss": {"glow": Color(1.0, 0.95, 0.86), "energy": 0.55},
	"leucht_linie": {"glow": Color(1.0, 0.90, 0.74), "energy": 1.7},
	"leucht_blau": {"glow": Color(0.12, 0.42, 1.0), "energy": 1.6},
	"fussmatte": {"tex": "rubber_tiles", "tile": 0.6, "tint": Color(0.30, 0.30, 0.31)},
	"gummi_band": {"color": Color(0.030, 0.031, 0.033), "rough": 0.72, "bump": "rubber_tiles", "tile": 0.3, "bumpy": 0.25},
	"stufe": {"color": Color(0.36, 0.37, 0.38), "metal": 0.85, "rough": 0.42},
	"teppich_blau": {"teppich": Color(0.10, 0.17, 0.30), "akzent": Color(0.36, 0.50, 0.68)},
	"teppich_koralle": {"teppich": Color(0.36, 0.13, 0.10), "akzent": Color(0.68, 0.40, 0.30)},
	"gurt_blau": {"tex": "rough_linen", "tile": 0.08, "tint": Color(0.03, 0.12, 0.42)},
	"sitz_koralle_leder": {"color": Color(0.50, 0.085, 0.05), "rough": 0.45, "bump": "fabric_leather_01", "tile": 0.45, "bumpy": 0.8},
	"wanne": {"color": Color(0.22, 0.24, 0.27), "rough": 0.55, "bump": "fabric_leather_01", "tile": 0.2, "bumpy": 0.3},
	"papier": {"color": Color(0.90, 0.89, 0.86), "rough": 0.7},
	"erde": {"tex": "farm_soil", "tile": 0.8, "tint": Color(0.55, 0.45, 0.38)},
	"tonne_gruen": {"color": Color(0.05, 0.28, 0.08), "rough": 0.45},
	# Waren und Gepäck
	"karton_rot": {"color": Color(0.46, 0.025, 0.03), "rough": 0.38},
	"karton_schwarz": {"color": Color(0.020, 0.019, 0.022), "rough": 0.30},
	"karton_lila": {"color": Color(0.17, 0.04, 0.24), "rough": 0.38},
	"karton_rosa": {"color": Color(0.76, 0.36, 0.42), "rough": 0.42},
	"duft_rosa": {"scheibe": Color(0.95, 0.45, 0.52, 0.72)},
	"duft_gold": {"scheibe": Color(0.90, 0.58, 0.16, 0.75)},
	"duft_blau": {"scheibe": Color(0.10, 0.28, 0.70, 0.75)},
	"duft_gruen": {"scheibe": Color(0.16, 0.55, 0.33, 0.72)},
	"duft_klar": {"scheibe": Color(0.85, 0.89, 0.90, 0.55)},
	"dose_rot": {"color": Color(0.62, 0.015, 0.02), "metal": 0.6, "rough": 0.28},
	"dose_blau": {"color": Color(0.02, 0.12, 0.50), "metal": 0.6, "rough": 0.28},
	"dose_gelb": {"color": Color(0.85, 0.50, 0.03), "metal": 0.5, "rough": 0.28},
	"dose_gruen": {"color": Color(0.04, 0.36, 0.10), "metal": 0.6, "rough": 0.28},
	"koffer_blau": {"color": Color(0.03, 0.10, 0.24), "rough": 0.34, "bump": "fabric_leather_01", "tile": 0.15, "bumpy": 0.25, "coat": 0.3},
	"koffer_rot": {"color": Color(0.42, 0.03, 0.04), "rough": 0.34, "bump": "fabric_leather_01", "tile": 0.15, "bumpy": 0.25, "coat": 0.3},
	"koffer_gelb": {"color": Color(0.74, 0.42, 0.05), "rough": 0.34, "bump": "fabric_leather_01", "tile": 0.15, "bumpy": 0.25, "coat": 0.3},
	# Vorfeld
	"schlepper_gelb": {"skin": Color(0.88, 0.55, 0.03)},
	"feuerrot": {"skin": Color(0.62, 0.020, 0.015)},
	"licht_rot_matt": {"color": Color(0.50, 0.02, 0.015), "rough": 0.3, "coat": 0.6},
	"balg": {"color": Color(0.085, 0.088, 0.095), "rough": 0.75, "bump": "rough_linen", "tile": 0.4, "bumpy": 0.5},
	"windsack_rot": {"color": Color(0.85, 0.16, 0.03), "rough": 0.85},
	"windsack_weiss": {"color": Color(0.88, 0.88, 0.86), "rough": 0.85},
	"mastlicht": {"color": Color(0.85, 0.87, 0.88), "rough": 0.1},
	"papi": {"glow": Color(1, 1, 1), "energy": 6.0},
	"bahnlicht_weiss": {"glow": Color(1.0, 0.93, 0.78), "energy": 5.0},
	"bahnlicht_gruen": {"glow": Color(0.05, 1.0, 0.35), "energy": 5.0},
	"bahnlicht_rot": {"glow": Color(1.0, 0.04, 0.02), "energy": 5.0},
	"bahnlicht_blau": {"glow": Color(0.05, 0.18, 1.0), "energy": 5.0},
	"markierung": {"aussen": "asphalt_02", "tint": Color(2.1, 2.1, 2.05), "tile": 3.0, "lage": 2.0, "abrieb": 0.55},
	"markierung_gelb": {"aussen": "asphalt_02", "tint": Color(2.9, 1.75, 0.22), "tile": 3.0, "lage": 2.0, "abrieb": 0.45},
	"markierung_rot": {"aussen": "asphalt_02", "tint": Color(1.9, 0.22, 0.14), "tile": 3.0, "lage": 2.0, "abrieb": 0.45},
	"bahn_asphalt": {"aussen": "asphalt_02", "tint": Color(0.60, 0.60, 0.62), "tile": 4.0, "lage": 1.0, "gummi": 1.0, "rand_schmutz": 0.8},
	"weg_asphalt": {"aussen": "asphalt_02", "tint": Color(0.80, 0.80, 0.81), "tile": 4.0, "lage": 1.0, "rand_schmutz": 0.8},
	"vorfeld_beton": {"aussen": "concrete_floor_worn_001", "tint": Color(1.02, 1.03, 1.03), "tile": 5.0, "lage": 1.5, "fugen": 6.0},
	"gehweg_beton": {"aussen": "concrete_floor_worn_001", "tint": Color(1.18, 1.16, 1.12), "tile": 2.6, "lage": 1.0, "fugen": 0.75},
	"feld": {"aussen": "leafy_grass", "tint": Color(0.36, 0.47, 0.29), "tile": 3.0, "lage": 0.0, "feld": 1.0},
	# Flughafen am Strand
	"strand_dach": {"wand": Color(0.80, 0.785, 0.74), "platte": Vector2(0.0, 0.0), "bump": "white_stucco", "tile": 2.2, "tiefe": 0.10, "rau": 0.62},
	"strand_weiss": {"wand": Color(0.80, 0.775, 0.725), "bump": "white_stucco", "tile": 1.5, "tiefe": 0.22, "rau": 0.62},
	"strand_weiss_glanz": {"color": Color(0.84, 0.82, 0.78), "rough": 0.16, "coat": 0.5},
	"strand_wand": {"wand": Color(0.80, 0.765, 0.70), "bump": "white_stucco", "tile": 1.3, "tiefe": 0.45, "rau": 0.70},
	"strand_beton": {"wand": Color(0.82, 0.79, 0.73), "bump": "concrete_wall_008", "tile": 1.4, "tiefe": 0.35, "rau": 0.75},
	"strand_latte": {"tex": "fine_grained_wood", "tile": 1.5, "tint": Color(2.45, 2.08, 1.55), "rot": true},
	"holz_leim": {"tex": "oak_veneer_01", "tile": 1.6, "tint": Color(1.05, 0.80, 0.54), "rough_mul": 0.75, "coat": 0.25},
	"strand_sand": {"tex": "coast_sand_01", "tile": 1.2, "tint": Color(1.05, 0.98, 0.86)},
	"strand_fliesen": {"tex": "long_white_tiles", "tile": 0.9, "tint": Color(0.16, 0.62, 0.60), "rough_mul": 0.5, "coat": 0.4},
	"strand_solar": {"color": Color(0.010, 0.022, 0.055), "metal": 0.35, "rough": 0.14, "bump": "interior_tiles", "tile": 0.5, "bumpy": 0.15, "coat": 0.8},
	"strand_deck": {"tex": "brown_planks_03", "tile": 1.8, "tint": Color(1.30, 1.10, 0.90), "rough_mul": 0.9},
	"strand_rattan": {"tex": "rough_linen", "tile": 0.10, "tint": Color(0.80, 0.54, 0.29), "rough_mul": 0.8},
	"strand_stroh": {"tex": "rough_linen", "tile": 0.35, "tint": Color(0.92, 0.70, 0.40)},
	"strand_mosaik": {"mosaik": 0, "farben": [Color(0.02, 0.22, 0.28), Color(0.04, 0.42, 0.44), Color(0.36, 0.66, 0.62), Color(0.80, 0.78, 0.66)]},
	"strand_schach": {"mosaik": 1, "farben": [Color(0.78, 0.74, 0.66), Color(0.04, 0.36, 0.38), Color(0.78, 0.30, 0.17), Color(0.88, 0.60, 0.16)]},
	"strand_wasser": {"wasser": true},
	"strand_terrazzo_tisch": {"terrazzo_tisch": true, "tex": "flug_terrazzo", "tile": 0.55, "tint": Color(1.05, 1.02, 0.97), "rough_mul": 0.35, "coat": 0.4},
	"strand_sonne": {"glow": Color(1.0, 0.46, 0.10), "energy": 1.35},
	"strand_tief": {"color": Color(0.012, 0.115, 0.165), "rough": 0.40, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.25},
	"strand_tuerkis": {"color": Color(0.030, 0.39, 0.40), "rough": 0.38, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.25},
	"strand_creme": {"color": Color(0.84, 0.74, 0.56), "rough": 0.45, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.25},
	"strand_gelb": {"color": Color(0.88, 0.54, 0.09), "rough": 0.38, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.25},
	"strand_orange": {"color": Color(0.84, 0.29, 0.05), "rough": 0.38, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.25},
	"strand_koralle": {"color": Color(0.78, 0.155, 0.095), "rough": 0.38, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.25},
	"strand_wein": {"color": Color(0.33, 0.035, 0.10), "rough": 0.40, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.25},
	"strand_tuerkis_brett": {"color": Color(0.035, 0.40, 0.41), "rough": 0.5, "bump": "wood_planks_grey", "tile": 1.3, "bumpy": 1.1, "coat": 0.15},
	"strand_creme_brett": {"color": Color(0.82, 0.73, 0.57), "rough": 0.5, "bump": "wood_planks_grey", "tile": 1.3, "bumpy": 1.1, "coat": 0.15},
	"strand_koralle_brett": {"color": Color(0.76, 0.17, 0.105), "rough": 0.5, "bump": "wood_planks_grey", "tile": 1.3, "bumpy": 1.1, "coat": 0.15},
	"strand_gelb_brett": {"color": Color(0.88, 0.55, 0.11), "rough": 0.5, "bump": "wood_planks_grey", "tile": 1.3, "bumpy": 1.1, "coat": 0.15},
	"strand_stoff_koralle": {"tex": "rough_linen", "tile": 0.35, "tint": Color(0.92, 0.27, 0.17)},
	"strand_stoff_tuerkis": {"tex": "rough_linen", "tile": 0.35, "tint": Color(0.07, 0.52, 0.52)},
	"strand_stoff_weiss": {"tex": "rough_linen", "tile": 0.35, "tint": Color(1.10, 1.05, 0.96)},
	"strand_stoff_gelb": {"tex": "rough_linen", "tile": 0.35, "tint": Color(1.05, 0.66, 0.14)},
	"strand_stoff_blau": {"tex": "rough_linen", "tile": 0.35, "tint": Color(0.06, 0.22, 0.42)},
	"strand_sitz_tuerkis": {"color": Color(0.025, 0.30, 0.31), "rough": 0.44, "bump": "fabric_leather_01", "tile": 0.45, "bumpy": 0.8},
	"strand_sitz_koralle": {"color": Color(0.66, 0.15, 0.09), "rough": 0.44, "bump": "fabric_leather_01", "tile": 0.45, "bumpy": 0.8},
	"teppich_strand": {"mosaik": 2, "farben": [Color(0.015, 0.14, 0.18), Color(0.03, 0.33, 0.34), Color(0.74, 0.62, 0.42), Color(0.80, 0.27, 0.13)]},
	"teppich_strand2": {"mosaik": 2, "farben": [Color(0.60, 0.16, 0.10), Color(0.82, 0.40, 0.14), Color(0.86, 0.72, 0.48), Color(0.03, 0.30, 0.32)]},
	"tz_creme": {"stein": Color(0.90, 0.85, 0.745), "splitt": 1.0, "faecher": 1.0},
	"tz_tief": {"stein": Color(0.030, 0.185, 0.235), "splitt": 1.0},
	"tz_tuerkis": {"stein": Color(0.10, 0.50, 0.485), "splitt": 1.0},
	"tz_koralle": {"stein": Color(0.86, 0.29, 0.19), "splitt": 1.0},
	"tz_gelb": {"stein": Color(0.98, 0.68, 0.23), "splitt": 1.0},
	"tz_orange": {"stein": Color(0.95, 0.42, 0.13), "splitt": 1.0},
	"tz_aussen": {"stein": Color(0.84, 0.78, 0.67), "splitt": 1.0, "matt": 0.45, "faecher": 1.0},
	"markierung_tuerkis": {"aussen": "asphalt_02", "tint": Color(0.16, 1.55, 1.50), "tile": 3.0, "lage": 2.0, "abrieb": 0.40},
	"promenade": {"mosaik": 3, "farben": [Color(0.74, 0.70, 0.62), Color(0.30, 0.31, 0.32), Color(0.62, 0.36, 0.25), Color(0.10, 0.36, 0.38)]},
	"maschendraht": {"draht": true},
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


## Glatter Lack für Gebäude und Möbel: gleiche Farbe, aber ohne Nieten und Blechstöße.
static func get_bau(n: String) -> Material:
	var c: Dictionary = T.get(n, {})
	if not c.has("skin"):
		return get_mat(n)
	var key := n + "~bau"
	if not _cache.has(key):
		var m := StadtMaterials._make(n, {"color": c.skin, "metal": c.get("metal", 0.0), "rough": 0.38, "bump": "painted_plaster_wall", "tile": 0.9, "bumpy": 0.10}) as StandardMaterial3D
		m.resource_name = n
		_cache[key] = m
	return _cache[key]


static func _make(n: String, c: Dictionary) -> Material:
	var d := c.duplicate()
	if c.has("teppich"):
		var g := ShaderMaterial.new()
		g.resource_name = n
		g.shader = load("res://src/shaders/flugteppich.gdshader")
		g.set_shader_parameter("t_diff", StadtMaterials.tex("poly_wool_herringbone", "diff"))
		g.set_shader_parameter("t_nor", StadtMaterials.tex("poly_wool_herringbone", "nor"))
		g.set_shader_parameter("farbe", c.teppich)
		g.set_shader_parameter("akzent", c.akzent)
		return g
	if c.has("skin"):
		var g := ShaderMaterial.new()
		g.resource_name = n
		g.shader = load("res://src/shaders/flughaut.gdshader")
		for q: Array in [["t_diff", "diff"], ["t_nor", "nor"], ["t_arm", "arm"]]:
			g.set_shader_parameter(q[0], StadtMaterials.tex("flug_haut", q[1]))
		g.set_shader_parameter("lack", c.skin)
		g.set_shader_parameter("metall", c.get("metal", 0.0))
		g.set_shader_parameter("rau", c.get("rough_mul", 0.40))
		return g
	if c.has("glas"):
		var g := StandardMaterial3D.new()
		g.resource_name = n
		g.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		g.albedo_color = c.glas
		g.roughness = 0.06
		g.metallic_specular = 0.8
		g.cull_mode = BaseMaterial3D.CULL_DISABLED
		return g
	if c.has("scheibe"):
		var g := StandardMaterial3D.new()
		g.resource_name = n
		g.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		g.albedo_color = c.scheibe
		g.roughness = 0.04
		g.metallic_specular = 0.6
		g.cull_mode = BaseMaterial3D.CULL_DISABLED
		return g
	if c.has("aussen"):
		var g := ShaderMaterial.new()
		g.resource_name = n
		g.shader = load("res://src/shaders/vorfeld.gdshader")
		g.set_shader_parameter("t_diff", StadtMaterials.tex(c.aussen, "diff"))
		g.set_shader_parameter("t_nor", StadtMaterials.tex(c.aussen, "nor"))
		g.set_shader_parameter("t_arm", StadtMaterials.tex(c.aussen, "arm"))
		for k: String in ["tint", "tile", "lage", "abrieb", "gummi", "fugen", "feld", "rand_schmutz"]:
			if c.has(k):
				g.set_shader_parameter(k, c[k])
		return g
	if c.has("stein"):
		var g := ShaderMaterial.new()
		g.resource_name = n
		g.shader = load("res://src/shaders/steinboden.gdshader")
		g.set_shader_parameter("t_diff", StadtMaterials.tex("flug_terrazzo", "diff"))
		g.set_shader_parameter("t_nor", StadtMaterials.tex("flug_terrazzo", "nor"))
		g.set_shader_parameter("t_schramme", StadtMaterials.tex("concrete_floor_worn_001", "arm"))
		g.set_shader_parameter("tint", c.stein)
		g.set_shader_parameter("splitt", c.get("splitt", 0.0))
		g.set_shader_parameter("faecher", c.get("faecher", 0.0))
		g.set_shader_parameter("matt", c.get("matt", 0.0))
		return g
	if c.has("wasser"):
		return StadtMaterials.water(0.0)
	if c.has("mosaik"): # Fliesen und Teppiche mit Muster: 0 Mosaik, 1 Zementfliesen, 2 Wellenteppich, 3 Wellenpflaster
		var g := ShaderMaterial.new()
		g.resource_name = n
		g.shader = load("res://src/shaders/strandmuster.gdshader")
		var stoff: String = ["interior_tiles", "concrete_floor_worn_001", "poly_wool_herringbone", "square_cobblestone"][c.mosaik]
		for q: Array in [["t_diff", "diff"], ["t_nor", "nor"], ["t_arm", "arm"]]:
			g.set_shader_parameter(q[0], StadtMaterials.tex(stoff, q[1]))
		g.set_shader_parameter("art", c.mosaik)
		for i in 4:
			g.set_shader_parameter("f%d" % i, c.farben[i])
		return g
	if c.has("wand"):
		var g := ShaderMaterial.new()
		g.resource_name = n
		g.shader = load("res://src/shaders/innenwand.gdshader")
		g.set_shader_parameter("t_nor", StadtMaterials.tex(c.bump, "nor"))
		g.set_shader_parameter("t_arm", StadtMaterials.tex(c.bump, "arm"))
		g.set_shader_parameter("farbe", c.wand)
		for k: String in ["platte", "tile", "tiefe", "rau", "metall"]:
			if c.has(k):
				g.set_shader_parameter(k, c[k])
		return g
	if c.has("draht"):
		var g := ShaderMaterial.new()
		g.resource_name = n
		g.shader = load("res://src/shaders/draht.gdshader")
		return g
	var m := StadtMaterials._make(n, d)
	if m is StandardMaterial3D:
		var s := m as StandardMaterial3D
		s.resource_name = n
		if d.has("tex") and d.has("metal"):
			s.metallic = d.metal
		if d.has("normal"):
			s.normal_scale = d.normal
		if d.has("coat"):
			s.clearcoat_enabled = true
			s.clearcoat = d.coat
			s.clearcoat_roughness = 0.08
	return m


## Setzt alle Materialien eines geladenen Modells nach ihren Namen.
static func dress(root: Node, bau := false) -> void:
	for m: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		if m.mesh == null:
			continue
		for i in m.mesh.get_surface_count():
			var mat := m.mesh.surface_get_material(i)
			if mat and T.has(mat.resource_name) and not mat == _cache.get(mat.resource_name):
				m.mesh.surface_set_material(i, get_bau(mat.resource_name) if bau else get_mat(mat.resource_name))
