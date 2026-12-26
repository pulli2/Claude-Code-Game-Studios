class_name StadtMaterials
extends RefCounted
## Materialtabelle: Die Blender-Modelle bringen nur Materialnamen mit, hier bekommen sie PBR-Texturen.
## UVs sind in Metern, `tile` ist die Kantenlänge einer Texturkachel in Metern.

const T := {
	"putz": {"tex": "scan_kratzputz", "tile": 2.0, "tint": Color(0.93, 0.80, 0.58), "wall": true, "flat": 1.0},
	"putz_eg": {"tex": "scan_kratzputz", "tile": 2.0, "tint": Color(0.83, 0.70, 0.51), "wall": true, "flat": 1.0},
	"putz_b": {"tex": "scan_kratzputz", "tile": 2.0, "tint": Color(0.62, 0.69, 0.66), "wall": true, "flat": 1.0},
	"putz_c": {"tex": "scan_kratzputz", "tile": 2.0, "tint": Color(0.80, 0.56, 0.44), "wall": true, "flat": 1.0},
	"putz_d": {"tex": "scan_kratzputz", "tile": 2.0, "tint": Color(0.86, 0.83, 0.76), "wall": true, "flat": 1.0},
	"stuck": {"tex": "scan_putz", "tile": 2.2, "tint": Color(0.85, 0.81, 0.72), "wall": true, "flat": 0.7},
	"ziegel": {"tex": "scan_ziegel_brand", "tile": 3.0, "tint": Color(0.91, 0.84, 0.80), "kern": Color(0.55, 0.27, 0.18), "spiel": 0.16, "putzreste": 0.42, "mauer": ""}, # Brandwände und Schornsteine
	"ziegel_hell": {"tex": "scan_ziegel_brand", "tile": 3.0, "tint": Color(0.91, 0.80, 0.73), "kern": Color(0.60, 0.32, 0.22), "spiel": 0.14, "mauer": ""},
	"granit": {"tex": "scan_beton", "tile": 2.4, "tint": Color(0.51, 0.51, 0.50), "wall": true, "flat": 0.4},
	"schiefer": {"tex": "scan_schiefer", "tile": 3.0, "tint": Color(1.05, 1.05, 1.05)},
	"bitumen": {"tex": "bitumen", "tile": 2.0},
	"zink": {"color": Color(0.42, 0.45, 0.47), "metal": 0.75, "rough": 0.48, "bump": "concrete_wall_008", "tile": 1.4},
	"terrakotta": {"color": Color(0.44, 0.19, 0.11), "rough": 0.85, "bump": "scan_beton", "tile": 1.0},
	"lack_weiss": {"color": Color(0.86, 0.845, 0.79), "rough": 0.38, "bump": "eigen_lack", "tile": 1.2, "bumpy": 0.25},
	"lack_laden": {"color": Color(0.030, 0.105, 0.085), "rough": 0.34, "bump": "eigen_lack", "tile": 1.2, "bumpy": 0.3},
	"lack_kueche": {"color": Color(0.34, 0.42, 0.38), "rough": 0.42, "bump": "eigen_lack", "tile": 1.2, "bumpy": 0.2},
	"schmiedeeisen": {"color": Color(0.022, 0.022, 0.024), "metal": 0.35, "rough": 0.46},
	"messing": {"color": Color(0.78, 0.62, 0.36), "metal": 1.0, "rough": 0.27},
	"messing_alt": {"color": Color(0.56, 0.40, 0.20), "metal": 0.85, "rough": 0.44, "bump": "concrete_wall_008", "tile": 0.9, "bumpy": 0.5},
	"edelstahl": {"color": Color(0.70, 0.70, 0.69), "metal": 1.0, "rough": 0.26},
	"porzellan": {"color": Color(0.88, 0.88, 0.86), "rough": 0.10},
	"heizkoerper": {"color": Color(0.80, 0.79, 0.74), "rough": 0.40},
	"eiche": {"tex": "oak_veneer_01", "tile": 1.2, "rot": true},
	"eiche_dunkel": {"tex": "oak_veneer_01", "tile": 1.3, "tint": Color(0.40, 0.27, 0.18), "rough_mul": 0.8},
	"marmor": {"tex": "scan_marmor", "tile": 2.4, "rough_mul": 0.55, "tint": Color(0.94, 0.93, 0.91)},
	"fliesen": {"tex": "long_white_tiles", "tile": 1.1, "rough_mul": 0.6},
	"boden_laden": {"tex": "floor_tiles_06", "tile": 1.7, "rough_mul": 0.75, "tint": Color(0.80, 0.77, 0.72)},
	"boden_flur": {"tex": "interior_tiles", "tile": 1.6},
	"boden_kueche": {"tex": "floor_tiles_08", "tile": 1.6},
	"boden_bad": {"tex": "interior_tiles", "tile": 1.2, "tint": Color(0.9, 0.95, 0.97)},
	"parkett": {"tex": "herringbone_parquet", "tile": 2.2, "rough_mul": 0.85},
	"decke": {"color": Color(0.88, 0.87, 0.84), "rough": 0.92, "bump": "plastered_wall", "tile": 1.6, "bumpy": 0.3},
	"stuck_innen": {"color": Color(0.90, 0.89, 0.86), "rough": 0.85},
	"wand_innen": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.93, 0.92, 0.88)},
	"wand_laden": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.86, 0.79, 0.66)},
	"wand_treppe": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.80, 0.80, 0.70)},
	"wand_salon": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.38, 0.49, 0.47)},
	"wand_kueche": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.91, 0.87, 0.76)},
	"wand_schlaf": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.60, 0.65, 0.72)},
	"wand_flur": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.86, 0.81, 0.72)},
	"wand_arbeit": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.60, 0.53, 0.42)},
	"wand_bad": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.70, 0.79, 0.78)},
	"wand_dunkel": {"color": Color(0.10, 0.09, 0.08), "rough": 0.95},
	"sand": {"tex": "farm_soil", "tile": 1.2, "tint": Color(1.75, 1.45, 1.02)},
	"boden_beton": {"tex": "concrete_floor_worn_001", "tile": 2.4, "rough_mul": 0.7, "tint": Color(0.92, 0.91, 0.90)},
	"marmor_dunkel": {"tex": "scan_marmor_dunkel", "tile": 2.4, "rough_mul": 0.5, "tint": Color(1.5, 1.5, 1.55)},
	"spiegel": {"color": Color(0.56, 0.60, 0.61), "metal": 0.45, "rough": 0.05},
	"brot": {"color": Color(0.50, 0.26, 0.09), "rough": 0.72, "bump": "plastered_wall", "tile": 0.4, "bumpy": 0.7},
	"turmglas": {"color": Color(0.16, 0.23, 0.28), "metal": 0.92, "rough": 0.11},
	"fensterglas": {"color": Color(0.10, 0.12, 0.14), "metal": 0.75, "rough": 0.11},
	"milchglas": {"color": Color(0.70, 0.78, 0.78), "rough": 0.35},
	"heckenkern": {"color": Color(0.030, 0.062, 0.016), "rough": 0.95},
	"blatt": {"color": Color(0.10, 0.20, 0.05), "rough": 0.6, "durch": 0.6},
	# Altbaustraße
	"sandstein": {"tex": "scan_quader", "tile": 2.7, "tint": Color(0.88, 0.86, 0.83), "wall": true},
	"ziegel_rot": {"tex": "scan_ziegel_rot", "tile": 2.0, "tint": Color(0.80, 0.75, 0.71), "kern": Color(0.60, 0.27, 0.17), "mauer": ""},
	"ziegel_gelb": {"tex": "scan_ziegel_gelb", "tile": 2.6, "tint": Color(0.91, 0.92, 0.98), "wall": true},
	"ziegel_dunkel": {"tex": "scan_klinker", "tile": 2.33, "tint": Color(0.76, 0.73, 0.71), "wall": true},
	"ziegel_bunt": {"tex": "scan_ziegel_bunt", "tile": 1.33, "tint": Color(0.91, 0.89, 0.87), "wall": true},
	"putz_blau": {"tex": "scan_kratzputz", "tile": 2.0, "tint": Color(0.50, 0.64, 0.76), "wall": true, "flat": 1.0},
	"putz_rosa": {"tex": "scan_kratzputz", "tile": 2.0, "tint": Color(0.93, 0.68, 0.62), "wall": true, "flat": 1.0},
	"putz_weiss": {"tex": "scan_kratzputz", "tile": 2.0, "tint": Color(1.12, 1.09, 1.02), "wall": true, "flat": 1.0},
	"putz_neu_weiss": {"tex": "scan_kratzputz", "tile": 2.0, "tint": Color(1.16, 1.14, 1.08), "wall": true, "flat": 1.0, "age": 0.5},
	"putz_neu_ocker": {"tex": "scan_kratzputz", "tile": 2.0, "tint": Color(0.96, 0.70, 0.36), "wall": true, "flat": 1.0, "age": 0.35},
	"putz_neu_grau": {"tex": "scan_kratzputz", "tile": 2.0, "tint": Color(0.56, 0.57, 0.58), "wall": true, "flat": 1.0, "age": 0.35},
	"putz_gruen": {"tex": "scan_kratzputz", "tile": 2.0, "tint": Color(0.56, 0.68, 0.52), "wall": true, "flat": 1.0},
	# Straßenputz mit Alterungsmaske; "fassade" und "feld" (Breite, z0, Höhe) gibt blender/strasse.py je Haus aus
	"putz_weiss_a": {"tex": "scan_putz", "tile": 2.2, "tint": Color(1.12, 1.08, 1.00), "flat": 1.0, "fassade": ""},
	"putz_rosa_a": {"tex": "scan_putz", "tile": 2.2, "tint": Color(0.86, 0.62, 0.56), "flat": 1.0, "fassade": ""},
	"putz_gruen_a": {"tex": "scan_putz", "tile": 2.2, "tint": Color(0.56, 0.68, 0.52), "flat": 1.0, "fassade": ""},
	"putz_ocker_a": {"tex": "scan_putz", "tile": 2.2, "tint": Color(1.00, 0.72, 0.34), "flat": 1.0, "fassade": ""},
	"putz_blau_a": {"tex": "scan_putz", "tile": 2.2, "tint": Color(0.46, 0.62, 0.77), "flat": 1.0, "fassade": ""},
	"putz_grau_a": {"tex": "scan_putz", "tile": 2.2, "tint": Color(0.60, 0.60, 0.60), "flat": 1.0, "fassade": ""},
	"fassade_kino": {"tex": "scan_putz", "tile": 2.2, "tint": Color(1.12, 1.08, 1.00), "flat": 1.0, "alt": Color(0.80, 0.72, 0.58), "fassade": "kino", "feld": Vector3(11.4, 5.4, 10.0), "pflege": 0.15},
	"fassade_baeckerei": {"tex": "scan_putz", "tile": 2.2, "tint": Color(1.12, 1.08, 1.00), "flat": 1.0, "alt": Color(0.80, 0.72, 0.58), "fassade": "baeckerei", "feld": Vector3(7.5, 3.5, 5.5), "pflege": 0.9},
	"fassade_blumen": {"tex": "scan_putz", "tile": 2.2, "tint": Color(0.86, 0.62, 0.56), "flat": 1.0, "alt": Color(0.86, 0.78, 0.62), "fassade": "blumen", "feld": Vector3(6.5, 3.4, 2.8), "pflege": 0.5},
	"fassade_friseur": {"tex": "scan_putz", "tile": 2.2, "tint": Color(0.56, 0.68, 0.52), "flat": 1.0, "alt": Color(0.84, 0.76, 0.58), "fassade": "friseur", "feld": Vector3(9.9, 4.0, 12.0), "pflege": 0.9},
	"fassade_hotel": {"tex": "scan_putz", "tile": 2.2, "tint": Color(1.12, 1.08, 1.00), "flat": 1.0, "alt": Color(0.80, 0.72, 0.58), "fassade": "hotel", "feld": Vector3(12, 4.6, 15.6), "pflege": 0.95},
	"fassade_brasserie": {"tex": "scan_putz", "tile": 2.2, "tint": Color(1.00, 0.72, 0.34), "flat": 1.0, "alt": Color(0.86, 0.80, 0.68), "fassade": "brasserie", "feld": Vector3(12, 4.3, 9.8), "pflege": 0.25},
	"fassade_uhren": {"tex": "scan_putz", "tile": 2.2, "tint": Color(0.46, 0.62, 0.77), "flat": 1.0, "alt": Color(0.82, 0.76, 0.62), "fassade": "uhren", "feld": Vector3(7, 3.7, 8.6), "pflege": 0.75},
	"fassade_apotheke": {"tex": "scan_putz", "tile": 2.2, "tint": Color(0.60, 0.60, 0.60), "flat": 1.0, "alt": Color(0.72, 0.71, 0.68), "fassade": "apotheke", "feld": Vector3(10.5, 3.9, 12.4), "pflege": 0.9},
	# Sicht- und Quadermauerwerk, jeder Stein altert für sich (src/shaders/mauer.gdshader)
	"ziegel_rot_a": {"tex": "scan_ziegel_rot", "tile": 2.0, "tint": Color(0.80, 0.75, 0.71), "kern": Color(0.60, 0.27, 0.17), "mauer": ""},
	"ziegel_gelb_a": {"tex": "scan_ziegel_gelb", "tile": 2.6, "tint": Color(0.91, 0.92, 0.98), "kern": Color(0.80, 0.58, 0.32), "mauer": ""},
	"ziegel_dunkel_a": {"tex": "scan_klinker", "tile": 2.33, "tint": Color(0.76, 0.73, 0.71), "kern": Color(0.50, 0.22, 0.15), "mauer": ""},
	"ziegel_bunt_a": {"tex": "scan_ziegel_bunt", "tile": 1.33, "tint": Color(0.91, 0.89, 0.87), "kern": Color(0.56, 0.31, 0.21), "spiel": 0.12, "mauer": ""},
	"sandstein_a": {"tex": "scan_quader", "tile": 2.7, "tint": Color(0.88, 0.86, 0.83), "kern": Color(0.80, 0.66, 0.44), "quader": 1.0, "spiel": 0.13, "mauer": ""},
	"fassade_buch": {"tex": "scan_ziegel_rot", "tile": 2.0, "tint": Color(0.80, 0.75, 0.71), "kern": Color(0.60, 0.27, 0.17), "mauer": "buch", "feld": Vector3(8.7, 4.2, 12.4), "pflege": 0.3},
	"fassade_gemuese": {"tex": "scan_ziegel_gelb", "tile": 2.6, "tint": Color(0.96, 0.92, 0.86), "kern": Color(0.80, 0.58, 0.32), "mauer": "gemuese", "feld": Vector3(8.6, 3.9, 8.8), "pflege": 0.85},
	"fassade_schreiner": {"tex": "scan_klinker", "tile": 2.33, "tint": Color(0.76, 0.73, 0.71), "kern": Color(0.50, 0.22, 0.15), "mauer": "schreiner", "feld": Vector3(9.5, 4.6, 11.8), "pflege": 0.1},
	"fassade_spielzeug": {"tex": "scan_ziegel_bunt", "tile": 1.33, "tint": Color(0.91, 0.89, 0.87), "kern": Color(0.56, 0.31, 0.21), "spiel": 0.12, "mauer": "spielzeug", "feld": Vector3(9, 4, 6.3), "pflege": 0.85},
	"fassade_wein": {"tex": "scan_quader", "tile": 2.7, "tint": Color(0.88, 0.86, 0.83), "kern": Color(0.80, 0.66, 0.44), "quader": 1.0, "spiel": 0.13, "mauer": "wein", "feld": Vector3(10, 4.5, 13.0), "pflege": 0.6},
	"unterputz": {"tex": "scan_kratzputz", "tile": 2.0, "tint": Color(2.34, 2.22, 2.00), "satt": 0.7, "reste": 0.0, "grob": 1.0},
	"ziegel_alt": {"tex": "scan_ziegel_brand", "tile": 3.0, "tint": Color(1.09, 1.00, 0.96), "satt": 0.72, "reste": 0.42},
	"putz_ocker": {"tex": "scan_kratzputz", "tile": 2.0, "tint": Color(0.96, 0.70, 0.36), "wall": true, "flat": 1.0},
	"putz_grau": {"tex": "scan_kratzputz", "tile": 2.0, "tint": Color(0.56, 0.57, 0.58), "wall": true, "flat": 1.0},
	"fliesen_fassade": {"tile_shader": true, "tint": Color(0.13, 0.27, 0.23)}, # Metrofliesen 7,5 x 15 cm
	"stein_hell": {"tex": "scan_beton", "tile": 2.4, "tint": Color(0.93, 0.87, 0.75), "wall": true, "flat": 0.5},
	"stein_grau": {"tex": "scan_beton", "tile": 2.4, "tint": Color(0.70, 0.69, 0.67), "wall": true, "flat": 0.4},
	# Gealterter Stuck und Werkstein: Namen setzt blender/abnutzung.py, Vertexfarben steuern die Alterung
	"stuck_alt": {"alt": 1.0, "haut": Color(0.89, 0.84, 0.72), "darunter": Color(0.74, 0.69, 0.60), "stein": Color(0.78, 0.67, 0.50)},
	"stein_hell_alt": {"alt": 0.0, "haut": Color(0.80, 0.75, 0.65), "darunter": Color(0.76, 0.71, 0.61), "stein": Color(0.95, 0.86, 0.69)},
	"stein_grau_alt": {"alt": 0.0, "haut": Color(0.66, 0.65, 0.62), "darunter": Color(0.60, 0.59, 0.57), "stein": Color(0.77, 0.75, 0.70)},
	"granit_alt": {"alt": 0.0, "haut": Color(0.50, 0.49, 0.48), "darunter": Color(0.46, 0.45, 0.44), "stein": Color(0.60, 0.59, 0.57), "korn": 0.6},
	"fachwerk": {"tex": "fine_grained_wood", "tile": 1.1, "tint": Color(0.30, 0.22, 0.17)},
	"ziegel_ton": {"tex": "scan_dachziegel", "tile": 2.6, "tint": Color(0.73, 0.72, 0.72)},
	"schiefer_grau": {"tex": "scan_schiefer", "tile": 3.0, "tint": Color(0.76, 0.78, 0.82)},
	"kupfer": {"color": Color(0.22, 0.36, 0.31), "metal": 0.25, "rough": 0.62, "bump": "concrete_wall_008", "tile": 1.4},
	"lack_petrol": {"color": Color(0.02, 0.13, 0.17), "rough": 0.34, "bump": "eigen_lack", "tile": 1.2, "bumpy": 0.3},
	"lack_wein": {"color": Color(0.20, 0.022, 0.035), "rough": 0.32, "bump": "eigen_lack", "tile": 1.2, "bumpy": 0.3},
	"lack_ocker": {"color": Color(0.62, 0.34, 0.07), "rough": 0.38, "bump": "eigen_lack", "tile": 1.2, "bumpy": 0.3},
	"lack_rosa": {"color": Color(0.70, 0.36, 0.36), "rough": 0.38, "bump": "eigen_lack", "tile": 1.2, "bumpy": 0.3},
	"lack_creme": {"color": Color(0.80, 0.73, 0.58), "rough": 0.38, "bump": "eigen_lack", "tile": 1.2, "bumpy": 0.3},
	"lack_salbei": {"color": Color(0.30, 0.40, 0.32), "rough": 0.40, "bump": "eigen_lack", "tile": 1.2, "bumpy": 0.3},
	"lack_taube": {"color": Color(0.26, 0.38, 0.48), "rough": 0.40, "bump": "eigen_lack", "tile": 1.2, "bumpy": 0.3},
	"lack_anthrazit": {"color": Color(0.050, 0.055, 0.06), "metal": 0.4, "rough": 0.42},
	"markise_rot": {"tex": "rough_linen", "tile": 0.5, "gray": Color(0.55, 0.07, 0.05), "cloth": true},
	"markise_blau": {"tex": "rough_linen", "tile": 0.5, "gray": Color(0.10, 0.22, 0.40), "cloth": true},
	"markise_gelb": {"tex": "rough_linen", "tile": 0.5, "gray": Color(0.85, 0.52, 0.08), "cloth": true},
	"boden_schach": {"tex": "checkered_pavement_tiles", "tile": 3.2, "rough_mul": 0.7, "tint": Color(1.35, 1.32, 1.28)},
	"teppich_kino": {"tex": "velour_velvet", "tile": 0.6, "tint": Color(0.45, 0.35, 0.35)},
	"samt_rot": {"tex": "velour_velvet", "tile": 0.4, "tint": Color(0.75, 0.55, 0.55)},
	"wand_kino": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.55, 0.10, 0.09)},
	"wand_kinosaal": {"color": Color(0.030, 0.022, 0.030), "rough": 0.95, "bump": "white_stucco", "tile": 1.6, "bumpy": 0.5},
	"wand_rot": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.48, 0.13, 0.10)},
	"wand_gruen": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.20, 0.32, 0.25)},
	"wand_blau": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.22, 0.32, 0.44)},
	"wand_rosa": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.90, 0.70, 0.66)},
	"wand_weiss": {"tex": "white_stucco", "tile": 1.6, "tint": Color(1.0, 0.99, 0.96)},
	"schriftgold": {"color": Color(0.86, 0.62, 0.24), "metal": 0.35, "rough": 0.38},
	"leuchtschrift": {"glow": Color(1.0, 0.62, 0.26), "energy": 2.6},
	"leuchtrot": {"glow": Color(1.0, 0.10, 0.07), "energy": 2.4},
	"leuchtgruen": {"glow": Color(0.10, 0.95, 0.35), "energy": 1.8},
	"leuchtweiss": {"glow": Color(1.0, 0.93, 0.80), "energy": 0.95},
	"wand_familie": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.93, 0.84, 0.68)},
	"wand_kind": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.60, 0.78, 0.80)},
	"wand_eltern": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.66, 0.70, 0.58)},
	"wand_bad_gelb": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.94, 0.84, 0.58)},
	"wand_musik": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.36, 0.17, 0.15)},
	"wand_atelier": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.80, 0.78, 0.74)},
	"ziegel_weiss": {"tex": "painted_brick", "tile": 2.0, "tint": Color(1.38, 1.34, 1.26), "wall": true, "flat": 1.0, "age": 0.12},
	"parkett_schraeg": {"tex": "diagonal_parquet", "tile": 2.0, "tint": Color(0.80, 0.92, 1.12), "rough_mul": 1.05},
	"dielen": {"tex": "wood_floor_worn", "tile": 2.2},
	"dielen_hell": {"tex": "plank_flooring_04", "tile": 2.0, "rough_mul": 0.9},
	"boden_terra": {"tex": "terracotta_floor_tiles", "tile": 1.8, "rough_mul": 0.8},
	"boden_terrazzo": {"tex": "terrazzo_tiles", "tile": 1.6, "rough_mul": 0.7},
	"fliesen_bad": {"tex": "long_white_tiles", "tile": 1.1, "rough_mul": 0.55, "tint": Color(0.42, 0.66, 0.74)},
	"fliesen_gruen": {"tex": "long_white_tiles", "tile": 1.1, "rough_mul": 0.5, "tint": Color(0.16, 0.34, 0.27)},
	"lack_blau": {"color": Color(0.12, 0.24, 0.36), "rough": 0.40, "bump": "eigen_lack", "tile": 1.2, "bumpy": 0.2},
	"lack_schwarz": {"color": Color(0.020, 0.020, 0.022), "rough": 0.28, "bump": "eigen_lack", "tile": 1.2, "bumpy": 0.12},
	"lack_rot": {"color": Color(0.46, 0.045, 0.03), "rough": 0.36},
	"lack_grau": {"color": Color(0.20, 0.21, 0.22), "rough": 0.42},
	"emaille_mint": {"color": Color(0.42, 0.66, 0.57), "rough": 0.14},
	"emaille_rot": {"color": Color(0.50, 0.03, 0.022), "rough": 0.14},
	"kiefer": {"tex": "eigen_holz", "tile": 1.2, "tint": Color(1.35, 1.18, 0.92)},
	"papier": {"color": Color(0.88, 0.86, 0.80), "rough": 0.9},
	"leinwand": {"color": Color(0.82, 0.78, 0.68), "rough": 0.95, "bump": "rough_linen", "tile": 0.2, "bumpy": 0.6},
	"wasser_still": {"color": Color(0.05, 0.055, 0.05), "rough": 0.04},
	"stoff_weiss": {"tex": "rough_linen", "tile": 0.35, "gray": Color(0.86, 0.85, 0.82), "cloth": true},
	"stoff_leinen": {"tex": "rough_linen", "tile": 0.4, "gray": Color(0.58, 0.62, 0.60), "cloth": true},
	"stoff_ocker": {"tex": "rough_linen", "tile": 0.4, "gray": Color(0.60, 0.33, 0.10), "cloth": true},
	"stoff_rot": {"tex": "rough_linen", "tile": 0.35, "gray": Color(0.58, 0.13, 0.10), "cloth": true},
	"stoff_sterne": {"tex": "rough_linen", "tile": 0.35, "gray": Color(0.10, 0.17, 0.33), "cloth": true},
	"vorhang_d": {"tex": "rough_linen", "tile": 0.5, "gray": Color(0.66, 0.40, 0.22), "cloth": true},
	"vorhang_dunkel": {"tex": "rough_linen", "tile": 0.5, "gray": Color(0.025, 0.025, 0.03), "cloth": true},
	"vorhang": {"tex": "rough_linen", "tile": 0.5, "gray": Color(0.47, 0.36, 0.28), "cloth": true},
	"vorhang_b": {"tex": "rough_linen", "tile": 0.5, "gray": Color(0.72, 0.66, 0.54), "cloth": true},
	"vorhang_c": {"tex": "rough_linen", "tile": 0.5, "gray": Color(0.28, 0.36, 0.42), "cloth": true},
	"gardine": {"tex": "rough_linen", "tile": 0.35, "gray": Color(0.93, 0.92, 0.89), "cloth": true, "alpha": 0.62},
	"markise_a": {"tex": "rough_linen", "tile": 0.5, "gray": Color(0.90, 0.85, 0.74), "cloth": true},
	"markise_b": {"tex": "rough_linen", "tile": 0.5, "gray": Color(0.07, 0.24, 0.19), "cloth": true},
	"teppich": {"tex": "floral_jacquard", "tile": 0.7, "tint": Color(1.7, 0.75, 0.55)},
	"teppich_blau": {"tex": "poly_wool_herringbone", "tile": 0.6, "tint": Color(0.45, 0.60, 0.72)},
	"teppich_rot": {"tex": "wool_boucle", "tile": 0.6, "tint": Color(0.95, 0.42, 0.30)},
	"gehweg": {"tex": "square_concrete_pavers", "tile": 3.0, "tint": Color(0.95, 1.0, 1.06)},
	"mosaik": {"tex": "square_cobblestone", "tile": 1.1, "tint": Color(1.0, 1.0, 1.1)},
	"asphalt": {"tex": "asphalt_02", "tile": 3.4},
	"hofmauer": {"tex": "rough_plaster_brick", "tile": 2.4, "tint": Color(1.12, 1.06, 0.98), "wall": true},
	"pflaster": {"tex": "cobblestone_floor_04", "tile": 2.6, "tint": Color(0.92, 0.92, 0.96)},
	"kies": {"tex": "gravel_floor_02", "tile": 1.5, "tint": Color(0.66, 0.60, 0.50)},
	"kantstein": {"tex": "scan_beton", "tile": 2.4, "tint": Color(0.47, 0.46, 0.45)},
	"rasen": {"tex": "leafy_grass", "tile": 2.0, "tint": Color(0.55, 0.70, 0.40)},
	"erde": {"tex": "farm_soil", "tile": 1.4, "tint": Color(0.62, 0.58, 0.55)},
	"bretter": {"tex": "brown_planks_03", "tile": 1.26, "tint": Color(0.92, 0.80, 0.66)},
	"bretter_boden": {"tex": "wood_planks_grey", "tile": 1.2, "tint": Color(1.3, 1.15, 1.0)},
	"kantholz": {"tex": "fine_grained_wood", "tile": 1.1, "tint": Color(1.15, 1.32, 1.42)},
	"dachziegel": {"tex": "scan_dachziegel", "tile": 2.6, "tint": Color(0.90, 0.90, 0.90)},
	"gusseisen": {"color": Color(0.025, 0.075, 0.055), "metal": 0.3, "rough": 0.42, "bump": "concrete_wall_008", "tile": 0.7, "bumpy": 0.35},
	"seil": {"color": Color(0.50, 0.40, 0.26), "rough": 0.95, "bump": "rough_linen", "tile": 0.06, "bumpy": 1.0},
	"gummi": {"color": Color(0.03, 0.03, 0.03), "rough": 0.85},
	"tonne_blau": {"color": Color(0.03, 0.09, 0.22), "rough": 0.5, "bump": "eigen_lack", "tile": 0.5, "bumpy": 0.25},
	"tonne_schwarz": {"color": Color(0.045, 0.047, 0.05), "rough": 0.55, "bump": "eigen_lack", "tile": 0.5, "bumpy": 0.25},
	"tonne_braun": {"color": Color(0.13, 0.07, 0.035), "rough": 0.55, "bump": "eigen_lack", "tile": 0.5, "bumpy": 0.25},
	# Schulviertel
	"opalglas": {"color": Color(0.90, 0.88, 0.82), "rough": 0.25, "glow": Color(1.0, 0.90, 0.74), "energy": 1.6},
	"opalglas_aus": {"color": Color(0.80, 0.80, 0.77), "rough": 0.25},
	"linoleum": {"tex": "eigen_linoleum", "tile": 2.4, "tint": Color(0.98, 1.45, 1.85), "rough_mul": 0.75},
	"linoleum_blau": {"tex": "eigen_linoleum", "tile": 2.4, "tint": Color(0.80, 1.30, 1.80), "rough_mul": 0.75},
	"sportboden": {"tex": "laminate_floor_03", "tile": 2.0, "tint": Color(1.30, 1.25, 1.15), "rough_mul": 0.65},
	"mulch": {"tex": "wood_chips", "tile": 1.6, "tint": Color(0.95, 1.05, 1.15)},
	"sand_fein": {"tex": "coast_sand_01", "tile": 2.0, "tint": Color(1.40, 1.25, 1.0)},
	"gummiboden": {"tex": "eigen_granulat", "tile": 1.3, "tint": Color(1.05, 0.95, 0.90)},
	"hofbelag": {"tex": "asphalt_02", "tile": 3.0, "tint": Color(1.25, 1.22, 1.18)},
	"gummi_platten": {"tex": "rubber_tiles", "tile": 2.0},
	"kletterwand": {"tex": "scan_beton", "tile": 2.4, "tint": Color(0.44, 0.47, 0.50)},
	"leder": {"tex": "fabric_leather_01", "tile": 0.9, "rough_mul": 0.8},
	"kork": {"tex": "linoleum_brown", "tile": 0.7, "tint": Color(0.80, 0.62, 0.44)},
	"tafel": {"color": Color(0.030, 0.085, 0.060), "rough": 0.85, "bump": "eigen_lack", "tile": 1.0, "bumpy": 0.1},
	"matte_blau": {"color": Color(0.05, 0.16, 0.36), "rough": 0.55, "bump": "fabric_leather_01", "tile": 0.5, "bumpy": 0.8},
	"matte_rot": {"color": Color(0.42, 0.06, 0.04), "rough": 0.55, "bump": "fabric_leather_01", "tile": 0.5, "bumpy": 0.8},
	"rundholz": {"tex": "fine_grained_wood", "tile": 1.1, "tint": Color(2.1, 2.0, 1.75), "rough_mul": 0.9},
	"riffelblech": {"color": Color(0.50, 0.51, 0.52), "metal": 0.9, "rough": 0.42, "bump": "rubber_tiles", "tile": 0.6},
	"seil_rot": {"color": Color(0.46, 0.05, 0.035), "rough": 0.9, "bump": "rough_linen", "tile": 0.06, "bumpy": 1.0},
	"lack_gelb": {"color": Color(0.83, 0.50, 0.035), "rough": 0.34, "bump": "eigen_lack", "tile": 1.2, "bumpy": 0.15},
	"lack_gruen": {"color": Color(0.07, 0.36, 0.13), "rough": 0.36, "bump": "eigen_lack", "tile": 1.2, "bumpy": 0.15},
	"ballgummi": {"color": Color(0.62, 0.22, 0.06), "rough": 0.62, "bump": "fabric_leather_01", "tile": 0.25, "bumpy": 0.7},
	"lack_orange": {"color": Color(0.78, 0.22, 0.03), "rough": 0.45},
	"stoff_gelb": {"tex": "rough_linen", "tile": 0.35, "gray": Color(0.86, 0.58, 0.14), "cloth": true},
	"stoff_gruen": {"tex": "rough_linen", "tile": 0.35, "gray": Color(0.20, 0.42, 0.22), "cloth": true},
	"stoff_blau": {"tex": "rough_linen", "tile": 0.35, "gray": Color(0.12, 0.28, 0.52), "cloth": true},
	# Innenausbau Kindergarten und Schule: gedämpfte Farben passend zum Bistro-Viertel
	"k_salbei": {"color": Color(0.360, 0.440, 0.320), "rough": 0.44, "bump": "eigen_lack", "tile": 0.9, "bumpy": 0.22},
	"k_salbei_dunkel": {"color": Color(0.130, 0.200, 0.130), "rough": 0.44, "bump": "eigen_lack", "tile": 0.9, "bumpy": 0.22},
	"k_nebel": {"color": Color(0.500, 0.570, 0.520), "rough": 0.44, "bump": "eigen_lack", "tile": 0.9, "bumpy": 0.22},
	"k_taube": {"color": Color(0.200, 0.320, 0.400), "rough": 0.44, "bump": "eigen_lack", "tile": 0.9, "bumpy": 0.22},
	"k_nacht": {"color": Color(0.120, 0.190, 0.290), "rough": 0.44, "bump": "eigen_lack", "tile": 0.9, "bumpy": 0.22},
	"k_senf": {"color": Color(0.660, 0.410, 0.110), "rough": 0.44, "bump": "eigen_lack", "tile": 0.9, "bumpy": 0.22},
	"k_ziegel": {"color": Color(0.470, 0.150, 0.085), "rough": 0.44, "bump": "eigen_lack", "tile": 0.9, "bumpy": 0.22},
	"k_ziegel_hell": {"color": Color(0.660, 0.280, 0.140), "rough": 0.44, "bump": "eigen_lack", "tile": 0.9, "bumpy": 0.22},
	"k_creme": {"color": Color(0.800, 0.740, 0.620), "rough": 0.44, "bump": "eigen_lack", "tile": 0.9, "bumpy": 0.22},
	"k_grau": {"color": Color(0.160, 0.160, 0.160), "rough": 0.44, "bump": "eigen_lack", "tile": 0.9, "bumpy": 0.22},
	"stoff_salbei": {"tex": "rough_linen", "tile": 0.3, "gray": Color(0.30, 0.40, 0.28), "cloth": true},
	"stoff_senf": {"tex": "rough_linen", "tile": 0.3, "gray": Color(0.70, 0.44, 0.13), "cloth": true},
	"stoff_ziegel": {"tex": "rough_linen", "tile": 0.3, "gray": Color(0.52, 0.18, 0.11), "cloth": true},
	"stoff_taube": {"tex": "rough_linen", "tile": 0.3, "gray": Color(0.20, 0.34, 0.44), "cloth": true},
	"leinen_senf": {"tex": "rough_linen", "tile": 0.45, "gray": Color(0.80, 0.64, 0.38), "cloth": true},
	"leinen_taube": {"tex": "rough_linen", "tile": 0.45, "gray": Color(0.50, 0.62, 0.66), "cloth": true},
	"leinen_nacht": {"tex": "rough_linen", "tile": 0.45, "gray": Color(0.16, 0.24, 0.36), "cloth": true},
	"leinen_natur": {"tex": "rough_linen", "tile": 0.45, "gray": Color(0.78, 0.72, 0.60), "cloth": true},
	"wolle_creme": {"tex": "poly_wool_herringbone", "tile": 0.35, "tint": Color(1.55, 1.45, 1.25)},
	"wolle_salbei": {"tex": "poly_wool_herringbone", "tile": 0.35, "tint": Color(0.55, 0.70, 0.47)},
	"wolle_senf": {"tex": "poly_wool_herringbone", "tile": 0.35, "tint": Color(1.25, 0.80, 0.28)},
	"wolle_ziegel": {"tex": "poly_wool_herringbone", "tile": 0.35, "tint": Color(0.95, 0.36, 0.22)},
	"wolle_taube": {"tex": "poly_wool_herringbone", "tile": 0.35, "tint": Color(0.36, 0.56, 0.70)},
	"papier_creme": {"color": Color(0.93, 0.88, 0.76), "rough": 0.95, "bump": "rough_linen", "tile": 0.5, "bumpy": 0.25, "durch": 0.55},
	"papier_senf": {"color": Color(0.88, 0.62, 0.24), "rough": 0.95, "bump": "rough_linen", "tile": 0.5, "bumpy": 0.25, "durch": 0.55},
	"papier_salbei": {"color": Color(0.55, 0.66, 0.48), "rough": 0.95, "bump": "rough_linen", "tile": 0.5, "bumpy": 0.25, "durch": 0.55},
	"papier_ziegel": {"color": Color(0.78, 0.36, 0.22), "rough": 0.95, "bump": "rough_linen", "tile": 0.5, "bumpy": 0.25, "durch": 0.55},
	"papier_taube": {"color": Color(0.42, 0.58, 0.66), "rough": 0.95, "bump": "rough_linen", "tile": 0.5, "bumpy": 0.25, "durch": 0.55},
	"wasserpflanze": {"color": Color(0.08, 0.26, 0.06), "rough": 0.5, "durch": 0.6},
	"wasserpflanze_hell": {"color": Color(0.24, 0.42, 0.08), "rough": 0.5, "durch": 0.6},
	"fisch_orange": {"color": Color(0.86, 0.24, 0.03), "rough": 0.25},
	"fisch_weiss": {"color": Color(0.90, 0.88, 0.82), "rough": 0.25},
	"fisch_blau": {"color": Color(0.05, 0.22, 0.62), "metal": 0.3, "rough": 0.25},
	"fisch_gelb": {"color": Color(0.92, 0.66, 0.08), "rough": 0.25},
	"aquariumglas": {"glass": true, "tint": Color(0.50, 0.74, 0.76, 0.10)},
	"pluesch": {"tex": "curly_teddy_natural", "tile": 0.16, "tint": Color(0.72, 0.48, 0.28)},
	"pluesch_hell": {"tex": "curly_teddy_natural", "tile": 0.16, "tint": Color(1.15, 0.98, 0.76)},
	"strassenteppich": {"tex": "strassenteppich", "tile": 2.6, "off": Vector3(0, 1.0 - 1.0 / 2.6, 0)},
	"parkett_eiche": {"tex": "rectangular_parquet", "tile": 2.0, "tint": Color(1.12, 1.08, 1.02), "rough_mul": 1.2},
	"wand_sonne": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.96, 0.89, 0.74)},
	"wand_fische": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.95, 0.91, 0.81)},
	"wand_ruhe": {"tex": "white_stucco", "tile": 1.6, "tint": Color(0.60, 0.68, 0.74)},
	# Obergeschosse der Straßenhäuser
	"tapete_damast_rot": {"tex": "tapete_damast", "tile": 1.25, "tint": Color(0.62, 0.16, 0.13)},
	"tapete_damast_gruen": {"tex": "tapete_damast", "tile": 1.25, "tint": Color(0.26, 0.42, 0.33)},
	"tapete_damast_gold": {"tex": "tapete_damast", "tile": 1.25, "tint": Color(1.05, 0.84, 0.52)},
	"tapete_damast_blau": {"tex": "tapete_damast", "tile": 1.25, "tint": Color(0.30, 0.42, 0.58)},
	"tapete_ranken": {"tex": "tapete_ranken", "tile": 1.5},
	"tapete_ranken_rosa": {"tex": "tapete_ranken", "tile": 1.5, "tint": Color(1.0, 0.80, 0.76)},
	"tapete_deco_petrol": {"tex": "tapete_deco", "tile": 1.4, "tint": Color(0.26, 0.52, 0.56)},
	"tapete_deco_schwarz": {"tex": "tapete_deco", "tile": 1.4, "tint": Color(0.42, 0.38, 0.34)},
	"tapete_streifen_blau": {"tex": "tapete_streifen", "tile": 1.3, "tint": Color(0.66, 0.80, 0.94)},
	"tapete_streifen_creme": {"tex": "tapete_streifen", "tile": 1.3, "tint": Color(1.10, 1.02, 0.86)},
	"tapete_streifen_salbei": {"tex": "tapete_streifen", "tile": 1.3, "tint": Color(0.74, 0.86, 0.70)},
	# Fenster mit Blick in Zimmer (src/shaders/raum.gdshader), Maße wie in blender/hochhaus.py
	"raum_wohn": {"raum": {"gruppe": 0.0, "breite": 3.25, "fenster": 1.5, "hoehe": 2.7, "sturz": 2.35, "vorhang": 0.62, "rollo": 0.12}},
	"raum_loggia": {"raum": {"gruppe": 0.0, "breite": 3.25, "fenster": 2.55, "hoehe": 2.7, "sturz": 2.37, "vorhang": 0.7, "rollo": 0.05}},
	"raum_kontor": {"raum": {"gruppe": 1.0, "breite": 3.6, "felder": 2.0, "fenster": 2.76, "hoehe": 3.25, "tiefe": 6.2, "sturz": 3.23, "vorhang": 0.06, "rollo": 0.42, "lamellen": 1.0, "an": 0.5}},
	"raum_deco": {"raum": {"gruppe": 1.0, "breite": 3.6, "felder": 2.0, "fenster": 2.5, "hoehe": 3.55, "tiefe": 6.2, "sturz": 3.7, "vorhang": 0.0, "rollo": 0.5, "lamellen": 1.0, "an": 0.5, "spiegel": 0.12}},
	"raum_glas": {"raum": {"gruppe": 1.0, "breite": 2.45, "felder": 3.0, "fenster": 2.45, "hoehe": 3.4, "tiefe": 7.0, "sturz": 3.5, "vorhang": 0.0, "rollo": 0.16, "lamellen": 1.0, "an": 0.35, "spiegel": 0.42, "glas": Color(0.50, 0.66, 0.70)}},
	"raum_laden": {"raum": {"gruppe": 1.0, "breite": 4.2, "fenster": 4.0, "hoehe": 3.0, "tiefe": 5.0, "sturz": 3.0, "vorhang": 0.0, "rollo": 0.0, "an": 0.9, "spiegel": 0.02}},
	"quader_hell_a": {"tex": "scan_quader_hell", "tile": 3.6, "tint": Color(1.38, 1.38, 1.36), "kern": Color(0.86, 0.80, 0.68), "quader": 1.0, "spiel": 0.09, "mauer": ""},
	"quader_grau_a": {"tex": "scan_quader_hell", "tile": 3.6, "tint": Color(1.03, 1.08, 1.18), "kern": Color(0.66, 0.64, 0.60), "quader": 1.0, "spiel": 0.10, "mauer": ""},
	"moertel": {"color": Color(0.42, 0.40, 0.36), "rough": 0.95, "bump": "scan_kratzputz", "tile": 1.1, "bumpy": 0.5},
	"klinker_a": {"color": Color(0.27, 0.085, 0.055), "rough": 0.72, "bump": "scan_beton", "tile": 0.7, "bumpy": 0.7},
	"klinker_b": {"color": Color(0.19, 0.065, 0.055), "rough": 0.68, "bump": "scan_beton", "tile": 0.7, "bumpy": 0.7},
	"klinker_c": {"color": Color(0.34, 0.125, 0.075), "rough": 0.75, "bump": "scan_beton", "tile": 0.7, "bumpy": 0.7},
	"terrakotta_dunkel": {"color": Color(0.33, 0.15, 0.10), "rough": 0.85, "bump": "scan_beton", "tile": 1.0, "bumpy": 0.6},
	"laerche": {"tex": "eigen_holz", "tile": 1.2, "tint": Color(0.98, 0.82, 0.68)},
	"laerche_hell": {"tex": "eigen_holz", "tile": 1.13, "tint": Color(1.12, 0.98, 0.84)},
	"laerche_dunkel": {"tex": "eigen_holz", "tile": 1.31, "tint": Color(0.78, 0.68, 0.60)},
	"palmdach": {"tex": "eigen_holz", "tile": 0.55, "tint": Color(0.74, 0.78, 0.74)},
	"palmdach_hell": {"tex": "eigen_holz", "tile": 0.50, "tint": Color(0.90, 0.96, 0.92)},
	"palmdach_dunkel": {"tex": "eigen_holz", "tile": 0.60, "tint": Color(0.56, 0.57, 0.53)},
	"strandholz": {"tex": "eigen_holz", "tile": 1.2, "tint": Color(0.70, 0.76, 0.80)}, # von Sonne und Salz ausgeblichen
	"strandholz_hell": {"tex": "eigen_holz", "tile": 1.13, "tint": Color(0.80, 0.88, 0.92)},
	"flasche_gruen": {"color": Color(0.03, 0.12, 0.05), "rough": 0.06},
	"flasche_braun": {"color": Color(0.10, 0.04, 0.015), "rough": 0.06},
	"flasche_klar": {"color": Color(0.56, 0.62, 0.60), "rough": 0.06},
	"flasche_bernstein": {"color": Color(0.50, 0.22, 0.04), "rough": 0.06},
	"flasche_rot": {"color": Color(0.32, 0.02, 0.03), "rough": 0.06},
	"saft_orange": {"color": Color(0.86, 0.40, 0.05), "rough": 0.15},
	"saft_rot": {"color": Color(0.62, 0.05, 0.07), "rough": 0.15},
	"saft_gruen": {"color": Color(0.42, 0.58, 0.14), "rough": 0.15},
	"fuge_dunkel": {"color": Color(0.11, 0.105, 0.10), "rough": 0.95},
	"leuchtwarm": {"glow": Color(1.0, 0.80, 0.52), "energy": 2.2},
	"sockelputz": {"tex": "scan_kratzputz", "tile": 2.0, "tint": Color(0.50, 0.49, 0.47), "wall": true, "flat": 1.0},
	"geraetelack": {"color": Color(0.56, 0.57, 0.55), "rough": 0.55, "metal": 0.1, "bump": "eigen_lack", "tile": 1.2, "bumpy": 0.3},
	"gehwegplatte": {"tex": "scan_beton", "tile": 2.4, "tint": Color(0.62, 0.61, 0.59)},
	"laufspur": {"spur": 0.62},
	"wasser": {"water": true},
	"glas": {"glass": true},
	"fensterscheibe": {"scheibe": true},
}

static var _cache := {}


static func tex(set_name: String, map: String) -> Texture2D:
	return load("res://assets/textures/%s/%s.jpg" % [set_name, map])


static func get_mat(n: String) -> Material:
	if _cache.has(n):
		return _cache[n]
	var c: Dictionary = T.get(n, {})
	var m := _gebraucht(n, T[n.trim_suffix("_g")]) if c.is_empty() and n.ends_with("_g") and T.has(n.trim_suffix("_g")) else _make(n, c)
	_cache[n] = m
	return m


static func _make(n: String, c: Dictionary) -> Material:
	if c.is_empty():
		push_warning("Material fehlt: " + n)
		return StandardMaterial3D.new()
	if c.has("water"):
		return water(0.0)
	if c.has("raum"):
		return _raum(c.raum)
	if c.has("scheibe"):
		return _scheibe()
	if c.has("spur"):
		var l := ShaderMaterial.new()
		l.shader = load("res://src/shaders/laufspur.gdshader")
		l.set_shader_parameter("t_spur", load("res://assets/textures/scan_laufspur/spur.png"))
		l.set_shader_parameter("staerke", float(c.spur))
		return l
	if c.has("fassade"):
		return _fassade(c)
	if c.has("mauer"):
		return _mauer(c)
	if c.has("satt"):
		return _kern(c)
	if c.has("alt"):
		return _stein(c)
	if c.has("tile_shader"):
		var f := ShaderMaterial.new()
		f.shader = load("res://src/shaders/fliese.gdshader")
		f.set_shader_parameter("tint", c.tint)
		return f
	if c.has("wall") or c.has("gray") or c.has("veins"):
		return _shader(c)
	var m := StandardMaterial3D.new()
	m.resource_name = n
	if c.has("glow"):
		m.albedo_color = c.glow
		m.emission_enabled = true
		m.emission = c.glow
		m.emission_energy_multiplier = c.energy
		return m
	if c.has("glass"):
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.albedo_color = c.get("tint", Color(0.55, 0.62, 0.60, 0.10))
		m.roughness = 0.12
		m.metallic_specular = 0.75
		m.specular_mode = BaseMaterial3D.SPECULAR_SCHLICK_GGX
		return m
	var s := 1.0 / float(c.get("tile", 1.0))
	m.uv1_scale = Vector3(s, s, 1)
	m.uv1_offset = c.get("off", Vector3.ZERO)
	if c.has("durch"): # Papier lässt Licht durch
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.backlight_enabled = true
		m.backlight = Color(c.color) * float(c.durch)
	if c.has("tex"):
		m.albedo_texture = tex(c.tex, "diff")
		m.albedo_color = c.get("tint", Color.WHITE)
		m.normal_enabled = true
		m.normal_texture = tex(c.tex, "nor")
		m.roughness_texture = tex(c.tex, "arm")
		m.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
		m.roughness = c.get("rough_mul", 1.0)
		m.ao_enabled = true
		m.ao_texture = tex(c.tex, "arm")
		m.ao_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
	else:
		m.albedo_color = c.color
		m.roughness = c.get("rough", 0.5)
		m.metallic = c.get("metal", 0.0)
		if c.has("bump"):
			m.normal_enabled = true
			m.normal_texture = tex(c.bump, "nor")
			m.normal_scale = c.get("bumpy", 0.5)
	return m


## Gealterter Stuck (alt = 1, gestrichen) oder Naturstein (alt = 0).
static func _stein(c: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://src/shaders/stein.gdshader")
	m.set_shader_parameter("t_stein", tex("rough_concrete", "diff"))
	m.set_shader_parameter("t_stein_n", tex("rough_concrete", "nor"))
	m.set_shader_parameter("t_haut", tex("scan_putz", "diff"))
	m.set_shader_parameter("t_haut_n", tex("scan_putz", "nor"))
	m.set_shader_parameter("t_orn", load("res://assets/textures/stuck_orn/stuck_orn.png")) # Ornamente aus blender/stuck.py
	m.set_shader_parameter("anstrich", float(c.alt))
	m.set_shader_parameter("korn", float(c.get("korn", 0.0)))
	for k: String in ["haut", "darunter", "stein"]:
		m.set_shader_parameter(k, c[k])
	return m


static func _shader(c: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	var kind := "marble" if c.has("veins") else ("cloth" if c.has("gray") else "wall")
	if kind == "cloth" and c.has("alpha"):
		kind = "sheer"
	m.shader = load("res://src/shaders/%s.gdshader" % kind)
	m.set_shader_parameter("tile", float(c.tile))
	if kind == "marble":
		return m
	m.set_shader_parameter("t_diff", tex(c.tex, "diff"))
	m.set_shader_parameter("t_nor", tex(c.tex, "nor"))
	m.set_shader_parameter("t_arm", tex(c.tex, "arm"))
	m.set_shader_parameter("tint", c.get("gray", c.get("tint", Color.WHITE)))
	if kind == "wall":
		m.set_shader_parameter("flatten", float(c.get("flat", 0.0)))
		m.set_shader_parameter("age", float(c.get("age", 1.0)))
		m.set_shader_parameter("t_korn", tex("scan_kratzputz", "nor"))
	if kind == "sheer":
		m.set_shader_parameter("alpha", float(c.alpha))
	return m


static func _pbr(shader: String, c: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://src/shaders/%s.gdshader" % shader)
	for k: String in ["diff", "nor", "arm"]:
		m.set_shader_parameter("t_" + k, tex(c.tex, k))
	m.set_shader_parameter("tile", float(c.tile))
	m.set_shader_parameter("tint", c.get("tint", Color.WHITE))
	return m


## Straßenputz; "fassade" ist der Name der Maske in assets/haus/masken oder leer (Erker, Nebenflächen).
static func _fassade(c: Dictionary) -> ShaderMaterial:
	var m := _pbr("fassade", c)
	m.set_shader_parameter("t_korn", tex("white_stucco", "nor"))
	m.set_shader_parameter("flatten", float(c.get("flat", 0.85)))
	m.set_shader_parameter("pflege", float(c.get("pflege", 0.0)))
	if c.fassade == "":
		return m
	_maske(m, c.fassade, c.feld)
	m.set_shader_parameter("t_risse", load("res://assets/haus/masken/%s_risse.png" % c.fassade))
	if c.has("alt"):
		m.set_shader_parameter("alt_farbe", c.alt)
	return m


## Alterungsmaske eines Hauses; feld = Breite, Unterkante und Höhe in Metern.
static func _maske(m: ShaderMaterial, haus: String, feld: Vector3) -> void:
	m.set_shader_parameter("mit_maske", true)
	m.set_shader_parameter("t_maske", load("res://assets/haus/masken/%s.png" % haus))
	m.set_shader_parameter("breite", feld.x)
	m.set_shader_parameter("z0", feld.y)
	m.set_shader_parameter("hoehe", feld.z)
	m.set_shader_parameter("versatz", Vector2(hash(haus) % 97, hash(haus) % 89))


## Ziegel und Quader; "mauer" ist der Name der Maske oder leer.
static func _mauer(c: Dictionary) -> ShaderMaterial:
	var m := _pbr("mauer", c)
	m.set_shader_parameter("t_form", load("res://assets/textures/%s/form.png" % c.tex))
	m.set_shader_parameter("t_stein", load("res://assets/textures/%s/stein.png" % c.tex))
	var ton := "res://assets/textures/%s/ton.png" % c.tex
	if ResourceLoader.exists(ton):
		m.set_shader_parameter("t_ton", load(ton))
		m.set_shader_parameter("mit_ton", true)
	for k: String in ["kern", "spiel", "quader", "menge", "putzreste", "pflege"]:
		if c.has(k):
			m.set_shader_parameter(k, c[k])
	if c.has("putzreste"):
		m.set_shader_parameter("t_putz", tex("scan_kratzputz", "diff"))
		m.set_shader_parameter("t_putz_n", tex("scan_kratzputz", "nor"))
	if c.mauer != "":
		_maske(m, c.mauer, c.feld)
	return m


## Kennt die Tabelle dieses Material (auch als gebrauchte Fassung "<name>_g")?
static func kennt(n: String) -> bool:
	return T.has(n) or T.has(n.trim_suffix("_g"))


## Lack und Holz mit Gebrauchsspuren; die Endung _g setzt blender/kit.py an Möbeln und Spielgeräten.
static func _gebraucht(n: String, c: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.resource_name = n
	m.shader = load("res://src/shaders/gebraucht.gdshader")
	m.set_shader_parameter("t_spuren", load("res://assets/textures/eigen_gebrauch/spuren.png"))
	m.set_shader_parameter("tile", float(c.get("tile", 1.2)))
	if c.has("tex"):
		m.set_shader_parameter("mit_bild", true)
		for k: String in ["diff", "nor", "arm"]:
			m.set_shader_parameter("t_" + k, tex(c.tex, k))
		m.set_shader_parameter("farbe", c.get("tint", Color.WHITE))
		m.set_shader_parameter("rauh", c.get("rough_mul", 1.0))
		return m
	m.set_shader_parameter("t_nor", tex(c.get("bump", "eigen_lack"), "nor"))
	m.set_shader_parameter("farbe", c.color)
	m.set_shader_parameter("rauh", c.get("rough", 0.5))
	m.set_shader_parameter("metall", c.get("metal", 0.0))
	m.set_shader_parameter("bumpy", c.get("bumpy", 0.3))
	if n.begins_with("lack_"): # Spielgeräte: Stahl mit Grundierung unter dem Lack
		m.set_shader_parameter("grund", Color(0.36, 0.33, 0.30))
		m.set_shader_parameter("grund_metall", 0.35)
	return m


## Glasscheibe mit Zimmer dahinter.
static func _raum(c: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://src/shaders/raum.gdshader")
	for k: String in ["tag", "lampe"]:
		m.set_shader_parameter("t_" + k, load("res://assets/textures/fensterraeume/%s.jpg" % k))
	m.set_shader_parameter("t_himmel", load("res://assets/hdri/sky.hdr"))
	for k: String in c:
		m.set_shader_parameter(k, c[k])
	return m


## Fenster und Glastüren mit echtem Raum dahinter: klare Spiegelung je nach Blickwinkel.
static func _scheibe() -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://src/shaders/scheibe.gdshader")
	m.set_shader_parameter("t_himmel", load("res://assets/hdri/sky.hdr"))
	return m


## Abendstimmung für alle Fenster mit Zimmern.
static func abend(ja: bool) -> void:
	for n: String in T:
		if T[n].has("raum") or T[n].has("scheibe"):
			var m := get_mat(n) as ShaderMaterial
			m.set_shader_parameter("abend", 1.0 if ja else 0.0)
			m.set_shader_parameter("t_himmel", load("res://assets/hdri/%s.hdr" % ("abend" if ja else "sky")))
			m.set_shader_parameter("himmel_kraft", 0.55 if ja else 1.0)
	StadtFernhaus.abend(ja)


## Stufenlose Dämmerung für alle Fenster: wert 0 = Tag, 1 = Nacht; ton färbt den gespiegelten Himmel (src/tageszeit.gd).
static func daemmerung(wert: float, ton: Color) -> void:
	for n: String in T:
		if T[n].has("raum") or T[n].has("scheibe"):
			var m := get_mat(n) as ShaderMaterial
			m.set_shader_parameter("abend", wert)
			m.set_shader_parameter("himmel_ton", Vector3(ton.r, ton.g, ton.b))
	StadtFernhaus.daemmerung(wert)
	StadtRand.daemmerung(wert)


## Unterputz und Ziegel in den Bruchstellen.
static func _kern(c: Dictionary) -> ShaderMaterial:
	var m := _pbr("kern", c)
	for k: String in ["satt", "reste", "grob"]:
		m.set_shader_parameter(k, float(c.get(k, 0.0)))
	return m


## Wasser: flow 0 = stehend, 1 = Strahl.
static func water(flow: float) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://src/shaders/wasser.gdshader")
	var t := NoiseTexture2D.new()
	t.noise = FastNoiseLite.new()
	(t.noise as FastNoiseLite).frequency = 0.02
	t.seamless = true
	t.as_normal_map = true
	t.bump_strength = 6.0
	m.set_shader_parameter("ripple", t)
	m.set_shader_parameter("flow", flow)
	return m
